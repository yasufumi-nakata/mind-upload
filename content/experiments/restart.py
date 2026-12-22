"""What state must follow an in-silico circuit across a pause?"""
d = data('restart')
half = d['splits'][1]['cases']
assert [c['omitted'] for c in half] == list(range(16))
title = ('脳の計算を途中で保存するには、何を残すか',
         'What must we save to resume a brain simulation?')
lead = (
    '同じ配線と同じ刺激を用意しても、再開時には移動中の信号が効きます。ハエのモデルを0.5秒で止めて再開し、膜電位、入力、不応期、到着待ちの信号を残す16通りを試しました。',
    'With identical wiring and stimuli, spikes already in transit can change the restart. We paused a fly circuit at half a second and tested all 16 ways to retain voltage, synaptic drive, refractory state and pending signals.')
takeaways = [
    ('<a href="#state">状態を全て戻すと</a>、3種類の中断時刻で各30試行の全ての発火を再現できました。',
     '<a href="#state">Restoring all four components</a> reproduced every spike in 30 trials at each of three pause times.'),
    ('<a href="#queue">届く前の信号を外すと</a>、発火数の合計が近くても時刻に差が現れます。',
     '<a href="#queue">Omitting pending spikes</a> can leave totals similar but change spike times.'),
    ('<a href="#timing">同じ入力を使う利点</a>を、別の試行と組み合わせた場合に比べます。',
     'Compare <a href="#timing">matched inputs with cross-trial pairs</a> to interpret timing overlap.'),
]


def describe(mask, ja):
    labels = ['電位', '入力', '不応期', '待ち信号'] if ja else ['Voltage', 'Drive', 'Refractory', 'Pending']
    if mask == 0:
        return '全て復元' if ja else 'Full restore'
    if mask == 15:
        return '全て初期化' if ja else 'Reset all'
    return ('・' if ja else ' + ').join(label for i, label in enumerate(labels) if mask & (1 << i))


def values(c):
    z = c['output']
    return [f'{z["spikes"]:,}', str(z['equal_counts']), str(z['exact_trials']), f'{z["f1_10"]:.3f}']


def overview(ja):
    labels = (['MN9発火数', '回数が同じ試行', '時刻まで同じ試行', '時刻のF1（±1 ms）'] if ja else
              ['MN9 spikes', 'Trials with same count', 'Trials with identical times', 'F1 within 1 ms'])
    cols = ['初期化する状態' if ja else 'Reset component', *labels]
    rows = [[describe(c['omitted'], ja), *values(c)] for c in half]
    return (compare('0.5秒で初期化する状態を選ぶ' if ja else 'Choose what to reset at 0.5 seconds',
                    labels, [(r[0], r[1:]) for r in rows], 8)
            + table('再開後0.5秒間のMN9。各条件30試行です。' if ja else
                    'MN9 over the final half-second, 30 trials per condition',
                    cols, [rows[i] for i in (0, 1, 2, 4, 8, 15)])
            + detail('複数の状態を同時に外す10通り' if ja else 'Ten joint resets of two or three components',
                     table('同じ試行の連続実行と比較' if ja else 'Compared with each uninterrupted trial',
                           cols, [rows[i] for i in (3, 5, 6, 7, 9, 10, 11, 12, 13, 14)])))


def control(ja):
    samples = []
    for i in (0, 1, 2, 4, 8, 15):
        v = half[i]['output']
        samples.append([describe(i, ja), f'{v["f1_10"]:.3f}', f'{v["other_trial"]["f1_10"]:.3f}',
                        f'{v["first_changed"]}/30'])
    return table('0.5秒で再開した後のMN9。時刻の許容幅は前後1ミリ秒です。' if ja else
                 'MN9 after a restart at 0.5 seconds, with 1 ms tolerance',
                 ('初期化', '同じ試行のF1', '別の試行のF1', '次の発火時刻が変わった試行') if ja else
                 ('Reset', 'Same trial F1', 'Other trial F1', 'First spike time changed'), samples)


