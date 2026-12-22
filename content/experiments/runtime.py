"""Recompute connection, simulation and energy budgets from the Kurth et al. archive."""
d = data('runtime')
short, long = d['model_10s'], d['model_100s']
title = ('回路の準備から数えて、脳の100秒に追いつけるか',
         'Can a simulation keep up for 100 seconds if the clock starts at setup?')
lead = (
    '皮質回路の100秒を89.67秒で計算できた装置があります。接続を作る14.40秒を足すと104.07秒です。準備をいつ済ませるかで、身体に応答を返せる時間が変わります。',
    'A cortical model ran 100 seconds of activity in 89.67 seconds. Building its connections added 14.40 seconds, bringing the total to 104.07. When we prepare a circuit changes the time available to respond to a body.')
takeaways = [
    ('<a href="#ten">1台で試した193条件</a>のうち、10秒の活動を10秒未満で計算したのは81条件です。',
     '<a href="#ten">Of 193 single-node configurations</a>, 81 simulated ten seconds in under ten.'),
    ('<a href="#long">100秒の記録</a>で、準備から終了までを測り直します。',
     'Recount from setup through completion in <a href="#long">the 100-second records</a>.'),
    ('<a href="#meter">電力を時刻ごとに足す</a>と、消費電力の大きい配置が先に終わり、使った電力量が少なくなる例が見えます。',
     '<a href="#meter">Integrate the meter readings</a> to see when a higher-power layout finishes sooner and uses less energy.'),
]


def names(ja):
    return ('64・隣接', '64・分散', '128・2プロセス') if ja else ('64 compact', '64 spread', '128 in 2 processes')


def scale(ja):
    layouts = ('隣接', '分散', '2プロセス') if ja else ('compact', 'spread', '2 processes')
    labels = dict(zip(('compact', 'spread', 'two_processes'), layouts))
    rows = []
    for r in short['examples']:
        name = f'{r["threads"]} · {labels[r["layout"]]}'
        rows.append([name, *(f'{r[k]:.2f}' for k in ('connections_s', 'run_s', 'sum_s')), f'{r["rtf"]:.3f}'])
    return table('10秒分の計算例。時間は秒、実時間比は計算だけで求めます' if ja else
                 'Ten seconds of activity. Times are in seconds. Only simulation enters the factor.',
                 ('スレッド数と配置', '接続作成', '計算', '合計', '実時間比') if ja else
                 ('Threads and layout', 'Connect', 'Simulate', 'Sum', 'Real-time factor'), rows)


def timeline(ja):
    caption = ('薄い区間は接続作成、太い線は計算です。縦の破線は100秒の時点です。' if ja else
               'Outlined segments show connection building, thick lines show simulation. The dashed line marks 100 seconds.')
    out = ['<figure class="ex-figure"><svg class="ex-trend" viewBox="0 0 360 206" aria-hidden="true">']
    def at(t):
        return 15 + t * 1.94
    for i, r in enumerate(long.values()):
        y = 26 + 53 * i
        stop = r['connection_plus_run_s']
        out.append(f'<text x="15" y="{y}">{names(ja)[i]}</text><text x="345" y="{y}" text-anchor="end">{stop:.2f} s</text>'
                   f'<rect x="15" y="{y+9}" width="{1.94*r["connection_s"]:.2f}" height="11" fill="none" stroke="currentColor"/>'
                   f'<line x1="{at(r["connection_s"]):.2f}" y1="{y+14.5}" x2="{at(stop):.2f}" y2="{y+14.5}" stroke="var(--accent)" stroke-width="11"/>')
    out.append(f'<path d="M{at(100)} 6 V175" fill="none" stroke="currentColor" stroke-dasharray="3 3" stroke-width="1.5"/>')
    for n in (0, 50, 100, 150):
        out.append(f'<text x="{at(n)}" y="192" text-anchor="middle">{n}</text>')
    return ''.join(out) + f'</svg><figcaption>{caption}</figcaption></figure>'


def totals(ja):
    rows = []
    for name, r in zip(names(ja), long.values()):
        rows.append((name, *(f'{r[k]:.2f}' for k in
                              ('connection_s', 'logged_run_s', 'connection_plus_run_s', 'nest_to_end_s'))))
    return table('モデル内の100秒に対する経過時間（秒）' if ja else 'Elapsed seconds for 100 seconds in the model',
                 ('配置', '接続作成', '計算', '合計', 'NEST開始から終了まで') if ja else
                 ('Layout', 'Connect', 'Simulate', 'Sum', 'From NEST start to end'), rows)


