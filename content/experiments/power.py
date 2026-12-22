"""Time, counted events and energy in two cortical microcircuit studies."""
d = data('power')
title = ('脳の10秒を計算するとき、何を数えて電力を比べるか',
         'What counts when comparing the cost of ten seconds of brain activity?')
lead = (
    '一つの脳状態から四つの刺激を試すとします。計算を順番に走らせるか、同時に走らせるか。大脳皮質の局所回路で測った時間を使い、準備に使える秒数と電力の比べ方を考えます。',
    'Suppose we test four stimuli from a single brain state. Should we run them in sequence or together? Measurements on a local cortical circuit help us budget setup time and interpret energy readings.')
takeaways = [
    ('<a href="#deadline">10秒間を実時間で計算</a>しても、発火が集中した一瞬の処理には差が出ます。',
     'A simulation can <a href="#deadline">keep up for ten seconds</a> while treating spikes differently at peaks.'),
    ('<a href="#energy">待機中の電力</a>を含めるかどうかで、同じ入力の費用が変わります。',
     'Whether you include <a href="#energy">idle power</a> changes the cost of processing the same input.'),
    ('<a href="#branches">準備時間を変え</a>、四つの結果が早くそろう方法を探せます。',
     '<a href="#branches">Vary setup time</a> to find which schedule finishes all four runs first.'),
]


def energy(ja):
    rows, raw = [], []
    for label, key in zip(('一定電流', 'ポアソン入力') if ja else ('Constant current', 'Poisson input'),
                          ('dc', 'poisson')):
        a = d['energy']['inputs'][key]
        raw.append([label, f'{a["kwh"]:.2f}', f'{a["printed_10s_kwh"]:.6f}', f'{a["events"] / 1e9:.3f}',
                    f'{a["reported"]:.3f}', f'{a["from_10s"]:.3f}'])
        for base, name in zip(('wall', 'above_auxiliaries', 'above_idle'),
                              ('全体', '周辺分を引く', '待機分を引く') if ja else
                              ('Total', 'Less auxiliaries', 'Less idle')):
            x = a[base]
            rows.append([f'{label} · {name}', f'{x["watts"]:.2f}', f'{x["joules_10s"]:,.0f}',
                         f'{x["microjoules_per_event"]:.3f}'])
    return (table('12時間の電力量を使った本サイトの換算' if ja else 'Site conversion from 12-hour readings',
                  ('入力と範囲', '平均電力（W）', '10秒分（J）', '1件当たり（µJ）') if ja else
                  ('Input and boundary', 'Mean power (W)', '10 s (J)', 'Per event (µJ)'), rows),
            table('表1の数字と、10秒分の値から求めた単価' if ja else 'Table 1 and cost calculated from its 10 s estimates',
                  ('入力', '12時間（kWh）', '10秒（kWh）', '件数（十億件）', '原著（µJ/件）', '再計算（µJ/件）') if ja else
                  ('Input', '12 h (kWh)', '10 s (kWh)', 'Events (billions)', 'Reported (µJ/event)',
                   'Recalculated (µJ/event)'), raw))


def branches(ja):
    variants = []
    for row in d['schedule']['cases']:
        a, b = row['serial_s'], row['parallel_s']
        unit = '秒' if ja else ' s'
        faster = ('順番に' if a < b else '同時に') if ja else ('In sequence' if a < b else 'Together')
        variants.append((str(row['setup_s']) + unit, [f'{a:.2f}{unit}', f'{b:.2f}{unit}', faster]))
    labels = ('順番に4回', '同時に4回', '早くそろう方法') if ja else ('Four in sequence', 'Four together', 'Earlier finish')
    return (compare('1回の準備にかかる時間を仮定する' if ja else 'Assume a setup time per run', labels, variants, 2)
            + table('準備を含めて四つが終わるまでの試算' if ja else 'Estimated time to finish all four including setup',
                    ['1回の準備' if ja else 'Setup per run', *labels], [[k, *v] for k, v in variants]))


