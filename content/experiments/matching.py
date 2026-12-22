"""Comparing matched controllers, impostors and median profiles on the same animals."""
d = data('matching')
assert d['observed']['rest']['durations']['first'] == 33
title = ('どの魚に合わせたモデルか、泳ぎと休みから見分けられるか',
         'Can swimming and resting reveal which fish a controller was fitted to?')
lead = (
    '100匹に一つずつ合わせたモデルを入れ替えます。泳いだ後の休みで比べると、対応するモデルがほかの99個全てよりも近い魚は33匹です。条件によって休みがどう変わるかに絞ると、順位が動きます。',
    'Swap controllers fitted to 100 fish. Judging by rest durations, the matched controller beats all 99 alternatives for 33 fish. Rankings change when we focus on how rest varies with feedback.')
takeaways = [
    ('<a href="#swap">同じ魚の休み</a>に対する平均絶対誤差は273ミリ秒、入れ替えると570ミリ秒でした。',
     '<a href="#swap">Matched rest predictions</a> averaged 273 ms of absolute error, compared with 570 ms after swapping.'),
    ('<a href="#shape">普段の長さを差し引く</a>と、泳ぎではほかの魚の中央値が強い対照になります。',
     'After <a href="#shape">subtracting typical durations</a>, a median from the other fish is competitive for swimming.'),
    ('<a href="#change">映像を打ち切る効果</a>に絞ると、対応するモデルが休みの予測で単独首位になるのは6匹です。',
     'For the <a href="#change">effect of cutting off feedback</a>, the matched controller wins outright for six fish on rest.'),
]


def rowset(phase, ja):
    rows = []
    for part, a, b in [('swim', '泳ぎ', 'Swim'), ('rest', '休み', 'Rest')]:
        for metric, j, e in [('durations', '時間', 'duration'), ('centred', '平均との差', 'centred'),
                             ('after_swim', '打ち切りとの差', 'feedback contrast')]:
            v = d[phase][part][metric]
            rows.append(((a + '・' + j) if ja else (b + ', ' + e), f"{v['matched_ms']:.1f}",
                         f"{v['swapped_ms']:.1f}", f"{v['other_fish_median']['mae_ms']:.1f}",
                         str(v['other_fish_median']['wins']), str(v['first'])))
    return rows


def results(ja, train=False):
    labels = (['比べる量', '対応', '入れ替え', '他の魚の中央値', '中央値より近い魚', '単独首位の魚']
              if ja else ['Target', 'Matched', 'Swapped', 'Median of other fish', 'Beats median', 'Outright first'])
    if train:
        caption = '適合に使った値での比較。最初の3列の数値は平均絶対誤差（ms）' if ja else 'Training targets. First three numeric columns give mean absolute error (ms).'
    else:
        caption = '図2の実測表での比較。最初の3列の数値は平均絶対誤差（ms）' if ja else 'Figure 2 observations. First three numeric columns give mean absolute error (ms).'
    return table(caption, labels, rowset('training' if train else 'observed', ja), True)


def rank(ja):
    rec = d['observed']['rest']
    names = ['18条件の時間', '平均との差', '打ち切りとの差'] if ja else ['18 durations', 'Centred durations', 'Feedback contrast']
    rows = []
    for name, key in zip(names, ('durations', 'centred', 'after_swim')):
        a = rec[key]
        rows.append((name, f"{a['stricter_wins']:,}", str(a['tied_pairs']), f"{a['median_midrank']:g}"))
    return table('休みの予測で、対応するモデルを他の99個と順に比べる（各行9,900組）' if ja else
                 'Rest predictions. Matched controller against each of 99 others, 9,900 pairs per row.',
                 (['比べる量', '対応が勝つ', '同点', '対応の順位の中央値'] if ja else
                  ['Target', 'Matched wins', 'Tied', 'Median matched rank']), rows)


