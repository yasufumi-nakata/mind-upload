"""What crosses a pause at the interface between a controller and its environment?"""
d = data('feedback')
assert d['agreements'] == d['checks'] == 3600
assert [r['omitted'] for r in d['restart']] == list(range(16))
assert d['restart'][8]['shorter'] == 351
title = ('泳ぎを止めた瞬間、どの信号を残すと次の動きが合うか',
         'At the end of a swim, which signals preserve the next movement?')
lead = (
    'ゼブラフィッシュの泳ぎに合わせて縞模様が動く実験を使います。泳ぎ終わっても、見たものを処理する時間と、運動が画面に反映されるまでの時間が残ります。100匹分のモデルで両者を切り分けました。',
    'In a zebrafish experiment a moving grating responds to swimming. At the end of a bout, some images are still being processed and some movements have yet to affect the display. We separated these delays in 100 fitted controllers.')
takeaways = [
    ('<a href="#clock">二つの遅れ</a>を含めると、泳ぐ時間と休む時間の計算値3,600個が配布表と一致しました。',
     'With <a href="#clock">both delays</a>, all 3,600 computed swim and rest durations matched the distributed model table.'),
    ('<a href="#pause">画面に届く前の動き</a>だけを消すと、400条件中351条件で次の泳ぎが早まりました。',
     'Removing only <a href="#pause">movement still due on screen</a> advanced the next bout in 351 of 400 cases.'),
    ('<a href="#fish">実際の魚での差</a>とモデルの差を、遅れの長さごとに比べます。',
     'Compare the <a href="#fish">observed and modelled changes</a> for each added delay.'),
]


def diagram(ja):
    items = [
        ('泳ぎが止まる', '泳いだ結果が次の225ミリ秒にわたって画面に届く', '0 ms'),
        ('縞の速度が変わる', '泳ぎが続いていたときの動きが順次反映される', '5–225 ms'),
        ('視覚の処理が終わる', '画面が変わった各時点から220ミリ秒後に制御器へ届く', '225–445 ms')
    ] if ja else [
        ('Swimming stops', 'A change in the display is still due over the next 225 ms.', '0 ms'),
        ('The grating changes speed', 'Movement from the preceding bout reaches the display.', '5–225 ms'),
        ('Visual processing ends', 'Each update reaches the controller 220 ms after it appears.', '225–445 ms')]
    caption = ('例は225ミリ秒の遅れを加えたモデルです。泳ぎが止まった計算時点を0とし、次の泳ぎが始まるまでを追います。'
               if ja else 'Model example with 225 ms of added delay. Time zero is the first silent step. Follow this schedule until the next bout begins.')
    return ('<figure class="ex-figure"><ol class="ex-flow">' +
            ''.join(f'<li><b>{a}</b><span>{b}</span><strong>{c}</strong></li>' for a, b, c in items)
            + f'</ol><figcaption>{caption}</figcaption></figure>')


def cases(ja):
    names = ['視覚の積分値', '運動の積分値', '処理中の映像', '画面に届く前の動き'] if ja else [
        'Visual integral', 'Motor integral', 'Images being processed', 'Pending movement']
    labels = (['一致', '早まる', '遅くなる', '時間内に次の泳ぎなし', 'ずれの中央値（ms）'] if ja else
              ['Same onset', 'Earlier', 'Later', 'No onset in time', 'Median absolute shift (ms)'])
    rows = []
    for r in d['restart']:
        mask = r['omitted']
        name = ('・' if ja else ' + ').join(s for i, s in enumerate(names) if mask & (1 << i))
        vals = [str(r[k]) for k in ('matched', 'shorter', 'longer', 'censored')]
        assert sum(map(int, vals)) == r['cases'] == 400
        rows.append((name or ('全て保持' if ja else 'Retain all'), vals + [f"{r['median_abs_ms']:g}"]))
    order = [0, 1, 2, 4, 8, 12, 15] + [3, 5, 6, 7, 9, 10, 11, 13, 14]
    options = [rows[i] for i in order]
    pick = compare('初期化する情報を選ぶ' if ja else 'Reset these components', labels, options, 4)
    head = ['初期化する情報' if ja else 'Reset'] + labels
    full = [(s, *v) for s, v in options]
    return (pick + table('連続実行と比べた次の泳ぎの時刻（各400条件）' if ja else
                         'Onset relative to uninterrupted runs, 400 cases each', head, full[:7], True)
            + detail('残り9通りの組み合わせを開く' if ja else 'Show the other nine combinations',
                     table('二つ以上の情報を同時に初期化した結果' if ja else 'Further joint resets', head, full[7:], True)))


