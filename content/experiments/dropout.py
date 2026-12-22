"""Sensitivity of the conditional v630 model to a single missing connection."""
d = data('dropout')
top = d['single_edge'][0]
assert top['first'] == -258 and top['second'] == -270
title = ('接続を1組失ったとき、運動ニューロンの何が変わるか',
         'What changes in a motor neuron when one connection is lost?')
lead = (
    '糖に応答する運動ニューロンMN9に、229個の細胞が直接信号を送れる配線です。1組ずつ接続を外しても毎試行でMN9は発火します。発火時刻まで比べると、57組で違いが現れました。',
    'The fly model has 229 cells with a direct edge to motor neuron MN9. Remove any one of those edges and MN9 still fires on every sugar-input trial. Spike times reveal changes for 57 edges.')
takeaways = [
    ('<a href="#one">接点が最多の接続</a>と、失うと応答が最も変わる接続を比べます。',
     'Compare <a href="#one">the most contacts</a> with the largest response change.'),
    ('<a href="#counts">総発火数の差が1回だけでも</a>、試行ごとのずれは合計173回になる例があります。',
     '<a href="#counts">The total can change by one spike</a> while absolute trial differences add up to 173.'),
    ('<a href="#priority">どこを再撮影・再校正するか</a>を決める次の実験を考えます。',
     'Design a test to <a href="#priority">prioritise reimaging or proofreading</a>.'),
]


def rank(ja):
    return table('各接続を一つずつ外したときのMN9の変化。前半の変化が大きい順に5組を示します。' if ja else
                 'Five single-edge removals ranked by absolute change in the first half',
                 ('送信元の末尾6桁', '接点数と符号', '送信元の発火', '前半の増減', '後半の増減') if ja else
                 ('Source ID suffix', 'Signed contacts', 'Source spikes', 'First 15 change', 'Last 15 change'),
                 [[r['source'][-6:], f'{r["signed_contacts"]:+,}', f'{r["emitted"]:,}',
                   f'{r["first"]:+}', f'{r["second"]:+}'] for r in d['single_edge'][:5]])


def sweep(ja):
    rows, choices = [], []
    for r in d['threshold']:
        vals = [f'{r["spikes"]:,}', f'{r["absolute_count_difference"]:,}',
                f'{r["f1_10"]:.3f}', f'{r["f1_50"]:.3f}']
        choices.append((f'≥ {r["minimum"]}', vals))
        rows.append([r['minimum'], f'{r["edges"]:,}', *vals])
    metrics = ('MN9の発火', '試行別の差の絶対値の和', '時刻のF1（±1 ms）', '時刻のF1（±5 ms）') if ja else (
        'MN9 spikes', 'Sum of absolute count differences', 'F1 within 1 ms', 'F1 within 5 ms')
    return (compare('全脳で残す接点数の下限を選ぶ' if ja else 'Choose the minimum contacts across the brain',
                    metrics, choices, 1)
            + table('同じ30試行で、全接続を使った結果と比較' if ja else
                    'Against all edges on the same 30 trials',
                    ['最低数', '残る接続', *metrics] if ja else ['Minimum', 'Edges kept', *metrics], rows))


