"""Use the contrast and sample identity, as well as the figure number, to locate a result."""
d = data('targets')
title = ('配線のどこに視覚応答の似方が表れるか', 'Where does visual similarity appear in the wiring?')
lead = ('同じ領域にある細胞、突起が近づく細胞、シナプスでつながる細胞を順に比べます。さらに、同じ送り手を持つ受け手同士の関係を調べます。',
        'Compare cells in the same area, cells whose branches come close and cells linked by synapses. Then compare the recipients of a common input with one another.')
takeaways = [
    ('<a href="#steps">高次視覚野から一次視覚野へ</a>の接続では、平均相関の差0.0359を二つの比較に分けられます。',
     '<a href="#steps">From higher visual areas to primary visual cortex</a>, two contrasts add up to a mean correlation gap of 0.0359.'),
    ('<a href="#ensemble">受け手同士の相関</a>は、複数の記録から一つの応答を補うときにも役立ちます。',
     '<a href="#ensemble">Correlations among recipients</a> also matter when pooling records to fill in a missing response.'),
    ('<a href="#strength">強い結合を11組中10組まで選べたら</a>、残りの1組にどれだけの重みが集中するかを調べます。',
     '<a href="#strength">If we identify ten of the eleven strongest connections</a>, how much weight could the missed one carry?'),
]
base = 'https://github.com/cajal/microns-funconn-2025/blob/bc9302a21443453b1f39819676f2388e91bd43a3/'
plot = base + 'figures/common_input.py#L25-L32'
code = base + 'funconnect/compute/common_inputs.py'
book = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC11981947.1/41586_2025_8840_MOESM3_ESM.xlsx'
order = ('V1->V1', 'V1->HVA', 'HVA->V1', 'HVA->HVA')
areas = {k.replace('->', ' → '): d['by_projection'][k] for k in order}


def contrasts(ja):
    return table('補足表2から計算したモデル応答の平均相関の差。丸める前の値で計算しました。' if ja else
                 'Differences in mean model response correlation from Supplementary Table 2, calculated before rounding.',
                 ('投射方向', '送り手の数', '近接 − 同じ領域', '接続 − 近接', '接続 − 同じ領域') if ja else
                 ('Projection', 'Senders', 'Near − area', 'Connected − near', 'Connected − area'),
                 [(k, x['n_pair'], *(f'{x[t]:.4f}' for t in ('proximity', 'contact', 'total')))
                  for k, x in areas.items()])


def tests(ja):
    return table('観測値とモデルによる期待値の比較。表21・22の全体効果に対応する行を使いました。' if ja else
                 'Observed versus expected values. Total-effect rows of Tables 21 and 22.',
                 ('投射方向', '送り手の数', '送り手と受け手のp値', '受け手同士のp値', '受け手同士の補正後p値') if ja else
                 ('Projection', 'Senders', 'Sender–recipient p', 'Recipient–recipient p', 'Adjusted recipient–recipient p'),
                 [(k, x['n_model'], *(f'{x[t]:.3g}' for t in ('pre_post_p', 'post_post_p', 'post_post_adjusted')))
                  for k, x in areas.items()])


def weight_panel(ja):
    rows = d['strength']['rows']
    assert d['strength']['caps'] == [1.0, 0.15, 0.1]
    assert d['strength']['pairs'] == 45 and d['strength']['top'] == 11
    assert d['strength']['share'] == 0.78
    metrics = (('群内で無作為に選ぶ平均', '順位と合計だけでの最小値', '1組15%までの最小値', '1組10%までの最小値')
               if ja else ('Mean under random selection within groups', 'Minimum from rank and total alone',
                           'Minimum with a 15% cap', 'Minimum with a 10% cap'))
    values = [(str(row['hits']), [f'{x:.1%}' for x in (row['mean'], *row['minimum'])]) for row in rows]
    return (compare('選んだ11組と上位11組の一致数' if ja else
                    'How many of the 11 selected pairs are in the true top 11?', metrics, values, 10)
            + table('選んだ11組が占める振幅の割合。本サイトの仮定に基づく計算です。' if ja else
                    'Share of summed amplitudes captured by the selected 11 pairs under the stated assumptions.',
                    ('一致数' if ja else 'Hits', *metrics), [[n, *v] for n, v in values]))