def fish(ja):
    rows = []
    for rec in d['paired']:
        def value(kind):
            return f'{rec[kind]["mean_ms"]:+.1f}'
        rows.append((str(rec['lag_ms']), value('measured_bout'), value('measured_rest'),
                     str(rec['measured_rest']['positive']), value('model_rest'), str(rec['model_rest']['positive'])))
    return table('運動後も反映する条件から、終了時に打ち切る条件を引いた値。時間差は100匹の平均（ms）' if ja else
                 'Keep minus cut off feedback after swimming. Mean paired differences in ms over 100 fish.',
                 (['遅れ（ms）', '実測の泳ぎ', '実測の休み', '休みが延びた魚', 'モデルの休み', '休みが延びたモデル'] if ja else
                  ['Lag (ms)', 'Observed swim', 'Observed rest', 'Fish resting longer', 'Model rest', 'Models resting longer']), rows)


sections = [
    ('clock', '映像の処理にかかる時間と、画面が動くまでの時間',
     'Visual processing and display updates run on separate clocks',
     '<p>Markovらは、頭を固定したゼブラフィッシュの仔魚に、動く縞模様を見せました。尾の動きから泳ぐ速さを推定し、その分だけ縞の速度を変えます。自分の動きが次に見る映像を変える仕組みを、閉ループと呼びます。[[MARKOV2021_FEEDBACK]]</p>'
     '<p>著者のモデルには、縞の動きを少しずつ蓄える仕組みと、泳ぎを終わらせる方向に働く運動の蓄積があります。これらをそれぞれ視覚と運動の積分値と呼びます。画面が変化してから、視覚の積分値を更新するまでに220ミリ秒かかります。実験者はこれとは別に、泳ぎが画面に反映されるまでの時間を変えています。</p>'
     + diagram(True) +
     '<p>本サイトでは著者が100匹に合わせた8個ずつのパラメータを使い、5ミリ秒刻みで計算し直しました。1回目は通常の泳ぎ、2回目だけ条件を変えます。18条件での2回目の泳ぎと次の休みの長さは、著者のモデルの表と3,600値全てが同じ刻みで一致しました。</p>',
     '<p>Markov and colleagues showed moving stripes to head-restrained larval zebrafish. They estimated swimming speed from tail movements and subtracted it from the grating speed. The fish’s own action changes what it sees next. This is closed-loop feedback.[[MARKOV2021_FEEDBACK]]</p>'
     '<p>The authors’ controller accumulates visual motion and separately accumulates a motor signal that helps terminate the swim. We call these the visual and motor integrals. The visual integral receives each display change 220 ms later. The experimenter separately varies the delay from swimming to the display.</p>'
     + diagram(False) +
     '<p>We reimplemented the model with the eight parameters fitted for each of 100 fish and a 5 ms step. Bout one had normal feedback. Only bout two varied. Its duration and the following interval matched all 3,600 entries of the published model output across 18 conditions at this resolution.</p>'),
    ('pause', '2回目の泳ぎを終えた時点から再開する', 'Restart at the end of the second bout',
     '<p>本サイトの再開実験では、次の運動が始まる時刻を予測します。各モデルで75、150、225、300ミリ秒の遅れを加えた4条件を使います。泳ぎを止めた計算時点で、時計とパラメータはそのままにして、四つの情報を残す組み合わせを変えます。</p>'
     '<ul><li>視覚または運動の積分値を初期化するときは、値を0にします。</li><li>処理中の映像を消すときは、直前の44コマを泳いでいないときの縞の速度に置き換えます。</li><li>画面に届く前の動きを消すときは、次のコマから泳ぎの効果を打ち切ります。</li></ul>'
     + cases(True) +
     '<p>元の試行の10秒が経過した時点で判定を終えます。ずれは、次の運動がその時点までに始まった条件だけで求めました。0も含めた絶対値の中央値です。4条件は同じ魚に由来するので、比較した個体は100匹です。</p>'
     '<p>全てを保持して次の泳ぎを予測した場合は、18条件を通した1,800例でも時刻が一致しました。画面に届く前の動きだけを消すと、遅れのある400例の全てで、運動後の映像変化を打ち切るよう最初から設定したモデルと同じ結果になりました。</p>',
     '<p>We predict the next onset for each controller with added delays of 75, 150, 225 and 300 ms. At the first silent step we keep the clock and parameters fixed and vary which of four components survive.</p>'
     '<ul><li>Reset either integral to zero.</li><li>Replace 44 frames still being processed with the grating speed for a resting fish.</li><li>Cancel movement pending at the display from the next frame on.</li></ul>'
     + cases(False) +
     '<p>We stop at the original ten-second trial limit. Median absolute shifts include zeros and use only cases with an onset by that time. Four delays per fish still give 100 animals.</p>'
     '<p>Restoring everything also reproduced the next onset in all 1,800 cases across all 18 conditions. Cancelling only the pending movement in the 400 delayed cases gave exactly the same intervals as configuring the model from the outset to cut off feedback at the end of the swim.</p>'),
    ('fish', '同じ操作をした魚で、次の泳ぎまで何ミリ秒変わるか', 'How large is the difference in the fish?',
     '<p>実験では、泳ぎが終わった後の映像にも運動を反映する場合と、終わると同時に打ち切る場合があります。原著の図2から、同じ個体が各条件で示した平均時間を取り出し、二つの条件の差を求めました。別々の泳ぎを個体内で比べます。[[MARKOV2021_FEEDBACK]]</p>'
     + fish(True) +
     '<p>225ミリ秒の条件では、映像への反映を続けると92匹で休みが延びました。平均の延長は実測で463.6ミリ秒、モデルで351.1ミリ秒です。モデルが捉えたのは平均変化の向きです。個体ごとの変化量には、<a href="matching.html">別の魚のモデルと入れ替える比較</a>を使えます。</p>',
     '<p>In the experiment, the display either continued to reflect the previous swim or stopped doing so at its end. We subtracted each fish’s mean durations across these two conditions using Figure 2 source data. The observations come from separate bouts within a fish.[[MARKOV2021_FEEDBACK]]</p>'
     + fish(False) +
     '<p>With a 225 ms lag, 92 fish rested longer when feedback continued. The mean increase was 463.6 ms in the fish and 351.1 ms in the controllers. This captures the direction of the mean shift. Test the size of the change per animal by <a href="matching.html">swapping controllers between fish</a>.</p>'),
    ('transfer', '身体をつないだモデルの保存項目を決める', 'Decide what to save with a simulated body',
     '<p><a href="restart.html">ハエの発火の再開</a>では、回路の中を伝わっている信号を保存しました。魚の例では、過去の運動がこれから変える画面も保存対象です。運動が止まった瞬間にも、装置は過去の運動を覚えています。</p>'
     '<p>次は、実際の装置で指令時刻、画面の更新時刻、感覚の到達時刻を別々に記録します。直前の運動から次の映像を再現できるなら、保存する履歴の長さを縮めて試せます。途切れた時点から誤差が増えるなら、その区間を保存します。<a href="adaptation.html">長く続いた遅れへの適応</a>には、さらに長い時間の比較を使います。</p>'
     '<p>入力は原著の図2の元表、<a href="https://doi.org/10.5281/zenodo.5052785">モデルの係数と条件</a>です。<a href="https://doi.org/10.5281/zenodo.5147934">著者コード1.1</a>で更新順を照合しました。ここで試したのは行動を表す制御器です。</p>'
     + run_links('ja', 'feedback', ('R05', 'R10', 'R11')),
     '<p>To <a href="restart.html">resume fly spiking</a> we saved signals in transit inside the circuit. In the fish example, a future change in the display also depends on past motion. At rest, the apparatus still retains part of the movement history.</p>'
     '<p>Next, timestamp commands, display updates and sensory arrivals separately. If recent motion predicts future frames, shorten the saved history. If errors grow where the history ends, retain that interval. <a href="adaptation.html">Learning under persistent delay</a> takes a longer test.</p>'
     '<p>Inputs are Figure 2 source data and <a href="https://doi.org/10.5281/zenodo.5052785">fitted parameters and conditions</a>. We checked the step order against <a href="https://doi.org/10.5281/zenodo.5147934">author code v1.1</a>. The model here is a behavioural controller.</p>'
     + run_links('en', 'feedback', ('R05', 'R10', 'R11'))),
]
