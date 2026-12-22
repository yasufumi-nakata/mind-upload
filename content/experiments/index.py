"""Bilingual catalogue of the site's reproducible analyses."""
from pathlib import Path
import runpy

links = runpy.run_path(str(Path(__file__).with_name('routes.py')))
title = ('個体の脳を復元するための実験ノート', 'Research notes on reconstructing an individual brain')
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


def entries(names, lang):
    value = []
    for name in names:
        content = notes[name]
        value.append(f'<article><h3><a href="{name}.html">{content["title"][lang]}</a></h3>'
                     f'<p>{content["lead"][lang]}</p></article>')
    return '<div class="ex-notes">' + ''.join(value) + '</div>'


sections = [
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