sections = [
    ('swap', '同じ100匹に対してモデルを入れ替える', 'Swap the controllers on the same 100 fish',
     '<p>Markovらの制御器は、同じ魚でも縞模様の動き方によって泳ぎ方が変わる様子を表します。原著の図2には、泳ぐ時間と次の泳ぎまでの休みが個体別にあります。<a href="feedback.html">18条件で著者の計算値を再現</a>した上で、その対応にどれだけ情報があるかを本サイトで調べました。[[MARKOV2021_FEEDBACK]]</p>'
     '<ol><li>各条件で実測と予測の時間差の絶対値を求めます。条件ごとに同じ重みを与え、魚ごとに平均します。</li>'
     '<li>1匹に対し、その魚に合わせたモデルと、別の魚に合わせた99個を一つずつ試します。入れ替えの欄は99通りの誤差の平均です。</li>'
     '<li>もう一つの対照には、対象の魚を外し、残る99匹の実測値から条件ごとに取った中央値を使います。</li></ol>'
     + results(True),
     '<p>Markov and colleagues modelled how fish change their swimming as the grating responds differently. We use per-fish observations of the swim and the following rest from Figure 2. After <a href="feedback.html">reproducing the model values in 18 conditions</a>, we asked how much the pairing itself contributes.[[MARKOV2021_FEEDBACK]]</p>'
     '<ol><li>Compute absolute differences between observed and predicted times. Average over conditions with equal weight for each fish.</li>'
     '<li>For each fish test its fitted controller and each of 99 others. The swapped column averages errors across those 99 choices.</li>'
     '<li>For another baseline, leave this fish out and use the median observation of the remaining fish in each condition.</li></ol>'
     + results(False)),
    ('shape', '普段の長さと条件への反応を分ける', 'Separate overall duration from the response profile',
     '<p>例えば、いつも長く休む魚なら、それだけで対応するモデルを見つけやすくなります。そこで実測と予測のそれぞれで18条件の平均を引きました。実測を使って平均を引くので、ここで測るのは反応の形の類似度です。</p>'
     '<p>泳ぎの形では、対応するモデルの誤差31.8ミリ秒に対し、他の魚の形の中央値は27.9ミリ秒です。休みの形では175.0ミリ秒と191.2ミリ秒で関係が逆転します。個体別に残す量を選ぶなら、まず休みを調べる理由になります。</p>'
     + rank(True),
     '<p>A fish that usually rests longer could be easy to match for that reason alone. Subtract the mean across all 18 conditions from each observation profile and independently from each prediction profile. Because centring uses the observed mean, this is a measure of shape similarity.</p>'
     '<p>For swim profiles the matched error is 31.8 ms, compared with 27.9 ms for the median of other profiles. For rest the ordering reverses, at 175.0 and 191.2 ms. This makes rest a useful starting point for deciding what to preserve per individual.</p>'
     + rank(False)),
    ('change', '泳ぎの終了後にだけ変わる条件を対照にする', 'A control that changes only after a swim',
     '<p>4種類の遅れについて、泳ぎ終わってからも映像に動きを反映する場合と、打ち切る場合の差を比べます。どのモデルも2回目の泳ぎが終わるまで同じ条件を受けるので、この操作による泳ぎの長さの差は全て0です。実測には別の試行同士のばらつきが入ります。</p>'
     '<p>休みの長さなら操作の影響が出ます。対応するモデルの誤差が入れ替え相手より小さいのは6,664組、同点は78組です。全相手に勝つ魚は6匹です。一つの相手に勝つ場合と、100候補から特定できる場合を分けて評価できます。</p>'
     '<p>9,900組は100匹を繰り返し使っています。同点は平均絶対誤差を計算上1ナノ秒単位に丸めて判定し、順位には同順位の平均を使います。モデルの時間刻みは5ミリ秒です。</p>',
     '<p>At four lags, contrast continuing the visual feedback after a bout with cutting it off. For every controller the two environments agree through the second bout, so the predicted difference in swim length is exactly zero. Observations also contain variation across separate bouts.</p>'
     '<p>Rest intervals respond to the manipulation. The matched controller wins in 6,664 pairs and ties in 78. For six fish it beats every other controller. Outperforming one alternative and distinguishing the source from a panel of 100 are different criteria.</p>'
     '<p>All 9,900 pairs reuse 100 fish. We round mean errors to a nanosecond to resolve numerical ties and assign midranks to ties. The model step is 5 ms.</p>'),
    ('next', '同じ個体の別の記録で次の予測を試す', 'Predict another record from the same individual',
     '<p>照合には、図2の配布表の各行と、同じ行に載った8個の係数を使いました。<a href="https://doi.org/10.5281/zenodo.5052785">公開した係数ファイル</a>との並びも確認しました。著者は各条件の半数を適合に使ったと記しています。同じ個体が適合にも分析にも登場するので、この順位は対象の100匹についての記述です。[[MARKOV2021_FEEDBACK]]</p>'
     + detail('適合に使われた値と比べる', results(True, True) +
              '<p>配布された学習用の平均値に対しては、休みで単独首位の魚は67匹です。表が変わったときの違いを調べるために示しています。</p>')
     + '<p><a href="bouts.html">同じ魚の記録を試行順に分けた解析</a>では、その魚の前半から後半を予測しました。<a href="future.html">別集団で予測式を固定して試す例</a>では、実測に近い直前の値をそのまま使う対照も加えました。</p>'
     + run_links('ja', 'matching', ('R05', 'R10', 'R11')),
     '<p>We paired each row of Figure 2 source data with its eight parameters and verified their order against the <a href="https://doi.org/10.5281/zenodo.5052785">released parameter file</a>. The authors describe using half the observations per condition for fitting. The same animals enter fitting and analysis, so ranks describe this panel.[[MARKOV2021_FEEDBACK]]</p>'
     + detail('Compare with training targets', results(False, True) +
              '<p>Against released training averages, 67 fish rank first outright on rest. We show this to assess sensitivity to the table being compared.</p>')
     + '<p>With a <a href="bouts.html">time split on these fish</a>, we predicted late records from earlier trials. In a <a href="future.html">transfer across cohorts</a> we also test a baseline that simply carries forward the latest observation.</p>'
     + run_links('en', 'matching', ('R05', 'R10', 'R11'))),
]
