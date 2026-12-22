"""Separate within-bout reaction, history-dependent changes and repeated observations."""
d = data('adaptation')
panels = d['panels']
assert d['exchangeable'] == [3, 24]
assert panels['wild']['lag']['sequence'] == 77 and panels['wild']['normal']['sequence'] == 38
title = ('視覚の遅れに慣れた後、元の環境で何が残るか',
         'What persists when a familiar visual delay disappears?')
lead = (
    '泳ぐと景色が遅れて動く環境を、ゼブラフィッシュが210試行経験します。初めて遅れに出会ったとき、慣れた後、遅れが消えた後を、同じ魚で比べます。',
    'Larval zebrafish experience 210 trials in which the visual scene responds late to swimming. Compare each fish at first exposure, after extended exposure and after the delay disappears.')
takeaways = [
    ('<a href="#history">三つの変化</a>が同じ向きにそろったのは遅れを加えた100匹中77匹、通常条件を保った103匹中38匹です。',
     '<a href="#history">Three linked changes</a> appeared in 77 of 100 delayed-feedback fish and in 38 of 103 controls.'),
    ('<a href="#overlap">同じ記録を二度使う影響</a>を調べるため、奇数と偶数の試行を分けました。',
     'Split odd and even trials to check <a href="#overlap">reuse of the same measurements</a>.'),
    ('<a href="#difference">小脳の働きと適応</a>を、最初の反応とその後の変化に分けて読みます。',
     'Examine <a href="#difference">cerebellar involvement</a> separately for the initial response and later changes.'),
]


def chart(ja):
    x = lambda i: 48 + 19 * i
    y = lambda ms: 193 - (ms - 250) * .365
    heading = ('各10試行での最初の泳ぎの長さ（ms）' if ja else 'First swim duration per ten-trial block (ms)')
    grid = []
    for ms in (300, 400, 500, 600):
        yy = y(ms)
        grid.append(f'<path class="axis" d="M44 {yy} H478"/><text text-anchor="end" x="38" y="{yy+5}">{ms}</text>')
    for i, label in [(0, '前' if ja else 'Pre'), (1, '1'), (5, '5'), (10, '10'),
                     (15, '15'), (21, '21'), (22, '後' if ja else 'Post')]:
        grid.append(f'<text x="{x(i)}" y="{222 if i in (0,22) else 204}" text-anchor="middle">{label}</text>')
    body = ''
    for arm, name in [('normal', 'reset'), ('lag', 'saved')]:
        pts = [(x(i), round(y(val), 2)) for i, val in enumerate(panels['wild'][arm]['blocks_ms'])]
        line = ' '.join(f'{a},{b}' for a, b in pts)
        body += f'<polyline class="{name}" points="{line}"/>'
        for a, b in pts:
            body += (f'<circle class="saved" cx="{a}" cy="{b}" r="3.7"/>' if arm == 'lag'
                     else f'<rect class="reset" x="{a-3}" y="{b-3}" width="6" height="6"/>')
    caption = ('● 遅れあり　■ 通常。中央の1〜21は遅れを加えた期間の区切りです。各魚で測れた試行の平均を取り、群の中央値を示します。'
               if ja else '● Delayed, ■ normal. Blocks 1–21 span exposure. Each point is the median of fish means over recorded trials.')
    detail_rows = [(('前' if ja else 'Pre') if i == 0 else ('後' if ja else 'Post') if i == 22 else str(i),
                    *(f"{panels['wild'][k]['blocks_ms'][i]:.1f}" for k in ('lag', 'normal'))) for i in range(23)]
    return ('<figure class="ex-figure"><svg class="ex-trend" role="img" viewBox="0 0 506 232" '
            f'aria-label="{heading}"><title>{heading}</title><text x="12" y="19">{heading}</text>' +
            ''.join(grid) + body + f'</svg><figcaption>{caption}</figcaption></figure>' +
            detail('図の全23点を表で読む' if ja else 'Read all 23 points as a table',
                   table(heading, ['区間', '遅れあり', '通常'] if ja else ['Block', 'Delayed', 'Normal'], detail_rows, True)))


def names(ja):
    return {'wild': '野生型', 'control': '処置対照', 'pc': 'プルキンエ細胞を除去'} if ja else {
        'wild': 'Wild type', 'control': 'Treatment control', 'pc': 'Purkinje cell ablation'}


def ms(v):
    return f'{v:+.1f}'.replace('-', '−')


