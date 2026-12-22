"""Exact marginalization over an unobserved segment of an animal's choices."""
d = data('horizon')
a = d['third']
title = ('直近5回の選択を伏せても、行動を予測できるか',
         'Can a model predict behaviour when the last five choices are hidden?')
lead = ('元の個体から行動を毎回教えてもらえる予測器は、その手がかりが途切れるとどうなるでしょうか。マウスが実際に見た刺激を固定し、途中の選択をモデルに任せます。',
        'A predictor can use a running record of the animal’s actions. What happens when that feed stops? Replay the same visual cues and let the model generate the intervening choices.')
takeaways = [
    ('<a href="#forecast">5回の選択を伏せた場合</a>、その直前の履歴を残すと、初期化するより96匹中78匹で予測が改善しました。',
     '<a href="#forecast">With five choices hidden</a>, preserving the state just before the gap improved prediction over a reset in 78 of 96 mice.'),
    ('<a href="#paths">途中の選択は32通り</a>です。起こりやすさを掛け合わせ、すべての経路を使って次の予測を計算します。',
     '<a href="#paths">There are 32 possible paths.</a> Weight each by its probability to compute the next prediction.'),
]


def chart(ja):
    # Axes and line styles identify conditions even without colour.
    desc = ('伏せる回数を1から5へ増やすと、履歴を残す場合の誤差は0.1931から0.2017へ増え、'
            '初期化した場合は0.2316から0.2134へ減ります。' if ja else
            'From one to five hidden choices, error with a saved state rises from 0.1931 to 0.2017. '
            'After a reset it falls from 0.2316 to 0.2134.')
    saved, reset, seen, label = (('保存', '初期化', '全履歴', '伏せる選択の数') if ja else
                                  ('Saved', 'Reset', 'Observed', 'Hidden choices'))
    x = lambda k: 61 + (k - 1) * 60
    y = lambda v: 205 - (v - .18) * 2950
    items = []
    for tick in (.18, .20, .22, .24):
        at = y(tick)
        items.append(f'<path class="axis" d="M50 {at}H316"/><text x="41" y="{at+5}" text-anchor="end">{tick:.2f}</text>')
    for k in range(1, 6):
        items.append(f'<text x="{x(k)}" y="227" text-anchor="middle">{k}</text>')
    items.append(f'<text x="181" y="253" text-anchor="middle">{label}</text>')
    for key, text, dash in [('saved', saved, ''), ('reset', reset, '8 6'), ('observed', seen, '2 5')]:
        values = [a[key] if key == 'observed' else a[f'{key}_{k}'] for k in range(1, 6)]
        points = ' '.join(f'{x(k)},{y(v):.1f}' for k, v in enumerate(values, 1))
        attr = f' stroke-dasharray="{dash}"' if dash else ''
        items.append(f'<polyline class="{key}" points="{points}"{attr}/>')
        for k, v in enumerate(values, 1):
            if key == 'saved':
                items.append(f'<circle class="saved" cx="{x(k)}" cy="{y(v):.1f}" r="4"/>')
            if key == 'reset':
                items.append(f'<rect class="reset" x="{x(k)-4}" y="{y(v)-4:.1f}" width="8" height="8"/>')
        items.append(f'<text x="320" y="{y(values[-1])+5:.1f}">{text}</text>')
    caption = ('縦軸は予測の二乗誤差です。下ほどよく当たります。下の点線は全履歴を毎回与えた条件です。'
               if ja else 'Mean squared prediction error on the vertical axis. Lower is better. '
               'The bottom dotted line uses all previous choices.')
    return ('<figure class="ex-figure"><svg class="ex-trend" role="img" viewBox="0 0 402 264" '
            f'aria-label="{desc}" data-no-terms="true" xmlns="http://www.w3.org/2000/svg">'
            + ''.join(items) + f'</svg><figcaption>{caption}</figcaption></figure>')


def metrics(ja):
    lab = (('保存した状態から', '初期化から', '保存で改善した匹数') if ja else
           ('From saved state', 'From reset', 'Mice helped by saving'))
    options, rows = [], []
    for k in range(1, 6):
        p = a['paired'][f'reset_{k}_minus_saved_{k}']
        vals = [f'{a[f"saved_{k}"]:.4f}', f'{a[f"reset_{k}"]:.4f}', f'{p["better"]}/{p["n"]}']
        rows.append([str(k), *vals])
        options.append((f'{k}回' if ja else f'{k}', vals))
    return (compare('直前の何回を伏せるか' if ja else 'Number of choices to hide', lab, options, 4)
            + table('同じ13,524試行での比較' if ja else 'Same 13,524 target trials throughout',
                    ('回数' if ja else 'Hidden', *lab), rows, True))