def derivation(ja):
    if ja:
        return detail('順位と合計から最小値を求める方法',
                      '<p>選んだ11組のうち、上位に入る数を h とします。上位11組の合計を78%、残る34組を22%と置きます。両群の中で無作為に選ぶと、期待値は 78 × h / 11 ＋ 22 × (11 − h) / 34 です。以下、数値の単位は合計に対する%です。</p>'
                      '<p>選んだ下位の組の合計を y とします。選ばずに残った下位の組は 23 ＋ h 組で、平均は (22 − y) / (23 ＋ h) です。選んだ上位 h 組はどれもこの平均以上です。したがって、選んだ全体の合計は h × (22 − y) / (23 ＋ h) ＋ y 以上です。y が0のとき、この下限は最も小さくなります。</p>'
                      '<p>さらに、1組の上限を c とすれば、上位の取りこぼしは最大でも (11 − h) × c です。二つの条件から得る最小値は <strong>22 × h / (23 ＋ h) と 78 − (11 − h) × c の大きい方</strong>です。上限を追加しない列では c を100とします。</p>'
                      '<p>45個の重みを大きい順に並べ、二つの群の合計を固定して線形計画法でも検算しました。同順位と重み0を許したときの最小値です。重みがすべて異なる正の値なら、この端に近づけます。78%は原著の丸めた値を固定した仮定です。</p>')
    return detail('Derive the minimum from ranks and group totals',
                  '<p>Let h of the 11 selections be true top pairs. Take the top 11 to account for 78% and the other 34 for 22%. Uniform draws within each group give an expected share of 78 × h / 11 + 22 × (11 − h) / 34, in percent of the total.</p>'
                  '<p>Let y be the share from selected lower pairs. The 23 + h unselected lower pairs average (22 − y) / (23 + h). Every selected top pair reaches at least that average. The selected share is therefore at least h × (22 − y) / (23 + h) + y, smallest at y = 0.</p>'
                  '<p>If each pair also has a cap c, missed top pairs carry at most (11 − h) × c. The minimum is <strong>the larger of 22 × h / (23 + h) and 78 − (11 − h) × c</strong>. Use c = 100 for the column with no further cap.</p>'
                  '<p>We also minimized over 45 ordered weights by linear programming with the two totals fixed. This minimum allows ties and zeros. Strictly ordered positive weights can approach it. The calculation holds the paper’s rounded 78% fixed.</p>')


