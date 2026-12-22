"""Fit and check a common gain under a change of synapse detector."""
d = data('calibration')
a, b = d['results'], d['sensitivity']['results']
fine = d['sensitivity']['selected_per_thousand']
best = d['selected_per_thousand']
assert (best, fine) == (575, 589)
title = ('接続の強さを調整すると、どの予測まで戻るか',
         'Which predictions return after refitting connection strength?')
lead = (
    '同じハエから作った二つの回路で、運動ニューロンの発火を比べます。発火の合計が936回と940回まで近づいても、別の入力や介入で予測が分かれます。何を保てば同じ機能と言えるかを調べる例です。',
    'Compare motor output from two circuits built from one fly. We can bring calibration totals to 936 and 940 spikes yet obtain different predictions for other inputs and interventions. This lets us test what a functional match requires.')
takeaways = [
    ('<a href="#fit">1接点の強さを調整</a>するために、最初の15試行を使います。',
     'Use the first 15 trials to <a href="#fit">fit the strength per contact</a>.'),
    ('<a href="#held">残り15試行と、別の入力30試行</a>で、調整の効果を比較します。',
     'Evaluate on <a href="#held">the other 15 trials and 30 trials with different inputs</a>.'),
    ('<a href="#silence">途中の細胞から出る信号を止める</a>と、似た出力を作る回路を見分けられます。',
     '<a href="#silence">Silence one cell’s outgoing signals</a> to discriminate circuits with similar totals.'),
]


def search(ja):
    sub = [r for r in d['grid'] if r['per_thousand'] in (550, 575, 581, 587, 589, 600, 1000)]
    rows = [[f'{r["per_thousand"]/1000:.3f}', f'{r["spikes"]:,}', f'{r["diff"]:+,}', f'{r["squared_count_error"]:,}']
            for r in sorted(sub, key=lambda v: v['per_thousand'])]
    return table('前半15試行。73通りから抜粋した倍率です。' if ja else
                 'First 15 trials. Selected values among 73 gains.',
                 ('元の強さに対する倍率', '発火数', '936回との差', '試行ごとの誤差の二乗和') if ja else
                 ('Gain', 'Spikes', 'Difference from 936', 'Sum of squared trial errors'), rows)


def fit(ja):
    rows = []
    for x, y, label in zip(a, b, ('後半15試行', '別入力30試行') if ja else ('Last 15', 'Alternate 30')):
        rows.append([label, f'{x["original"]:,}', f'{x["plain"]:,}', f'{x["spikes"]:,}', f'{y["spikes"]:,}'])
    return table('調整に使った前半を除くMN9の合計発火数' if ja else 'Total MN9 spikes outside the fitting set',
                 ('入力', '基準', '倍率1.000', '倍率0.575', '倍率0.589') if ja else
                 ('Inputs', 'Reference', '1.000', '0.575', '0.589'), rows)


def interventions(ja):
    rows = []
    for x, y, label in zip(a, b, ('後半', '別入力') if ja else ('Last 15', 'Other 30')):
        for cell, r, q in zip('ABC', x['effects'], y['effects']):
            assert r['old'] == q['old']
            rows.append([f'{label} · {cell}', f'{r["old"]:+}', f'{r["fitted"]:+}', f'{q["fitted"]:+}',
                         f'{q["same_direction"]} / {x["trials"]}'])
    return table('各回路で介入前から変化した発火数。正の数は増加を表します。' if ja else
                 'Changes from each circuit’s own baseline. Positive means more spikes.',
                 ('入力と細胞', '基準', '0.575', '0.589', '基準と0.589で向きが合う試行') if ja else
                 ('Inputs and cell', 'Reference', '0.575', '0.589', 'Direction agrees at 0.589'), rows)


