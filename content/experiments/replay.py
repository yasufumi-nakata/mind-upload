"""Conditional reproduction and intervention in a published fly model."""
d = data('replay')
control = d['sets'][0]
assert sum(r['computed'] for r in d['sets']) == 1292871
root = 'https://github.com/philshiu/Drosophila_brain_model/'
commit = '91bdd1e7dcf193f3e7ca5a8933497fcef63b7960'
code = 'https://github.com/yasufumi-nakata/mind-upload/blob/main/analysis/'
title = ('21細胞の発火から、ハエの摂食回路の計算を再現する',
         'Replay a fly feeding circuit from 21 sensory spike trains')
lead = (
    '糖を感知する21細胞がいつ発火したかだけを入力に、残り127,379細胞の活動を計算しました。公開された5条件、計150試行で、入力を除く1,292,871回の発火が細胞番号と時刻まで一致しました。',
    'We supplied the spike times of 21 sugar-sensing cells and computed activity in the remaining 127,379 cells. Across 150 trials in five public examples, every one of the 1,292,871 computed spikes matched the archived cell and time.')
takeaways = [
    ('<a href="#given">入力に何を与えたか</a>を確認できます。刺激を受けた細胞の発火を固定して、その先を再計算します。',
     'See <a href="#given">which events the solver receives</a>. Hold sensory spikes fixed and recompute everything downstream.'),
    ('<a href="#readout">運動ニューロンMN9の発火</a>を、細胞ごとの接続と信号の遅れから計算します。',
     'Compute <a href="#readout">spikes in motor neuron MN9</a> from cell-level wiring and transmission delays.'),
    ('<a href="#paired">同じ入力でもう一度実行すると</a>、途中の細胞から出る信号の効果を調べられます。',
     '<a href="#paired">Run the same input twice</a> to isolate the effect of one cell’s outgoing signals.'),
]


def names(ja):
    return ['100 Hz', 'sugarR', 'B', 'C', 'A']


def flow(ja):
    labels = (('固定する感覚入力', '21細胞 · 62,359回'), ('計算した発火', '226,714回'), ('そのうちMN9', '2,011回')) if ja else (
        ('Clamped sensory input', '21 cells · 62,359 spikes'), ('Computed spikes', '226,714'),
        ('Of which, MN9', '2,011'))
    blocks = ''.join(f'<li><span>{label}</span><b>{val}</b></li>' for label, val in labels)
    cap = ('100 Hz条件の30試行です。MN9は計算した細胞に含まれます。' if ja else
           'Thirty trials at 100 Hz. MN9 is one of the cells whose activity was computed.')
    return f'<figure class="ex-figure"><ol class="ex-flow">{blocks}</ol><figcaption>{cap}</figcaption></figure>'


def result(ja):
    rows = [[name, f'{r["forced"]:,}', f'{r["computed"]:,}', f'{r["active_cells"]:,}',
             f'{r["mn9"]["spikes"]:,}', f'{r["exact_trials"]}/30'] for name, r in zip(names(ja), d['sets'])]
    return table('1秒を30回ずつ計算した照合結果' if ja else 'Thirty one-second trials per condition',
                 ('記録', '入力の発火', '計算した発火', '発火した細胞', 'MN9の発火', '全発火が一致した試行') if ja else
                 ('Archive', 'Input spikes', 'Computed spikes', 'Active cells', 'MN9 spikes', 'Exact trials'), rows)


def change(ja):
    rows = []
    for label, r in zip('ABC', d['interventions']):
        x, y = r['matched_baseline'], r['matched_alternate']
        rows.append([label, f'{r["observed_difference"]:+}', f'{x["difference"]:+}',
                     f'{y["difference"]:+}', f'{x["more"]} / {x["fewer"]} / {30-x["more"]-x["fewer"]}'])
    return table('出力を止めた場合のMN9の発火数から、通常時の数を引いた値' if ja else
                 'MN9 spike count with one outgoing signal silenced minus count with that signal intact',
                 ('細胞', '別々の入力での差', '通常の入力で固定', '介入時の入力で固定', '通常の入力で増／減／同数の試行') if ja else
                 ('Cell', 'Different inputs', 'Fixed control inputs', 'Fixed intervention inputs',
                  'More / fewer / tied trials on control inputs'), rows)


