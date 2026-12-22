"""Build the guide's bilingual worked examples. The site build reads aggregates only."""
import json
from html import escape
from pathlib import Path
import re
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = 'https://github.com/yasufumi-nakata/mind-upload/blob/main/analysis/'
STUDIES = ('wiring', 'flydata', 'identity', 'redetection', 'proofreading', 'edittime', 'repeats', 'recording', 'pairing', 'alignment', 'readout', 'recognition', 'rejection', 'catalogue', 'fusion', 'movies', 'targets', 'partners', 'sampling', 'across', 'choices', 'horizon', 'preservation', 'spines', 'spacing', 'regions', 'retention', 'linking', 'power', 'runtime', 'traffic', 'replay', 'dropout', 'transfer', 'calibration', 'restart', 'feedback', 'matching', 'bouts', 'adaptation', 'future')


def data(name):
    return json.loads((ROOT / 'data' / 'experiments' / (name + '.json')).read_text(encoding='utf-8'))


def table(caption, columns, rows, compact=False):
    """All markup in cells is authored here. Provide explicit row/column labels and a scroll target."""
    classes = 'ex-table' + (' ex-compact' if compact else '')
    title = escape(caption)
    head = ''.join(f'<th scope="col">{c}</th>' for c in columns)
    cells = []
    for row in rows:
        if len(row) != len(columns):
            raise ValueError(caption)
        cells.append(f'<tr><th scope="row">{row[0]}</th>' +
                     ''.join(f'<td>{item}</td>' for item in row[1:]) + '</tr>')
    return (f'<div class="{classes}" tabindex="0" role="region" aria-label="{title}">'
            f'<table><caption>{title}</caption><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(cells)}</tbody></table></div>')


def compare(label, metrics, choices, default=0):
    """Enhance precomputed results with a native select. Authors also provide a static table."""
    def attr(x):
        return escape(json.dumps(x, ensure_ascii=False), quote=True)
    options = []
    for j, (title, values) in enumerate(choices):
        if len(values) != len(metrics):
            raise ValueError(label)
        selected = ' selected' if j == default else ''
        options.append(f'<option value="{j}" data-values="{attr(values)}"{selected}>{escape(title)}</option>')
    items = ''.join(f'<div><dt>{escape(key)}</dt><dd>{escape(val)}</dd></div>'
                    for key, val in zip(metrics, choices[default][1]))
    return ('<div class="ex-compare" data-comparison hidden data-no-terms="true">'
            f'<label>{escape(label)}<select>{"".join(options)}</select></label>'
            f'<dl aria-live="polite" aria-atomic="true">{items}</dl></div>')


def run_links(lang, name, tasks, extra=''):
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    code, guide, numbers, back = (
        ('計算コード', '実行方法と入力の版', '集計値（JSON）', '12課題の実験ノート') if ja else
        ('Analysis code', 'Run instructions and input versions', 'Counts and estimates (JSON)', 'All research notes'))
    links = [f'<a href="{BASE}{name}.py">{code}</a>', f'<a href="{BASE}README.md#{name}">{guide}</a>',
             f'<a href="/data/experiments/{name}.json">{numbers}</a>']
    route = '研究課題' if ja else 'Tasks'
    route_links = ' · '.join(f'<a href="{prefix}history.html#{task}">{task}</a>' for task in tasks)
    return ('<div class="ex-run"><ul>' + ''.join(f'<li>{item}</li>' for item in links) + '</ul>' + extra
            + f'<p>{route}　{route_links}</p><p><a href="{prefix}experiments/">{back}</a></p></div>')


def detail(title, body):
    return f'<details class="ex-more"><summary>{escape(title)}</summary>{body}</details>'


def install(page, section, pages):
    """A note exports a title, lead and an ordered list of paired sections."""
    refs = json.loads((ROOT / 'content' / 'references.json').read_text(encoding='utf-8'))
    tasks = {}

    def record_links(lang, name, numbers, extra=''):
        if tasks.setdefault(name, tuple(numbers)) != tuple(numbers):
            raise ValueError(f'Task numbers differ between languages in {name}.')
        return run_links(lang, name, numbers, extra)

    parts = {'data': data, 'table': table, 'compare': compare, 'run_links': record_links, 'detail': detail}
    notes = {}
    for name in STUDIES + ('index',):
        note = runpy.run_path(str(HERE / (name + '.py')), init_globals={**parts, 'notes': notes})
        if name != 'index':
            notes[name] = {k: note[k] for k in ('title', 'lead')}
            notes[name]['tasks'] = tasks[name]
            ids = sorted({ref for part in note['sections'] for ref in re.findall(r'\[\[([A-Z0-9_]+)\]\]', part[3])})
            notes[name]['sources'] = ' '.join(
                ' '.join([refs[ref]['title'], refs[ref]['doi'], refs[ref]['author_display'][0],
                          *refs[ref].get('search_aliases', ())]) for ref in ids)
        key = 'experiments/' + name
        page(key, *note['title'], *note['lead'], [section(*entry) for entry in note['sections']])
        if 'intro' in note:
            pages[key]['intro'] = dict(zip(('ja', 'en'), note['intro']))
        if 'takeaways' in note:
            pages[key]['takeaways'] = {lang: [row[n] for row in note['takeaways']]
                                       for n, lang in enumerate(('ja', 'en'))}