def pause(ja):
    grid = []
    for r in d['splits']:
        zero, skip = [next(c for c in r['cases'] if c['omitted'] == mask) for mask in (0, 8)]
        grid.append([str(r['tick']//10), f'{zero["output"]["spikes"]:,}', f'{skip["output"]["spikes"]:,}',
                     f'{skip["earliest_change_ticks"]/10:.1f}', f'{skip["output"]["f1_10"]:.3f}'])
    return table('待ち信号を外した場合。発火数は各中断時刻から1秒の終了時までです。' if ja else
                 'Omit pending signals. Counts run from each pause to the one-second endpoint.',
                 ('中断時刻（ms）', '連続時のMN9', '再開時のMN9', '回路で最初にずれた時点（再開後ms）', 'MN9のF1（±1 ms）')
                 if ja else ('Pause (ms)', 'MN9 continuous', 'MN9 resumed', 'Earliest circuit change (ms later)', 'MN9 F1 within 1 ms'), grid)


sections = [
    ('state', '中断時刻の前後で受け渡す情報', 'Which information crosses the pause?',
     '<p><a href="replay.html">糖の感覚入力から活動を再現したモデル</a>を使います。Shiuらの使用例の100 Hz条件で、各試行1秒の途中で一度止めます。以下は本サイトの独自実装で行った、同じ計算機上での保存と再開です。[[V4GV7JAJ]]</p>'
     '<ol><li><strong>膜電位</strong>は、次の発火までどれだけ電位が変わる必要があるかを決めます。</li>'
     '<li><strong>シナプスからの入力</strong>は、すでに届いた信号の効果です。入力が途切れても、少しの間、電位を動かします。</li>'
     '<li><strong>不応期の残り時間</strong>で、発火直後の細胞がいつ入力を受け付け始めるかが決まります。</li>'
     '<li><strong>到着待ちの信号</strong>には、中断前に出て再開後に届く発火が入ります。</li></ol>'
     '<p>配線と定数は固定し、感覚細胞の発火は記録を同じ時刻から読み進めます。保存ファイルに時刻と各細胞の状態、到着待ちの発火を書き出し、作業用の状態を作り直してから読み込みます。0.25秒、0.50秒、0.75秒でそれぞれ試すと、全てを戻した場合は各30試行で全細胞の発火が連続実行と一致しました。</p>',
     '<p>Start from the <a href="replay.html">sugar-input replay</a> at 100 Hz in the Shiu example. We pause each one-second trial once. The site implementation writes and restores state on the same machine.[[V4GV7JAJ]]</p>'
     '<ol><li><strong>Membrane voltage</strong> sets the distance to threshold.</li>'
     '<li><strong>Synaptic drive</strong> carries the effect of signals already received. It can still move the voltage after arrivals stop.</li>'
     '<li><strong>Remaining refractory time</strong> determines when a cell that just fired can accept inputs again.</li>'
     '<li><strong>Pending signals</strong> have left the source before the pause and will arrive after it.</li></ol>'
     '<p>The wiring and constants stay fixed. Sensory trains continue from the same point in the record. Write the clock, cell states and pending spikes to a file, recreate the working state and read the file. At 0.25, 0.50 and 0.75 seconds, restoring all components reproduced every cell’s spikes in all 30 trials per pause time.</p>'),
    ('queue', '1.8ミリ秒の伝達の途中で止める', 'Pausing during a 1.8 ms transmission',
     '<p>このモデルでは、499.0ミリ秒に出た信号が500.8ミリ秒に届きます。500.0ミリ秒で保存するとき、その信号はすでに送り出され、受け手の電位にはまだ現れていません。到着待ちの記録がここをつなぎます。</p>'
     + overview(True)
     + '<p>待ち信号だけを外すと、運動ニューロンMN9の合計は1,030回から1,018回に変わります。膜電位だけを戻さない場合も同じ1,018回ですが、次の発火がずれた試行数は異なります。<strong>同じ総数になる二つのモデルでも、最初に調べる場所が違います。</strong></p>'
     + detail('初期化の規則',
              '<p>保存は指定時刻の計算を始める直前です。選んだ状態だけを初期値にします。電位は静止電位、入力は0、不応期は即時受付、待ち信号は空です。残す状態には保存した値を使います。感覚入力の時刻、配線、強さ、伝達時間、時計は全条件でそろえます。</p>'),
     '<p>A spike emitted at 499.0 ms arrives at 500.8 ms. At a 500.0 ms pause, it has left the sender but has yet to affect the receiver. The pending queue connects those two instants.</p>'
     + overview(False)
     + '<p>Dropping only the queue changes the motor neuron MN9 total from 1,030 to 1,018. Resetting voltage alone also gives 1,018 spikes, but the number of trials with an altered next spike differs. <strong>Identical totals can point to different causes.</strong></p>'
     + detail('Reset convention',
              '<p>The snapshot precedes the update at the named tick. Selected resets set voltage to rest, drive to zero, refractory cells to immediately available or the queue to empty. Other components keep their saved values. Sensory events, wiring, weights, delays and clock remain matched throughout.</p>')),
    ('timing', '時刻が近い発火を、別の試行とも比べる', 'Compare near matches with different trials',
     '<p>同じ試行で時刻が前後1ミリ秒以内に入る発火を早い順に1対1で結びます。対応した数の2倍を両方の発火数の和で割った値がF1です。対照では、再開した発火列を残る29試行の連続実行にそれぞれ対応させます。各試行を同じ回数ずつ使います。</p>'
     + control(True)
     + '<p>不応期だけを初期化したときは次の発火時刻が19試行で保たれます。後半全体が一致するのは3試行です。直後の確認に加えて、何秒先まで同じ刺激への応答が保たれるかを測る理由がここにあります。別試行の組み合わせには同じ記録を繰り返し使うため、独立な試行数は増えません。</p>'
     + pause(True),
     '<p>Match spikes one to one within 1 ms, earliest eligible pair first. F1 is twice the number of matches divided by the combined spike count. As a control, pair each restarted train with the other 29 continuous runs. Each trial contributes equally often.</p>'
     + control(False)
     + '<p>Restoring everything except refractory state preserves the next spike time in 19 trials. Only three match throughout the second half. In addition to the immediate check, measure how long the response to a given input stays reproducible. Cross-trial pairs reuse the same records and do not increase the number of independent trials.</p>'
     + pause(False)),
    ('beyond', '同じ感覚入力を与える試験から身体を動かす試験へ', 'From a fixed input to a moving body',
     '<p>この試験では将来の刺激も保存した列から与えました。<a href="feedback.html">泳ぎと映像を結んだモデル</a>では、運動が次の感覚入力に戻る条件を試しました。さらに身体の位置と速度、センサーの遅れ、乱数の状態も保存し、同じ中断時刻から再開します。</p>'
     '<p>同じ入力を与えたときの発火が合い、身体を動かしたときに軌道がずれたら、最初に異なる感覚入力が届いた時刻を調べます。そこで同じ入力を再び与えると、回路内の状態と身体を通る経路の寄与を分けられます。</p>'
     + run_links('ja', 'restart', ('R05', 'R09', 'R10', 'R11')),
     '<p>Here the future input was also read from a record. In a <a href="feedback.html">model linking swimming to vision</a> we tested how movement feeds back into the next sensory input. Save position, velocity, sensor delays and random generator states too, then resume at matched times.</p>'
     '<p>If spikes match under fixed input but trajectories diverge with the body, locate the first divergent sensory arrival. Replaying the same input from that point can distinguish contributions of circuit state and bodily feedback.</p>'
     + run_links('en', 'restart', ('R05', 'R09', 'R10', 'R11'))),
]
