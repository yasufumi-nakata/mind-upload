"""Structure, reconstruction effort and response prediction. R01/R02/R04/R05."""
d = data('wiring')
title = ('配線図を重ねると、どの個体の回路になるか', 'Which animal does a merged wiring diagram describe?')
lead = (
    '線虫2個体の配線と、別の113個体から得た刺激応答を照合します。複数の脳を合わせて作った経路と、1個体を通っている経路を、細胞名から区別できます。',
    'Compare wiring from two worms with a response atlas from 113 others. Trace a route by cell name and check whether all of its connections occur in a single animal.')
takeaways = [
    ('<a href="#relay">配線図を重ねると434組に経路が現れます。</a>元の2個体で経路を一つずつ調べる方法と比べます。',
     '<a href="#relay">Merging adds paths for 434 pairs.</a> Check the individual maps before attributing a route to an animal.'),
    ('<a href="#threshold">小さな接続を省くと、何が変わるか</a>。配線の一致度と応答を拾える範囲を比べます。',
     '<a href="#threshold">Change the minimum contact count.</a> Compare agreement between maps with coverage of detected responses.'),
    ('<a href="#prediction">次は中継細胞を選びます。</a>同じ応答を予測する二つの回路を、介入で見分ける実験案です。',
     '<a href="#prediction">Choose a relay to test.</a> Design an intervention to distinguish two circuits with the same predicted response.'),
]
W = '[[WITVLIET2021_DEVELOPMENT]]'
R = '[[ISSUE283_RANDI2023]]'
C = '[[CREAMER2025_PROPAGATION]]'
X = '[[XU2013_ANNOTATION]]'
PUMP = 'https://github.com/leiferlab/pumpprobe/blob/1dbc5e0a2b609d54bc9b1c90c73d4e3bf183d3c7/scripts/fconnectivity/'
ATLAS = 'https://github.com/francescorandi/wormneuroatlas/blob/b2e13d88b670efcb3438aeacba2ad4bd6c383933/wormneuroatlas/data/funatlas.h5'
WIT = 'https://github.com/dwitvliet/nature2021/tree/0646af9d25896ae660f97d462eab2d67282f5625/tables'


def relay(ja):
    e = d['example']
    lines = []
    for name, a, b in [('D7', 1, 0), ('D8', 0, 1), ('合成' if ja else 'Merged', 1, 1)]:
        def leg(exists, via):
            text = (via + ' →') if exists else ('記載なし' if ja else 'absent')
            return f'<span class="{"edge" if exists else "absent"}">{text}</span>'
        lines.append(f'<div class="ex-path"><strong>{name}</strong><b>{e["source"]}</b>{leg(a, "D7")}'
                     f'<b>{e["relay"]}</b>{leg(b, "D8")}<b>{e["target"]}</b></div>')
    caption = ('各矢印は記録された化学シナプス1件を示します。下段の2本は別々の個体に由来します。本サイトが公開表から作図しました。'
               if ja else 'Each arrow stands for one recorded chemical contact. The two arrows in the last row come from different animals. Diagram by this site from public tables.')
    return f'<figure class="ex-figure">{"".join(lines)}<figcaption>{caption}{W}</figcaption></figure>'


def paths(ja):
    names = [('直接の接続が少なくとも片方にある', 'Direct edge in either map'),
             ('両方で同じ細胞を中継できる', 'A shared relay in both'),
             ('両方で中継できるが相手が違う', 'Both, with disjoint relay sets'),
             ('片方だけで中継できる', 'Relay in one map only'),
             ('重ねたときだけ中継できる', 'Relay only after merging'),
             ('重ねても2段を超えるか、届かない', 'Longer than two steps or unreachable')]
    groups = ('direct', 'same_relay', 'different_relays', 'one_map', 'mixed_only', 'beyond_two')
    rows = []
    for label, key in zip(names, groups):
        g = d['paths'][key]
        rows.append((label[0 if ja else 1], f'{g["pairs"]:,}', f'{g["detected"]:,}'))
    return table('直接の接続を先に数えた14,547組の内訳' if ja else '14,547 pairs classified with direct connections first',
                 ('経路の条件', '組数', '応答を検出') if ja else ('Route', 'Pairs', 'Detected'), rows, True)


