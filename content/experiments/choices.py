"""Predicting an individual’s choices across dates and experimental contexts."""
d = data('choices')
A, B, C, D = ('[[IBL2021_CHOICE]]', '[[IBL2022_CORRECTION]]',
              '[[IBL2025_BWM]]', '[[FINDLING2025_PRIOR]]')
plot = ('https://github.com/int-brain-lab/paper-behavior/blob/5066ab721053cfaf70a82e997a5d601273e95594/'
        'figure4de_psychfuncs_biased.py#L119-L213')
manifest = ('https://github.com/int-brain-lab/paper-brain-wide-map/blob/1eab1554ce50e439f0441aca7224189929794fb9/'
            'brainwidemap/fixtures/2023_12_bwm_release.csv')
title = ('同じ個体の記録は、次の日の選択にどれだけ役立つか',
         'How much does a mouse’s own record help predict choices on another day?')
lead = ('左右を選ぶ場面で、その個体らしさをどこから読み取れるでしょうか。マウスの視覚課題で、過去2日分の記録と、数秒前から積み重なった選択を分けて調べます。',
        'What makes a left or right choice characteristic of one animal? Separate information from two previous days from the sequence of choices made moments ago in a visual task.')
takeaways = [
    ('<a href="#exchange">記録を入れ替える試験</a>では、96匹中86匹で、同じ施設の別個体を使うより元の個体の方がよく当たりました。',
     'In a <a href="#exchange">record swap</a>, 86 of 96 mice were better predicted by their own profile than by assigning another mouse from the same institution at random.'),
    ('<a href="#distance">同じ33匹を追う試験</a>では、個体別の調整が共通モデルを上回ったのは、近い日で21匹、装置が替わった後で13匹でした。',
     'For <a href="#distance">the same 33 mice</a>, individual adjustment beat a common model for 21 on a nearby day and 13 later on a different rig.'),
]

groups = (
    ('third', '訓練時の3日目', 'Third date in training data'),
    ('matched', 'うち同じ33匹の3日目', 'Of these, the matched 33'),
    ('later', '同じ33匹の後日', 'Same 33, later recording'),
    ('other', '別の60匹の3日目', 'Third date for 60 other mice'))


def score(q):
    return f'{q:.4f}'


def signed(q):
    return f'{q:+.5f}'.replace('-', '−')


def history(lang):
    ja = lang == 'ja'
    turns, later = d['third']['reversal'], d['other']['reversal']
    rows = []
    for a, b in zip(turns, later):
        row = [f'{a["first"]}–{a["last"]}']
        for r in (a, b):
            row += [f'{100*r["toward_new_side"]:.1f}%', f'{r["mice"]} / {r["trials"]:,}']
        rows.append(row)
    return table('出やすい側が反転した後、その新しい側を選んだ割合' if ja else
                 'Choosing the newly favoured side after a reversal',
                 ('反転後の試行', '訓練時', '匹 / 試行', '別の個体群', '匹 / 試行') if ja else
                 ('Trial since switch', 'Training', 'Mice / trials', 'Other cohort', 'Mice / trials'), rows)


def swap(lang):
    ja = lang == 'ja'
    cols = (('比較対象', '共通', '個体別', '改善した匹数', '別個体への交換', '交換より良い匹数') if ja else
            ('Evaluation', 'Shared', 'Individual', 'Improved', 'Swapped', 'Better than swap'))
    rows, items = [], []
    for key, a, b in groups:
        r = d[key]['priors']['16']
        u, v = (r['paired'][name] for name in ('action_minus_own', 'swap_minus_own'))
        label = a if ja else b
        rows.append((label, score(r['action']), score(r['own']), f'{u["better"]}/{u["n"]}',
                     score(r['swap']), f'{v["better"]}/{v["n"]}'))
        items.append((label, [f'{r["trials"]:,}', signed(u['mean']), signed(v['mean'])]))
    fields = (('判定した試行数', '共通 − 個体別', '別個体 − 個体別') if ja else
              ('Test choices', 'Shared − individual', 'Swapped − individual'))
    return (compare('比較する集団と時期' if ja else 'Cohort and timing', fields, items, default=2)
            + table('同じ試行で比べた予測誤差と個体数' if ja else
                    'Prediction error and counts of mice on the same target trials', cols, rows))


