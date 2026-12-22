"""Differentiate logical spike destinations from physical network costs."""
d = data('traffic')
title = ('一つの発火を何台に送れば、同じ回路を動かせるか',
         'How many destinations need a copy of each spike?')
lead = (
    'ハエの脳を8分割するとします。脳の領域を手掛かりに細胞をまとめると、発火を渡す先は無作為配置の平均約66万件から約31万件に減ります。一方、処理が集中するところには平均の1.55倍の仕事が残ります。',
    'Divide a fly circuit into eight parts. Grouping cells by brain region lowers the number of remote deliveries from about 658,000 under random assignment to 306,000. The busiest part still has 1.55 times the average work in this example.')
takeaways = [
    ('<a href="#unit">同じ発火を1回ずつ届ける</a>とき、受信側でまとめられる情報を数えます。',
     '<a href="#unit">Send a spike once</a> per destination and count how much work can stay at the receiver.'),
    ('<a href="#map">分割数と残す接続を替えて</a>、送信先の数と仕事の偏りを比べられます。',
     '<a href="#map">Change the number of parts and the contact cutoff</a> to compare deliveries and load.'),
    ('<a href="#trade">同じ細胞数を割り当てる場合と、処理量をそろえる場合</a>を比較します。',
     'Compare <a href="#trade">equal cell counts and balanced work estimates</a>.'),
]


def values(r):
    a, b = r['cells'], r['work']
    return (f'{a["random_same_sizes"]["recipients"]:,.0f}', f'{a["recipients"]:,}',
            f'{a["peak_over_mean"]:.4f}', f'{b["recipients"]:,}', f'{b["peak_over_mean"]:.4f}')


def grid(ja):
    metrics = ('無作為の平均', '細胞数で分割', '仕事の最大／平均', '仕事量で分割', '再分割後の最大／平均') if ja else (
        'Random mean', 'By cells', 'Peak / mean work', 'By workload', 'New peak / mean')
    choices = []
    tables = []
    for cut in (5, 1):
        rows = []
        for r in d['results']:
            if r['minimum'] != cut:
                continue
            k = r['groups']
            vals = values(r)
            label = f'{k}分割・接点{cut}か所以上' if ja else f'{k} parts · ≥{cut} contacts'
            choices.append((label, vals))
            rows.append((k, *vals))
        tables.append(table(f'接点が{cut}か所以上の組を残したときの送信先の延べ数と負荷の比' if ja else
                            f'Remote deliveries and work imbalance at ≥{cut} contacts',
                            ['分割数' if ja else 'Parts', *metrics], rows))
    return (compare('分割数と接点数の下限を選ぶ' if ja else 'Choose partitions and minimum contacts', metrics,
                    choices, 2) + tables[0] + detail('全接続を使う場合' if ja else 'With all connections', tables[1]))