ja_cost, ja_audit = energy(True)
en_cost, en_audit = energy(False)
sections = [
    ('deadline', '10秒の平均と0.1ミリ秒ごとの締切', 'Ten-second averages and 0.1 ms deadlines',
     '<p>脳から体に運動の指令を返すとき、いつ届くかが次の感覚入力を決めます。そこで、経過時間をモデル内の時間で割った<strong>実時間比</strong>と、一つずつの入力が届いた時刻を別々に調べます。10秒の活動を10秒で計算すれば比は1です。</p>'
     '<p>Rhodesらは約7万7千個の神経細胞からなる皮質のモデルを、神経回路の計算に特化した装置SpiNNakerで実時間で動かしました。0.1ミリ秒ごとに次へ進みます。図8の例では、ある計算コアが1刻みに処理できる発火は約26件です。開始後約1,190ミリ秒で入力が集中し、処理を待っていた発火の一部を破棄して時刻を守りました。[[RHODES2020_REALTIME]]</p>'
     '<p>一方、最初の1秒を除く9秒間の発火率、発火間隔のばらつき、細胞間の相関の分布は、別のシミュレーターNESTの結果に近づきました。図9が示す集団統計の一致に、次は特定の入力に対する応答時刻の比較を加えられます。[[RHODES2020_REALTIME]]</p>',
     '<p>When a brain sends a motor command to a body, arrival time shapes the next sensory input. Track both individual arrivals and the <strong>real-time factor</strong>, elapsed time divided by model time. Ten simulated seconds in ten seconds give a factor of one.</p>'
     '<p>Rhodes and colleagues ran a cortical model of about 77,000 neurons in real time on the specialized SpiNNaker system. It advances every 0.1 ms. One core in Figure 8 could process about 26 spikes per step. Around 1,190 ms, input peaked and the core discarded some pending spikes to keep its deadline.[[RHODES2020_REALTIME]]</p>'
     '<p>Over the nine seconds after the first second, distributions of firing rates, variability of intervals between spikes and pairwise correlations resembled those from another simulator, NEST. The next test can add response timing for particular inputs to the population statistics in Figure 9.[[RHODES2020_REALTIME]]</p>'),
    ('energy', '装置の電力量をシナプスへの到着数で割る', 'Dividing energy by deliveries to synapses',
     '<p>一つの発火が100個のシナプスに届くと、ここでは100件と数えます。電力は1秒当たりのエネルギーで、単位はワット（W）です。10秒分のエネルギーをジュール（J）に直し、10秒間の件数で割ります。1マイクロジュール（µJ）は100万分の1ジュールです。</p>'
     '<p>著者らは24枚の基板を収めた装置のうち12枚を起動し、電源や冷却も含めてコンセントで測りました。12時間の電力量は周辺機器だけで0.93 kWh、12枚を起動して待機すると4.93 kWhです。一定の電流と、発火を確率的に与えるポアソン入力の2条件で比較できます。[[RHODES2020_REALTIME]]</p>'
     + ja_cost
     + '<p>装置を専用に確保する場合は全体を見ます。待機中の装置に仕事を足す場合は待機分を引きます。例えばポアソン入力では、同じ仕事が約0.634 µJと約0.194 µJに見えます。差はどこまでを計算の費用に含めたかで生じます。</p>'
     + detail('原著の0.628 µJと換算値を照合する', ja_audit
              + '<p>原著表1の10秒分は長い測定からの推定値です。1 kWhは36億ミリジュール、すなわち3.6×10<sup>12</sup> µJです。ポアソン入力では0.001646にこの換算係数を掛け、93億4,300万件で割ると0.63423 µJです。12時間の7.11 kWhからは0.63416 µJになります。[[RHODES2020_REALTIME]]</p>'
              '<p>10秒分の電力量と件数をそれぞれ表示の最終桁の半分ずつ動かすと、約0.63400〜0.63446 µJです。表示の丸めだけで動く幅を示します。計器の精度や集計前の値が別に関わるため、表の報告値と換算値を併記しました。</p>'),
     '<p>If a spike arrives at 100 synapses, count 100 events. Power measures energy per second in watts (W). Convert the energy for ten seconds to joules (J) and divide by the number of events in that window. One microjoule (µJ) is one millionth of a joule.</p>'
     '<p>The authors booted 12 boards in a 24-board system and measured electricity at the socket, including power supplies and cooling. Over 12 hours, auxiliaries used 0.93 kWh and the system with 12 boards idle used 4.93 kWh. The two conditions used constant current or stochastic spikes from Poisson input.[[RHODES2020_REALTIME]]</p>'
     + en_cost
     + '<p>Use total power for a dedicated installation. Subtract idle power to price extra work on an idle machine. For Poisson input the same calculation costs about 0.634 µJ or 0.194 µJ depending on the boundary.</p>'
     + detail('Check the reported 0.628 µJ against the conversion', en_audit
              + '<p>Table 1 estimates ten-second energy from a longer measurement. One kWh equals 3.6 × 10<sup>12</sup> µJ. Multiplying 0.001646 by this factor and dividing by 9.343 billion Poisson-condition events gives 0.63423 µJ. Starting with 7.11 kWh for twelve hours gives 0.63416 µJ.[[RHODES2020_REALTIME]]</p>'
              '<p>Allowing half a unit of the last displayed digit for both ten-second energy and event count gives about 0.63400–0.63446 µJ. This checks rounding alone. Meter accuracy and values before aggregation are separate questions, so we retain both the reported and the recalculated value.</p>')),
    ('branches', '同じ状態から四つの刺激を試す時間', 'Time to test four stimuli from one state',
     '<p>Kurthらは1台の計算機で、皮質モデルの10秒間を4回計算する時間を比べました。32スレッドずつに分けて同時に走らせると、最後の計算が終わるまで平均72.64秒です。128スレッドを全部使った1回の平均を4倍すると30.60秒です。32スレッドで1回だけ走らせた対照でも49.43秒かかりました。各条件15回の測定に基づきます。[[KURTH2022_SUBREAL]]</p>'
     '<p><strong>ここからは本サイトの試算です。</strong> 表1の時間に、同じ状態を展開する準備を足します。準備は毎回必要とし、同時実行では4回分を完全に重ねられると仮定します。原著が測ったのは独立な計算です。保存状態を読み出す時間はここで仮定しています。</p>'
     + branches(True)
     + '<p>順番に走らせると計算だけで42.04秒を節約できます。準備が3回分多いので、1回当たり約14.01秒で順序が逆転します。準備を一部共有できる場合は、<strong>両方式で余分にかかる時間の差</strong>を42.04秒と比べれば選べます。</p>',
     '<p>Kurth and colleagues compared four ten-second cortical simulations on one compute node. Splitting it into four groups of 32 threads gave a mean last completion of 72.64 seconds. Four times the mean with all 128 threads was 30.60 seconds. Even one isolated 32-thread run took 49.43 seconds. Each condition used 15 repetitions.[[KURTH2022_SUBREAL]]</p>'
     '<p><strong>Site scenario.</strong> Add time to restore the same state to the timings in Table 1. Each run needs setup, with perfect overlap when all four start together. The paper timed independent simulations. Restore times here are assumptions.</p>'
     + branches(False)
     + '<p>Running in sequence saves 42.04 seconds of simulation time but adds three setups. The crossover is about 14.01 seconds per setup. With partial sharing, compare the <strong>difference in total overhead</strong> between schedules with 42.04 seconds.</p>'),
    ('decision', '時間を節約しても同じ応答が得られるか', 'Does a faster schedule preserve the responses?',
     '<p>次の計測では、復元した一つの回路に、モデルの調整から外しておいた四つの刺激を与えます。まず同じ刺激で再開し、中断せずに動かした回路と比較します。到着待ちの信号や乱数の状態も戻して、発火時刻と出力がどこからずれるかを記録します。</p>'
     '<p>同じ刺激への応答を保てたら、刺激を替えたときの差を調べます。発火が集中した時点で差が広がるなら、入力を処理し切る条件を対照に加えます。これで、体に返す応答を保ったまま、個体ごとに試せる刺激の数を見積もれます。<a href="runtime.html#long">準備を含めた100秒の計算例</a>で時間の配分も試せます。</p>'
     + run_links('ja', 'power', ('R09', 'R10', 'R11')),
     '<p>Next, reserve four stimuli during model fitting and test each on the same recovered circuit. First resume under identical input and compare with an uninterrupted run. Restore pending signals and random number state and record the first divergence of spike times and output.</p>'
     '<p>Once responses to repeated input agree, measure differences across stimuli. If differences grow at spike peaks, include a control that processes all inputs. This estimates how many stimuli we can test per individual while preserving responses sent to a body. Check the time budget against <a href="runtime.html#long">100-second runs with setup</a>.</p>'
     + run_links('en', 'power', ('R09', 'R10', 'R11'))),
]
