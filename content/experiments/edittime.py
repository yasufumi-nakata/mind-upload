"""Turn proofreading split-operation replays into matched latency comparisons."""
d = data('edittime')
stats = d['combined']
raw = 'https://github.com/seung-lab/FlyWirePaper/blob/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/pcg_vs_naive.csv'
title = ('配線図を直すとき、計算の待ち時間をどこまで縮められるか',
         'How long does a proofreading tool make the reviewer wait?')
lead = (
    '誤ってつながった枝を切り分ける計算を15,233件の記録で調べます。扱う範囲を狭めると、二つの処理にかかる時間の中央値が3.69秒から0.39秒になります。小さな断片では順序が逆転します。',
    'Compare two stages of 15,233 requests to split incorrectly joined branches. Restricting the computation to a local region cuts the median from 3.69 to 0.39 seconds. The ranking reverses for small fragments.')
takeaways = [
    ('<a href="#parts">人の時間と計算の時間</a>を別に記録する理由を確認できます。',
     'Separate <a href="#parts">human effort and machine time</a>.'),
    ('<a href="#size">画像の断片の大きさ</a>で、処理を切り替える候補が見つかります。',
     '<a href="#size">Fragment size</a> suggests when to switch algorithms.'),
    ('<a href="#wait">1秒で計算を終える</a>という条件で、同じ依頼を比べます。',
     'Match requests under a <a href="#wait">one-second computation budget</a>.'),
]


def stages(ja):
    labels = ('接続を読む', '切り分ける', '依頼ごとの合計') if ja else ('Read edges', 'Compute cut', 'Sum per request')
    return table('二つの処理の時間（秒）' if ja else 'Elapsed time in seconds for two processing stages',
                 ('処理', '全体の中央値', '局所の中央値', '全体の95%点', '局所の95%点') if ja else
                 ('Stage', 'Full median', 'Local median', 'Full 95th percentile', 'Local 95th percentile'),
                 [[label, *[f'{d[k][t][metric]:.3f}' for metric in ('median', 'p95') for t in ('full', 'local')]]
                  for label, k in zip(labels, ('read', 'cut', 'combined'))])


def sizes(ja):
    rows = []
    for r in d['by_size']:
        a, z = r['low'], r['high_excluded']
        label = f'{a:,}–{z-1:,}' if z else f'≥ {a:,}'
        rows.append([label, f'{r["count"]:,}', f'{r["full"]["median"]:.3f}', f'{r["local"]["median"]:.3f}',
                     f'{r["local_faster"]:,} ({r["local_faster"]/r["count"]:.1%})'])
    return table('断片全体のスーパーボクセル数別に集計' if ja else 'Grouped by supervoxels in the full component',
                 ('個数', '依頼数', '全体の中央値（秒）', '局所の中央値（秒）', '局所の方が速い件数') if ja else
                 ('Size', 'Requests', 'Full median (s)', 'Local median (s)', 'Local faster'), rows)


def within(ja):
    metrics = ('両方', '局所だけ', '全体だけ', '両方で超過') if ja else ('Both', 'Local only', 'Full only', 'Neither')
    rows = [[f'{row["seconds"]} s', *[f'{row[k]:,}' for k in ('both', 'local_only', 'full_only', 'neither')]]
            for row in d['within']]
    return (compare('計算に使える秒数を選ぶ' if ja else 'Choose the computing time available', metrics,
                    [(row[0], row[1:]) for row in rows], 2)
            + table('指定した秒数以内に終わる依頼の内訳' if ja else 'Which methods finish within budget?',
                    ['上限' if ja else 'Budget', *metrics], rows))


