"""Versioned neuron tables, anatomical aggregation and graph topology."""
d = data('flydata')
rows = d['by_threshold']
example = d['example']
source_url = 'https://zenodo.org/records/10676866'
model = 'https://github.com/philshiu/Drosophila_brain_model/tree/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960'
title = ('ハエの配線図を計算に移すとき、616細胞はどこへ行くか',
         'Where do 616 cells go between a fly wiring diagram and a model?')
lead = (
    '公開された細胞は139,255個。計算用の表には138,639個あります。送信元と受信先を一組ずつ照合すると、差が生じた場所と、回路をもっと大きく変える集計の順序が見えてきます。',
    'The release lists 139,255 cells and a model input lists 138,639. Matching every directed pair explains the gap and reveals a larger sensitivity to the order in which connections are counted.')
takeaways = [
    ('<a href="#match">1,509万組を照合しました。</a>細胞番号を手掛かりに、元の表と計算用の表を行き来できます。',
     '<a href="#match">Match 15 million directed pairs.</a> Use stable cell identifiers to move between two tables.'),
    ('<a href="#order">接点が3か所と2か所に分かれる例</a>で、領域をまたぐ接続の数え方を試せます。',
     '<a href="#order">Follow a split of three plus two contacts</a> across two brain regions.'),
    ('<a href="#paths">接続を残す基準を変えると</a>、信号が行き来できる範囲も変わります。',
     '<a href="#paths">Change the inclusion threshold</a> and track the cells that can still reach one another.'),
]


def counts(ja):
    return table('各方向で何か所の接点を求めるか' if ja else 'Minimum contacts in the same direction',
                 ('最低数', '細胞対ごとに合計して選択', '各領域で選んでから重複を除去', '後者で落ちる組') if ja else
                 ('Minimum', 'Sum by pair first', 'Filter regions first, then deduplicate', 'Pairs lost in the latter'),
                 [(x['minimum'], *[f'{x[k]:,}' for k in ('pairs', 'row_first_pairs', 'row_first_lost')])
                  for x in rows])


def reach(ja):
    metrics = ('残る方向付きの組', '残る接点', '互いに到達できる最大の集団') if ja else (
        'Directed pairs kept', 'Contacts retained', 'Largest mutually reachable group')
    facts = [('≥ ' + str(x['minimum']), [f'{x[k]:,} ({x[k]/total:.1%})'
                  for k, total in zip(('pairs', 'contacts', 'largest_strong'),
                                      (rows[0]['pairs'], rows[0]['contacts'], d['neurons']))]) for x in rows]
    return (compare('1方向で必要な接点の数を選ぶ' if ja else 'Choose contacts required in one direction',
                    metrics, facts, 2)
            + table('139,255細胞を固定した再集計' if ja else 'Recount with the same 139,255 cells',
                    ('最低数', '接点', '直接の往復がある組', '最大の強連結成分', '孤立した細胞') if ja else
                    ('Minimum', 'Contacts', 'Reciprocal pairs', 'Largest strongly connected component', 'Isolated cells'),
                    [(x['minimum'], *[f'{x[k]:,}' for k in ('contacts', 'reciprocal_pairs', 'largest_strong', 'isolates')])
                     for x in rows]))


