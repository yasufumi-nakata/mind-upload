"""Exact, versioned indexes for the Shiu et al. example wiring files.

Only parse tables. Never run downloaded code. Keep the original directed
pair counts separate from the sign assigned by these model files.
"""
from dataclasses import dataclass

import numpy as np
import pyarrow.parquet as pq

INPUTS = {
    "2023_03_23_completeness_630_final.csv": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/2023_03_23_completeness_630_final.csv",
        "e6b71e17671a9bdb05f55e4bc6774640a1418cb7a05125e0fc994ad40f9bfdfb",
    ),
    "2023_03_23_connectivity_630_final.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/2023_03_23_connectivity_630_final.parquet",
        "94db8c650533bc36ffa3223f2e62325d5648b8d6bd31c3a4e1c804628c7557b3",
    ),
    "Completeness_783.csv": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/Completeness_783.csv",
        "bbb847a4cc2caaa7a16349722d220c087317b946d148d4d592d94d250617a311",
    ),
    "Connectivity_783.parquet": (
        "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960/Connectivity_783.parquet",
        "efeb23fb99098e9c390f6869969b2a121a2ee92c833cfc45ecb2c1d8e1af0347",
    ),
}
VERSION = {630: tuple(INPUTS)[:2], 783: tuple(INPUTS)[2:]}


@dataclass
class Graph:
    ids: np.ndarray
    src: np.ndarray
    dst: np.ndarray
    count: np.ndarray
    sign: np.ndarray

    def directed(self):
        return self.src.astype(np.int64) * len(self.ids) + self.dst

    def degrees(self, minimum):
        mask = self.count >= minimum
        return (np.bincount(self.dst[mask], minlength=len(self.ids)),
                np.bincount(self.src[mask], minlength=len(self.ids)))


def versions(*vv):
    return {key: INPUTS[key] for v in vv for key in VERSION[v]}


def read(paths, version):
    cells, edges = VERSION[version]
    ids = np.loadtxt(paths[cells], skiprows=1, usecols=0, dtype=np.int64, delimiter=',')
    assert np.all(ids[1:] > ids[:-1])
    table = pq.ParquetFile(paths[edges])
    n = table.metadata.num_rows
    source = np.empty(n, np.int32)
    target = np.empty_like(source)
    contact = np.empty(n, np.int32)
    sign = np.empty(n, np.int8)
    start = 0
    for batch in table.iter_batches(batch_size=131072):
        a = {k: batch.column(k).to_numpy() for k in batch.schema.names}
        size = batch.num_rows
        s = slice(start, start + size)
        for dest, label in [(source, 'Presynaptic'), (target, 'Postsynaptic')]:
            idx = a[label + '_Index']
            assert idx.min() >= 0 and idx.max() < len(ids)
            assert np.array_equal(ids[idx], a[label + '_ID'])
            dest[s] = idx
        w, c = a['Excitatory'], a['Connectivity']
        assert np.all((w == 1) | (w == -1))
        assert np.array_equal(w * c, a['Excitatory x Connectivity'])
        assert 0 < c.min() <= c.max() <= np.iinfo(contact.dtype).max
        contact[s], sign[s] = c, w
        start += size
    assert start == n
    return Graph(ids, source, target, contact, sign)