def fraction(n, total):
    return f'{n:,} / {total:,} ({100*n/total:.1f}%)'


def filtering(ja):
    rows = []
    for rec in d['thresholds']:
        both, union = rec['both']['pairs'], rec['either']['pairs']
        rows.append((str(rec['minimum']), fraction(both, union),
                     fraction(rec['either']['detected'], d['all']['detected'])))
    keys = (('2個体の接続の一致度', '検出した応答のうち直接の接続が残る割合') if ja else
            ('Overlap of the two maps', 'Detected pairs retaining a direct edge'))
    return (compare('接続を残す最小件数' if ja else 'Minimum contacts per edge', keys, [(k, [x, y]) for k, x, y in rows]) +
            detail('1〜12件の全条件を比較する' if ja else 'Compare all twelve thresholds',
                   table('各個体で別々に閾値を適用します' if ja else 'Apply each threshold to the maps separately',
                         ['最小件数' if ja else 'Minimum', *keys], rows, True)))


def sensitivity(ja):
    def pair(row):
        return f'{row["detected"]} / {row["pairs"]:,} ({100*row["detected"]/row["pairs"]:.2f}%)'
    cols = ['both', 'one', 'neither']
    rows = [[k] + [pair(v[c]) for c in cols] for k, v in d['minimum_observations'].items()]
    return table('著者が数えた観測の回数で絞った場合の検出数と分母' if ja else 'Detections and denominators by minimum atlas observation count',
                 ('最低観測回数', '両方にある', '片方にある', '両方で0件') if ja else
                 ('Min. observations', 'Both', 'One only', 'Neither'), rows)


def sites(ja):
    rows = []
    for r in d['matrices']:
        rows.append(('D' + r['dataset'][-1], f'{r["rows"]:,}', f'{r["site_ids"]:,}',
                     f'{r["sum_squares"]:,}', f'{r["sum_squares"]/r["rows"]:.3f}'))
    return table('全接続先を含む注釈のまとまりと欠落行数の分散比' if ja else 'Annotation groups for all targets and variance ratio for missing rows',
                 ('地図', '行数 N', '部位ID数', 'Σ m²', '分散比') if ja else
                 ('Map', 'Rows N', 'Site IDs', 'Σ m²', 'Ratio'), rows, True)