sections = [
    ('match', '細胞表の差を説明する接続の照合', 'Match every connection to account for the cell count',
     '<p>1個体の脳から回路を作るとき、最初に確かめたいのはどの細胞がどの相手につながるかです。成虫のショウジョウバエの電子顕微鏡像から配線を再構成したFlyWireでは、更新の時点ごとに版番号が付いています。[[ADD196]][[LIN2024_NETWORK]]</p>'
     f'<p>本サイトでは<a href="{source_url}">版783の校正済み細胞と接続</a>を、Shiuらが<a href="{model}">計算用に追加公開した同じ版の表</a>と照合しました。論文のモデルで使った版630と分けて扱います。[[V4GV7JAJ]]</p>'
     '<ol><li>元の接続表の1行は、送信元、受信先、脳の領域の組です。領域をまたいで同じ方向の接点数を足します。逆向きは別に数えます。</li>'
     '<li>16,847,997行が15,091,983組になります。計算用の表と照らすと、<strong>全組で両端の細胞番号と接点数が一致</strong>しました。</li>'
     '<li>計算用の細胞表に入らない616個は、元の接続表でも入力と出力がともに0です。計算用の表に残る全細胞には、少なくとも一つの入出力があります。</li></ol>'
     '<p>ここでの0は公開された細胞同士の化学シナプスを数えた値です。感覚器からの入力などを別に加えるモデルでは、外部から信号を受け取る細胞の一覧も照合できます。</p>',
     '<p>Building a circuit for one individual starts by identifying which cells connect to which partners. FlyWire reconstructs the adult fruit fly brain from electron microscopy. Each snapshot has a version number.[[ADD196]][[LIN2024_NETWORK]]</p>'
     f'<p>We compared <a href="{source_url}">proofread cells and connections in version 783</a> with the <a href="{model}">additional input tables for that version</a> released by Shiu and colleagues. The model in their paper used version 630.[[V4GV7JAJ]]</p>'
     '<ol><li>Each connection row specifies a source, a target and a brain region. Sum contacts across regions, keeping opposite directions separate.</li>'
     '<li>The 16,847,997 rows give 15,091,983 directed pairs. <strong>Both cell identifiers and the contact count match for every pair</strong> in the model input.</li>'
     '<li>All 616 cells absent from the model table have zero incoming and outgoing connections in the source table. Every cell in the model table has at least one incoming or outgoing edge.</li></ol>'
     '<p>Zero refers to chemical synapses between listed cells. Models that add sensory or other external drive can check their lists of input cells separately.</p>'),
    ('order', '同じ細胞対の接点を領域間で足す理由', 'Why add contacts across brain regions first?',
     '<p>例えば接点が5か所以上あれば接続を採用するとします。次の1組では、右の視葉の二つの領域に接点が分かれています。</p>'
     f'<p><code>{example["pre"]}</code> から <code>{example["post"]}</code> へ、LO_Rに3か所、ME_Rに2か所あります。<strong>細胞対で足すと5か所</strong>です。各領域で先に5か所を求めると、両方とも候補から外れます。</p>'
     + counts(True)
     + '<p>5か所を基準にしたとき、失う216,146組は合計後の組数の8.0%です。領域固有の入力を調べるなら領域情報を保ちます。一方、細胞ごとに信号を合計するモデルでは、合計した値を使って選び、採用した組の内訳を残すと追試できます。</p>',
     '<p>Suppose a directed connection needs at least five contacts. One pair has contacts in two regions of the right optic lobe.</p>'
     f'<p>From <code>{example["pre"]}</code> to <code>{example["post"]}</code> we find three contacts in LO_R and two in ME_R. <strong>The pair has five contacts.</strong> Applying the cutoff to each region first discards both rows.</p>'
     + counts(False)
     + '<p>At five contacts the 216,146 lost pairs represent 8.0% of the pair-first count. Keep the regional split to study local inputs. For a model that integrates by cell, select by total weight and retain the breakdown for later checks.</p>'),
    ('paths', '接点の数と、信号が戻れる細胞の数', 'Contact count and the size of the recurrent network',
     '<p>配線の矢印をたどって互いに行き来できる細胞の集まりを、強連結成分と呼びます。途中で何個の細胞を通っても構いません。表の「直接の往復」は、AからBとBからAの両方に接続がある2細胞を1組と数えます。</p>'
     + reach(True)
     + '<p>接点が5か所以上の組だけを使っても、全細胞の86.0%が同じ強連結成分に入ります。一方で、残る方向付きの組は17.9%です。<strong>回り道があることと、特定の中継細胞を経由すること</strong>は別々に検証できます。信号の強さや遅れを入れると、同じ終点に着いても反応の時間が変わり得ます。</p>',
     '<p>In a strongly connected component every cell can reach every other cell along directed edges, possibly via many relays. A reciprocal pair counts A and B once when both direct edges A to B and B to A exist.</p>'
     + reach(False)
     + '<p>At five or more contacts, 86.0% of cells still belong to one strongly connected component while 17.9% of directed pairs remain. Test <strong>the availability of any detour and the use of a particular relay</strong> separately. With weights and delays, routes to the same endpoint can yield different response times.</p>'),
    ('versions', '版を固定してから中継細胞の予測を試す', 'Fix the release before testing predictions about a relay',
     '<p>Linらの主解析は版630で、127,978細胞、接点5か所以上の2,613,129組です。方法欄には版783で2,701,601組とも記されています。[[LIN2024_NETWORK]]</p>'
     '<p>今回の版783で同じ基準を使うと2,700,513組です。公開された領域別の表、計算用の表、<a href="redetection.html#units">Codexの旧検出法の表</a>で一致します。領域が未割当の行を除くと2,700,370組に減ります。方法欄との差1,088組を特定するには、当時の対象リストと集計処理を同じ細胞対で比較できます。</p>'
     '<p><strong>次の実験案です。</strong> 領域を合計したときだけ残る中継経路と、どちらでも残る経路を選びます。入力数と総接点数をそろえ、中継細胞を抑えたときの出力の変化を予測します。前者だけで差を説明できれば、複数の領域から届く入力をどこで合計するかをモデルに組み込めます。</p>'
     + run_links('ja', 'flydata', ('R01', 'R02', 'R05')),
     '<p>Lin and colleagues analysed version 630 with 127,978 cells and 2,613,129 directed pairs at five or more contacts. Their Methods also list 2,701,601 pairs for version 783.[[LIN2024_NETWORK]]</p>'
     '<p>We find 2,700,513 pairs at that cutoff in version 783. The regional table, model input and <a href="redetection.html#units">earlier detector in Codex</a> agree. Excluding rows without a region reduces the count to 2,700,370. Locating the 1,088-pair difference from the Methods would require comparing the historical inclusion lists and aggregation steps pair by pair.</p>'
     '<p><strong>Proposed experiment.</strong> Compare relay routes retained only after summing over regions with routes retained under both rules. Match incoming partner counts and total contacts, then predict the output change when a relay is suppressed. An effect specific to the first group could guide how the model integrates inputs across regions.</p>'
     + run_links('en', 'flydata', ('R01', 'R02', 'R05'))),
]
