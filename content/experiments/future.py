"""Cross-cohort timing forecasts following removal of a visual lag."""
d = data('future')
a, b = d['test']['control'], d['test']['pc']
assert d['n_fit'] == 203 and a['n'] + b['n'] == 342
assert d['prediction'] == ['copy_baseline', 'copy_last', 'arm', 'baseline', 'early', 'recent', 'baseline_last', 'full']
title = ('直前の10試行を残すと、環境が変わった後の動きをどこまで読めるか',
         'How far do the last ten trials carry a forecast into a changed environment?')
lead = (
    '203匹の魚で予測式を作り、係数を固定して別の342匹に適用しました。泳ぎに対する視覚の遅れを解除した後の行動を、実験のどの区間から予測できるかを比べます。',
    'We fitted equations on 203 fish and applied the frozen coefficients to 342 others. We ask which parts of the record predict behaviour when visual feedback returns to normal.')
takeaways = [
    ('<a href="#design">予測する値</a>は、最後の10試行で最初の泳ぎが続く平均時間です。',
     '<a href="#design">Predict mean first-bout duration</a> over the final ten trials.'),
    ('<a href="#accuracy">直前の記録だけを条件と組み合わせる</a>と、処置対照169匹で平均絶対誤差は43.1ミリ秒です。',
     'Using <a href="#accuracy">exposure and recent behaviour</a> gives 43.1 ms of mean absolute error in 169 treatment controls.'),
    ('<a href="#specific">同じ条件の別の魚の記録に替える</a>と、どの程度個体の履歴を使っていたかを測れます。',
     '<a href="#specific">Substitute records from other fish</a> under the same exposure to measure reliance on individual history.'),
]


def methods(ja):
    return (['開始前の値をそのまま', '直前の値をそのまま', '条件だけ', '条件＋開始前', '条件＋開始前＋導入',
             '条件＋直前', '条件＋開始前＋直前', '条件＋開始前＋導入＋直前'] if ja else
            ['Copy baseline', 'Copy recent', 'Exposure only', 'Exposure + baseline', 'Exposure + baseline + early',
             'Exposure + recent', 'Exposure + baseline + recent', 'Exposure + baseline + early + recent'])


def errors(ja):
    labels = ['処置対照', '細胞除去群'] if ja else ['Treatment controls', 'After ablation']
    rows = [[name, f'{x:.1f}', f'{y:.1f}'] for name, x, y in zip(methods(ja), a['mae_ms'], b['mae_ms'])]
    return (compare('予測に使う記録' if ja else 'Choose a prediction rule',
                    [x + ' (ms)' for x in labels], [(r[0], r[1:]) for r in rows], 5)
            + table('最後の10試行の平均を予測したときの平均絶対誤差（ms）。小さいほど近い値です。' if ja else
                    'Mean absolute error (ms) in forecasting the final ten-trial mean. Lower is closer.',
                    ['予測に使う記録' if ja else 'Predictors', *labels], rows, True))


def arms(ja):
    rows = []
    for v, name in [(a, '処置対照' if ja else 'Treatment controls'), (b, '細胞除去群' if ja else 'After ablation')]:
        for i, cond in enumerate(['通常', '遅れあり'] if ja else ['Normal', 'Delayed']):
            y = v['mae_by_arm'][i]
            rows.append((name + ('・' if ja else ', ') + cond, str(v['arms'][i]), *(f'{y[j]:.1f}' for j in (1, 3, 5, 7))))
    return table('遅れを加えたかどうかで分けた平均絶対誤差（ms）。右3列は実験条件も使います。' if ja else
                 'Errors by exposure (ms). The last three rules also use exposure.',
                 ['対象', '匹数', '直前を写す', '開始前', '直前', '全区間'] if ja else
                 ['Cohort', 'Fish', 'Copy recent', 'Baseline', 'Recent', 'All blocks'], rows, True)


