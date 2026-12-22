"""One fish, two time series. No use of the held-out fish's future to choose weights."""
d = data('bouts')
swim, rest = (d['scores'][k] for k in ('bout_duration', 'next_interbout_duration'))
assert swim['selected_counts'] == [0, 0, 0, 100, 0] and rest['selected_counts'] == [0, 100, 0, 0, 0]
title = ('泳ぎと休みに、同じ割合で個体の記録を使うとどうなるか',
         'Should swim and rest forecasts use the same weight on individual history?')
lead = (
    'ゼブラフィッシュが泳いだ141,959回の記録を試行順に分け、前半から後半を予測しました。泳ぐ時間にはその魚の反応を強く、次に泳ぐまでの時間には集団の傾向を強く使うと、平均誤差が小さくなりました。',
    'We split 141,959 swims in trial order. Forecasts from the first half to the second had smaller average errors when swim duration relied more on the individual and rest duration more on the group.')
takeaways = [
    ('<a href="#split">前半と後半</a>を分け、同じ魚で18条件の反応を比べます。',
     'Compare 18 conditions per fish across <a href="#split">earlier and later trials</a>.'),
    ('<a href="#mix">個体の反応に置く重み</a>を、対象の魚を外して選びます。',
     'Choose a <a href="#mix">weight on the individual response</a> using other fish.'),
    ('<a href="#sparse">測定が少ない条件</a>を含む魚を除くと、特に休みの誤差が変わります。',
     'Check the influence of <a href="#sparse">sparsely observed conditions</a> on errors.'),
]


def grid(ja):
    labels = (['泳ぎ（ms）', '休み（ms）', '休みのうち、映像を打ち切る効果（ms）'] if ja else
              ['Swim (ms)', 'Rest (ms)', 'Effect of feedback cutoff on rest (ms)'])
    choices = []
    for k in ('0', '25', '50', '75', '100'):
        choices.append((k + '%', [f"{s['scores'][k]['mae_ms']:.1f}" for s in (swim, rest)] +
                        [f"{rest['lag_contrast_mae_ms'][k]:.1f}"]))
    return (compare('個体の反応に置く重み' if ja else 'Weight on the individual response', labels, choices, 1)
            + table('後半の平均絶対誤差。小さいほど実測に近い値です。' if ja else
                    'Mean absolute errors in later trials. Lower is closer.',
                    ['重み' if ja else 'Weight', *labels], [(k, *v) for k, v in choices], True))


def compare_samples(ja):
    methods = [('population', 'ほかの99匹だけ', 'Other 99 only'), ('constant', 'その魚の平均だけ', 'Own mean only'),
               ('0', '個体の平均＋集団の反応', 'Own mean + group profile'),
               ('other_fish_choice', '他の魚で選んだ重み', 'Weight chosen on other fish'),
               ('100', 'その魚の前半を写す', 'Copy own first half')]
    return table('測定回数の条件を変えたときの平均絶対誤差（ms）' if ja else
                 'Mean absolute error (ms) by minimum number of observations',
                 ['方法', '泳ぎ100匹', '泳ぎ89匹', '休み100匹', '休み70匹'] if ja else
                 ['Method', 'Swim, 100', 'Swim, 89', 'Rest, 100', 'Rest, 70'],
                 [(j if ja else e, *(f"{s['scores'][k][field]:.1f}" for s in (swim, rest)
                   for field in ('mae_ms', 'reliable_mae_ms'))) for k, j, e in methods], True)