def components(lang):
    ja = lang == 'ja'
    rows = []
    for name, a, b in (
            ('bias', '共通の右選択率', 'Pooled right-choice rate'),
            ('last', '直前の選択だけ', 'Last choice'),
            ('side', '正解だった側の履歴', 'History of correct sides'),
            ('action', '実際の選択の履歴', 'History of actual choices'),
            ('intercept', '選択履歴 ＋ 左右の好みを個別化', 'Choice history + individual intercept'),
            ('slope', '選択履歴 ＋ 履歴の重みを個別化', 'Choice history + individual slope'),
            ('own', '選択履歴 ＋ 両方を個別化', 'Choice history + both adjustments')):
        rows.append([a if ja else b] + [score(d[k]['priors']['16'][name]) for k in ('third', 'other', 'later')])
    return table('どの情報を加えると誤差が減るか' if ja else 'Which inputs reduce prediction error?',
                 ('予測に使える情報', '96匹', '別の60匹', '後日の33匹') if ja else
                 ('Available information', '96 mice', 'Other 60', '33 later'), rows)


def sensitivity(lang):
    ja = lang == 'ja'
    rows = []
    for key, a, b in groups:
        block = d[key]
        models = [block['priors'][i] for i in ('4', '16', '64')] + [block['timed_qc']]
        rows.append([a if ja else b] + [signed(r['paired']['action_minus_own']['mean']) for r in models])
    return table('共通モデルからの誤差の減少。正の値で個体別の方が良くなります。' if ja else
                 'Error reduction relative to the shared model. Positive values favour personalization.',
                 ('対象', '弱く 4', '基本 16', '強く 64', '記録条件を追加 16') if ja else
                 ('Cohort', 'Weak 4', 'Default 16', 'Strong 64', 'Extra checks 16'), rows)


