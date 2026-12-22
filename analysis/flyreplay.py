"""Drive the site model from only the 21 input cells in each example trial."""
from contextlib import contextmanager
import json
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
import pyarrow.parquet as pq

from flymodel import read, versions

INPUTS = {
    "sugarR_100Hz.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/results/example/sugarR_100Hz.parquet",
        "93722ec03c3faa5a85790d77ed16bdd7f1e38a7c847ed0bc3af3dc2e4d0c3d34",
    ),
    "sugarR.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/results/example/sugarR.parquet",
        "83921d50089d966785e402d6c0e3be5ab3eba5beb680410a09c557b0f22dcc28",
    ),
    "sugarR-720575940621754367.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/results/example/sugarR-720575940621754367.parquet",
        "f7d7cd7386663cbce864d6ca132ce5992d0cdb65f281b30768c3afe0804514a6",
    ),
    "sugarR-720575940617937543.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/results/example/sugarR-720575940617937543.parquet",
        "e0d39699bd979a5761138dbab964dbfe1c55feb945349cd24bc1c1f9a925753b",
    ),
    "sugarR-720575940622695448.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/results/example/sugarR-720575940622695448.parquet",
        "c6b5e102249e23c30989ad66ad897d81a6453681ba3756dd30c83e956aee803e",
    ),
    "example.ipynb": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/example.ipynb",
        "1737c3043af700504c4791c4bfc02d1856bbeb0d36c469832e4b9399dfddda3a",
    ),
    "model.py": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/model.py",
        "fc45837d7122c6ce2a7f3f2f23c515992e4b232aadb919efabb72337fac88e4e",
    ),
}
INPUTS.update(versions(630))
CONTROL = 'sugarR_100Hz.parquet'
MN9 = 720575940660219265
TRIALS, TICKS = 30, 10000


def source_ids(path):
    # Parse numeric constants in a pinned file. Do not execute notebook cells.
    text = '\n'.join(''.join(cell['source']) for cell in json.loads(path.read_text())['cells']
                     if cell['cell_type'] == 'code')
    match = re.search(r'neu_sugar\s*=\s*\[([\d,\s]+)\]', text)
    ids = np.array([int(k) for k in re.findall(r'\d+', match.group(1))], dtype=np.int64)
    assert len(np.unique(ids)) == len(ids) == 21
    assert re.search(rf'id_mn9\s*=\s*{MN9}\b', text) and MN9 not in ids
    return ids


def locate(ids, query):
    loc = np.searchsorted(ids, query)
    assert np.all(ids[loc] == query)
    return loc


def trials(file, ids):
    tab = pq.read_table(file)
    sec, trial, neuron = [tab[k].to_numpy() for k in ('t', 'trial', 'flywire_id')]
    assert tab['exp_name'].unique().to_pylist() == [file.stem]
    assert neuron.dtype == np.int64 and np.array_equal(np.unique(trial), np.arange(TRIALS))
    ticks = np.rint(sec*TICKS).astype(np.int32)
    assert np.max(np.abs(ticks-sec*TICKS)) < 1.e-7 and ticks.min() >= 0 and ticks.max() < TICKS
    cells = locate(ids, neuron)
    result = []
    for k in range(TRIALS):
        select = trial == k
        ev = np.column_stack([ticks[select], cells[select]]).astype(np.int32)
        ev = ev[np.lexsort((ev[:, 1], ev[:, 0]))]
        assert not np.any(np.all(ev[1:] == ev[:-1], axis=1))
        result.append(ev)
    return result


class Worker:
    """Native int32 input/output to a local, isolated worker compiled from this checkout."""
    def __init__(self, child, graph, fixed):
        self.child = child
        self.g = graph
        n = len(graph.ids)
        self.fixed = np.zeros(n, bool)
        self.fixed[fixed] = True
        self.offset = np.r_[0, np.cumsum(np.bincount(graph.src, minlength=n))]
        self.order = np.argsort(graph.src, kind='stable')
        self.send([n, len(graph.src), len(fixed)])
        self.send(self.offset)
        self.send(graph.dst[self.order])
        self.send((graph.count * graph.sign)[self.order])
        self.send(fixed)

    def send(self, block):
        self.child.stdin.write(np.ascontiguousarray(block, dtype=np.int32).tobytes())

    def edge(self, src, dst):
        lo, hi = self.offset[src:src+2]
        (loc,) = np.flatnonzero(self.g.dst[self.order[lo:hi]] == dst)
        return int(lo + loc)

    def run(self, inputs, duration=TICKS, split=-1, omit=0, minimum=1, mute=-1, remove=-1, gain=(1, 1)):
        self.send([len(inputs), duration, split, omit, minimum, mute, remove, *gain])
        self.send(inputs)
        self.child.stdin.flush()
        header = self.child.stdout.read(4)
        if len(header) != 4:
            raise RuntimeError('Replay stopped before returning an event count')
        n = int(np.frombuffer(header, dtype=np.int32)[0])
        out = np.frombuffer(self.child.stdout.read(8*n), dtype=np.int32).reshape(n, 2)
        return out[np.lexsort((out[:, 1], out[:, 0]))]


@contextmanager
def worker(g, fixed):
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/'replay'
        cmd = ['c++', '-O3', '-std=c++17', '-ffp-contract=off', '-Wall', '-Wextra',
               str(Path(__file__).with_name('fly_replay.cpp')), '-o', str(exe)]
        subprocess.run(cmd, check=True)
        with subprocess.Popen([str(exe), str(Path(tmp)/'state.bin')],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            try:
                yield Worker(proc, g, fixed)
            finally:
                proc.stdin.close()
                proc.stdout.close()
                proc.wait()
            if proc.returncode:
                raise RuntimeError(f'Replay worker exited with status {proc.returncode}')


def study(paths):
    g = read(paths, 630)
    return g, locate(g.ids, source_ids(paths['example.ipynb'])), locate(g.ids, MN9)


def clamp(sim, events):
    return events[sim.fixed[events[:, 1]]]


def match(t0, t1, tolerance):
    """Maximum-cardinality one-to-one matching of two sorted trains on the tick grid."""
    j = total = 0
    for t in t0:
        while j < len(t1) and t1[j] < t - tolerance:
            j += 1
        if j < len(t1) and t1[j] <= t + tolerance:
            j += 1
            total += 1
    return total


def matching(before, after):
    """Only match within the same trial and cell, then pool counts."""
    base, new = sum(map(len, before)), sum(map(len, after))
    summary = dict(original=base, spikes=new)
    for delta in (0, 10, 50):
        tp = sum(match(u, v, delta) for u, v in zip(before, after, strict=True))
        summary[f'f1_{delta}'] = round(2*tp/(base+new), 8) if base + new else None
    return summary


def target(events, cell, start=0, stop=TICKS):
    return events[(events[:, 1] == cell) & (events[:, 0] >= start) & (events[:, 0] < stop), 0]


def control_paths():
    return {k: v for k, v in INPUTS.items() if k == CONTROL or not k.startswith('sugar')}


def baseline(paths, sim):
    result = trials(paths[CONTROL], sim.g.ids)
    for k, original in enumerate(result):
        if not np.array_equal(original, sim.run(clamp(sim, original))):
            raise ValueError(f'Baseline firing mismatch on trial {k}')
    return result