sections = [
    ('design', '1匹の未来を、別集団で決めた式から予測する', 'Forecast an individual with a rule fitted in another cohort',
     '<p><a href="adaptation.html">遅れが続く実験</a>で、いつ記録を取ると後の行動をよく予測できるでしょうか。原著の図4・5の個体別データを使い、本サイトで次の課題を作りました。[[MARKOV2021_FEEDBACK]]</p>'
     '<ul><li><strong>予測対象</strong>は、通常の映像に戻った231〜240試行です。各試行で最初に泳いだ長さを測り、個体ごとに平均します。</li>'
     '<li><strong>使える記録</strong>は開始前の11〜20試行、導入時の21〜30試行、直前の221〜230試行です。条件は、途中に225ミリ秒の遅れを加えたかどうかです。</li>'
     '<li><strong>係数の決定</strong>には野生型203匹を使います。次に、同じ薬剤処置を受けた対照169匹と、小脳のプルキンエ細胞を除去した173匹で誤差を求めます。</li></ul>'
     '<p>たとえば、条件と直前の記録だけを使うときは、直前の平均をミリ秒で入力します。遅れを加えた魚ではLを1、通常群では0とします。</p>',
     '<p>Which measurements from the <a href="adaptation.html">sustained-delay experiment</a> best forecast later behaviour? We designed this task using individual data behind Figures 4 and 5.[[MARKOV2021_FEEDBACK]]</p>'
     '<ul><li><strong>Target.</strong> In trials 231–240, with feedback normal again, take each animal’s mean duration of its first swim per trial.</li>'
     '<li><strong>Inputs.</strong> Take the corresponding baseline (11–20), early (21–30) and recent (221–230) records. Exposure indicates whether 225 ms of extra lag was applied.</li>'
     '<li><strong>Fit.</strong> Use 203 wild types to estimate coefficients. Measure errors in 169 treatment controls and 173 animals after cerebellar Purkinje cell ablation.</li></ul>'
     '<p>For the equation with exposure and the recent mean, use milliseconds. Set L to 1 with prior delay and 0 otherwise.</p>'),
    ('accuracy', 'どの期間の記録が予測誤差を小さくするか', 'Which blocks reduce error?',
     f'<p><strong>予測値 ≈ {d["coefficients"][3][0]:.1f} − {abs(d["coefficients"][3][1]):.1f} × L ＋ {d["coefficients"][3][-1]:.3f} × 直前の平均</strong></p>'
     '<p>各式の係数は最小二乗法で求めました。最初の2行では観測値をそのまま使います。残る6行では使う情報の組み合わせごとに式を作り、同じ魚に適用します。</p>'
     + errors(True) +
     '<p>直前の記録を条件と組み合わせると、さらに開始前と導入時の記録を足した場合に近い予測になります。この課題では、保存できる時間が限られたら、直前の振る舞いを優先する理由があります。</p>',
     f'<p><strong>Forecast ≈ {d["coefficients"][3][0]:.1f} − {abs(d["coefficients"][3][1]):.1f} × L + {d["coefficients"][3][-1]:.3f} × recent mean</strong></p>'
     '<p>We fitted coefficients by least squares. The first two rows copy observations. The other six use separate regressions for different sets of inputs and evaluate each on the same fish.</p>'
     + errors(False) +
     '<p>Combining recent behaviour with exposure gets close to the errors achieved by including baseline and early responses too. For this target, recent behaviour is a priority when recording time is limited.</p>'),
    ('specific', '同じ条件を経験した別の魚と履歴を入れ替える', 'Swap histories within the same exposure',
     '<p>全区間を使う式で、開始前の値と条件を固定します。導入時と直前の記録を一組にして、同じ集団・同じ条件の他の魚と入れ替えました。全候補の誤差を1匹ずつ平均した後、魚を同じ重みで集計します。</p>'
     '<p>処置対照では誤差が43.2から98.5ミリ秒に、細胞除去群では54.3から109.4ミリ秒に増えます。条件が同じでも、その魚の履歴に予測を助ける情報があります。泳ぎの速さ、疲労、測定の癖も、記憶とともに個体差を生み得ます。</p>'
     + arms(True) +
     '<p>たとえば、遅れを加えた細胞除去群では、直前の値を写した場合の誤差は138.0ミリ秒です。条件と直前の値を一緒に使うと63.2ミリ秒です。環境の変化を伝える情報は、同じ個体の記録をどう使うかも変えます。</p>',
     '<p>With the full equation, keep baseline and exposure fixed. Exchange early and recent records as a pair with each other fish in the same cohort and exposure arm. Average over donor choices per fish, then give each fish equal weight.</p>'
     '<p>Errors rise from 43.2 to 98.5 ms in treatment controls and from 54.3 to 109.4 ms after ablation. History carries information specific to that fish within an exposure. Movement speed, fatigue and stable measurement effects could contribute alongside learning.</p>'
     + arms(False) +
     '<p>For example, after ablation in the delayed arm, copying the most recent value gives 138.0 ms of error. Combining recent behaviour and exposure gives 63.2 ms. Information about the environment changes how to use a record from the same individual.</p>'),
    ('interpret', '同じ魚を翌日に予測する試験へ', 'From adjacent blocks to a new day',
     '<p>直前の記録は時間的に近く、状態が似ているだけでも当たります。次は条件をそろえ、直前、休憩後、翌日の三つの間隔で同じ比較を繰り返します。直後にだけ利点が残れば起動時の状態を優先し、翌日にも残れば長く保つ量の候補として追えます。</p>'
     + detail('予測式の比較とばらつき',
              '<p>4区間すべてで値が取れた魚を使いました。図5の処置対照1匹は導入時の区間が欠けるため、全式で同じ169匹を比較します。開始前と条件の式から全区間の式に替えると、誤差が減ったのは112/169匹と96/173匹です。</p>'
              '<p>平均の減少は25.5ミリ秒と15.5ミリ秒です。係数を固定し、各条件で魚単位に1万回復元抽出した95%区間はそれぞれ16.4〜35.5、6.5〜24.9ミリ秒です。同じ研究の別集団を使った探索的な比較で、評価対象は行動の時間です。</p>')
     + run_links('ja', 'future', ('R06', 'R10', 'R11', 'R12')),
     '<p>Recent trials can predict the next block through short-lived state similarity. Repeat the comparison at matched exposures immediately, after a break and on a new day. An immediate-only advantage points to initialization. A persistent advantage identifies candidates for longer-term storage.</p>'
     + detail('Comparisons and uncertainty',
              '<p>We used fish with measurements in all four blocks. One treatment control lacked the early block, leaving the same 169 fish for all equations. Switching from exposure plus baseline to the full equation reduced error in 112/169 and 96/173 fish.</p>'
              '<p>The mean reductions were 25.5 and 15.5 ms. With coefficients frozen, 10,000 bootstrap samples of fish within each arm gave 95% intervals of 16.4–35.5 and 6.5–24.9 ms. This exploratory comparison tests behavioural timing across cohorts from the same study.</p>')
     + run_links('en', 'future', ('R06', 'R10', 'R11', 'R12'))),
]
