"""What proofreading changes at cell and synapse resolution."""
d = data('proofreading')
orig = 'https://github.com/seung-lab/FlyWirePaper/tree/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d'
title = ('細胞の形が合うと、同じシナプスまでたどれるか',
         'When a neuron’s shape agrees, do its synapse assignments agree too?')
lead = (
    'ハエの同じ183細胞を3人が順に校正しました。1回目で形の一致度が0.95以上になった細胞のうち、12個では接点の一致度が0.95を下回ります。どの段階で次の人に確認を頼むかを考えます。',
    'Three people reviewed each of 183 cells in sequence. After one round, 12 cells with volume overlap of at least 0.95 scored below 0.95 on synapse assignments. Which cells warrant another review?')
takeaways = [
    ('<a href="#measure">形と接点を分けて比べます。</a>基準は同じ細胞を3回校正した時点です。',
     '<a href="#measure">Score volume and synapses separately.</a> Use the third review of each cell as the reference.'),
    ('<a href="#cells">1個の細胞を追うと</a>、2回目に550か所のうち549か所が加わったことが分かります。',
     '<a href="#cells">Follow one cell</a> that gained 549 of 550 missing assignments in round two.'),
    ('<a href="#fast">60細胞で校正の仕方を替えると</a>、基準を満たす細胞も入れ替わります。',
     'See which cells switch sides when <a href="#fast">a faster review is tested on 60 cells</a>.'),
]


def stages(ja):
    labels = ('自動', '1回後', '2回後') if ja else ('Automated', 'After one', 'After two')
    return table('原著図5と同じ183細胞を再計算したF1' if ja else 'Recomputed F1 for the 183 cells in Figure 5',
                 ('段階', '体積の中央値', '接点の中央値', '体積の平均', '接点の平均') if ja else
                 ('Stage', 'Volume median', 'Synapse median', 'Volume mean', 'Synapse mean'),
                 [[name, *[f'{r[k][q]:.3f}' for q in ('median', 'mean') for k in ('voxel', 'synapse')]]
                  for name, r in zip(labels, d['paper_f1'])])


def grid(ja):
    labels = ('自動', '1回後', '2回後') if ja else ('Automated', 'After one', 'After two')
    metrics = ('両方を満たす', '体積だけ', '接点だけ', '両方とも下回る') if ja else (
        'Pass both', 'Volume only', 'Synapse only', 'Below both')
    rows = [[f'{label} ≥ {r["minimum"]:.2f}', *[str(r[k]) for k in ('both', 'voxel_only', 'synapse_only', 'neither')]]
            for label, block in zip(labels, d['cross_tab']) for r in block]
    return (compare('校正の段階とF1の下限を選ぶ' if ja else 'Choose a review stage and minimum F1', metrics,
                    [(r[0], r[1:]) for r in rows], 5)
            + table('両方を計算できる182細胞の内訳' if ja else 'Counts among 182 cells with both scores defined',
                    ['段階・下限' if ja else 'Stage and cutoff', *metrics], rows))


def work(ja):
    return table('最終の細胞に関わる編集。対象は183細胞です。' if ja else
                 'Edits retained for the final reconstructions of 183 cells',
                 ('校正回', '全編集', '1細胞の中央値', '大きな編集', 'その中央値') if ja else
                 ('Round', 'Edits', 'Median per cell', 'Large edits', 'Median large edits'),
                 [[e['round'], f'{e["edits"]:,}', e['median'], f'{e["large"]:,}', e['median_large']]
                  for e in d['recorded_edits']])


def fast(ja):
    return table('60細胞の接点の一致度を、同じ細胞ごとに比較' if ja else
                 'Agreement in synapse assignments on the same 60 cells',
                 ('F1の下限', '両方を満たす', '通常1回だけ', '短時間だけ', '両方とも下回る') if ja else
                 ('Minimum F1', 'Pass both', 'One full round only', 'Fast only', 'Below both'),
                 [[f'{r["minimum"]:.2f}', r['high_twice'], r['fall'], r['rise'], r['below_twice']]
                  for r in d['fast_vs_one']])