def consumption(ja):
    rows, variants = [], []
    for name, r in zip(names(ja), long.values()):
        a = r['by_shift'][1]
        rows.append([name, f'{r["mean_watts"]:.1f}', f'{a["simulation_kj"]:.2f}', f'{r["above_200w_kj"]:.2f}',
                     f'{a["since_nest_start_kj"]:.2f}'])
    for shift in range(3):
        variants.append((f'+{shift} s', [f'{r["by_shift"][shift]["simulation_kj"]:.2f} kJ' for r in long.values()]))
    return (table('100秒分の平均電力（W）と電力量（kJ）' if ja else
                  'Mean power (W) and energy (kJ) for 100 simulated seconds',
                  ('配置', '計算中のW', '計算中のkJ', '200 W分を引いたkJ', 'NEST開始からのkJ') if ja else
                  ('Layout', 'Simulation W', 'Simulation kJ', 'kJ above 200 W', 'kJ from NEST start'), rows)
            + compare('開始と終了の時刻を電力計の記録に対して動かす' if ja else
                      'Shift both log boundaries relative to the meter readings', names(ja), variants, 1)
            + detail('時刻合わせでどれだけ変わるか' if ja else 'Sensitivity to clock alignment',
                     table('時刻を動かしたときの計算中の電力量' if ja else 'Simulation energy as the clock alignment changes',
                           ['補正' if ja else 'Shift', *names(ja)], [[k, *v] for k, v in variants], True)))