sections = [
    ('unit', '受信側で分配すると減る通信', 'How local distribution reduces traffic',
     '<p>同じ細胞の発火を、別の計算機に置いた20細胞が受け取るとします。受け手と接続の強さをあらかじめそちらに置いておけば、送信元と発火時刻を1回知らせるだけで、相手側で20細胞に配れます。受け手が別々の3台に分かれれば、知らせる先は3か所になります。</p>'
     '<p>Fernandez-Musolesらは、発火する細胞ごとに信号を渡す必要がある計算先を数え、通信を減らす配置を調べました。図7では送信先を減らしても、処理全体にかかる時間の変化はわずかでした。図10では配置と通信手順を組み合わせることで、大きな皮質モデルの計算が速くなりました。[[FERNANDEZ2019_SPARSE]]</p>'
     '<p>以下は本サイトがハエの配線に適用した計算例です。<strong>発火ごとに、ほかのどれだけの区画へ通知するか</strong>を数えます。一区画を一つの計算単位とし、区画の中で完結する接続は通信0件です。複数の発火をまとめて送る場合のパケット数や実行秒数は、通信手順と装置ごとに測定します。</p>',
     '<p>Suppose 20 cells on another machine receive a spike from the same source. If the receiver holds the targets and their weights, one copy of the source identifier and spike time can serve all 20 cells. Targets spread over three remote machines need three deliveries.</p>'
     '<p>Fernandez-Musoles and colleagues counted destinations per source to guide placement. In Figure 7, fewer destinations alone made little difference to overall time. Figure 10 combines placement with a communication protocol to speed a large cortical model.[[FERNANDEZ2019_SPARSE]]</p>'
     '<p>Here we adapt that idea to a fly wiring diagram. Count <strong>distinct remote partitions per spike</strong>. Each partition is one processing unit. Connections within it need no remote delivery. Actual packet counts with batched spikes and elapsed times depend on the protocol and device.</p>'),
    ('map', '脳の領域を手掛かりに細胞を配置する', 'Place cells by brain region',
     '<p><a href="flydata.html#match">版783の表</a>で、出力に使う接点が最も多い領域を細胞ごとに選びます。Linらが脳内の位置を考慮した対照を作るときに用いた考え方です。ここでは接続先を固定し、計算機への配置を替えます。[[LIN2024_NETWORK]][[V4GV7JAJ]]</p>'
     '<p>全139,255細胞が一度ずつ発火すると仮定します。接点5か所以上、8分割、各区画の細胞数をそろえた例では、区画をまたぐ接続は1,451,605組です。これを送信元ごとに受信側でまとめると、306,449件の通知で足ります。</p>'
     + grid(True)
     + detail('配置の規則と無作為配置の計算',
              '<p>接点数の下限を適用する前に、領域を割り当てます。領域が分かる出力のある138,000細胞には出力、635細胞には入力を使います。残る620細胞を末尾に置きます。同数なら領域名のアルファベット順で選び、領域名、細胞番号の順に並べます。</p>'
              '<p>無作為配置の列は、各区画の細胞数をそのままに、全細胞を無作為に並べ替えたときの期待値です。送信元がその区画の外にある確率に、受け手の少なくとも1細胞が中に入る条件付き確率を掛けます。重複なく受け手を選ぶので、全員が外れる確率は1細胞選ぶごとに分母と分子を1ずつ減らして求めます。全送信元と区画について足し、整数に丸めました。</p>'),
     '<p>In the <a href="flydata.html#match">v783 tables</a>, assign each cell to the region where it has the most outgoing contacts. Lin and colleagues used a related assignment to construct a spatial control. Here we vary computing placement while holding the partners fixed.[[LIN2024_NETWORK]][[V4GV7JAJ]]</p>'
     '<p>Suppose each of 139,255 cells spikes once. With at least five contacts per edge and eight partitions of nearly equal cell count, 1,451,605 directed edges cross boundaries. Grouping by source and destination partition brings this to 306,449 deliveries.</p>'
     + grid(False)
     + detail('Placement rules and the random expectation',
              '<p>Assign regions before thresholding. Use outputs with a known region for 138,000 cells and inputs for 635 others. Place the remaining 620 last. Break ties alphabetically by region abbreviation and order by region, then cell ID.</p>'
              '<p>The random column gives the expected number of deliveries under uniform permutations with the same cell counts per partition. Multiply the probability of the source lying outside a partition by the conditional probability of at least one target inside it. Targets are distinct, so to calculate the probability of all missing, decrement numerator and denominator after each draw without replacement. Sum over sources and partitions, then round to the nearest integer.</p>')),
    ('trade', '通信と最も忙しい区画を同時に見る', 'Check both communication and the busiest partition',
     '<p>一区画の仕事量を、細胞ごとの更新1回と、届いた接続ごとの加算1回の合計と仮定します。仕事量で分ける場合は、この合計を横軸に細胞を並べ、等幅に区切って各細胞の中点を含む区画に配ります。</p>'
     '<p>8分割で接点5か所以上なら、仕事量をそろえると通知は11,678件増えますが、最も忙しい区画の仕事は550,051回から355,046回に減ります。代わりに、1区画の細胞数は最大17,407個から27,287個に増えます。各細胞が持つ状態のメモリも合わせて見積もる必要があります。</p>'
     '<p><strong>次の計測案です。</strong> <a href="replay.html">糖刺激を与えたときの記録</a>のように一部の細胞が集中して発火する場合には、短い時間ごとに届く加算の最大数を調べます。配置を替えても同じ出力が戻るかを先に確かめ、遅い区画の待ち時間を測れば、身体へ信号を返す締切で配置を選べます。</p>'
     + run_links('ja', 'traffic', ('R01', 'R09', 'R10')),
     '<p>Estimate local work as one update per cell plus one addition per incoming edge. For the work-based allocation, place cells in region order along a cumulative work axis. Cut the axis into equal lengths and assign each cell by its midpoint.</p>'
     '<p>At eight parts and five contacts, balancing this work adds 11,678 deliveries while reducing peak work from 550,051 to 355,046 operations. Peak cell count rises from 17,407 to 27,287. That also affects memory for local cell states.</p>'
     '<p><strong>Proposed measurement.</strong> When a small subset spikes intensely, as in the <a href="replay.html">sugar-input records</a>, measure peak arrivals in short intervals. Check output equality across placements and time the slowest partition. That can guide placement for a given sensorimotor deadline.</p>'
     + run_links('en', 'traffic', ('R01', 'R09', 'R10'))),
]