sections = [
    ('fit', '同じ脳から得た別の配線に強さを合わせる', 'Fit a second wiring diagram of the same brain',
     '<p>前の<a href="transfer.html">検出法を替える実験</a>では、同じ細胞から同じ発火を与えても、運動ニューロンMN9の出力が変わりました。ここでは従来のBuhmann法で作った版783のモデルを基準にします。Princeton法の配線を保ったまま、1接点の強さを全脳で同じ倍率にします。基準は計算値です。[[V4GV7JAJ]][[YU2025_SYN]]</p>'
     '<p>100 Hz条件の最初の15試行で、MN9の合計発火数が基準の936回に最も近い倍率を選びます。0.400〜1.000を0.025刻みで比べると0.575でした。続いてその前後を0.001刻みで調べると、0.589で940回になりました。</p>'
     + search(True)
     + '<p>合計の差が並べば試行ごとの誤差の二乗和が小さい倍率、さらに並べば小さい倍率を使います。表の0.587は合計で5回ずれ、0.589の差は4回です。一方、試行ごとの誤差の二乗和は0.587で小さくなります。<strong>倍率の選択には、何を一致とするかが影響します。</strong></p>',
     '<p>The <a href="transfer.html">detector comparison</a> changed motor neuron MN9 output under identical inputs. Here the earlier Buhmann-based v783 model supplies the reference. Keep the Princeton wiring fixed and apply one common multiplier to strength per contact. The targets are simulated outcomes.[[V4GV7JAJ]][[YU2025_SYN]]</p>'
     '<p>In the first 15 nominal 100 Hz trials, select the gain producing the total closest to 936 spikes. Searching 0.400 to 1.000 in steps of 0.025 gave 0.575. A subsequent local search at intervals of 0.001 gave 940 spikes at 0.589.</p>'
     + search(False)
     + '<p>Break equal absolute differences by lower summed squared trial error, then by smaller gain. At 0.587 the total misses by five spikes and at 0.589 it misses by four. Yet 0.587 has the smaller sum of squared trial errors. <strong>Which gain wins depends on the definition of agreement.</strong></p>'),
    ('held', '調整に使わなかった試行と、入力を替えた試行', 'Check unused trials and a change of input',
     '<p>残り15試行と、別ファイル <code>sugarR</code> の30試行を使います。どちらも同じ20個の入力細胞を選び、個々の発火時刻を回路間でそろえます。二つの倍率をそのまま使います。</p>'
     + fit(True)
     + '<p>後半15試行で各試行の発火数の差を絶対値にして足すと、元の689回から、0.575で220回、0.589で172回に縮みました。別入力では1,299回から293回、377回です。二つの倍率の順位は入れ替わります。</p>'
     '<p>時刻も調べます。0.589で前後1ミリ秒のずれを許すと、後半の発火の<a href="restart.html#timing">一致度F1</a>は0.146です。相手を別の試行に替えた平均は0.137でした。別入力では同じ試行でも別の試行でも小数第3位まで0.206です。合計発火数の改善から、個々の時刻まで戻るとは限りません。</p>'
     '<p>最初の比較を見てから倍率の刻みを細かくしました。ここでは両方の結果を探索例として示します。独立追試には新しい刺激列と、倍率を選ぶ手順を先に固定できます。</p>',
     '<p>Use the last 15 trials and 30 trials in the separate <code>sugarR</code> file. In each case, clamp the same 20 sensory IDs to identical event times across circuits. Keep both gains unchanged.</p>'
     + fit(False)
     + '<p>Over the last 15 trials, the sum of absolute count errors fell from 689 to 220 at 0.575 and 172 at 0.589. With alternate input, it fell from 1,299 to 293 and 377. The gains switch rank.</p>'
     '<p>At 0.589, <a href="restart.html#timing">timing F1</a> within 1 ms was 0.146 for the last 15 trials. Matching across different trials gave 0.137 on average. For the alternate input, both round to 0.206. Improved spike totals can coexist with weak trial-specific timing.</p>'
     '<p>We refined the search resolution after seeing the first comparison. Both results are exploratory. A replication can fix the selection rule in advance and use fresh stimuli.</p>'),
    ('silence', '1細胞の出力を止めると違いが見える', 'Probe the effect of removing one cell’s output',
     '<p><a href="replay.html#paired">版630の使用例から選んだA、B、C</a>の出力を、版783の各回路でも1個ずつ止めます。各モデルで通常の計算との差を求めてから、モデル間で比べます。試行ごとの向きは、増える、同数、減るの3通りで判定します。</p>'
     + interventions(True)
     + '<p>後半のCで、基準の−108回に対し0.589では−109回です。合計はほぼ戻りましたが、同じ向きに変化した試行は15回中8回です。Aでは基準の＋9回に対し＋248回です。どの介入を評価に選ぶかで、復元したい機能に関する判断が変わります。</p>'
     '<p><strong>次の実験案です。</strong> 同じ入力で似た発火数になる候補を残し、介入後の予測が最も分かれる細胞を選びます。候補選びに使った入力を除いて、その細胞と選び方を固定して比べます。個体の測定へ進むときは、この差を同じ個体内の反復のばらつきと比べます。</p>'
     + run_links('ja', 'calibration', ('R05', 'R11', 'R12')),
     '<p>Silence the outputs of <a href="replay.html#paired">A, B and C from the v630 example</a> one at a time in each v783 circuit. Compare the resulting change against each model’s own baseline. Trial-level direction has three categories, increase, tie and decrease.</p>'
     + interventions(False)
     + '<p>For C in the last 15 trials, the reference change is −108 and the 0.589 change is −109. These totals nearly coincide, yet only eight trials agree in direction. For A the corresponding changes are +9 and +248. Which intervention we choose affects what we learn about recovered function.</p>'
     '<p><strong>Proposed experiment.</strong> Retain candidate circuits with similar spike counts and select a cell whose intervention separates their predictions. Freeze that choice and its selection rule before testing on fresh inputs. In a living animal, compare the separation with variation across repeats within the same individual.</p>'
     + run_links('en', 'calibration', ('R05', 'R11', 'R12'))),
]