sections = [
    ('pairing', '2個体の配線と別集団の応答をどう比べるか', 'How the wiring and response samples overlap',
     '<p><strong>特定の個体を復元したいとき、標準的な配線図のどこに個体名を残す必要があるでしょうか。</strong>まず配線を1本ずつ比べ、次に2本をつないだときに答えが変わるかを調べます。</p>'
     '<p>Witvlietらは発達段階の異なる線虫8個体の配線を調べました。このうち若い成体の雌雄同体2個体をD7、D8と呼びます。透過型と走査型の電子顕微鏡を使い、D7では像のコントラストも低くなっています。両者の違いには測定条件も含まれます。' + W + '</p>'
     '<p>Randiらは別の113個体で細胞を一つずつ光で刺激し、応答をカルシウムイメージングで記録しました。原著は23,433組を調べ、1,310組で応答を検出しました。応答には間接経路、電気的な接続やシナプス外の伝達も寄与し得ます。' + R + '</p>'
     '<p><strong>本サイトの再解析</strong>では、刺激する細胞と受け手の名前がすべての資料で一致する136細胞を使います。方向を区別し、自己刺激と図2aの振幅が空欄の組を除くと14,547組です。著者の多重比較補正後の値が <i>q</i> &lt; 0.05 の820組を「検出」と呼びます。</p>'
     '<p>ここで調べるのは、別集団の応答を説明する候補を、成体2個体の化学シナプスからどう選ぶかです。各個体での予測は<a href="repeats.html">後の試行を伏せた検査</a>で扱います。</p>',
     '<p><strong>Where does a reference wiring map need to retain the identity of each animal?</strong> First compare single connections. Then ask what changes when two connections form a route.</p>'
     '<p>Witvliet and colleagues mapped eight worms at different developmental stages. We use two young adult hermaphrodites, D7 and D8. They were imaged by transmission and scanning electron microscopy respectively, with lower contrast in D7. Measurement conditions contribute to possible differences.' + W + '</p>'
     '<p>Randi and colleagues stimulated single cells with light and recorded responses by calcium imaging in 113 other worms. They reported 1,310 detections among 23,433 pairs. Indirect paths, electrical contacts and extrasynaptic transmission can contribute to a response.' + R + '</p>'
     '<p><strong>Our reanalysis</strong> uses 136 cells whose names match across all sources for the stimulated cell and its receiver. Keeping directions separate, removing self-pairs and requiring a numeric amplitude in Figure 2a leaves 14,547 pairs. We call the 820 pairs with the authors’ multiplicity-adjusted <i>q</i> &lt; 0.05 detections.</p>'
     '<p>The question is how to select candidate explanations for responses in another population using chemical contacts in two adults. See the <a href="repeats.html">held-out trial test</a> for prediction within recordings.</p>'),
    ('relay', 'R04　同じ個体の中で経路をたどる', 'R04　Trace a route within one animal',
     '<p>例えば、RMDRという細胞を刺激すると、別集団の表ではAVARに応答があります。観測は12回で、<i>q</i> は約0.0051です。間にRIMRを置くと、どの個体で経路をたどれるでしょうか。</p>'
     + relay(True) +
     '<p>D7で見えるのは最初の接続、D8で見えるのは次の接続です。両端を直接結ぶ接続は0件です。ほかの中継候補を含む180細胞を調べても、各地図で2段以内に届く経路は0本です。</p>'
     '<p><strong>このように重ねたときだけ2段で届くのは434組です。</strong>うち19組では別集団の応答も検出されます。応答と合う合成経路を一つ見つけても、どの個体を通ったかは改めて確かめる必要があります。</p>'
     + paths(True) +
     detail('経路を数える順序がなぜ効くのか',
            '<p>二つの配線を0と1の行列 A、B で表します。∨ はどちらかにある接続を残し、積は前後の接続がつながるかを調べます。行は受け手、列は送り手です。</p>'
            '<p>個体ごとにたどると A² ∨ B² です。先に重ねると (A ∨ B)² となり、AB と BA が加わります。例えば BA は最初の接続だけを A から取ります。434組はこの追加項だけで届き、直接の接続もない組です。数えた単位は両端の組です。一つの組に中継候補が複数あっても1組と数えます。</p>'),
     '<p>Consider stimulation of RMDR and the response of AVAR in the separate atlas. There are 12 recorded observations and <i>q</i> is about 0.0051. If RIMR is the relay, which worm contains the path?</p>'
     + relay(False) +
     '<p>D7 supplies the first edge and D8 the second. There is no direct edge. Searching all 180 possible relay cells yields zero paths within two steps in either map on its own.</p>'
     '<p><strong>Only the merged map puts 434 such pairs within two steps.</strong> Nineteen also show a response in the separate population. A match between a response and a merged path still leaves the individual route to be tested.</p>'
     + paths(False) +
     detail('Why the order of operations matters',
            '<p>Write the maps as binary matrices A and B. The union ∨ retains an edge from either map. A Boolean product checks whether successive edges connect. Rows are receivers, columns are senders.</p>'
            '<p>Tracing within animals gives A² ∨ B². Merging first gives (A ∨ B)², adding AB and BA. For example, BA takes only the first edge from A. The 434 pairs require one of those extra terms and lack a direct edge. We count each endpoint pair once even when several relays qualify.</p>')),
    ('threshold', 'R01　弱い接続を省くと何が変わるか', 'R01　What changes when small edges are removed?',
     '<p>ここでは接続の大きさを、同じ向きの細胞対に付いた化学シナプスの件数で表します。件数を伝達の強さに換算する前に、二つの割合を調べます。</p>'
     '<ul><li><strong>一致度</strong>は、どちらかの地図に残る組のうち、両方に残る割合です。</li>'
     '<li><strong>応答を拾える範囲</strong>は、検出した820組のうち、少なくとも一方に直接の接続が残る割合です。</li></ul>'
     + filtering(True) +
     '<p>最小件数を1から5にすると、一致度は54.4%から70.5%へ上がります。一方、直接の接続が残る検出組は115組から25組へ減ります。さらに10件まで上げると一致度も58.8%に下がります。</p>'
     '<p><strong>機能に必要な解像度を決める実験案</strong>です。件数の少ない接続から省くモデルと、同数を無作為に省くモデルを用意します。評価用の刺激を伏せ、伝達の重みを学習用記録だけから推定します。応答の向きと時間経過が許容差を外れる場所から、画像の再確認を始めます。</p>'
     + detail('2個体で共通の接続ほど応答が見つかるか',
         '<p>1件以上を残したとき、両方にある組の検出率は8.52%、片方にある組は8.69%です。観測回数を変えると、比較できる組も変わります。</p>'
         + sensitivity(True) +
         '<p>合計2件にそろえると、各個体に1件ずつある組では10 / 113、片方に2件ある組では9 / 103です。全件で両端の候補を1細胞ずつ除くと、検出率の差（両方 − 片方）は −0.78〜+0.43ポイントになります。</p>'
         '<p>同じ細胞が複数の組に入ります。この範囲は特定の細胞への依存を調べた値です。個体間の信頼区間や、2群の同等性を示す値とは区別します。</p>'),
     '<p>Here edge size is the recorded chemical synapse count for an ordered pair. Before assigning physiological weights, compare two proportions.</p>'
     '<ul><li><strong>Overlap</strong> is the fraction of the union of retained pairs present in both maps.</li>'
     '<li><strong>Coverage</strong> is the fraction of 820 detected pairs retaining a direct edge in at least one map.</li></ul>'
     + filtering(False) +
     '<p>Raising the minimum from one to five increases overlap from 54.4% to 70.5%. Detected pairs with a direct edge fall from 115 to 25. At ten contacts, overlap also falls, to 58.8%.</p>'
     '<p><strong>A proposed resolution test.</strong> Compare a model that drops small edges first with one dropping as many at random. Withhold test stimuli and estimate transmission weights from training recordings alone. Recheck images first where response direction or time course leaves the chosen tolerance.</p>'
     + detail('Are shared edges more likely to have detectable responses?',
         '<p>At a minimum of one contact, detection rates are 8.52% for shared edges and 8.69% for edges in only one map. Requiring more observations changes the set of eligible pairs.</p>'
         + sensitivity(False) +
         '<p>At two contacts in total, the counts are 10 / 113 for one in each animal and 9 / 103 for two in one. Across the full sample, dropping one endpoint cell at a time gives a difference (both minus one) from −0.78 to +0.43 percentage points.</p>'
         '<p>Pairs share cells. This is a sensitivity check for influential cells. Estimating uncertainty across animals and testing equivalence are separate questions.</p>')),
    ('proofreading', 'R02　校正時間と見落としを何件ずつ測るか', 'R02　Choose a unit for proofreading time and missed contacts',
     '<p>一つのシナプス部位から複数の細胞に信号が渡ると、表では接続先ごとに行が増えます。部位を丸ごと見落とすと、その行が一度に消えます。ここでは筋肉なども含めて注釈の作業量を調べます。</p>'
     '<p>Xuらは雄の線虫の後部で、119件の化学シナプスを二人が別々に判定した結果を比べました。連続切片上の大きさと相手がともに一致したのは41%でした。大きさが違うものが25%、相手が違うものが20%、一人だけが記録したものが14%です。観察者間で判断が分かれる箇所を分類した結果です。' + X + '</p>'
     '<p><strong>本サイトの計算例</strong>では、別の資料であるD7とD8の表で同じ部位IDをまとめました。各部位の行数を <i>m</i> とします。同じ確率で見落とすと仮定しても、部位単位で失うと、行ごとに独立に失う場合の約2.3〜2.4倍の分散になります。' + W + '</p>'
     + sites(True) +
     detail('仮定から分散比を導く',
            '<p>独立に確率 <i>p</i> で各部位が欠落すると、失う行数の期待値は <i>Np</i>、分散は <i>p</i>(1 − <i>p</i>) Σ <i>m</i>² です。行ごとに独立なら分散は <i>Np</i>(1 − <i>p</i>) です。0 &lt; <i>p</i> &lt; 1 のとき、比は Σ <i>m</i>² / <i>N</i> です。</p>'
            '<p>同じ部位で同じ相手が繰り返し現れる行も、著者の接続数行列に合わせて数えています。相手を重複なく数えるとD7は7,396件、D8は7,884件で、分散比は2.29と2.37です。ここでの仮定は見落としのまとまり方です。Xuらの不一致率を <i>p</i> に代入する手順は取りません。</p>') +
     '<h3>1時間の校正でどれだけ機能を取り戻せるか</h3>'
     '<p>同じ広さの画像を切片の境界と中央に分け、二人が独立に調べます。最初の部位を見つける時間を <i>a</i>、相手ごとの確認を <i>b</i>、1行ずつ調べる時間を <i>c</i> として記録します。</p>'
     '<p>部位から調べる方が速い条件は <i>a</i> + <i>mb</i> &lt; <i>mc</i> です。実際の費用には自動処理、待ち時間、再撮像、意見の調整を別に足します。校正前後で伏せた刺激の予測を比べ、1時間あたりの誤差の減少が大きい工程へ人手を回します。</p>',
     '<p>When one site has several recipients, the table expands into several rows. Missing that site removes the whole group. For annotation workload we include all targets, including muscles.</p>'
     '<p>Xu and colleagues compared two independent readings of 119 chemical synapses in the posterior of a male worm. Both size across serial sections and recipients matched for 41%. Size differed for 25%, a partner for 20%, and only one person recorded the event for 14%. These are categories of observer agreement.' + X + '</p>'
     '<p><strong>Our calculation</strong> groups the rows of a different source, D7 and D8, by site ID. Write <i>m</i> for the number of rows per site. At equal omission probability, losing whole sites gives about 2.3–2.4 times the variance of independent row losses.' + W + '</p>'
     + sites(False) +
     detail('Derive the variance ratio',
            '<p>If each site is lost independently with probability <i>p</i>, the expected row loss is <i>Np</i> with variance <i>p</i>(1 − <i>p</i>) Σ <i>m</i>². Independent row losses have variance <i>Np</i>(1 − <i>p</i>). For 0 &lt; <i>p</i> &lt; 1 the ratio is Σ <i>m</i>² / <i>N</i>.</p>'
            '<p>We count repeated recipients at the same site to match the published count matrix. Collapsing duplicate recipients leaves 7,396 entries in D7 and 7,884 in D8, with ratios of 2.29 and 2.37. The assumption concerns grouped loss. The disagreement rates in Xu et al. measure a different quantity from <i>p</i>.</p>') +
     '<h3>How much prediction error does an hour of review remove?</h3>'
     '<p>Have two readers independently check equal areas near section boundaries and in the interior. Record time <i>a</i> to locate a site, <i>b</i> per recipient and <i>c</i> per row under separate review.</p>'
     '<p>Reviewing by site is faster when <i>a</i> + <i>mb</i> &lt; <i>mc</i>. Account separately for automation, queues, reimaging and adjudication. Compare predictions of withheld stimuli before and after each correction. Prioritize steps that remove the most error per hour.</p>'),
    ('prediction', 'R05　同じ応答を予測する回路を見分ける', 'R05　Distinguish circuits that predict the same response',
     '<p>Randiらの図3では、接続数などから重みを与えたモデルと、測定した応答の大きさの一致は弱いものでした。一方、Creamerらのプレプリント第3版では、解剖学的な接続を制約に使い、重みを記録から学習しています。両研究は刺激応答データを共有します。' + R + C + '</p>'
     '<p>Creamerらは80個体で学習し、30個体で評価しました。刺激後30秒の平均応答曲線の積分値で、予測と測定の相関は約0.15です。学習群と評価群の測定値どうしでは約0.16でした。論文の相対相関0.92は、この比較で規格化した値です。個体の機能を何割再現したかとは単位が違います。</p>'
     '<p>すべての細胞対に重みを許すと、全体の成績は同程度でした。シナプス外伝達が候補の56組では、モデルの自由度を増やした方が相関が高くなりました。平均で得た結論を、次に調べたい細胞対で確かめる理由です。' + C + '</p>'
     '<h3>中継細胞への介入で予測が分かれる条件</h3>'
     '<p><strong>本サイトの推論です。</strong>入力と出力の間に二つの経路を仮定します。単純な線形近似では、直接の寄与を <i>d</i>、中継前後の利得を <i>a</i>、<i>b</i> とすると、総応答は <i>d</i> + <i>ab</i> です。直接だけで1になる回路と、中継だけで1になる回路は、通常の刺激で同じ値を返します。</p>'
     '<p>中継だけを抑えられる条件では、前者は1、後者は0を予測します。実験では元の細胞への刺激量と応答、周囲への影響を同時に確認します。残りの回路の変化が大きければ、時間経過や複数の介入を使うモデルへ進みます。</p>'
     '<p>同じ個体で活動を記録してから配線と対応付け、個体別モデル、合成地図モデル、個体名を入れ替えたモデルを比べます。接続数、調整回数、測定量をそろえます。伏せた介入で個体別の優位が続くなら、次は中継を特定するために必要な最小の測定を調べます。</p>',
     '<p>In Randi et al., Figure 3, weights assigned from features such as contact counts agreed weakly with measured response amplitude. Version 3 of the Creamer preprint instead uses anatomical connections as constraints and learns weights from recordings. The two studies share response data.' + R + C + '</p>'
     '<p>Creamer and colleagues trained on 80 animals and tested on 30. For the area under the average response curve in the first 30 seconds, predicted and measured values correlated at about 0.15. Measurements in training and test groups correlated at about 0.16. The reported relative correlation of 0.92 normalizes by this comparison. Its units differ from a fraction of individual function reproduced.</p>'
     '<p>Allowing weights between every pair gave similar performance overall. For 56 candidate extrasynaptic pairs, the more flexible model gave higher correlation. This motivates checking the particular cells of interest as well as the global average.' + C + '</p>'
     '<h3>When an intervention on a relay separates two predictions</h3>'
     '<p><strong>Our inference.</strong> Suppose a linear approximation has direct contribution <i>d</i> and gains <i>a</i> and <i>b</i> across a relay. The total is <i>d</i> + <i>ab</i>. A direct-only circuit giving one and a relay-only circuit giving one agree under ordinary stimulation.</p>'
     '<p>Under selective suppression of the relay, the first predicts one and the second zero. Monitor input dose, the stimulated cell’s response and effects on its neighbors. If the remaining network changes substantially, model time courses or several interventions.</p>'
     '<p>Record activity and then match the wiring in the same animal. Compare individual, merged and identity-swapped maps at matched edge, tuning and data budgets. If the individual advantage persists under held-out interventions, search for the smallest measurement set that identifies the relay.</p>'),
    ('opacity', '図の濃さから検定値を確かめる', 'Audit the test values behind the plotted opacity',
     '<p><strong>集計の訂正です。</strong><a href="/ja/projects/unsolved/#evidence-example">研究課題の例</a>で以前示した822組は、図2aの表で濃さが0.95を超える組です。著者の<a href="' + PUMP + 'figures/paper/fig2_commands.txt#L1">描画条件</a>と<a href="' + PUMP + 'funatlas_plot_intensity_map.py#L147-L153">変換式</a>を確認しました。1 − <i>q</i> の0.5から1を表示幅に合わせるので、濃さは 1 − 2<i>q</i> を0〜1に収めた値です。' + R + '</p>'
     '<p><i>q</i> &lt; 0.05 には、濃さが<strong>0.90を超える</strong>組が対応します。図の168細胞で、自己応答を除き振幅が数値の22,353組のうち<strong>1,124組</strong>です。空欄の5,703組に含まれる1組は、振幅の比較から外しています。</p>'
     + detail('名前と行列の対応、二つの検定を確認する',
              '<p>図の168細胞のうち、著者の<a href="' + ATLAS + '">公開行列</a>と名前がそのまま一致するのは165細胞です。振幅が数値の21,584組で、濃さは計算値と絶対差10⁻¹²以内で一致しました。該当する検出は1,089組です。</p>'
              '<p>残る3か所は、対応済みの細胞に対する行・列の濃さから一意に照合できます。AWCLとAWCOF、AWCRとAWCON、IL2V4とIL2VRです。図の数値を検算するための対応です。各個体の左右と機能の対応を決める際には別の情報が要るため、配線との照合には名前の一致だけを使います。</p>'
              '<p>配線と照合した14,547組では、差の検定と同等性の検定を分けました。後者の許容幅は著者が設定した対照の標準偏差の1.2倍です。ともに補正後の基準を0.05とすると、差だけ575組、同等性だけ7,934組、両方245組、どちらも基準外5,695組です。</p>'
              '<p>差を検出でき、かつ所定の幅に収まる小さな変化もあります。差の検定だけで伝達の有無を二分すると、この区別が消えます。</p>') +
     '<p>原著全体、図2aの数値、名前がそろう範囲、配線もそろう範囲の順に対象が変わります。どの集計も分母と一緒に読めます。</p>',
     '<p><strong>Correction.</strong> The previous count of 822 in the <a href="/projects/unsolved/#evidence-example">worked example</a> counts opacity above 0.95 in Figure 2a. The authors’ <a href="' + PUMP + 'figures/paper/fig2_commands.txt#L1">plot settings</a> and <a href="' + PUMP + 'funatlas_plot_intensity_map.py#L147-L153">transformation</a> rescale 1 − <i>q</i> from 0.5–1 to the display range. Opacity is therefore 1 − 2<i>q</i> with a lower bound of 0 and an upper bound of 1.' + R + '</p>'
     '<p>The criterion <i>q</i> &lt; 0.05 corresponds to opacity <strong>above 0.90</strong>. For the 168 cells in the figure, <strong>1,124 of 22,353</strong> numeric off-diagonal amplitudes qualify. We exclude one further detection among 5,703 blanks when comparing amplitudes.</p>'
     + detail('Check the matrix alignment and the two tests',
              '<p>Of 168 labels, 165 match the <a href="' + ATLAS + '">public matrices</a> literally. Across 21,584 numeric pairs, opacities agree within 10⁻¹² in absolute value. We count 1,089 detections here.</p>'
              '<p>Row and column profiles against matched cells uniquely align three more slots. They pair AWCL with AWCOF, AWCR with AWCON and IL2V4 with IL2VR. This checks figure values. Assigning side and functional identity in each animal needs additional evidence, so the anatomical comparison uses literal matches alone.</p>'
              '<p>For the 14,547 pairs with anatomy we separate the difference and equivalence tests. The authors set an equivalence margin of 1.2 control standard deviations. At an adjusted threshold of 0.05 for each, 575 pass only the difference test, 7,934 only equivalence, 245 both and 5,695 neither.</p>'
              '<p>A small change can be detectable and within a given tolerance. Classifying transmission by the difference test alone loses that distinction.</p>') +
     '<p>The study, the figure’s numeric entries, literal name matches and anatomically matched cells define successively different scopes. Keep the denominator with every count.</p>'),
    ('reproduce', '公開表から計算を再現する', 'Recompute the results from public tables',
     '<p><a href="' + WIT + '">配線の一覧と行列</a>から始めます。細胞名と向きを点検し、図の値と突き合わせてから経路を数えます。図の検算とサイト独自の比較を一つのスクリプトで繰り返せます。</p>'
     + run_links('ja', 'wiring', ('R01', 'R02', 'R04', 'R05')) +
     '<p>次は<a href="repeats.html">同じ刺激への応答を次の試行で予測する実験</a>です。</p>',
     '<p>Start from the <a href="' + WIT + '">connection list and matrices</a>. Check names and directions, reconcile the plotted values, then count routes. One script runs the figure checks and the new comparisons.</p>'
     + run_links('en', 'wiring', ('R01', 'R02', 'R04', 'R05')) +
     '<p>Continue to <a href="repeats.html">predict a later response to the same stimulus</a>.</p>'),
]