def extra(ja):
    rows = []
    for k, j, e in [('third', '訓練時', 'Training'), ('matched', 'うち33匹', 'Matched subset'),
                    ('later', '同じ33匹の後日', 'Same mice later'), ('other', '別の個体群', 'Other mice')]:
        t = d[k]
        p = t['paired']['reset_5_minus_saved_5']
        rows.append((j if ja else e, f'{t["targets"]:,}', f'{t["observed"]:.4f}',
                     f'{t["saved_5"]:.4f}', f'{t["reset_5"]:.4f}', f'{p["better"]}/{p["n"]}'))
    return table('5回を伏せ、別の日と別の個体群で再計算' if ja else
                 'Five hidden choices on different days and in different mice',
                 ('対象', '試行数', '全履歴', '保存', '初期化', '保存で改善') if ja else
                 ('Test set', 'Trials', 'Observed', 'Saved', 'Reset', 'Helped by saving'), rows)


sections = [
    ('forecast', 'どの時点からモデル自身の選択で進めるか', 'When does the model take over?',
     '<p><a href="choices.html">個体別の予測</a>では、それまでの選択をモデルに教え続けました。復元した脳が身体を動かすときは、その行動が次の経験をつくります。まず、行動を毎回教えることでどれだけ予測が助けられているかを測ります。</p>'
     '<p>元の個体が見た刺激の順番は保ちます。最後の数回に左右どちらを選んだかを伏せ、次の縞の見えない試行で右を選ぶ確率を予測します。対象は、同じセッション内で直前5回にも応答した96匹の合計13,524試行です。[[IBL2021_CHOICE]]</p>'
     '<ul><li><strong>保存</strong>では、選択を伏せ始める直前の履歴をモデルに渡します。</li>'
     '<li><strong>初期化</strong>では、同じ時点で履歴をゼロに戻します。個体別の係数は同じです。</li>'
     '<li><strong>全履歴</strong>では、直前までの選択をすべて与えます。</li></ul>'
     + chart(True) + metrics(True) +
     '<p>全履歴を与えたときの誤差は0.1883です。5回伏せて保存から進めると0.2017で、96匹中92匹で誤差が増えます。初期化から進めると0.2134です。<strong>履歴を保存する利点と、途中の行動を観測し続ける利点を別々に測れます。</strong></p>',
     '<p>The <a href="choices.html">individual prediction test</a> supplies the animal’s previous choices at every step. When a reconstructed brain controls a body, its own actions shape its next experience. We can first measure how much help the model receives from continuing to observe the animal.</p>'
     '<p>Keep the recorded cues in order. Hide the last few actions and predict a rightward choice on the next zero-contrast trial. The same 13,524 test trials from 96 mice have responses on the previous five trials in the same session.[[IBL2021_CHOICE]]</p>'
     '<ul><li><strong>Saved</strong> starts with the history just before the hidden segment.</li>'
     '<li><strong>Reset</strong> sets that history to zero at the same point. Individual coefficients stay fixed.</li>'
     '<li><strong>Observed</strong> supplies the actual choices right up to the target trial.</li></ul>'
     + chart(False) + metrics(False) +
     '<p>Observing every choice scores 0.1883. Hiding five and starting from the saved state scores 0.2017, with more error for 92 of 96 mice. Resetting scores 0.2134. <strong>We can measure the value of saving history separately from the value of ongoing observation.</strong></p>'),
    ('paths', '二つの選択肢から32通りを計算する', 'From two choices to 32 possible paths',
     '<p>一つ前の行動だけを伏せる例です。説明用に、履歴が0.60で、右を選ぶ確率を 1 / (1 + exp(−2 × 履歴)) とします。途中の試行と評価する試行は、どちらもコントラストがゼロです。</p>'
     '<ol><li>途中で右を選ぶ確率は約0.769です。右なら履歴は0.8 × 0.60 + 0.2 = 0.68となり、次に右を選ぶ確率は約0.796です。</li>'
     '<li>左なら履歴は0.28に下がり、次に右を選ぶ確率は約0.636です。</li>'
     '<li>両経路を合わせると、次に右を選ぶ確率は 0.769 × 0.796 + 0.231 × 0.636 ≈ 0.759 です。</li></ol>'
     '<p>5回なら2の5乗で32通りです。それぞれの経路の確率を使うと、まれな選択からその後の履歴が変わる効果も含められます。計算では各経路の履歴を別々に更新しました。</p>',
     '<p>Hide one action. For this arithmetic example the initial history is 0.60 and the rightward probability is 1 / (1 + exp(−2 × history)). Both the hidden trial and the target are at zero contrast.</p>'
     '<ol><li>The probability of right on the hidden trial is about 0.769. A right action takes history to 0.8 × 0.60 + 0.2 = 0.68. Right then has probability 0.796.</li>'
     '<li>A left action takes history to 0.28. Right then has probability 0.636.</li>'
     '<li>Combining the paths, the next rightward probability is 0.769 × 0.796 + 0.231 × 0.636 ≈ 0.759.</li></ol>'
     '<p>Five steps yield 2 to the fifth power, or 32 paths. Weighting each path includes how a rare action alters subsequent history. We update the history separately for every path.</p>'),
    ('body', '実際の刺激を再生する試験から、身体を動かす試験へ', 'From replayed cues to a body that moves',
     extra(True) +
     '<p>初期化の直後は直近の情報が失われます。何回か刺激を受けると、初期化したモデルも新しい履歴をつくれます。一方、保存したモデルも、実際のマウスと異なる選択を重ねると履歴が変わります。この二つが、図の誤差が両側から近づく理由の候補です。</p>'
     '<p>実験では車輪を回すと縞も動きます。正解のときには報酬を受け取ります。今回の計算で固定したのは試行冒頭の刺激列です。[[IBL2025_BWM]]</p>'
     '<p><strong>次の比較</strong>では、最初の状態と刺激をそろえ、車輪の回転量をモデル自身が決める条件を加えます。正解に達するまでの時間と、誤った後の左右の選び方を比較します。そこで差が広がれば、感覚が戻る遅れや報酬で更新する状態を調べる順番が決まります。</p>',
     extra(False) +
     '<p>A reset discards recent evidence. A few new cues let the reset model build a new history. The saved model also accumulates a different history whenever its choices diverge from the mouse’s. These are two candidate explanations for the converging error curves.</p>'
     '<p>In the experiment a wheel turn moves the grating, and correct choices earn a reward. This calculation fixes the sequence of cues at the start of each trial.[[IBL2025_BWM]]</p>'
     '<p><strong>Next test.</strong> Match the starting state and stimuli, then let the model control wheel displacement. Compare time to the correct position and choice patterns after errors. Where the gap widens can guide tests of sensory delay and reward-dependent updates.</p>'),
    ('method', '固定した条件と再計算', 'Fixed conditions and replication',
     '<p>履歴は前の値の8割と今回の選択の2割を足して更新します。直近の行動に重みを置く原著を参考に、本サイトで固定した規則です。[[FINDLING2025_PRIOR]]</p>'
     '<p>個体別の係数を求める際、最初の2日分にある応答を全コントラストで使いました。右を選ぶ確率の計算には左右の偏り、履歴の重み、縞の濃さ4段階ごとの左右の効果を加えます。共通値に近づける強さは16です。<a href="choices.html#protocol">ゼロの試行だけで調整した前の比較</a>とは、当てはめる情報と試行数が違います。</p>'
     '<p>右を1、左を0とした二乗誤差を個体内、次に個体間で平均しました。試行冒頭の刺激時刻が直前5回と今回のすべてにそろう条件でも、5回を伏せたときの保存の利点は95匹平均で0.01177でした。活動地図では評価試行に配布表の採用条件も使った結果を集計値に収録しています。</p>'
     + run_links('ja', 'horizon', ('R06', 'R10', 'R11')),
     '<p>History retains 80% of the previous value and adds 20% of the latest action. This site fixes that rule, motivated by the published weighting of recent actions.[[FINDLING2025_PRIOR]]</p>'
     '<p>Fit on all answered trials at all contrasts from the first two dates. Predict right from side bias, a history weight and signed effects at four nonzero contrast levels. The penalty toward common coefficients has strength 16. The <a href="choices.html#protocol">zero-contrast fit</a> used different information and target counts.</p>'
     '<p>Average squared errors for right (1) and left (0) within mice, then across mice. Requiring recorded stimulus onsets on the target and all five preceding trials gave a five-step advantage from saving of 0.01177 over 95 mice. The aggregate file also reports a check in the Brain Wide Map using its trial inclusion flag on the target.</p>'
     + run_links('en', 'horizon', ('R06', 'R10', 'R11'))),
]
