"""A measurement, a nucleus and a reconstructed object play different roles."""
d = data('pairing')
title = ('元の細胞の記録を学習用と評価用にどう分けるか',
         'How should recordings from one cell be split for testing?')
lead = ('マウス1匹の視覚野では、19,181件の活動記録と15,439個の細胞核を結べます。同じ細胞の再測定を手がかりに、何を予測する試験になるかを調べます。',
        'In one mouse visual cortex, 19,181 functional observations map to 15,439 nuclei. How do repeat measurements change the prediction being tested?')
takeaways = [
    ('<a href="#count">撮像ごとの内訳</a>から、論文の図と公開表の件数をつなげます。',
     '<a href="#count">Scan-level counts</a> connect a published figure to the archived table.'),
    ('学習用に80%を割り当てるとき、<a href="#split">同じ核が両側に入る確率</a>は分け方に応じて変わります。',
     'At 80% training probability, the <a href="#split">chance of sharing a nucleus with training</a> depends on how the split is made.'),
]
schema = 'https://tutorial.microns-explorer.org/annotation-tables.html#manual-coregistration'
versions = 'https://tutorial.microns-explorer.org/materialization-version.html#access-archived-data-versions'


def counts(ja):
    rows = [(f'{s["session"]} / {s["scan"]}', f'{s["printed"]:,}' if s['printed'] is not None else
             ('欄外' if ja else 'Not listed'), f'{s["nuclei"]:,}', f'{s["repeats"]:,}', f'{s["rows"]:,}')
            for s in d['scans']]
    rows.append(('合計' if ja else 'Sum', f'{d["printed"]:,}', f'{d["printed"] + d["additional"]:,}',
                 f'{d["repeated_in_scan"]:,}', f'{d["rows"]:,}'))
    return detail('16回の撮像と拡張データ図4aの14行を照合する' if ja else 'Compare 16 scans with the 14 rows of Extended Data Fig. 4a',
                  table('撮像内で最初の1件を核数、2件目以降を重複分とします。' if ja else
                        'Count each nucleus once per scan. Further observations in that scan are repeats.',
                        ('撮像日程 / 撮像番号', '図4a', '核数', '重複分', '記録数') if ja else
                        ('Session / scan', 'Fig. 4a', 'Nuclei', 'Repeats', 'Records'), rows, True))


def split(ja):
    names = ('観測1件', '撮像1回', 'セッション', '細胞核') if ja else ('One observation', 'One scan', 'One session', 'One nucleus')
    cols = ('50%', '80%', '90%')
    rows = []
    for name, item in zip(names, d['splits'].values()):
        rows.append((name, f'{item["nuclei_repeated"]:,}', *(f'{item["conditional"][c[:-1]]:.2%}' for c in cols)))
    return (compare('一緒に割り当てる単位' if ja else 'Assign each group together',
                    [f'学習用 {c} のとき' if ja else f'{c} training' for c in cols],
                    [(r[0], r[2:]) for r in rows])
            + table('評価に回った1件と同じ核が学習にも入る確率。列は学習用に割り当てる確率です。' if ja else
                    'Probability that a test observation shares its nucleus with training. Columns give training probability.',
                    (('単位', '複数の単位に現れる核数') if ja else ('Group', 'Nuclei in multiple groups')) + cols, rows))