sections = [
    ('split', '泳ぎを前半の105試行と後半の105試行に分ける', 'Split 210 trials into two blocks of 105',
     '<p>Markovらは、泳ぐたびに縞模様の動き方を変え、泳ぎの長さと次の泳ぎまでの間隔を測りました。ここでは<a href="matching.html">著者の制御器同士を比べた実験</a>と同じ100匹を使い、個々の泳ぎに戻ります。[[MARKOV2021_FEEDBACK]]</p>'
     '<p>本サイトでは試行21〜125の泳ぎ70,526回を予測用に、126〜230の71,433回を評価用に分けました。試行最後の泳ぎなどでは次の泳ぎまでの時間が取れません。測れた休みは前半62,123回、後半62,723回です。</p>'
     '<p>前半と後半を合わせて集計すると、原著の図2の3,600値を全て0.001ミリ秒以内で再現できます。予測には前半のデータから計算した値を使います。原著で得た個体別の係数は使いません。</p>',
     '<p>Markov and colleagues varied how a grating responded to each swim, measuring bout duration and the interval to the next bout. We revisit individual events in the 100 fish used to <a href="matching.html">compare fitted controllers</a>.[[MARKOV2021_FEEDBACK]]</p>'
     '<p>Trials 21–125 provide 70,526 bouts for prediction. Trials 126–230 provide 71,433 for evaluation. A final bout in a trial has no subsequent interval there. The available rest counts are 62,123 and 62,723 respectively.</p>'
     '<p>Recombining the two halves reproduces all 3,600 observations in Figure 2 within 0.001 ms. Forecasts use early records only for the target fish. We set aside the controller coefficients fitted in the original work.</p>'),
    ('mix', 'いつもの長さを固定して、条件ごとの反応を混ぜる', 'Keep typical duration fixed and blend response profiles',
     '<p>一つの魚で、まず18条件の平均時間を求めます。各条件でそこからどれだけ長く、または短くなるかを、その魚の反応と呼びます。ほかの99匹でも同じ差を取り、条件ごとの中央値を求めます。18条件の平均が0になるようにそろえたものが、集団の反応です。</p>'
     '<p>例えば25%なら、その魚の平均に、その魚の反応の4分の1と集団の反応の4分の3を足します。各条件で予測と実測の差の絶対値を取り、条件、魚の順に同じ重みで平均します。</p>'
     + grid(True) +
     '<p>5候補から選ぶときは、評価する魚を1匹外し、ほかの99匹で前半から後半への平均誤差を比べます。99匹の各予測にはさらにその魚も外した98匹で集団の反応を作ります。この選定を100回繰り返すと、毎回、泳ぎでは75%、休みでは25%が選ばれました。</p>'
     '<p>最終列は、<a href="feedback.html#fish">泳いだ後の映像変化を続ける場合と打ち切る場合の差</a>を予測した結果です。4種類の遅れで平均しました。条件ごとの長さを予測する力と、二つの条件の差を予測する力を分けて読めます。</p>',
     '<p>Compute a fish’s mean over 18 condition means. The deviation in each condition from this level is the fish’s profile. For each condition take the median deviation of the other 99 fish and centre these medians to give a group profile with zero mean.</p>'
     '<p>At 25%, add one quarter of the individual profile and three quarters of the group profile to the fish’s own mean. Average absolute errors over conditions and then fish with equal weight at each step.</p>'
     + grid(False) +
     '<p>To choose among five weights, leave one fish out and compare early-to-late errors among the other 99. For each of those predictions, the group profile uses the remaining 98 fish. All 100 selections chose 75% for swimming and 25% for resting.</p>'
     '<p>The last column predicts the <a href="feedback.html#fish">effect of continuing versus cutting off feedback after a swim</a>, averaged across four lags. This tests changes between conditions separately from absolute duration.</p>'),
    ('sparse', '条件あたりの記録数をそろえると何が分かるか', 'Check the influence of sparse measurements',
     '<p>後半には休みを1回だけ測れた条件があります。前後半の18条件すべてで10回以上測れた魚に絞り、同じ予測の誤差を調べました。対象は泳ぎ89匹、休み70匹です。</p>'
     + compare_samples(True) +
     '<p>休みでは、集団の反応だけを足した場合から、他の魚で選んだ重みに替えると、66匹で誤差が小さくなり、14匹で同じでした。18条件すべてで予測が実測より短い場合などには、平均を固定したまま予測を変えても、平均絶対誤差が同じになります。</p>'
     '<p>この比較で調べたのは、1回の実験の中で持ち越せる個体差です。次は、<a href="future.html">別集団への予測</a>や<a href="choices.html">別の日の選択</a>で同じ重みを先に固定し、状態が変わっても残る情報を調べます。</p>'
     '<p><a href="https://doi.org/10.5281/zenodo.5052785">著者の行動データ</a>のうち、野生型の急性反応実験で解析対象となった泳ぎを使いました。候補の比較は本サイトの探索的な解析です。</p>'
     + run_links('ja', 'bouts', ('R06', 'R10', 'R11', 'R12')),
     '<p>One later condition has just one measured rest for a fish. Re-score the same forecasts in fish with at least ten measurements in every condition in each half. This leaves 89 fish for swimming and 70 for resting.</p>'
     + compare_samples(False) +
     '<p>For rest, switching from the group profile to the selected weight reduced error for 66 fish and left it unchanged for 14. For example, if both forecasts are too short in every condition, holding the mean fixed keeps mean absolute error unchanged.</p>'
     '<p>Here we measured what persists within one experiment. Next, freeze the weights before <a href="future.html">testing other cohorts</a> or <a href="choices.html">predicting on another day</a> to identify features that persist through state changes.</p>'
     '<p>We used eligible wild-type bouts in the acute experiment from the <a href="https://doi.org/10.5281/zenodo.5052785">authors’ behavioural data</a>. Comparing the weights is an exploratory site analysis.</p>'
     + run_links('en', 'bouts', ('R06', 'R10', 'R11', 'R12'))),
]