sections = [
    ('ten', '10秒の活動から準備時間の影響を見積もる', 'A setup budget from ten seconds of activity',
     '<p>Kurthらは、皮質の局所回路をシミュレーターNESTで動かしました。計算を分担するスレッドを隣り合うコアに割り当てる方法と、高速な一時記憶を別々に使えるよう分散させる方法を比べています。[[KURTH2022_SUBREAL]]</p>'
     '<p><strong>本サイトの再集計です。</strong> 著者の<a href="https://doi.org/10.5281/zenodo.5637375">2021年の図1用データ</a>で、計算機1台、モデル内の10秒を測った表を使いました。隣接配置の64条件、分散配置の128条件、計算の実行単位を二つのプロセスに分けた1条件です。掲載論文の表1の反復測定は<a href="power.html#branches">別に扱います</a>。[[KURTH2022_SUBREAL]]</p>'
     '<p>計算だけなら81条件で10秒を下回りました。分散配置で最初に下回るのは49スレッドです。接続を毎回作ると、193条件すべてで合計が10秒を超えます。</p>'
     + scale(True)
     + '<p>64スレッドに注目します。分散すると計算は5.60秒速くなりますが、接続作成は7.30秒長くなります。10秒分なら、二つを足して隣接配置が1.70秒速く終わります。計算時間が区間の長さに比例するなら、モデル内の約13.04秒で順位が入れ替わります。</p>'
     + detail('順位が替わる時間と、実時間に追いつく時間の違い',
              '<p>モデル内の秒数を <var>T</var> とします。隣接配置の所要時間は 7.08 ＋ 1.42 × <var>T</var>、分散配置は 14.38 ＋ 0.86 × <var>T</var> です。二つを等しくすると約13.04秒です。分散配置が準備を含めて実時間に追いつくには、後者が <var>T</var> 以下になる約102.71秒が必要です。</p><p>初期化や通信の準備は別に時間を使います。ここでは、接続を作る時間と計算する時間だけを選び、計算速度が変わらない場合を試しました。</p>'),
     '<p>Kurth and colleagues simulated a local cortical circuit with NEST. They compared assigning threads, the workers sharing the computation, to neighboring cores or spreading them to reduce competition for fast cache memory.[[KURTH2022_SUBREAL]]</p>'
     '<p><strong>Site reanalysis.</strong> We selected single-node tables for ten seconds of model time in the authors’ <a href="https://doi.org/10.5281/zenodo.5637375">2021 Figure 1 archive</a>. They cover 64 compact layouts, 128 spread layouts and one configuration with two processes. We treat the journal paper’s <a href="power.html#branches">repeated timings in Table 1 separately</a>.[[KURTH2022_SUBREAL]]</p>'
     '<p>Simulation alone took less than ten seconds in 81 configurations. The first spread layout below ten seconds used 49 threads. Adding connection building pushed all 193 above ten.</p>'
     + scale(False)
     + '<p>Look at 64 threads. Spreading them saves 5.60 seconds during simulation and adds 7.30 seconds to connection building. For ten seconds of activity the compact layout finishes 1.70 seconds earlier. If simulation time scales with duration, the ordering reverses at about 13.04 seconds of model time.</p>'
     + detail('Overtaking the other layout and catching up with real time',
              '<p>For <var>T</var> simulated seconds, the compact layout takes 7.08 + 1.42 × <var>T</var> seconds and the spread layout takes 14.38 + 0.86 × <var>T</var>. They meet at about 13.04 seconds. To catch up with real time, the second expression must be at most <var>T</var>. This takes about 102.71 model seconds.</p><p>Initialization and communication setup add other costs. This projection includes only building connections and simulation, assuming constant throughput.</p>')),
    ('long', '100秒の記録で見積もりを確かめる', 'Checking the projection against 100-second runs',
     '<p>同じ配布資料の電力測定には、モデル内の100秒を動かした別の記録が3本あります。ここでは記録に残った秒数を使います。[[KURTH2022_SUBREAL]]</p>'
     + timeline(True) + totals(True)
     + '<p>64スレッドの分散配置で、短い記録から計算した合計は100.38秒です。実測の合計は104.07秒でした。接続を先に作っておけば、計算が終わった時点で100秒まで10.33秒残ります。接続から始めると4.07秒超えます。</p>'
     '<p>128スレッドで2プロセスに分けた場合、接続と計算の合計は79.72秒です。初期化なども含むNEST開始から終了までは79.76秒でした。この差から、測定を始める場所を記録する理由が分かります。</p>'
     '<p>各配置につき1本の実行例です。使用したプログラムの記録や乱数の初期値にも違いがあります。配置だけの効果を調べる次の試験では、実行する版と回路をそろえて繰り返します。</p>',
     '<p>Three separate meter logs in the same archive cover 100 seconds of model time. Here we use the recorded durations.[[KURTH2022_SUBREAL]]</p>'
     + timeline(False) + totals(False)
     + '<p>For 64 spread threads the shorter run predicts 100.38 seconds in total. The logged sum was 104.07. With connections prepared in advance, 10.33 seconds remain at completion. With connections built on demand, the run goes 4.07 seconds over.</p>'
     '<p>For 128 threads in two processes, building connections plus simulation took 79.72 seconds. The interval from NEST start to end, including initialization, was 79.76 seconds. This is why we specify where the clock starts.</p>'
     '<p>Each layout contributes one run. Program paths and random seeds also vary across logs. A study targeting placement alone should repeat the comparison with a fixed build and circuit.</p>'),
    ('meter', '消費電力が高い配置が使う電力量', 'When higher power leads to less energy',
     '<p>時刻ごとの電力を二つの給電系統で足します。次の測定までの秒数を掛けて足し合わせると、電力量になります。三つの記録で計2,506時点です。原著図1cの作図処理に合わせ、計算の開始と終了を電力計の時刻上で1秒後ろへずらしました。[[KURTH2022_SUBREAL]]</p>'
     + consumption(True)
     + '<p>64スレッドを分散すると、平均消費電力は約136 W増えます。それでも計算が早く終わり、計算中の電力量は約14.87 kJ減ります。待機分を一律200 Wと仮定して引くと、差は約1.88 kJです。計算中ずっと必要な電力を含めるほど、時間短縮の影響が大きく見えます。</p>'
     + detail('区間の端と時計のずれを分ける',
              '<p>表は開始・終了時刻で測定区間を切り、区間の左端の電力を使いました。著者の作図コードと同じ標本の選び方で累積値を引くと、計算分は表の順に64.34、49.51、37.17 kJになります。補正を0秒と2秒に動かしても、3条件の順序は同じです。</p>'),
     '<p>Sum the two power feeds at each reading. Multiply by the time to the next reading and sum over time to obtain energy. There are 2,506 timestamps across the three traces. We shifted both simulation boundaries one second later on the meter clock, following the authors’ Figure 1c code.[[KURTH2022_SUBREAL]]</p>'
     + consumption(False)
     + '<p>Spreading 64 threads raises mean power by about 136 W. Earlier completion still saves about 14.87 kJ during simulation. Subtracting a hypothetical constant 200 W idle load reduces the difference to about 1.88 kJ. The more baseline power we include, the larger the benefit of a shorter run.</p>'
     + detail('Endpoint conventions and clock offsets',
              '<p>The table clips intervals at exact log times and holds power at the reading on the left. Differencing cumulative sums at the sample indices used by the plotting code gives 64.34, 49.51 and 37.17 kJ in table order. Moving the clock shift to zero or two seconds preserves the ranking.</p>')),
    ('restart', '復元した脳を身体につなぐ前に測る時間', 'Timing a recovered model before connecting it to a body',
     '<p><strong>本サイトの提案です。</strong> 接続を毎回作る場合と、一度作った状態を読み戻す場合を比べます。保存に使った時間、読み出す時間、最初の正しい反応までの時間を別々に測ります。前もって用意できる接続と、直前の活動で変わる値を分けられます。</p>'
     '<p>一連の計算に余裕があっても、体を動かす瞬間には別の締切があります。<a href="power.html#deadline">発火が集中した時刻</a>に絞って、最も遅い応答や入力の欠落を確認します。遅れる場所が分かれば、通信の分け方と保存状態の読み方のどちらを先に変えるか選べます。</p>'
     + run_links('ja', 'runtime', ('R09', 'R10')),
     '<p><strong>Site proposal.</strong> Compare rebuilding connections with restoring a previously built state. Time saving, loading and the first correct response separately. This distinguishes connections we can prepare early from values that depend on the most recent activity.</p>'
     '<p>Even with time to spare over a whole run, each movement has a deadline. Inspect the slowest responses and missed inputs at <a href="power.html#deadline">peaks in spiking</a>. Their timing can guide whether to change communication or the recovery of saved state first.</p>'
     + run_links('en', 'runtime', ('R09', 'R10'))),
]
