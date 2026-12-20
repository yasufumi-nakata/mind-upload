"""Recompute the odor-choice example with Python 3.10+ (standard library).

    python3 odor_choice.py elife-70317-fig4-data1.xlsx
    python3 odor_choice.py --fetch

Source: Lesar et al. (2021), eLife 10:e70317, Fig. 4, source data 1.
https://doi.org/10.7554/eLife.70317
The three groups also appear in Table 2. The forecasts are the guide's
retrospective comparisons. The authors did not fit these predictors.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SOURCE = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC8510578.1/elife-70317-fig4-data1.xlsx'
DIGEST = '79bf5f9e5671d1260b93529a25e341872687a37aaca13925d38e5aad309ba856'
# Only these sheets of the byte-verified workbook are used. B = animal ID,
# E = naive, F = immediate or next day, G = next day if tested immediately.
SHEETS = {4: 'Paired x2', 5: 'Paired x2, only test next day', 3: 'Paired x5'}


def rates(sequences):
    """C is the CO₂ arm and A is the air arm. Keep one row per larva."""
    if not sequences or any(not s or set(s) - {'A', 'C'} for s in sequences):
        raise ValueError('Expected a nonempty A/C sequence for every larva')
    return [s.count('C') / len(s) for s in sequences]


def summarize(sequences):
    per_larva = rates(sequences)
    count = sum(s.count('C') for s in sequences)
    total = sum(map(len, sequences))
    return dict(co2=count, choices=total, pooled=count / total, per_larva=mean(per_larva),
                fewest=min(map(len, sequences)), most=max(map(len, sequences)))


def forecasts(now, later):
    """Each target contributes equally. No next-day data enter a forecast."""
    if len(now) != len(later) or len(now) < 2:
        raise ValueError('Need two or more paired observations')
    other = []
    baseline = []
    for i, target in enumerate(later):
        peers = now[:i] + now[i + 1:]
        other.append(mean((p - target) ** 2 for p in peers))
        baseline.append(mean(peers))
    # The whole slider can be reconstructed from three aggregate errors.
    def error(weight):
        return mean((weight * x + (1 - weight) * m - y) ** 2
                    for x, m, y in zip(now, baseline, later))

    return dict(own=error(1), other=mean(other), peer_mean=error(0), half=error(0.5))


def sensitivity(now, later):
    """Omit each larva in turn from both forecasts and targets. Not a confidence interval."""
    if len(now) != len(later) or len(now) < 3:
        raise ValueError('Need three or more paired observations')
    differences = []
    for i in range(len(now)):
        mse = forecasts(now[:i] + now[i + 1:], later[:i] + later[i + 1:])
        differences.append(mse['half'] - mse['peer_mean'])
    return dict(half_minus_mean_min=min(differences), half_minus_mean_max=max(differences))


def analyze(data):
    """Read only the pinned file, directly from memory, without extracting it."""
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Workbook differs from the original PMC file. Check the source and version.')
    result = {}
    ids = set()
    with ZipFile(io.BytesIO(data)) as book:
        def xml(path):
            return ET.fromstring(book.read('xl/' + path))

        strings = [''.join(e.itertext()) for e in xml('sharedStrings.xml')]
        for number, name in SHEETS.items():
            sheet = xml(f'worksheets/sheet{number}.xml')
            rows = []
            for row in sheet.find('{*}sheetData'):
                if int(row.get('r')) < 6:
                    continue
                cells = {c.get('r').rstrip('0123456789'): strings[int(c.findtext('{*}v'))]
                         for c in row if c.get('t') == 's'}
                if not cells:
                    continue
                if cells['B'] in ids:
                    raise ValueError('Repeated animal ID')
                ids.add(cells['B'])
                rows.append(cells)
            next_col = 'F' if number == 5 else 'G'
            day = [r[next_col] for r in rows]
            group = dict(larvae=len(rows), before=summarize([r['E'] for r in rows]),
                         next_day=summarize(day))
            if next_col == 'G':
                immediate = [r['F'] for r in rows]
                x, y = rates(immediate), rates(day)
                group.update(immediate=summarize(immediate), mse=forecasts(x, y),
                             omit_one=sensitivity(x, y), squared_mean_shift=(mean(x) - mean(y)) ** 2)
            result[name] = group
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('workbook', nargs='?', type=Path, help='Original, unmodified XLSX file')
    source.add_argument('--fetch', action='store_true', help='Read the open file from PMC')
    args = parser.parse_args()
    if args.fetch:
        with urlopen(SOURCE, timeout=30) as response:
            data = response.read(1_000_000)
    else:
        data = args.workbook.read_bytes()
    print(json.dumps(analyze(data), indent=2))


if __name__ == '__main__':
    main()
