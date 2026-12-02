#!/usr/bin/env python3
"""Measure what participation has contributed, using the public ledger.

    python scripts/participation_metrics.py                    # read origin/participation-ledger with git
    python scripts/participation_metrics.py --ledger-dir DIR   # read state.json and status.json from DIR
    python scripts/participation_metrics.py --format json

The report separates volume (verified units, notes) from effect: whether a unit added
information the verifier did not already compute, whether editors decided or published
notes, and whether accounts other than the maintainers took part. Notes stay encrypted;
this script reads only their ledger records.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EFFECT = runpy.run_path(str(ROOT / 'content/participation_effect.py'))
CATALOG = json.loads((ROOT / 'participation/catalog.json').read_text(encoding='utf-8'))
DEFAULT_REF = 'origin/participation-ledger'
MAINTAINERS = (52214705,)  # yasufumi-nakata, the site owner and editor
NOTE_STATES = ('pending', 'adopted', 'declined', 'published')
DECIDED = ('adopted', 'declined', 'published')


def load_ledger(ref=DEFAULT_REF, directory=None):
    """Return (state, status, source) from a folder or a git ref of the ledger branch."""
    if directory:
        folder = Path(directory)
        state, status = (json.loads((folder / name).read_text(encoding='utf-8')) for name in ('state.json', 'status.json'))
        return state, status, str(folder)
    loaded = []
    for name in ('state.json', 'status.json'):
        result = subprocess.run(['git', '-C', str(ROOT), 'show', f'{ref}:{name}'], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f'{ref}:{name} を読めません。`git fetch origin participation-ledger` を実行してください。')
        loaded.append(json.loads(result.stdout))
    commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', ref], capture_output=True, text=True).stdout.strip()
    return loaded[0], loaded[1], f'{ref} ({commit})' if commit else ref


def iso(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).strftime('%Y-%m-%d %H:%M UTC') if timestamp else None


def actor_class(record, maintainers):
    if record.get('origin') == 'migration':
        return 'migration'
    actor = record.get('actor')
    if actor is None:
        return 'unknown'
    return 'maintainer' if actor in maintainers else 'external'


def summarize(state, status, maintainers=MAINTAINERS):
    """Compute effect indicators per project and for the whole ledger."""
    units = [u for u in state.get('units', {}).values() if u.get('state') == 'accepted']
    notes = list(state.get('notes', {}).values())
    live = {p['id']: p for p in status.get('projects', [])}
    reference_time = status.get('updated_at')
    project_ids = list(dict.fromkeys([p['id'] for p in CATALOG['projects']] + list(live)))
    projects = []
    for pid in project_ids:
        mine = [u for u in units if u.get('project') == pid]
        own_notes = [n for n in notes if n.get('project') == pid]
        times = sorted(u['accepted_at'] for u in mine if u.get('accepted_at'))
        classes = Counter(actor_class(u, maintainers) for u in mine)
        note_states = Counter(n.get('state') for n in own_notes)
        link = EFFECT['LINKS'].get(pid, {})
        info = live.get(pid, {})
        new_information = 0 if EFFECT['VERIFICATION'] == 'recomputed' else len(mine)
        projects.append(dict(
            id=pid, retired=bool(info.get('retired')), accepted=len(mine), open=info.get('open'), total=info.get('total'),
            contributors=len({u.get('actor') for u in mine if u.get('actor') is not None}),
            accepted_by=dict(classes), backends=dict(Counter(u.get('backend') for u in mine)),
            first_accepted=iso(times[0]) if times else None, last_accepted=iso(times[-1]) if times else None,
            notes=len(own_notes), notes_by_state={s: note_states.get(s, 0) for s in NOTE_STATES},
            external_notes=sum(actor_class(n, maintainers) == 'external' for n in own_notes),
            new_information_units=new_information, plan=list(link.get('plan', ())),
        ))
    actors = Counter(u.get('actor') for u in units if u.get('actor') is not None)
    note_actors = Counter(n.get('actor') for n in notes if n.get('actor') is not None)
    external = sorted({a for a in list(actors) + list(note_actors) if a not in maintainers})
    note_states = Counter(n.get('state') for n in notes)
    decided = sum(note_states.get(s, 0) for s in DECIDED)
    pending_times = [n.get('created_at') or n.get('imported_at') for n in notes if n.get('state') == 'pending']
    pending_times = [t for t in pending_times if t]
    oldest_days = round((reference_time - min(pending_times)) / 86400, 1) if pending_times and reference_time else None
    maintainer_units = sum(n for a, n in actors.items() if a in maintainers)
    # Accepted challenge steps are checked solutions, not recomputations, so each one is new information.
    steps = [s for entry in (state.get('challenges') or {}).values() for s in entry.get('steps', [])]
    step_actors = Counter(s.get('actor') for s in steps if s.get('actor') is not None)
    totals = dict(
        version=status.get('version'), updated_at=iso(reference_time), accepted=len(units),
        open=sum(p['open'] or 0 for p in projects if not p['retired'] and p['open'] is not None),
        notes=len(notes), notes_by_state={s: note_states.get(s, 0) for s in NOTE_STATES},
        decided_notes=decided, review_rate=round(decided / len(notes), 3) if notes else None,
        oldest_pending_days=oldest_days, published_notes=note_states.get('published', 0),
        new_information_units=sum(p['new_information_units'] for p in projects),
        challenge_steps=len(steps), challenge_contributors=len(step_actors),
        external_challenge_steps=sum(n for a, n in step_actors.items() if a not in maintainers),
        contributors=len(set(actors) | set(note_actors) | set(step_actors)),
        external_contributors=len(set(external) | {a for a in step_actors if a not in maintainers}),
        external_units=sum(n for a, n in actors.items() if a not in maintainers),
        external_notes=sum(n for a, n in note_actors.items() if a not in maintainers),
        maintainer_unit_share=round(maintainer_units / len(units), 3) if units else None,
        verification=EFFECT['VERIFICATION'],
    )
    return dict(totals=totals, projects=projects, contributors=dict(
        units={str(a): n for a, n in actors.most_common()}, notes={str(a): n for a, n in note_actors.most_common()}),
        flags=flags(totals))


def flags(totals):
    """Conditions that limit effect, in the order they should be addressed."""
    found = []
    if totals['open'] == 0:
        found.append(('intake_exhausted', '受付可能な計算課題が0件です。新しい版のカタログが必要です。'))
    if totals['notes'] and totals['decided_notes'] == 0:
        found.append(('review_backlog', f'提案{totals["notes"]}件のうち、編集判断を終えたものはありません。'))
    if totals['accepted'] and totals['new_information_units'] == 0 and totals['challenge_steps'] == 0:
        found.append(('no_new_information', '検算済みの計算はすべて検算器が再計算する練習で、受理された課題の解き方もまだありません。'))
    if totals['maintainer_unit_share'] is not None and totals['maintainer_unit_share'] >= 0.9:
        found.append(('single_contributor', f'検算済みの計算の{totals["maintainer_unit_share"]:.1%}が管理者のアカウントからです。'))
    if totals['published_notes'] == 0:
        found.append(('no_site_effect', '公開された提案がなく、参加の成果はまだサイトに反映されていません。'))
    return [dict(id=key, message=message) for key, message in found]


def render_markdown(summary, source):
    t = summary['totals']
    rate = '—' if t['review_rate'] is None else f'{t["review_rate"]:.1%}'
    share = '—' if t['maintainer_unit_share'] is None else f'{t["maintainer_unit_share"]:.1%}'
    lines = [
        '# 参加の効果の集計', '',
        f'- 台帳：{source}（版 {t["version"]}、更新 {t["updated_at"]}）',
        f'- 検証方式：{t["verification"]}（recomputed は、検算器が全件を再計算する方式です）', '',
        '| 指標 | 値 |', '|---|---:|',
        f'| 検算済みの計算 | {t["accepted"]} |',
        f'| うち新しい情報を含む計算 | {t["new_information_units"]} |',
        f'| 受理された課題の解き方（うち外部） | {t["challenge_steps"]}（{t["external_challenge_steps"]}） |',
        f'| 受付可能な計算 | {t["open"]} |',
        f'| 管理者アカウントの割合（計算） | {share} |',
        f'| 参加アカウント（うち外部） | {t["contributors"]}（{t["external_contributors"]}） |',
        f'| 外部の計算・提案 | {t["external_units"]}・{t["external_notes"]} |',
        f'| 提案（確認待ち・採用・見送り・公開） | {t["notes"]}（{t["notes_by_state"]["pending"]}・{t["notes_by_state"]["adopted"]}・'
        f'{t["notes_by_state"]["declined"]}・{t["notes_by_state"]["published"]}） |',
        f'| 編集判断の完了率 | {rate} |',
        f'| 最も古い確認待ちの経過日数（台帳の更新時点） | {"—" if t["oldest_pending_days"] is None else t["oldest_pending_days"]} |', '',
        '## 案件別', '',
        '| 案件 | 研究課題 | 検算済み | 外部 | 新しい情報 | 受付可能 | 提案（確認待ち/判断済み） | 期間（UTC） |',
        '|---|---|---:|---:|---:|---:|---|---|',
    ]
    for p in summary['projects']:
        decided = sum(p['notes_by_state'][s] for s in DECIDED)
        span = f'{p["first_accepted"]} 〜 {p["last_accepted"]}' if p['first_accepted'] else '—'
        name = p['id'] + ('（受付終了）' if p['retired'] else '')
        lines.append(
            f'| {name} | {"・".join(p["plan"]) or "—"} | {p["accepted"]} | {p["accepted_by"].get("external", 0)} | '
            f'{p["new_information_units"]} | {"—" if p["open"] is None else p["open"]} | '
            f'{p["notes_by_state"]["pending"]}/{decided} | {span} |')
    lines += ['', '## 効果を妨げている条件', '']
    lines += [f'- `{f["id"]}`：{f["message"]}' for f in summary['flags']] or ['- なし']
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--ref', default=DEFAULT_REF, help='ledger branch ref (default: %(default)s)')
    parser.add_argument('--ledger-dir', help='folder with state.json and status.json instead of a git ref')
    parser.add_argument('--format', choices=('markdown', 'json'), default='markdown')
    parser.add_argument('--maintainer', type=int, action='append', help='GitHub user ID treated as a maintainer')
    args = parser.parse_args(argv)
    state, status, source = load_ledger(args.ref, args.ledger_dir)
    summary = summarize(state, status, tuple(args.maintainer or MAINTAINERS))
    if args.format == 'json':
        json.dump(dict(source=source, **summary), sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write('\n')
    else:
        sys.stdout.write(render_markdown(summary, source))


if __name__ == '__main__':
    main()