sections = [
    ('parts', '校正者の判断と計算機の二つの処理', 'A human decision and two computing stages',
     '<p>画像の小さな区画をまとめ、編集の最小単位としたものをスーパーボクセルと呼びます。別の細胞の枝が一体になっていると校正者が気づくと、分けたい場所の両側を指定します。計算機は単位間のつながりを読み、どこを切れば分かれるかを求めます。[[DORKENWALD2022_FLYWIRE]]</p>'
     f'<p>本サイトでは、FlyWireの試用期間の依頼を使った<a href="{raw}">図3g〜iの再実行記録</a>を読みました。つながった断片全体を扱う方法と、階層を使って必要な範囲だけを扱うChunkedGraphを、同じ依頼ごとに比べます。[[DORKENWALD2022_FLYWIRE]]</p>'
     + stages(True)
     + '<p>最後の行は依頼ごとに二つの秒数を足した後、中央値と95%点を計算しています。95%点はおよそ95%の依頼が収まる時間です。校正者が画像を調べている時間や、修正後の画像を画面に表示する時間は別に測ります。</p>',
     '<p>A supervoxel groups small image elements into a single unit for editing. When a reviewer sees two branches incorrectly joined, they mark opposite sides of a proposed split. The server reads edges between units and finds a cut that separates the selected parts.[[DORKENWALD2022_FLYWIRE]]</p>'
     f'<p>We used the <a href="{raw}">Figure 3g–i replay table</a> of requests from the FlyWire beta period. For each request, compare processing the full connected component with ChunkedGraph, which uses a hierarchy to restrict the affected area.[[DORKENWALD2022_FLYWIRE]]</p>'
     + stages(False)
     + '<p>The last row adds the two times per request before computing quantiles. About 95% of requests finish within the 95th percentile time. Time spent inspecting the image or rendering the result requires separate measurements.</p>'),
    ('size', '断片の大きさで変わる処理時間', 'How the size of a fragment changes the comparison',
     '<p>同じ依頼でどちらが速いかを比べると、局所処理が先に終わるのは13,270件です。断片の大きさが1桁変わるごとに分けると、一つの目安が得られます。</p>'
     + sizes(True)
     + '<p>1,000個未満では1,675件のうち1,427件で全体を処理する方が速く、10万個以上では全2,037件で局所処理が先に終わります。著者らは小さな断片では階層を扱う手間が効くと解釈しています。[[DORKENWALD2022_FLYWIRE]]</p>'
     + detail('倍率が集計方法で変わる理由',
              '<p>全依頼の合計時間を比べると、全体処理は局所処理の18.59倍かかりました。依頼ごとの時間の比を取ってから中央値を求めると7.55倍です。全体処理の最長記録は31,812秒です。この1件を両方から外すと、合計の比は15.25倍になります。総消費時間と、目の前の1件の典型的な変化には別の値を使えます。</p>'),
     '<p>In 13,270 head-to-head comparisons the local method finishes first. Grouping by orders of magnitude reveals a useful distinction.</p>'
     + sizes(False)
     + '<p>Below 1,000 units the full method wins on 1,427 of 1,675 requests. At or above 100,000 the local method wins on all 2,037. The authors attribute extra time on small fragments to the overhead of using the hierarchy.[[DORKENWALD2022_FLYWIRE]]</p>'
     + detail('Why the speed ratio depends on the summary',
              '<p>Summed over all requests, full processing takes 18.59 times as long as local processing. The median of the paired ratios is 7.55. Full processing peaks at 31,812 seconds. Omitting this one request on both sides gives a ratio of totals of 15.25. The two summaries answer questions about aggregate time and a typical individual request.</p>')),
    ('wait', '1秒以内に終わる依頼の入れ替わり', 'Which requests meet a one-second budget?',
     '<p>校正中の応答の目標を仮に1秒とします。局所処理にすると新たに8,694件が間に合い、36件が時間を超えます。0.1秒では逆転が起きます。</p>'
     + within(True)
     + '<p><strong>次の実験案です。</strong> 編集前に大きさを即座に読める場合に、1,000個を境に処理を切り替えます。別の依頼群で、選ぶ手間を含めた表示までの時間と、同じ枝が切り分けられたかを測ります。違う切り方が選ばれた場合は、校正者が再び直した回数と<a href="proofreading.html#cells">接点の一致度</a>を比べます。</p>'
     + run_links('ja', 'edittime', ('R02', 'R09')),
     '<p>Suppose we allow one second for these two processing stages. Switching to local processing brings 8,694 requests inside the budget and pushes 36 outside. At 0.1 seconds the balance reverses.</p>'
     + within(False)
     + '<p><strong>Proposed experiment.</strong> Where component size is readily available before editing, try switching methods at 1,000 units. On new requests, time the entire operation through display, including algorithm selection, and check whether the same branches separate. For divergent cuts, compare the number of subsequent corrections and <a href="proofreading.html#cells">agreement in synapse assignments</a>.</p>'
     + run_links('en', 'edittime', ('R02', 'R09'))),
]