def methods(ja):
    codepath = root + 'blob/' + commit + '/'
    links = (('計算用の表と保存された発火', root + 'tree/' + commit),
             ('著者の使用例', codepath + 'example.ipynb'), ('著者のモデル', codepath + 'model.py'),
             ('本サイトの計算部分', code + 'fly_replay.cpp')) if ja else (
             ('Model input and saved spikes', root + 'tree/' + commit),
             ('Authors’ example', codepath + 'example.ipynb'), ('Authors’ model', codepath + 'model.py'),
             ('Site solver', code + 'fly_replay.cpp'))
    return '<p>' + ' · '.join(f'<a href="{url}">{label}</a>' for label, url in links) + '</p>'


sections = [
    ('given', '糖を感知した後の発火を固定する', 'Fix the spikes after sensing sugar',
     '<p>脳を別の装置で動かしたとき、同じ入力から同じ出力が得られるでしょうか。まず、比較する両側の配線と動作規則が分かる例で試せます。Shiuらはショウジョウバエの配線から神経活動を計算し、摂食運動に関わる運動ニューロンMN9の応答などを調べました。[[V4GV7JAJ]]</p>'
     '<p>本サイトでは、著者の公開例から右側の糖感覚細胞21個を取り出しました。1秒間にそれぞれが発火した時刻を0.1ミリ秒刻みで与えます。100 Hzはこの例で設定した刺激頻度で、実際の入力には試行ごとの揺れがあります。</p>'
     + flow(True)
     + '<p>計算には著者の版630の配線を使い、全14,687,178組の接続を保ちます。入力の21細胞が受けるフィードバックは、記録済みの発火時刻に含まれる範囲で固定されます。糖の濃度から感覚細胞の活動を作る過程は、その前に試せる課題です。</p>',
     '<p>Can a circuit running on another device reproduce an output from the same input? Start with a case where we know the wiring and dynamics on both sides. Shiu and colleagues used a fruit fly wiring diagram to study responses including those of MN9, a motor neuron involved in feeding.[[V4GV7JAJ]]</p>'
     '<p>We took 21 right-side sugar-sensing cells from the public example and supplied their spikes over one second on a 0.1 ms grid. The 100 Hz label specifies a stimulation rate. Actual input trains vary across trials.</p>'
     + flow(False)
     + '<p>We retain all 14,687,178 directed pairs in the authors’ v630 model. Feedback to the 21 clamped cells is fixed to the extent already reflected in the supplied spikes. Generating their activity from sugar concentration is a separate upstream test.</p>'),
    ('readout', 'MN9の発火を0.1ミリ秒ごとに照合する', 'Check MN9 at each 0.1 ms step',
     '<p>細胞ごとに入力を足し、膜電位がしきい値を超えると発火させます。発火は1.8ミリ秒後に相手へ届きます。本サイトで別に書いた計算プログラムに与える発火記録は、感覚細胞の分だけです。出力を得てから、試行、時刻、細胞番号の順に全記録と照合しました。[[V4GV7JAJ]]</p>'
     + result(True)
     + '<p>100 Hz条件ではMN9は全30試行で発火しました。1試行53〜80回、平均67.03回です。発火した404細胞は30試行で1回以上発火した細胞の合計で、入力も含みます。残りの細胞は発火しないことまで確認できました。</p>'
     '<p>A、B、Cはそれぞれ1個の細胞からの出力を止めた記録です。<code>sugarR</code> は使用例の説明に200 Hz、同じ版のプログラムの初期値に150 Hzとあります。記録済みの発火時刻を使い、この条件はファイル名で示しました。</p>'
     + detail('電位と入力を更新する式',
              '<p>静止電位−52 mVからの変化をu、シナプスからの入力をgとします。単位は両方ともmVです。外部からの到着がない区間がtミリ秒続くとき、a = exp(−t/20)、b = exp(−t/5)です。uは a × u + (a − b) × g / 3 に、gは b × g に変わります。</p>'
              '<p>uが7 mVを超えると発火して両方を0に戻し、2.2ミリ秒の不応期に入ります。各刻みでしきい値を判定した後、受け付けられる到着分をgに加えます。1接点当たりの大きさは0.275 mVです。興奮性なら足し、抑制性なら引きます。信号が届くまでしきい値を超えようのない細胞は、次に入力を受けたときに経過分をまとめて計算できます。</p>'),
     '<p>Each cell sums its inputs and fires above threshold. Its spike arrives at its partners 1.8 ms later. The independently written solver receives just the sensory trains. Only after simulation do we compare all events, sorted by trial, time and cell ID.[[V4GV7JAJ]]</p>'
     + result(False)
     + '<p>At 100 Hz, MN9 fired in all 30 trials, with 53 to 80 spikes per trial and a mean of 67.03. The 404 active cells include inputs and count each cell firing at least once across the 30 trials. The other cells also matched in remaining silent.</p>'
     '<p>A, B and C each silence the outgoing influence of one cell. The notebook describes <code>sugarR</code> as 200 Hz and the code at this commit has a default of 150 Hz. We use its recorded inputs and refer to the condition by filename.</p>'
     + detail('How the two state variables evolve',
              '<p>Let u be the voltage above the resting potential of −52 mV, and g the synaptic drive, both in mV. For t milliseconds without arriving signals, set a = exp(−t/20) and b = exp(−t/5). The new values are a × u + (a − b) × g / 3 and b × g, respectively.</p>'
              '<p>Above 7 mV the cell fires, resets both variables to zero and enters a 2.2 ms refractory period. After threshold testing at each tick, accepted arrivals add to g. Each excitatory contact adds 0.275 mV and each inhibitory contact subtracts it. Where a bound rules out firing before the next arrival, the solver advances the cell in one update at that arrival.</p>')),
    ('paired', '同じ入力で1細胞の出力だけを止める', 'Silence one cell’s output under matched inputs',
     '<p>著者の使用例では、100 Hz条件で最も多く発火した3細胞を順に選んでいます。ここでは発火数の順にA、B、Cと呼びます。BとCは固定した感覚入力に含まれ、Aは計算する側にあります。3細胞ともMN9への直接の接続は0組です。</p>'
     '<ul><li>A　<code>720575940622695448</code></li><li>B　<code>720575940621754367</code></li><li>C　<code>720575940617937543</code></li></ul>'
     '<p>著者の <code>silence</code> 関数に合わせ、選んだ細胞から出る信号の強さだけを0にしました。細胞自体は発火できます。公開ファイル同士では感覚入力も異なります。そこで通常時の入力と介入時の入力をそれぞれ使い、同じ入力で出力の有無だけを変えて差を計算しました。</p>'
     + change(True)
     + '<p>例えばCでは、公開ファイルの差は−113回です。通常時の入力にそろえると−72回、介入時の入力にそろえると−126回です。通常時の入力では、減る18試行と増える10試行がありました。<strong>平均の向きが同じでも、どの入力で逆に働くか</strong>が次に予測できる問いになります。</p>',
     '<p>The authors’ example selects the three most active cells at 100 Hz. We label them A, B and C in order of spike count. B and C belong to the clamped sensory set. Cell A is simulated. None has a direct edge to MN9.</p>'
     '<ul><li>A　<code>720575940622695448</code></li><li>B　<code>720575940621754367</code></li><li>C　<code>720575940617937543</code></li></ul>'
     '<p>Following the authors’ <code>silence</code> function, we set outgoing weights to zero. The cell can still fire. Because sensory trains differ between archived conditions, we repeated each intervention twice, once holding the control inputs fixed and once holding the intervention inputs fixed.</p>'
     + change(False)
     + '<p>For C the archived totals differ by −113 spikes. With control inputs fixed the change is −72. With intervention inputs fixed it is −126. Among control trials, 18 had fewer spikes and 10 had more. Even with the same sign on average, we can ask <strong>which inputs reverse the effect</strong>.</p>'),
    ('test', '計算の再現から、元の個体の予測へ', 'From replay to predicting an individual',
     '<p>ここでの一致は、保存した感覚細胞の出力、配線、定数から、公開モデルの応答を計算できることを示します。生きたハエの応答との一致を調べるには、同じ個体の入力と出力を記録し、調整に使わなかった介入で予測を比べます。</p>'
     '<p>モデルの中では、既に二つの比較ができます。<a href="dropout.html">接続を1組失う場合</a>と、<a href="restart.html">同じ回路を途中から再開する場合</a>です。どちらも同じ刺激で発火の回数と時刻を別々に確かめます。</p>'
     + run_links('ja', 'replay', ('R05', 'R09', 'R10', 'R11'), methods(True)),
     '<p>The match shows that the stored sensory outputs, wiring and constants suffice to compute the public model’s responses in these examples. To test a living fly, record inputs and outputs in the same individual and reserve interventions for testing after model fitting.</p>'
     '<p>Two further comparisons are possible now. <a href="dropout.html">Remove one connection</a> or <a href="restart.html">resume the circuit partway through a trial</a>. Check spike counts and spike times separately under matched stimulation.</p>'
     + run_links('en', 'replay', ('R05', 'R09', 'R10', 'R11'), methods(False))),
]
