"""Bilingual catalogue of the site's reproducible analyses."""
from html import escape
from pathlib import Path
import runpy

links = runpy.run_path(str(Path(__file__).with_name('routes.py')))
title = ('個体の脳を復元するための実験ノート', 'Research notes on reconstructing an individual brain')
intro = (
    '<nav class="ex-jump" aria-label="実験ノートの読み方"><a class="button" href="#find">課題や論文から探す</a>'
    '<a class="button button-secondary" href="#compare">何を残すか比べる</a></nav>',
    '<nav class="ex-jump" aria-label="Explore the research notes"><a class="button" href="#find">Find a task or paper</a>'
    '<a class="button button-secondary" href="#compare">Compare what to keep</a></nav>')
lead = (
    f'何を測り、何を保存すれば、元の個体の反応を予測できるでしょうか。全脳エミュレーションの12課題を、本サイトで公開資料から計算した{len(notes)}本のノートでたどります。',
    f'What should we measure and retain to predict the original individual’s responses? Explore 12 whole-brain emulation tasks through {len(notes)} analyses we ran on public sources.')
takeaways = [
    ('<a href="#circuit">配線から発火へ</a>。ハエの糖感覚細胞から、残る127,379細胞の活動を計算します。',
     '<a href="#circuit">From wiring to spikes.</a> Use sugar-sensing cells to compute activity in the other 127,379 cells of a fly model.'),
    ('<a href="#preserve">組織の保存から記憶へ</a>。形が戻ったとき、どの経験まで予測できるかを考えます。',
     '<a href="#preserve">From preserved tissue to memory.</a> What might a recovered structure tell us about experience?'),
    ('<a href="#body">脳から身体へ</a>。泳ぎが止まった瞬間にも残る信号を、100匹分の制御器で調べます。',
     '<a href="#body">From brain to body.</a> Test which signals persist when swimming stops in 100 fitted controllers.'),
]


def tasks(lang):
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    return table('研究課題の番号から比較を選ぶ' if ja else 'Find a comparison by task number',
                 ('研究計画', '実験ノート') if ja else ('Plan', 'Worked example'),
                 [(f'<a href="{prefix}history.html#{task}">{task}</a>', links['note_link'](task, lang))
                  for task in links['NOTES']], True)


# One primary placement per article. Related links can cross group boundaries.
groups = [
    ('map', '配線を同じ個体のまま読み取る', 'Keep each connection tied to the right brain',
     '細胞名、形、シナプスの位置を順にたどると、どこで別の経路が生まれたかを切り分けられます。',
     'Track cell identifiers, shape and synapse locations to find where a new path first appears.',
     ('wiring', 'flydata', 'identity', 'redetection', 'proofreading', 'edittime')),
    ('signals', '観測した活動を次の応答に結び付ける', 'Connect recorded activity to a future response',
     '発火を測る装置の遅れを調べ、同じ細胞の次の応答をどの記録と比べるかを決めます。',
     'Measure the delay in reading spikes and choose a benchmark for the next response of the same cell.',
     ('recording', 'repeats', 'pairing', 'alignment', 'readout', 'recognition', 'rejection', 'catalogue', 'fusion', 'movies')),
    ('imputation', '配線から欠けた活動記録を補う', 'Use the wiring to fill gaps in activity records',
     '同じマウスの配線と映像への応答を重ねます。ある細胞を隠したとき、どの細胞を何個測っておくと役立つでしょうか。',
     'Combine wiring and movie responses in one mouse. Which cells should we record, and how many, to recover a missing trace?',
     ('targets', 'partners', 'sampling', 'across')),
    ('circuit', '配線から刺激と介入への応答を計算する', 'Compute responses to stimuli and interventions',
     '同じハエの配線を使って、入力、接続、信号の強さを一つずつ変えます。どの違いが出力まで届くでしょうか。',
     'Vary inputs, connections and signal strength one at a time in a fly circuit. Which changes reach the output?',
     ('replay', 'dropout', 'transfer', 'calibration')),
    ('preserve', '保存した組織から学習した経験をたどる', 'Trace learning through preserved tissue',
     '保存した組織で確認できる情報を、経路の応答、分子の量、経験の想起へと結びます。それぞれの原著で調べた試料を区別します。',
     'Relate preserved information to pathway responses, molecular abundance and recall. Keep track of which samples each paper examined.',
     ('preservation', 'spacing', 'spines', 'regions', 'retention', 'linking')),
    ('compute', '回路を動かし、同じ状態から再開する', 'Run the circuit and resume from the same state',
     '身体が次の信号を待っている間に計算を終えるには、準備の時間や計算機どうしの通信も予算に入ります。',
     'When the body is waiting for the next signal, setup and communication between machines matter too.',
     ('runtime', 'traffic', 'power', 'restart')),
    ('body', '運動が次の感覚を変えるときの予測を試す', 'Predict behaviour when motion changes sensory input',
     '泳ぎを終えた直後の数百ミリ秒から、同じ環境を何度も経験した後まで、残すべき情報を調べます。',
     'Investigate what to retain over hundreds of milliseconds after a swim and over repeated exposure to an environment.',
     ('feedback', 'matching', 'bouts', 'adaptation', 'future')),
    ('behaviour', 'どの個体の記録が翌日の選択を予測するか', 'Whose history predicts tomorrow’s choice?',
     '元の個体の記録を、ほかの個体や集団の傾向と入れ替えます。途中の行動をどれだけ観察できるかも変えます。',
     'Swap an animal’s record for another or for a group estimate. Vary how much of the intervening behaviour the model sees.',
     ('choices', 'horizon')),
]
members = [n for g in groups for n in g[-1]]
if sorted(members) != sorted(notes):
    raise ValueError('The research catalogue must include every study exactly once.')