sections = [
    ('switch', '出やすい側が替わると、何回で選択が変わるか', 'How fast does behaviour change after a reversal?',
     f'<p>画面の左右どちらかに縞が出ます。マウスは車輪を回して縞を中央へ動かします。右が正解になる確率は、合図なしに20%と80%の間で切り替わります。コントラストがゼロの試行では縞が見えず、それまでの経験が手がかりになります。{A}{C}</p>'
     f'<p>Findlingらは複数の記録がある107匹で、セッションを一つずつ外してモデルを比べました。最近取った行動ほど重く数えるモデルが、正解だった側を数えるモデルよりよく選択を説明しました。行動の影響が約37%まで下がる時間の中央値は5.45試行でした。{D}</p>'
     '<h3>公開データを本サイトで数え直した結果</h3>'
     + history('ja') +
     '<p>切り替わった最初の試行を1とします。直前まで左右が同じ確率だった区間は除きます。対象は各個体の評価日のうち、縞が見えず応答があった試行です。各区間に該当する個体だけで、個体ごとの割合を平均しました。</p>'
     '<p>両群とも、反転直後は古い側を選ぶ傾向があり、11〜20回目には約3分の2が新しい側です。ここで測ったのは新しい側を選ぶ割合です。新しい側でも5回に1回は反対側が正解になり得ます。</p>',
     f'<p>A mouse turns a wheel to move a grating from one side of a screen to the centre. The probability that right is correct alternates between 20% and 80% without a cue. At zero contrast the grating disappears, making experience informative.{A}{C}</p>'
     f'<p>Findling and colleagues compared models by holding out one session at a time in 107 mice with multiple sessions. A model weighting recent actions more heavily accounted for choices better than one tracking which side was correct. The median time for the weight to fall to about 37% was 5.45 trials.{D}</p>'
     '<h3>New counts from the released tables</h3>'
     + history('en') +
     '<p>Trial 1 starts the new block. Transitions out of equal probabilities are excluded. Count answered zero-contrast trials on the test date and average mouse-level fractions over mice contributing to that window.</p>'
     '<p>Both groups initially favour the old side. By trials 11–20 about two thirds of choices favour the new side. This is a choice fraction. Even then the opposite side can be correct one time in five.</p>'),
    ('exchange', '元の個体、別の個体、共通モデルを比べる', 'Compare the original mouse, a swap and a common model',
     '<p>復元したい個体の過去2日分から、右を選びやすい程度と、選択履歴に置く重みを調整します。3日目の試行ごとに、右を選ぶ確率を予測します。どのモデルにも評価日当日の直前までの選択を同じように与えます。</p>'
     '<ul><li><strong>共通</strong>は、ほかの施設の記録から求めた係数を使います。</li>'
     '<li><strong>個体別</strong>は、共通の係数を元の個体の記録で調整します。</li>'
     '<li><strong>別個体への交換</strong>は、同じ施設のほかの個体で調整した係数を一組ずつ代入し、誤差を平均します。</li></ul>'
     '<p>誤差は右を1、左を0として予測確率との差を二乗した平均です。これをブライアスコアと呼びます。毎回50%と答えると0.25です。<strong>小さいほど予測がよく、誤差の差が正なら個体別が優位</strong>です。</p>'
     + swap('ja') +
     '<p>行ごとに各個体を等しく数えました。33匹は96匹の一部です。別の60匹では同じ研究室に比較相手がいる59匹で交換を評価しました。この59匹での個体別の誤差は0.1773です。</p>'
     '<p><strong>後日の33匹</strong>では、元の個体の係数が別個体との交換より良くても、共通の係数がさらに良い場合があります。入れ替えだけで判定すると、個体を特定する情報がどれだけ実用に役立つかを大きく見積もり得ます。</p>',
     '<p>Use two dates of data to adjust a mouse’s tendency to turn right and the weight given to recent choices. Predict the probability of a rightward choice on a third date. Every model gets the same preceding choices from that test session.</p>'
     '<ul><li><strong>Shared</strong> coefficients come from other institutions.</li>'
     '<li><strong>Individual</strong> coefficients adjust that common model using the target mouse.</li>'
     '<li><strong>Swapped</strong> coefficients come from each other mouse at the same institution in turn. Average their errors.</li></ul>'
     '<p>Score a right choice as 1 and left as 0. The mean squared difference between that outcome and the predicted probability is the Brier score. Predicting 50% every time scores 0.25. <strong>Lower error is better. A positive difference favours the individual model.</strong></p>'
     + swap('en') +
     '<p>Each mouse contributes equally within a row. The 33 are a subset of the 96. Among the other 60, 59 have a second mouse in their lab for the swap comparison. Their individual error is 0.1773.</p>'
     '<p>For the <strong>33 later recordings</strong>, original coefficients can beat a swap while the shared model does better still. A swap test alone can overstate the practical value of matching a mouse.</p>'),
    ('distance', '同じ33匹を、近い日と装置が替わった後で追う', 'Follow 33 mice across dates and a change of rig',
     f'<p>訓練時のモデルを固定して、同じマウスが神経記録用の装置で選んだ側を予測しました。係数を決めた2日目から、近い試験までは中央値1日、後の試験までは33日です。装置、訓練段階、刺激の出現頻度も変わります。{A}{C}</p>'
     '<p>共通モデルに比べた個体別の改善幅は、近い日のほうが33匹中23匹で大きく、平均差は0.01005でした。評価から1施設ずつ外した平均差は0.00799〜0.01449です。時期と環境が一緒に変わったときの差として読めます。</p>'
     '<p><strong>次の実験</strong>では同じ個体を同じ時期に二つの装置で測り、装置の順序を個体間で入れ替えます。刺激の出現頻度をそろえ、各装置で時間を空けた再測定も行います。装置を戻すと個体別の利点も戻るなら、身体と入力の対応を先に補正する理由が生まれます。</p>',
     f'<p>Freeze the training coefficients and predict the same mice on the neural recording rig. Median gaps from the second fitting date were one day for the nearer test and 33 days for the later test. Apparatus, training stage and stimulus frequencies also changed.{A}{C}</p>'
     '<p>Individual improvement over the shared model was greater on the nearby date for 23 of 33 mice. The mean difference was 0.01005. Leaving one institution at a time out of scoring gave 0.00799–0.01449. This contrast combines elapsed time and context.</p>'
     '<p><strong>Next test.</strong> Cross rigs within the same period, counterbalance their order between mice and match the stimulus frequencies. Repeat on each rig after a delay. If the individual advantage returns on the original rig, first recalibrate the mapping between the body and its inputs.</p>'),
    ('weights', '左右の好みと、履歴に置く重みを切り分ける', 'Separate side preference from the weight on recent choices',
     components('ja') +
     '<p>96匹では、共通の係数から左右の好みだけを替えると、誤差が0.00536減りました。そこから履歴の重みも替えた分は0.00012です。別の60匹でも順に0.00646と0.00020でした。</p>'
     '<p><strong>本サイトの推論</strong>では、まず個体の左右の偏りを合わせ、それを超えて履歴の使い方を復元できるかを調べます。姿勢、視野のずれ、車輪の抵抗でも左右の偏りが生じ得ます。個体の学習を調べるには、左右の条件を入れ替えた後の変化が手がかりになります。</p>'
     '<p>実際の選択をモデルに伝えるのを止めるとどうなるでしょうか。<a href="horizon.html">直近5回を伏せる比較</a>では、同じ手がかりからモデル自身の選択を積み重ねます。</p>',
     components('en') +
     '<p>For the 96 mice, replacing just the intercept reduced error by 0.00536. Also replacing the history weight added 0.00012. In the other 60 the corresponding reductions were 0.00646 and 0.00020.</p>'
     '<p><strong>Our inference.</strong> Match side preference first, then ask how much more is gained by recovering an individual’s use of history. Posture, an offset in the visual field or wheel resistance could all produce a side bias. Track changes after reversing the left and right contingencies to isolate learning.</p>'
     '<p>What happens when the model stops receiving actual choices? In the <a href="horizon.html">five hidden choices comparison</a> it generates its own history given the same cues.</p>'),
]