sections = [
    ('steps', '突起が近づくとき、シナプスでつながるとき', 'When branches approach and when they connect',
     '<p>一つの細胞から信号が届く先を、映像への反応から絞れるでしょうか。Dingらは、マウスの視覚野で機能を調べた送り手148細胞と受け手4,811細胞を配線図に対応付けました。視覚応答の再現性とモデルの予測性能の両方で選ぶと、144細胞と3,920細胞が残ります。[[DING2025_WIRING]]</p>'
     '<p>一次視覚野をV1、高次視覚野のうち対象となる二つの領域を合わせてHVAと呼びます。図2では、各送り手と次の3群について、映像に対するモデル応答の相関を比べています。</p>'
     '<ul><li><strong>同じ領域</strong>。行き先の領域にあり、次の2群に入らない細胞です。</li><li><strong>近接</strong>。樹状突起が送り手の軸索から5 µm以内に近づき、直接のシナプスが観測されなかった細胞です。</li><li><strong>接続</strong>。送り手から一つ以上のシナプス入力が見つかった細胞です。</li></ul>'
     + contrasts(True)
     + '<p>たとえばHVAからV1では、基準を同じ領域から近接に移すと平均相関は0.0071上がります。そこから接続に移すとさらに0.0287上がります。後者は差の合計の約80%です。これは群の平均を引き算して得た比率です。シナプスを加える操作の効果は、同じ細胞への介入で別に測れます。</p>'
     '<p>図3では、細胞が反応する視野内の位置と、映像のどの特徴に反応するかを分けています。突起が近くを並走する長さを考慮した後にも、特徴の似方が接続の手がかりになりました。著者らは、軸索の伸び方と局所的な接続の選択を分けて考えています。[[DING2025_WIRING]]</p>',
     '<p>Can visual responses help locate the targets of an axon? Ding et al. mapped 148 functionally characterized senders and 4,811 recipients in mouse visual cortex. Of these, 144 and 3,920 passed both response reliability and model performance criteria.[[DING2025_WIRING]]</p>'
     '<p>V1 is primary visual cortex. HVA pools two higher visual areas. Figure 2 compares each sender’s modelled responses to movies with those of three groups.</p>'
     '<ul><li><strong>Area.</strong> Cells in the destination region outside the next two groups.</li><li><strong>Near.</strong> A dendrite came within 5 µm of the axon with no observed direct synapse.</li><li><strong>Connected.</strong> At least one synapse from this sender was observed.</li></ul>'
     + contrasts(False)
     + '<p>For HVA to V1, switching from area to near raises mean correlation by 0.0071. Switching from near to connected adds 0.0287. The second step accounts for about 80% of the total difference between group means. The causal effect of adding synapses would require a separate intervention on the same cells.</p>'
     '<p>Figure 3 separates where a cell responds in the visual field from which image features it prefers. Similarity in preferred features predicted synaptic connections after accounting for how far the branches ran together. The authors distinguish axon targeting from local synapse selection.[[DING2025_WIRING]]</p>'),
    ('ensemble', '一つの細胞から信号を受ける集団の似方', 'How similar are cells sharing one input?',
     '<p>送り手Aに似た受け手BとCを選ぶと、BとCもある程度は似るはずです。原著の図5では、まず送り手と受け手の特徴などからシナプス数を予測します。これを重みに使うと、受け手同士の相関がどれほどになるかも計算できます。</p>'
     '<p>著者らの観測では、4方向のうち3方向で受け手同士の類似度がモデルの予想を上回りました。著者らは、細胞を一対ずつ見ると見落とす集団の規則があると解釈しました。[[DING2025_WIRING]]</p>'
     + detail('図5cから補足表と計算までをたどる',
              f'<p>図5cの説明は補足表21を案内しています。<a href="{book}">別添ファイル</a>では表21が送り手と受け手、表22が受け手同士です。<a href="{plot}">図を描くコード</a>は受け手同士の全体効果を選びます。そこで本サイトは、比較する細胞と標本数が合う表22の値を図5cに対応付けました。</p>'
              + tests(True)
              + f'<p>表の見出しには対応のあるt検定とあります。統計量の列名と<a href="{code}#L178-L208">重み付き相関の計算</a>に続く<a href="{code}#L240-L276">公開コードの検定</a>はウィルコクソンの符号付順位検定に対応します。表22の12個のp値にベンジャミニ・ホッホベルグ法を適用すると、補正後の値に一致します。ここでの再計算は補正段階です。</p>')
     + '<p>この関係は、活動記録を補う際にも重要です。似た反応をする受け手を何個増やしても、皆に共通する変動は平均に残ります。そこで、<a href="sampling.html">送り手との相関と受け手同士の相関を別々に使う式</a>を、同じマウスの記録で確かめます。</p>',
     '<p>If B and C each resemble sender A, some resemblance between B and C is already expected. In Fig. 5 the authors predicted synapse counts from pairwise functional properties. Weighting by those counts gives an expected correlation among recipients.</p>'
     '<p>In three of four projections, recipients were more similar to one another than the pairwise model predicted. The authors interpret this as evidence for additional organization at the group level.[[DING2025_WIRING]]</p>'
     + detail('From Fig. 5c to the source tables and calculations',
              f'<p>The caption points to Supplementary Table 21. In the <a href="{book}">workbook</a>, Table 21 compares senders and recipients. Table 22 compares recipients with each other. The <a href="{plot}">plotting code</a> selects the total effect among recipients. We use Table 22 for Fig. 5c based on the comparison and sample counts.</p>'
              + tests(False)
              + f'<p>The table headings mention paired t-tests. The statistic column and the <a href="{code}#L240-L276">public test code</a> following the <a href="{code}#L178-L208">weighted correlation calculation</a> indicate Wilcoxon signed-rank tests. Applying the Benjamini–Hochberg procedure to the 12 p-values in Table 22 recovers the adjusted entries. Our recalculation starts at the adjustment step.</p>')
     + '<p>Shared variation survives averaging across recipients. This matters when filling in a missing recording. We test <a href="sampling.html">a formula separating similarity to the sender from similarity among recipients</a> on recorded activity in the same mouse.</p>'),
    ('strength', '強い結合を一つ見逃すと、どれだけの重みが残るか',
     'How much weight do we keep if we miss one strong connection?',
     '<p>配線を読むとき、どの相手とつながるかに加え、その相手にどれだけ強く作用するかも知りたいところです。Cossellらは別のマウスの実験で、送り手の発火に続く受け手の電位変化を測りました。ここでは興奮性シナプス後電位の振幅を重みとします。[[COSSELL2015_STRENGTH]]</p>'
     '<p><strong>原著の結果です。</strong> 図3では、視野のどこに反応するかを表す受容野を、受け手に合わせて位置や向きをそろえました。解析した結合45組のうち、振幅が大きい11組で全体の78%を占めました。複数の受け手にわたる集計です。[[COSSELL2015_STRENGTH]]</p>'
     '<p><strong>本サイトの試算です。</strong> 配線から優先して調べる11組を選び、上位11組のうち10組を当てたとします。各群の中で無作為に選べば、振幅の合計の平均71.6%を拾えます。ところが順位と群の合計だけを条件にすると、最小値は6.7%です。1組が占める割合に10%の上限を仮定すると、最小値は68.0%に上がります。</p>'
     + weight_panel(True)
     + '<p>6.7%は、見逃した1組に全体の約71.3%を集めた極端な配分で生じます。表の上限は感度を調べる仮定です。原著で観測された個々の振幅や、脳の機能が残る割合を表す数値とは区別します。</p>'
     + derivation(True)
     + '<p><strong>次に測る量です。</strong> 配線から選んだ相手と、候補から外れた相手の両方で振幅を測ります。上位の一致数が同じ二つの選び方で、拾えた振幅の合計と、別の刺激に対する電位の予測誤差を比べます。合計が近くても予測が分かれたら、到着時刻と受け手のどの枝に届くかを加えます。</p>',
     '<p>Besides identifying a partner, we want to know how strongly it is affected. In a separate mouse study, Cossell and colleagues measured how the recipient’s voltage changed after a sender fired. Here the weight is the amplitude of the excitatory postsynaptic potential.[[COSSELL2015_STRENGTH]]</p>'
     '<p><strong>Original observation.</strong> A receptive field describes where in the visual field a neuron responds. For Figure 3, the authors aligned receptive fields to the receiving neuron. The 11 largest amplitudes accounted for 78% of the sum across the 45 connected pairs analysed. The pairs were pooled across recipients.[[COSSELL2015_STRENGTH]]</p>'
     '<p><strong>Our sensitivity analysis.</strong> Suppose we select 11 pairs from wiring and identify ten of the true top 11. Uniform selection within each group captures 71.6% of the summed amplitude on average. With just the ranks and group totals, the minimum is 6.7%. If each pair is capped at 10% of the sum, the minimum rises to 68.0%.</p>'
     + weight_panel(False)
     + '<p>The extreme 6.7% case concentrates about 71.3% in the one missed top pair. The caps are hypothetical. These numbers describe possible allocations of the sum. Individual recorded amplitudes and the fraction of brain function retained would require different evidence.</p>'
     + derivation(False)
     + '<p><strong>Next measurement.</strong> Measure amplitudes for both selected and excluded partners. For two rules with the same top-pair count, compare the summed amplitude captured and the voltage prediction error on new stimuli. If totals are close but predictions diverge, add arrival times and the receiving branch.</p>'),
    ('release', '148細胞を別の版で探す', 'Locate the 148 cells in a later release',
     '<p>本サイトでは補足表1の核の番号から、MICrONSの版1507で148細胞すべてを特定できました。高次視覚野の二つの区分で、ALからRLへ1細胞、RLからALへ7細胞の表記が変わります。V1とHVAに分けると全件で一致します。[[6TNZ57MZ]]</p>'
     '<p>原著で軸索全体をたどる対象だった84細胞のうち、版1507では57細胞に領域をまたぐ枝を優先する印が付きます。<a href="https://www.microns-explorer.org/manifests/mm3-proofreading">どの枝を調べたか</a>を記録した上で、<a href="partners.html">接続相手から活動を補う比較</a>へ進みます。</p>'
     + run_links('ja', 'targets', ('R01', 'R04', 'R05')),
     '<p>We located all 148 senders from Supplementary Table 1 in MICrONS release 1507 by nucleus ID. Within HVA, one label changes from AL to RL and seven change from RL to AL. All agree at the V1 versus HVA level.[[6TNZ57MZ]]</p>'
     '<p>Of 84 cells originally assigned full axonal extension, 57 carry a label for prioritizing interareal branches in 1507. Track <a href="https://www.microns-explorer.org/manifests/mm3-proofreading">the branches inspected</a> before <a href="partners.html">estimating activity from partners</a>.</p>'
     + run_links('en', 'targets', ('R01', 'R04', 'R05'))),
]