def finder(ja):
    short = (('解像度と誤結合', '校正の時間と費用', '活動の計測', '同じ細胞の対応', '刺激と介入',
              '学習と選択', '組織と分子の保存', '記憶の想起', '計算の速度と電力', '身体・状態の再開', '個体別の検証', '別の標本での検証')
             if ja else
             ('Resolution and false joins', 'Review time and cost', 'Record activity', 'Match the same cells',
              'Stimuli and interventions', 'Learning and choice', 'Preserve tissue and molecules', 'Recall',
              'Speed and energy', 'Body and restart', 'Individual checks', 'Tests in other samples'))
    numbers = list(links['NOTES'])
    options = ''.join(f'<option value="{k}">{k}　{label}</option>' for k, label in zip(numbers, short))
    all_tasks, keyword, task, clear = (('すべての課題', '表題・概要・筆頭著者・DOI', '研究課題', '条件を消す') if ja else
                                      ('All tasks', 'Title, overview, first author or DOI', 'Research task', 'Clear'))
    placeholder = '例　発火、海馬、Ding' if ja else 'Try spikes, hippocampus or Ding'
    prompt = ('<p>同じマウスでの<a href="partners.html">配線からの予測</a>と、同じハエでの<a href="transfer.html">配線を読み直した影響</a>を比べると、計測の優先順位を考えられます。<a href="#tasks">研究計画の番号順</a>でも読めます。</p>'
              if ja else
              '<p>Compare <a href="partners.html">prediction from wiring in one mouse</a> with <a href="transfer.html">reading the same fly wiring twice</a> to decide what to measure first. You can also browse <a href="#tasks">by research plan number</a>.</p>')
    return (prompt + '<div class="ex-finder" data-note-search hidden data-no-terms="true" role="search">'
            f'<label>{keyword}<input type="search" placeholder="{placeholder}" autocomplete="off"></label>'
            f'<label>{task}<select><option value="">{all_tasks}</option>{options}</select></label>'
            f'<button type="button">{clear}</button><p role="status" aria-live="polite"></p>'
            '<ul hidden></ul></div>')