sections = [
    ('count', '19,181件をどの細胞に結び付けるか', 'Which cells account for the 19,181 observations?',
     '<p>生きていたときの活動と、後から撮った細胞の構造を結ぶと、同じ個体の配線から応答を予測する試験ができます。MICrONSの研究チームは、マウスの視覚野を二光子顕微鏡で撮像しました。血管や周囲の細胞体の並びを手がかりに、蛍光の観測領域と電子顕微鏡画像の細胞を手作業で対応付けました。[[6TNZ57MZ]]</p>'
     f'<p>本サイトでは<a href="{schema}">手作業の対応表</a>の版1507を集計しました。セッションは複数の撮像をまとめた単位です。セッション、撮像番号、領域の番号の組で観測1件を指定します。対応先には細胞核の番号（<code>target_id</code>）を使いました。</p>'
     '<p>論文の拡張データ図4aに並ぶ14回の撮像で、撮像ごとに核を1回ずつ数えました。14行とも図と一致し、合計は18,361件です。公開表には別の2回に413件と3件があります。同じ撮像内で同じ核に付いた2件目以降も足せば、本文の総数に届きます。</p>'
     '<p><strong>18,361 ＋ 416 ＋ 404 ＝ 19,181件</strong>です。本文には14回とあります。ここでは図に載った14回と、取得表で識別できる16回を分けて数えました。2回を図に含める条件は著者に確認したい点です。</p>'
     + counts(True),
     '<p>Linking live activity to later structural images makes it possible to test predictions from the wiring of the same animal. The MICrONS team imaged mouse visual cortex with two-photon microscopy. They used blood vessels and neighbouring somata to match fluorescence regions to cells in electron micrographs by hand.[[6TNZ57MZ]]</p>'
     f'<p>We counted observations in version 1507 of the <a href="{schema}">manual table</a>. A session groups multiple scans. Session, scan number and functional unit identify an observation. The matched nucleus is indexed by <code>target_id</code>.</p>'
     '<p>Count each nucleus once per scan for the 14 scans listed in Extended Data Fig. 4a. All 14 counts match, summing to 18,361. Two additional scans in the archive contribute 413 and 3. Include further observations of the same nucleus in the same scan to reach the total in the paper.</p>'
     '<p><strong>18,361 + 416 + 404 = 19,181 observations.</strong> The text describes 14 scans. We distinguish the 14 listed from the 16 present in the archive. The reason for the difference in scan inclusion is a question for the authors.</p>'
     + counts(False)),
    ('split', '次の測定と初めて見る細胞を分けて予測する', 'Predict another measurement or predict a new cell',
     '<p>撮像をまたいで核をまとめると、1回だけ記録された核は12,181個、2回は2,816個、3回は401個、4回は40個、5回は1個でした。複数の記録がある3,258個のうち、2,980個は別の撮像にも現れます。</p>'
     '<p>ここからは本サイトの計算です。評価に使う観測と同じ核を、モデルが学習中にも見られる確率を求めます。観測を1件ずつ無作為に学習用へ80%の確率で配ると、評価に回った1件についてこの確率は<strong>30.36%</strong>です。撮像単位でも27.78%、セッション単位でも19.63%です。</p>'
     + split(True)
     + detail('確率を計算する例',
              '<p>全観測から一様に1件を選び、その1件が評価側に来たとします。同じ核を含む割り当て単位が計3つなら、残り2つが両方とも評価側に来る確率は0.2 × 0.2です。したがって学習側にも現れる確率は96%です。</p>'
              '<p>単位の数が k 個、評価側に入る確率が p なら、1 − p<sup>k−1</sup> を全観測で平均します。単位ごとに独立に配る想定です。あらかじめ件数を固定する分割では確率が変わります。この値は重なりの機会を表します。予測精度の増分は実際のモデルで別に測ります。</p>'),
     '<p>Counting a nucleus once across the entire archive gives 12,181 with one recording, 2,816 with two, 401 with three, 40 with four and one with five. Of the 3,258 repeatedly observed nuclei, 2,980 appear in multiple scans.</p>'
     '<p>We calculated the chance that training includes the nucleus of a test observation. Assign observations independently to training with probability 80%. Conditional on a randomly chosen observation being in the test set, the chance of overlap is <strong>30.36%</strong>. Grouping by scan gives 27.78% and grouping by session gives 19.63%.</p>'
     + split(False)
     + detail('Work through the probability',
              '<p>Pick an observation uniformly and condition on it being in test. If its nucleus occurs in three groups in total, both remaining groups go to test with probability 0.2 × 0.2. The chance of its nucleus appearing in training is therefore 96%.</p>'
              '<p>For k groups and test probability p, average 1 − p<sup>k−1</sup> over observations. We assign groups independently. Fixing the number of training cases changes the probability. This quantifies opportunity for overlap. Measuring a change in predictive performance requires a model evaluation.</p>')),
    ('versions', '配線の版を替えるときに保持する番号', 'Which identifier survives a wiring update?',
     f'<p><a href="{versions}">保存された版</a>1078、1412、1507で、手作業の表 <code>coregistration_manual_v4</code> を比較しました。観測と核の対応は全19,181件で同じです。一方、画像から再構成した物体の番号（<code>pt_root_id</code>）は、版1078から1507で3,577件、核で数えると2,828個で変わりました。番号の変化だけから形の変化量は決まりません。[[6TNZ57MZ]]</p>'
     '<p>版1507では別々の6個の核でこの番号がすべて0です。0を一つの細胞として扱うと、その6個の間に15組の見かけの対応が生じます。そこで核の番号と取得版を保存し、版ごとに対応する構造を引き直します。</p>',
     f'<p>We compared <code>coregistration_manual_v4</code> across <a href="{versions}">snapshots</a> 1078, 1412 and 1507. All 19,181 observation-to-nucleus links agree. The reconstructed object identifier (<code>pt_root_id</code>) changed for 3,577 observations representing 2,828 nuclei between 1078 and 1507. An ID change alone says little about the size of a shape change.[[6TNZ57MZ]]</p>'
     '<p>Six different nuclei have an object identifier of zero in 1507. Treating zero as one cell would introduce 15 apparent pairs among them. Retain the nucleus key and snapshot, then resolve the corresponding structure separately in each version.</p>'),
    ('test', '同じ個体で二つの試験を組む', 'Run two tests within one individual',
     '<p>同じ細胞の次の応答を当てる試験では、前の撮像を使う意味があります。別の撮像の刺激を伏せておき、その刺激への応答を予測する段階で刺激を提示します。一方、初めて見る細胞へ規則を移せるかを問うなら、同じ核の全記録をまとめて評価用に回します。個体をまたぐ予測にはさらに別の個体を丸ごと確保します。</p>'
     '<p>次は<a href="alignment.html#pairs">自動で細胞を対応付けるとき</a>です。同じ核に別々の番号が付いたら、番号で分けても重複が残ります。手作業の表を基準にその大きさを測れます。</p>'
     + run_links('ja', 'pairing', ('R04', 'R11', 'R12')),
     '<p>For another response from the same cell, earlier scans are informative. Reserve a stimulus from a separate scan and reveal it at prediction time. For transfer to a new cell, hold out every observation linked to that nucleus. Generalization across animals requires holding out whole individuals as well.</p>'
     '<p>Next try <a href="alignment.html#pairs">automatic matching</a>. If one nucleus receives several predicted IDs, grouping by predicted ID can leave overlap. The manual table lets us measure it.</p>'
     + run_links('en', 'pairing', ('R04', 'R11', 'R12'))),
]