sections = [
    ('measure', '同じ細胞の3回目を基準にした一致度', 'Use each cell’s third review as the reference',
     '<p>電子顕微鏡の画像から復元したいのは、どの枝がどの細胞に属し、どこで信号を受け渡すかです。Dorkenwaldらは、機械刺激を処理する領域へ主に枝を伸ばすショウジョウバエの細胞を選びました。13人の校正者のうち細胞ごとに別々の3人が順に太い枝を詳しく調べました。[[DORKENWALD2022_FLYWIRE]]</p>'
     '<p>体積は細胞を構成する画像の小区画（ボクセル）、接点はその細胞に割り当てたシナプスを数えます。接点では入力と出力を足します。<strong>F1は、両時点に共通する数の2倍を、各時点の数の和で割った値</strong>です。片方にだけある要素が増えるほど小さくなります。</p>'
     + stages(True)
     + '<p>自動の段階には、最終の細胞と重なる体積が最大の断片を使います。3回目を参照するので、数値は最終の校正結果にどれだけ近いかを表します。細い枝を見落としたまま両者が一致することもあります。独立に画像を調べると、この共通の見落としを測れます。</p>',
     '<p>Reconstructing a circuit means identifying both the branches that belong to each cell and the sites where it exchanges signals. Dorkenwald and colleagues studied fly neurons projecting mostly into mechanosensory areas. From a team of 13, three different proofreaders successively reviewed the backbone of each cell.[[DORKENWALD2022_FLYWIRE]]</p>'
     '<p>Volume counts small image elements called voxels. Synapse counts pool incoming and outgoing assignments. <strong>F1 is twice the count common to both stages divided by the sum of their counts.</strong> A larger share unique to one stage lowers the score.</p>'
     + stages(False)
     + '<p>The automated baseline uses the fragment with the largest volume overlap with the final cell. These scores quantify agreement with the third review. A thin branch missed at both stages can still give perfect agreement. An independent image review can test for such shared omissions.</p>'),
    ('cells', '体積がよく合うのに接点が異なる細胞', 'Cells with similar volume but different synapse assignments',
     '<p>本サイトでは、体積と接点の両方に同じ下限を置いてみます。1細胞ではどの段階でも接点が0件です。上表では著者の計算に合わせてこの細胞の接点のF1を0としました。ここからは分母のある182細胞を比べます。下限は比較のために置いた例です。</p>'
     + grid(True)
     + '<p>1回目で体積が0.95以上の158細胞のうち、接点も0.95以上は146細胞です。残る12細胞で差が最大の例が著者の細胞番号1214です。体積は0.971です。接点は最終の2,035件のうち1,485件が一致し、余分な接点は0件でした。F1は0.844です。</p>'
     '<p>2回目には2,034件が一致し、余分な接点は7件、F1は0.998になりました。182細胞全体で見ると、接点のF1が2回目に0.95の下から上へ移った細胞が20個、逆が1個あります。残る差の大きさを調べるには、個々の細胞を追う必要があります。</p>',
     '<p>We apply the same illustrative cutoff to both scores. One cell had zero synapses at every stage. The preceding table follows the authors’ code and assigns it synapse F1 of zero. Here we use the 182 cells with a defined denominator.</p>'
     + grid(False)
     + '<p>After one round, 146 of 158 cells with volume F1 of at least 0.95 also pass for synapses. Among the other 12, cell 1214 in the authors’ table shows the largest gap. Its volume score was 0.971. It matched 1,485 of the final 2,035 synapse assignments with zero extra sites, giving F1 of 0.844.</p>'
     '<p>After round two, 2,034 sites matched, with seven extra assignments and F1 of 0.998. Across 182 cells, 20 crossed the 0.95 synapse threshold upwards in round two and one crossed downwards. Following individual cells reveals the size of the remaining discrepancies.</p>'),
    ('edits', '大きな修正が少なくなる時点', 'When large corrections become rarer',
     '<p>著者の記録で、1立方マイクロメートルを超える体積を変えた編集を「大きな編集」として集計しました。一度分けて元に戻した箇所や、後で切り離した部分への編集は著者が除いています。[[DORKENWALD2022_FLYWIRE]]</p>'
     + work(True)
     + '<p>3回目は大きな編集の中央値が0件でも、全体には467件あります。編集の合計は2回目より多くなります。校正の作業量には、問題を探している時間も加わります。<a href="edittime.html">計算機で処理する時間</a>と分けて記録すると、必要な人員を見積もれます。</p>',
     '<p>We counted edits changing more than one cubic micrometre as large. The authors excluded splits reversed after inspection and work on parts subsequently removed from the neuron.[[DORKENWALD2022_FLYWIRE]]</p>'
     + work(False)
     + '<p>In round three, the median cell needed zero large edits, yet 467 such edits remained across the sample. The total number of edits rose from round two. Work also includes searching for errors. Recording that time separately from <a href="edittime.html">machine processing time</a> helps estimate staffing.</p>'),
    ('fast', '同じ60細胞で通常の校正と短時間の校正を比べる', 'Compare fast and full reviews on the same 60 cells',
     '<p>著者らは無作為に選んだ60細胞を、担当経験がない専門家に自動処理直後の状態から渡しました。大きな誤りに絞ると、1細胞当たり中央値13分、平均19.1分でした。通常の1回目と同じ参照先を使い、どの細胞が基準を満たしたかを本サイトで照合しました。[[DORKENWALD2022_FLYWIRE]]</p>'
     + fast(True)
     + '<p>0.95以上は通常51細胞、短時間50細胞です。合計の差は1個ですが、片方だけで満たす細胞は7個あります。中継点を一つ選んで調べる研究では、その7個の中に目的の細胞があるかが重要です。</p>'
     f'<p><strong>次の実験案です。</strong> <a href="{orig}">著者の記録</a>を例に、校正の途中で選べる候補を考えます。独立した2人の結果で刺激から出力までの経路が変わる細胞を優先し、同数の無作為抽出と比べます。同じ人時で第三者が確認できた接点数と、介入後の応答予測が改善した数を別々に記録します。</p>'
     + run_links('ja', 'proofreading', ('R01', 'R02', 'R11')),
     '<p>The authors gave a random subset of 60 cells, in their initial automated state, to experts who had not worked on those cells. Focusing on major errors took a median 13 minutes and a mean 19.1 minutes per cell. We compared the cells passing each cutoff with those passing after one full review, using the same reference.[[DORKENWALD2022_FLYWIRE]]</p>'
     + fast(False)
     + '<p>At 0.95, one full review passes 51 cells and fast review passes 50. Totals differ by one, yet seven cells pass under just one strategy. When the experiment hinges on a specific relay, it matters whether that cell is among the seven.</p>'
     f'<p><strong>Proposed experiment.</strong> Building on the <a href="{orig}">review archive</a>, use two independent reconstructions to select cells where the paths from stimulus to output differ. Compare with an equal number chosen at random. Under matched person-hours, separately record contacts confirmed by a third reviewer and interventions with better response predictions.</p>'
     + run_links('en', 'proofreading', ('R01', 'R02', 'R11'))),
]