def contrasts(ja):
    rows = []
    for group, title in names(ja).items():
        for arm, label in [('lag', '遅れあり' if ja else 'Delayed'), ('normal', '通常' if ja else 'Normal')]:
            x = panels[group][arm]
            rows.append((title + ('・' if ja else ', ') + label, *(ms(v) for v in x['medians_ms']),
                         f"{x['sequence']}/{x['all_three']}"))
    return table('個体ごとの差の中央値（ms）と、三つの向きがそろった匹数' if ja else
                 'Median within-fish changes (ms) and fish showing the full sequence',
                 ['集団・条件', '導入', '継続', '解除後と開始前', '＋、−、−'] if ja else
                 ['Group, arm', 'Onset', 'Continued exposure', 'Return vs pre', '+, −, −'], rows, True)


def uncertainty(ja):
    rows = []
    for group, title in names(ja).items():
        b = panels[group]['between']
        rows.append((title, *(f"{ms(m)} ({ms(lo)}, {ms(hi)})"
                     for m, lo, hi in zip(b['medians_ms'], b['low'], b['high']))))
    return table('遅れありの中央値から通常群の中央値を引いた差と95%区間（ms）' if ja else
                 'Delayed minus normal median change, with 95% intervals (ms)',
                 ['集団', '導入', '継続', '解除後と開始前'] if ja else
                 ['Group', 'Onset', 'Continued exposure', 'Return vs pre'], rows)