def choices(ja):
    if ja:
        return ('<p>本サイトでは、同じ記録から二つの答えを作ってみます。片方は元の個体の情報を保ち、もう片方は一つだけ情報を取り替えます。差がどこに出るかで、次に残す情報を選びます。</p>'
                + table('全脳を復元する前に試せる三つの比較',
                        ('残す情報', '公開データから計算できた差', '次に確かめること'), [
                            ('細胞の対応', '<a href="across.html#choice">同じマウスの41細胞</a>で、別の撮像で同じ細胞の記録が接続相手からの推定を上回るのは38例です。', '位置や視覚応答の特徴をそろえ、同じ細胞に戻る利点を測ります。'),
                            ('突起の長さと太さの対応', '<a href="spines.html#shape">116個の突起</a>で、個別の抵抗の平均は109.7 MΩです。平均の形からは52.5 MΩになります。', '長さと断面積の対応を残すと、電流の予測が改善するか比べます。'),
                            ('進行中の信号', '<a href="restart.html#queue">ハエの回路の再開</a>では、到着前の信号を外すと発火時刻が変わります。', '運動と感覚をつないだ状態でも、停止前の動きから連続して進めるかを試します。')])
                + '<p>各行は別の系を扱います。これらを結ぶ実験では、ある個体で学習前後の応答を測り、刺激の一部を評価用に残します。保存した構造と状態でその個体への予測が改善したら、学習条件を替えて同じ差が残るかを調べます。差が縮むときは、細胞の対応、接触の形、時間のずれを順に戻して原因を探ります。</p>')
    return ('<p>Start with two estimates from the same records. Keep information from the individual in one and replace a single element in the other. Where the estimates diverge helps decide what to preserve next.</p>'
            + table('Three comparisons possible before whole-brain reconstruction',
                    ('Information to retain', 'Difference measured on public data', 'Next test'), [
                        ('Cell identity', 'For <a href="across.html#choice">41 cells in one mouse</a>, a separate recording of the same cell beats its recipients in 38 cases.', 'Match position and visual tuning to isolate the benefit of returning to the same cell.'),
                        ('Paired dimensions', 'For <a href="spines.html#shape">116 spines</a>, the mean individual resistance is 109.7 MΩ. The mean shape gives 52.5 MΩ.', 'Test whether keeping length and cross section paired improves current prediction.'),
                        ('Signals in transit', 'After <a href="restart.html#queue">a fly circuit restart</a>, omitting pending signals changes spike timing.', 'Test continuity of movement with sensory feedback from the body.')])
            + '<p>Each row describes a separate system. To connect them, record one animal before and after learning and reserve some stimuli for evaluation. If retaining structure and state improves predictions for that individual, vary the learning condition. If the gain shrinks, restore cell identity, local geometry and timing in turn to locate the source.</p>')


def entries(names, lang):
    value = []
    for name in names:
        content = notes[name]
        tags = ' '.join(content['tasks'])
        source = escape(content['sources'], quote=True)
        value.append(f'<article data-tasks="{tags}" data-sources="{source}"><h3><a href="{name}.html">{content["title"][lang]}</a></h3>'
                     f'<p>{content["lead"][lang]}</p><small>{tags}</small></article>')
    return '<div class="ex-notes">' + ''.join(value) + '</div>'


sections = [
    ('find', '研究課題や論文から探す', 'Find notes by task or paper', finder(True), finder(False)),
    ('compare', '元の個体から何を残すか', 'What to retain from the individual', choices(True), choices(False)),
] + [
    (anchor, ja, en, '<p>' + jp + '</p>' + entries(names, 0), '<p>' + eng + '</p>' + entries(names, 1))
    for anchor, ja, en, jp, eng, names in groups
] + [
    ('tasks', '研究計画と計算の対応', 'From the research plan to a calculation', tasks('ja'), tasks('en')),
    ('methods', '原著の結果と本サイトの再解析の読み方', 'How to read the evidence',
     '<p>各章で、原著の観測、著者の解釈、本サイトの計算と提案を分けました。いくつかの章では、同じ実験を別の問いから読み直しています。ハエの同じ脳の別の版や、同じ魚から得た複数の記録は、独立した個体数を増やしません。</p>'
     '<p>各章の末尾から集計値と計算コードを開けます。<a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/analysis/README.md">実行手順</a>で入力の版を確かめ、条件を一つ変えてください。別の個体でどう確かめるかは<a href="/ja/validation.html#protocol">検証手順</a>をご覧ください。</p>',
     '<p>Each note distinguishes original observations, the authors’ interpretation and our calculations or proposals. Several revisit the same study for different questions. Multiple versions of a fly brain or multiple observations of one fish still describe one individual.</p>'
     '<p>Each note ends with aggregates and code. Check input versions in the <a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/analysis/README.md">run instructions</a>, then change one condition. For independent tests, see the <a href="/validation.html#protocol">validation protocol</a>.</p>'),
]