sections = [
    ('setup', '同じ発火を入力して、接続を1組ずつ外す', 'Hold the inputs fixed and remove one edge at a time',
     '<p>Shiuらの<a href="replay.html#readout">公開モデルの発火を再計算した結果</a>を基準にします。版630で、糖を感知する21細胞の記録を1秒ずつ30試行与えます。刺激は100 Hz条件です。ここから先は、本サイトが同じ入力で行った接続の欠損試験です。[[V4GV7JAJ]]</p>'
     '<p>MN9へ直接届く接続には5,591か所の接点があります。1組を外すたびに全回路を初期状態に戻し、選んだ送信元からMN9への接点だけをすべて外します。ほかの相手への出力や接点の強さは保ちます。</p>'
     '<ul><li>167個の送信元は、全30試行で発火が0回でした。この条件では取り除く信号が0件なので、結果は同じと分かります。</li>'
     '<li>発火した62個を一つずつ試すと、57個でMN9の発火列が少なくとも1試行変わり、49個で回数も変わりました。</li>'
     '<li>どの1組を外しても、MN9は30試行全てで少なくとも1回発火しました。</li></ul>',
     '<p>Use our <a href="replay.html#readout">replay of the Shiu model</a> as the reference. In version 630, 21 sugar-sensing cells supply the recorded inputs from 30 one-second trials at 100 Hz. The following deletion tests are new site calculations.[[V4GV7JAJ]]</p>'
     '<p>Direct inputs to MN9 comprise 5,591 contacts. Restart the whole circuit from the initial state for each deletion, omitting all contacts from the selected source to MN9. Keep every other target and all other strengths fixed.</p>'
     '<ul><li>167 sources were silent throughout the 30 trials. A deleted edge from a silent source carries no events that could initiate a divergence.</li>'
     '<li>Testing the 62 active sources one at a time changed the MN9 spike train in at least one trial for 57 sources. Counts also changed for 49 sources.</li>'
     '<li>For every single deletion, MN9 fired at least once on all 30 trials.</li></ul>'),
    ('one', '接点数の順位と、応答への影響の順位', 'Ranking by contacts and by response change',
     '<p>前半15試行の合計発火数が最も大きく変わった接続を選び、後半15試行の値を別に示します。正は興奮性、負は抑制性として計算した接続です。送信元の発火数は介入前の30試行の合計です。</p>'
     + rank(True)
     + f'<p>送信元 <code>{top["source"]}</code> の接点424か所を外すと、前半は1,005回から747回、後半は1,006回から736回に減りました。561か所ある組の変化より大きくなります。送信元がいつ何回発火するか、MN9が次の入力を受け付ける時刻はいつかが、接点の効果に関わります。</p>'
     '<p>この順位は同じ脳の同じ入力条件で得たものです。別の感覚入力では、ここで発火が0回だった細胞にも再び役割が生じ得ます。</p>',
     '<p>Rank by absolute change in total firing over the first 15 trials. Report the last 15 separately. Positive contact counts indicate an excitatory model sign and negative counts indicate inhibition. Source spikes are baseline totals over all 30 trials.</p>'
     + rank(False)
     + f'<p>Removing 424 contacts from <code>{top["source"]}</code> reduced the first half from 1,005 to 747 spikes and the second half from 1,006 to 736. Both effects exceeded those of removing the edge with 561 contacts. The effective drive depends on the timing and number of source spikes and on when MN9 can accept input again.</p>'
     '<p>This ranking describes one model under one input condition. Other sensory tasks could recruit cells that were silent here.</p>'),
    ('counts', '接点1か所の組を全脳で外すと、なぜ総数だけでは見分けにくいか',
     'Why totals can hide the loss of single-contact edges',
     '<p>次は全脳で、接点数が基準を下回る接続をまとめて外します。1か所の組を外すと、MN9は合計2,011回から2,012回に変わりました。その差は1回です。ところが<strong>30試行全てで回数が変わり、各試行の差を絶対値にして足すと173回</strong>です。</p>'
     + sweep(True)
     + '<p>時刻のF1は、同じ試行で許容時間内に対応する発火を1対1で選び、対応数の2倍を両列の発火数の和で割ります。早いものから対応を決め、全試行の件数を合算します。許容時間を広げると、偶然でも対応しやすくなります。<a href="restart.html#timing">試行をずらした対照</a>でその大きさを調べられます。</p>',
     '<p>Now remove every connection below a minimum contact count across the brain. Removing single-contact pairs changes the MN9 total from 2,011 spikes to 2,012. That is a net change of one. Yet <strong>all 30 trial counts changed, with absolute differences summing to 173 spikes</strong>.</p>'
     + sweep(False)
     + '<p>Timing F1 matches spikes one to one within the same trial and tolerance, taking the earliest possible matches first. Pool the match counts over trials, double the total and divide by the combined spike count. Wider tolerances also increase chance matches. Estimate their scale with <a href="restart.html#timing">a comparison across trials</a>.</p>'),
    ('priority', '画像を確かめる順序を機能から決める', 'Choose which image regions to revisit',
     '<p><strong>次の比較案です。</strong> 画像を再確認する人時をそろえ、接点が多い組から選ぶ方法と、調整用の入力で影響が大きい組から選ぶ方法を比べます。どちらも選定に使わなかった刺激で評価し、接点の判定が直った数、出力の回数と時刻の改善を記録します。</p>'
     '<p>少数の接続に効果が集中すれば、その周辺を優先できます。刺激を替えると順位が動くなら、複数の課題で選んだ候補を組み合わせます。<a href="transfer.html">同じ脳を二つの検出法で比べる計算</a>では、実際にどの接続が入れ替わるかも扱います。</p>'
     + run_links('ja', 'dropout', ('R01', 'R02', 'R05', 'R11')),
     '<p><strong>Proposed comparison.</strong> Match image review hours between two strategies. Rank by contact count or by effect under training inputs. On stimuli reserved from selection, count corrected contacts and improvements in both output counts and timing.</p>'
     '<p>If the effect concentrates on a few connections, focus review there. If rankings move across stimuli, combine candidates from multiple tasks. <a href="transfer.html">Comparing two detectors on one brain</a> introduces actual differences between reconstructions.</p>'
     + run_links('en', 'dropout', ('R01', 'R02', 'R05', 'R11'))),
]