sections = [
    ('history', '最初の泳ぎを、実験の四つの時点で比べる', 'Compare the first swim at four points',
     '<p>Markovらは仔魚を二群に分けました。片方では尾の動きが縞模様の速度に反映されるまでの時間を225ミリ秒延ばします。もう片方は通常の条件を保ちます。1試行は30秒です。各試行の最初の泳ぎに注目すると、直前に同じ試行で泳いだ影響を避けられます。[[MARKOV2021_FEEDBACK]]</p>'
     + chart(True) +
     '<p>図4の元データから、最初の校正10試行を除き、次の四つの区間を選びました。Aは開始前の11〜20試行、Bは導入直後の21〜30試行、Cは終盤の221〜230試行、Dは通常条件に戻した231〜240試行です。</p>'
     '<p>本サイトで数えたのは、同じ魚で <strong>BがAより長く、CがBより短く、DがAより短い</strong> 場合です。野生型の遅れありで77/100匹、通常群で38/103匹でした。条件を変えなくてもこの並びは起こるので、通常群での頻度が解釈を助けます。</p>',
     '<p>Markov and colleagues assigned larvae to two groups. In one, tail motion affected the speed of a grating with 225 ms of added delay. The other retained normal feedback. Each trial lasted 30 seconds. Focusing on the first swim avoids carryover from earlier bouts in that trial.[[MARKOV2021_FEEDBACK]]</p>'
     + chart(False) +
     '<p>We excluded ten calibration trials and identified four blocks in Figure 4 source data. A is baseline at trials 11–20, B is early exposure at 21–30, C is late exposure at 221–230 and D is the return to normal at 231–240.</p>'
     '<p>We counted fish with <strong>B longer than A, C shorter than B and D shorter than A</strong>. In wild types the count was 77/100 with a delay and 38/103 with normal feedback. This ordering also occurs with constant feedback, making its frequency in controls informative.</p>'),
    ('overlap', '同じ10試行を二度使うと何が起きるか', 'What happens when two changes share a block?',
     '<p>Bがたまたま大きければ、導入時の増加も、継続中の減少も大きく見えます。仮に四つの区間の長さが交換可能で同値がないなら、24通りの並びのうち、Bが最大でDがAより小さい3通りが条件を満たします。実験には時間の流れがあるため、これは算数の例です。</p>'
     '<p>そこでB−Aには奇数試行だけを使い、C−BとD−AではBとAの偶数試行を使いました。CとDは各10試行を使います。結果は遅れあり68/99匹、通常39/103匹でした。奇数と偶数を逆にすると68/99匹と34/103匹です。どちらの分け方でも、遅れありでこの並びが多く見られます。</p>',
     '<p>An unusually high B makes both the initial rise and the subsequent fall look larger. If the four block values were exchangeable and distinct, three of the 24 orders would have B largest and D below A. This is a counting illustration. The actual blocks carry temporal order.</p>'
     '<p>We used odd trials for B−A and even trials of B and A for C−B and D−A. All ten trials remained eligible in C and D. The sequence appeared in 68/99 delayed and 39/103 normal fish. Reversing odd and even gave 68/99 and 34/103. Both splits gave a higher frequency with delay.</p>'),
    ('difference', '小脳のプルキンエ細胞と、長く続く変化を照合する', 'Check the link to cerebellar Purkinje cells',
     '<p>著者は、小脳の出力を担うプルキンエ細胞を除去した魚と、同じ薬剤処置を受けた対照でも調べました。遅れに対する最初の反応が保たれ、持続する遅れへの適応が弱まることから、著者は小脳が運動の制御を調整すると解釈しました。[[MARKOV2021_FEEDBACK]]</p>'
     + contrasts(True) +
     '<p>同じ方法で図4・5の個体別の差を計算し、配布表の該当欄と照合しました。表の導入はB−A、継続はC−B、解除後はD−Aです。最後の列は本サイトの集計です。小脳の処置を受けた遅れありの群でも50/90匹で三つの向きがそろいます。変化の大きさと通常群との差が次の手掛かりです。</p>'
     + uncertainty(True) +
     '<p>継続中の変化で両条件を比べると、野生型では−136.7ミリ秒、処置対照では−34.7ミリ秒、除去群では+2.4ミリ秒です。除去群から処置対照を引くと+37.1ミリ秒です。区間は−29.3から+102.1ミリ秒に広がります。最初の反応と、経験を重ねた後の変化には別々の精度で見積もりを付けられます。</p>',
     '<p>The authors also compared fish after ablation of cerebellar output neurons called Purkinje cells with controls receiving the same drug treatment. They interpreted the preserved initial response and weaker adaptation to sustained delay as evidence for cerebellar calibration of movement control.[[MARKOV2021_FEEDBACK]]</p>'
     + contrasts(False) +
     '<p>We verified the per-fish contrasts against the respective columns of Figures 4 and 5. Onset is B−A, continued exposure C−B, return D−A. The last column is our count. Even after ablation, 50/90 fish in the delayed arm showed all three directions. The size of each change relative to normal feedback adds information.</p>'
     + uncertainty(False) +
     '<p>For continued exposure, the delayed minus normal differences were −136.7 ms in wild types, −34.7 ms in treatment controls and +2.4 ms after ablation. The direct contrast between ablation and treatment controls is +37.1 ms, with a wide interval from −29.3 to +102.1 ms. We can quantify uncertainty separately for the first response and for changes with experience.</p>'),
    ('forecast', '次の行動を予測するための記録を選ぶ', 'Choose a record for predicting the next action',
     '<p>本サイトでは、時間を経て現れる変化をモデルのどこに保存するかを考えます。<a href="feedback.html">運動直後の数百ミリ秒の記録</a>で説明できる成分と、次の試行まで持ち越す変化を分けます。<a href="future.html">203匹で合わせた予測式を別の魚で試す</a>と、直前の10試行がどれだけ役立つかを測れます。</p>'
     + detail('欠測と区間の求め方',
              '<p>測れた試行で区間ごとの平均を取ります。区間の全試行が欠けるときは、その区間を使う比較からだけ外します。図5の通常条件の処置対照1匹にはBの値がありません。欠測を含む個体の行ごとに、各群・条件内で復元抽出を1万回行いました。各差の2.5、97.5百分位を示します。</p>'
              '<p>四つの区間すべてで8試行以上測れた野生型だけに絞ると、遅れあり90匹と通常87匹です。三つの差は+191.2、−138.7、−30.5ミリ秒です。原著の図4fは順位に基づく検定で p = 0.02 と報告しています。ここでの中央値の差とは比較する量が異なります。</p>')
     + run_links('ja', 'adaptation', ('R06', 'R10', 'R11')),
     '<p>Which part of a model needs to carry a change over time? Separate the effects of <a href="feedback.html">a few hundred milliseconds of feedback</a> from changes that persist across trials. <a href="future.html">Fit on 203 fish and test on other animals</a> to measure what the last ten trials contribute.</p>'
     + detail('Missing observations and intervals',
              '<p>Average over observed trials per block. A missing block excludes that fish only from comparisons requiring that block. One treatment control with normal feedback in Figure 5 lacks B. We resampled whole animals, including their missing values, 10,000 times within each group and arm. Intervals use the 2.5th and 97.5th percentiles of each contrast.</p>'
              '<p>Requiring at least eight observations in each block leaves 90 wild types with delay and 87 with normal feedback. The contrasts become +191.2, −138.7 and −30.5 ms. The original rank test in Figure 4f reports p = 0.02. Here the target is a difference of medians.</p>')
     + run_links('en', 'adaptation', ('R06', 'R10', 'R11'))),
]
