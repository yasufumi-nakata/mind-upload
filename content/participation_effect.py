"""How each participation task relates to the research plan, and what its results can show.

The current tasks are synthetic exercises. The official verifier repeats every submitted
unit, so a verified unit confirms that intake and verification work; it adds no new research
result and no rubric points. docs/participation-design.md records the evaluation and the plan
for tasks whose results are not known in advance.
"""
from html import escape

# How a verified unit is checked. 'recomputed': the verifier repeats the whole calculation.
VERIFICATION = 'recomputed'

# Research-plan IDs (R01–R12, M1–M4 in content/research_plan.py) whose methods each exercise practises.
LINKS = {
    'unsolved': dict(plan=('R05', 'R11'), practice=(
        '刺激応答表で、測定値のゼロと欠測を分けて分母を数えます。',
        'Separate measured zeros from missing values when counting denominators in a stimulation table.')),
    'theory': dict(plan=('R05', 'M1'), practice=(
        '刺激を加えると係数を識別できるかを、量子化した観測で数えます。',
        'Count whether an added input makes coefficients identifiable under quantized observations.')),
    'leanneuro': dict(plan=('R03', 'M1'), practice=(
        '二つの観測で状態を一意に復元できるかを、有限の状態で検査します。',
        'Check exhaustively whether two observations identify each state in a finite model.')),
    'neurocore': dict(plan=('R11', 'M3'), practice=(
        '参加者単位で評価群を分け、初めて登場した参加者の正答率を数えます。',
        'Split evaluation by participant and score previously unseen participants.')),
    'resources': dict(plan=('R03',), practice=(
        'チャンネル表を名前で照合し、単位と参照電極を特徴量まで引き継ぎます。',
        'Match channels by name and carry units and the reference through to features.')),
    'distributed': dict(plan=('R09',), practice=(
        '分割した計算の報告を照合し、重複した報告と独立した再計算を区別します。',
        'Reconcile partitioned reports and tell duplicate reports from independent reruns.')),
    'openri': dict(plan=('R12',), practice=(
        '符号検定のp値を再計算し、丸めで説明できない報告値を見分けます。',
        'Recompute sign-test p-values and flag reported values that rounding cannot explain.')),
    'engram': dict(plan=('R10', 'M4'), practice=(
        '予測時点の保存と再開後の評価を分け、遅延後の成績で確かめます。',
        'Keep the saved prediction apart from evaluation after resuming, then check delayed recall.')),
}

DESIGN_URL = 'https://github.com/yasufumi-nakata/mind-upload/blob/main/docs/participation-design.md'
ISSUES_URL = 'https://github.com/yasufumi-nakata/mind-upload/issues'


def plan_link(plan_id, lang):
    prefix = '/ja/' if lang == 'ja' else '/'
    anchor = plan_id if plan_id.startswith('R') else 'score-' + plan_id
    return f'<a href="{prefix}history.html#{anchor}">{plan_id}</a>'


def effect_section(cards, lang):
    """Bilingual explanation shown before the participation instructions."""
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    separator = '・' if ja else ', '
    rows = []
    for card in cards.values():
        link = LINKS[card['id']]
        plans = separator.join(plan_link(plan_id, lang) for plan_id in link['plan'])
        rows.append(
            f'<tr><th scope="row">{escape(card["name_" + lang])}</th>'
            f'<td>{escape(link["practice"][0 if ja else 1])}</td><td>{plans}</td></tr>'
        )
    head = ('<tr><th scope="col">案件</th><th scope="col">練習する手順</th><th scope="col">関わる研究課題</th></tr>' if ja else
            '<tr><th scope="col">Project</th><th scope="col">Practised method</th><th scope="col">Related research tasks</th></tr>')
    table = f'<div class="table-wrap"><div class="tbl"><table><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div></div>'
    if ja:
        return (
            '<p>現在の計算課題は、合成データで検査手順を確かめる練習です。'
            '提出された計算は、GitHub Actionsが別の実装で再計算して照合します。</p>'
            '<p>検算済みの件数は、受付と検算の仕組みが動いていることを示します。'
            '新しい研究結果や、達成率への加点を示すものではありません。'
            '各課題は、研究計画の次の課題に関わる手順を扱います。</p>' + table +
            '<p><strong>研究を前に進めやすい貢献：</strong></p><ol>'
            '<li><a href="#challenges">分解して解く課題</a>に、検証できる解き方を提出してください。'
            '受理された解き方は新しい情報として、貢献者名とともに公開されます。</li>'
            f'<li>公開ページの記述を一次資料と照合し、訂正や補足を<a href="{ISSUES_URL}">GitHub Issues</a>で提案してください。'
            '対象の文と、根拠となる資料の箇所を示してください。</li>'
            f'<li>ハエ全脳モデルの計算再現と構造誤差試験（{plan_link("M2", lang)}）を再現し、結果を報告してください。'
            f'<a href="{prefix}action.html#projects">実験の計画</a>に、準備・完了・成功の条件があります。</li>'
            '<li>検算済みのケースから提案を送るときは、関わる研究課題の番号と、次に確かめる具体的な検証を書いてください。</li></ol>'
            f'<p>効果の集計方法、評価の結果、改善の計画は<a href="{DESIGN_URL}">参加の設計と効果の記録</a>に記載しています。</p>'
        )
    return (
        '<p>The current calculation tasks are exercises that check procedures on synthetic data. '
        'GitHub Actions recomputes every submitted calculation in a separate implementation.</p>'
        '<p>Verified counts show that intake and verification work. '
        'They are not new research results and add no points to the achievement score. '
        'Each task practises a method related to the following research tasks.</p>' + table +
        '<p><strong>Contributions that move the research forward:</strong></p><ol>'
        '<li>Submit a verifiable step to an <a href="#challenges">open challenge</a>. '
        'An accepted step is new information and is published with its contributor.</li>'
        f'<li>Check a statement on a public page against its primary source, and propose a correction or addition in <a href="{ISSUES_URL}">GitHub Issues</a>. '
        'Identify the statement and the supporting passage.</li>'
        f'<li>Reproduce the fly whole-brain model test with connectivity errors ({plan_link("M2", lang)}) and report the result. '
        f'The <a href="{prefix}action.html#projects">experiment plan</a> sets preparation, completion and success conditions.</li>'
        '<li>When you submit a note on a verified case, name the related research task and the specific check to run next.</li></ol>'
        f'<p>The <a href="{DESIGN_URL}">participation design and effect record</a> explains how effect is measured, the current evaluation and the improvement plan.</p>'
    )