sections.append(
    ('protocol', '記録の対応、計算式、条件を変えた場合', 'Data linkage, equations and sensitivity',
     detail('二つの公開表を結ぶ手順',
            f'<p>International Brain Laboratory（IBL）の図4の表には、7施設98匹の294セッション、237,269試行があります。試行前の静止区間は訂正記事に従い400〜700ミリ秒です。原著では、コントラストがゼロのときの右選択率の差は28.5ポイントです。<a href="{plot}">著者のコード</a>は各個体の全コントラストから曲線を求めます。応答のあったゼロ試行を直接数え、右が出やすい区間から左が出やすい区間を引いて98匹で平均すると、{d["raw_zero_shift"]*100:.1f}ポイントです。{A}{B}</p>'
            '<p>表にある日付が3日そろう96匹を採用しました。最初の2日が194セッション、3日目が97セッションです。同じ日付の記録は同じ側に置きます。間隔は暦日で計算しました。</p>'
            f'<p>IBLの脳全体の活動地図（Brain Wide Map）には<a href="{manifest}">699件の電極の挿入記録</a>があります。識別子でまとめると459セッション、139匹、295,920試行です。論文の主要な神経解析はさらに品質を絞った集団を扱います。二つのNature論文は電気生理の記録を共有します。{C}{D}</p>'
            '<p>両表にある33匹は個体名と研究室名が一致します。個体別のカタログでは訓練時の99件中98件と後日の115件すべてで、日付と識別子が一致しました。残る訓練時の1件は3日目で、図4の表の個体識別子で結びました。2日分の調整と後日への予測に使う記録はすべて照合できました。</p>'
            '<p>33匹の後日の試験には各個体の活動地図での最初の日を使いました。ほかの106匹から、3日以上の記録がある60匹を選び、最初の2日から3日目を予測しました。この60匹では12研究室を単位に、共通モデルを学び直しました。</p>')
     + detail('予測に使った情報と、誤差の集計方法',
              '<p>右を+1、左を−1とし、応答があるたびに履歴を <var>h</var> ← 0.8<var>h</var> + 0.2 × 選択 と更新します。セッションの開始と無応答の直後にゼロに戻します。正解側の履歴は、選択に報酬ありなら+1、誤りなら−1を掛けて更新します。どちらも現在の試行に入る直前の値で予測します。二つの表は選択の符号が逆で、方向が明らかな応答と正誤の全件で照合しました。</p>'
              '<p>右を選ぶ確率を 1 / (1 + exp(−(<var>b</var> + <var>w</var> × <var>h</var>))) と置きます。<var>b</var> は左右の偏り、<var>w</var> は履歴の重みです。条件が替わった時点やその試行の報酬は、予測が済んだ後の集計に使います。</p>'
              '<p>モデルの当てはめと採点には、コントラストがゼロで応答のある試行を使います。共通の係数は対象施設を除く初めの2日分から、対数尤度を最大にして求めます。個体別には、共通の係数からのずれの二乗和に係数の半分を掛け、対数尤度の合計から引きます。切片だけ、傾きだけの比較では、同時に求めた2係数の片方を共通値に戻します。</p>'
              '<p>各個体の試行で二乗誤差を平均し、次に個体間で平均します。共通モデルには別個体の後の暦日の記録が含まれることがあります。比較は公開済み記録の再解析です。施設を一つずつ外す範囲は評価時の感度を示します。</p>')
     + sensitivity('ja') +
     '<p>数値が大きいほど係数を共通値に近づけます。「記録条件を追加」では、刺激時刻が記録された試行に絞り、活動地図では配布表の選択条件も適用しました。履歴には直前までの応答を残します。後日の33匹では、共通値に強く近づけると差がほぼゼロになります。間隔だけから個体差が持続する日数を決めるには、同じ条件で測る系列が必要です。</p>'
     + run_links('ja', 'choices', ('R06', 'R11', 'R12')),
     detail('How the two releases are linked',
            f'<p>Figure 4 of the International Brain Laboratory (IBL) study covers 237,269 trials in 294 sessions from 98 mice at seven institutions. The correction sets the pretrial quiescent period at 400–700 ms. The authors report a 28.5 percentage point shift at zero contrast. Their <a href="{plot}">plotting code</a> fits a curve to all contrasts for each mouse. Directly counting right choices on answered zero-contrast trials, subtracting left-block from right-block fractions and averaging over the 98 mice gives {d["raw_zero_shift"]*100:.1f} points.{A}{B}</p>'
            '<p>We took 96 mice with three distinct recorded dates. The first two dates provided 194 sessions and the third provided 97. Sessions on one calendar date stay together. Gaps count calendar days.</p>'
            f'<p>Collapsing <a href="{manifest}">699 probe insertions</a> by session in the IBL Brain Wide Map gave 459 sessions, 139 mice and 295,920 trials in the behaviour table. The original main neural analyses applied further quality filters. The two Nature papers share electrophysiology recordings.{C}{D}</p>'
            '<p>For the 33 matches, both mouse name and lab agree. Individual catalogues confirmed dates and identifiers for 98 of 99 training sessions and all 115 later sessions. One third-date record is linked by the mouse identifier in Figure 4. All sessions used to fit two dates and transfer to a later recording match the catalogues.</p>'
            '<p>For those 33 we took the first Brain Wide Map date per mouse. Among the other 106, 60 had at least three dates. We trained on their first two dates and evaluated the third, refitting common models by leaving out one of 12 labs.</p>')
     + detail('Inputs, model and aggregation',
              '<p>Encode right as +1 and left as −1. On a response, update <var>h</var> ← 0.8<var>h</var> + 0.2 × choice. Reset to zero at session start and after a nonresponse. To track correct sides, multiply choice by +1 for reward or −1 for an error before updating. Predict from the value just before the trial. Choice codes have opposite signs across files, checked against every directional response and outcome.</p>'
              '<p>The probability of right is 1 / (1 + exp(−(<var>b</var> + <var>w</var> × <var>h</var>))). Here <var>b</var> captures side preference and <var>w</var> sets history weight. Reversal times and current outcomes are used only after prediction.</p>'
              '<p>Fit and score answered zero-contrast trials. Estimate common coefficients by maximum likelihood on the first two dates outside the target institution. For a mouse, subtract half the penalty strength times the sum of squared deviations from common coefficients from the total log likelihood. In each one-component comparison, return one of the two jointly fitted coefficients to its common value.</p>'
              '<p>Average squared errors over trials within a mouse, then over mice. Other animals’ fitting data can be later in calendar time. This is a retrospective comparison of released records. Leaving out one group at scoring measures sensitivity to the composition of the test set.</p>')
     + sensitivity('en') +
     '<p>Larger penalties draw estimates closer to the common model. Extra checks require recorded stimulus onset and, for the Brain Wide Map, the inclusion flag in the trial release. Earlier responses still update history. With strong shrinkage the difference for the later 33 approaches zero. To estimate how long individual effects last, measure a time series under matched conditions.</p>'
     + run_links('en', 'choices', ('R06', 'R11', 'R12'))))
