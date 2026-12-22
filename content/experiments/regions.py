"""A separate test for regional contrast, within-region level and individual identity."""
d = data('regions')
title = ('保存したRNAから海馬と皮質の違いをどこまで読めるか',
         'Which differences between hippocampus and cortex survive in RNA measurements?')
lead = ('保存後にも、ある遺伝子のRNAが皮質より海馬で多く読めたとします。その差が2倍のままか、各領域の量も元に近いかは別々に確かめられます。マウスの公開データで三つの条件を比べます。',
        'Suppose a gene still has more RNA reads in hippocampus than cortex after storage. Is the contrast still at least twofold? Are both regional levels close to their original values? We compare the three criteria in mouse data.')
takeaways = [
    ('<a href="#contrast">新鮮な組織で2倍以上の領域差がある914件</a>のうち、ガラス化後も同じ向きで2倍以上だったのは661件です。',
     'Of <a href="#contrast">914 genes with at least a twofold regional contrast in fresh tissue</a>, 661 retained that threshold and direction after vitrification.'),
    ('<a href="#levels">各領域の相対量にも条件を加える</a>と、許す変化の幅によって件数が変わります。',
     'Requiring <a href="#levels">agreement in each region</a> changes the counts according to the tolerance.'),
    ('3匹分を混ぜた測定から、<a href="#identity">個体差を測る次の実験</a>に必要な情報を考えます。',
     'Pooling tissue from three mice suggests what to keep for <a href="#identity">a future individual-level comparison</a>.'),
]


def contrast(ja):
    labels = (('急速凍結', 'ガラス化') if ja else ('Snap freezing', 'Vitrification'))
    keys = (('新鮮時の対象', '向きが一致', '向きも2倍差も維持') if ja else
            ('Selected fresh', 'Direction retained', 'Direction and ≥2×'))
    subsets = (('すべて', '皮質で多い', '海馬で多い') if ja else
               ('All', 'Higher in cortex', 'Higher in hippocampus'))
    rows = []
    for subset, name in zip(('both_regions', 'higher_cortex', 'higher_hippocampus'), subsets):
        item = d['main'][subset]
        for k, method in zip(('snap', 'vitrified'), labels):
            rows.append([f'{name} · {method}', item['n'], item[k]['direction'], item[k]['magnitude']])
    return table('新鮮時の領域差を保存後の同じ遺伝子で調べる' if ja else
                 'Test the fresh contrast for the same genes after storage',
                 ('対象と条件' if ja else 'Subset and storage', *keys), rows)


def levels(ja):
    labels = (('急速凍結', 'ガラス化') if ja else ('Snap freezing', 'Vitrification'))
    cols = (('各領域が範囲内', 'さらに2倍差も維持', '2倍差だけを維持') if ja else
            ('Both regions within range', 'Also retain ≥2×', 'Retain ≥2× only'))
    rows = []
    for i in range(4):
        for k, method in zip(('snap', 'vitrified'), labels):
            r = d['within_region'][k][i]
            label = f'{method} · 1/{r["factor"]} 〜 {r["factor"]}倍' if ja else (
                f'{method} · 1/{r["factor"]} to {r["factor"]}×')
            rows.append([label, *[str(r[j]) for j in ('within', 'intersection', 'retained_outside')]])
    return (compare('新鮮時と比べて許す倍率' if ja else 'Allowed factors relative to fresh',
                    cols, [(r[0], r[1:]) for r in rows], 3)
            + table('914件のうち各条件に合う遺伝子数' if ja else 'Genes meeting each criterion out of 914',
                    ('保存法と倍率' if ja else 'Storage and range', *cols), rows))


def sensitivity(ja):
    rows = []
    for r in [d['main'], *d['sensitivity']]:
        a, b = (r['both_regions'][k] for k in ('snap', 'vitrified'))
        cells = [f'{t["direction"]:,} / {t["magnitude"]:,}' for t in (a, b)]
        rows.append([str(r['floor_cpm']), f'{r["fold"]}×', f'{r["selected"]:,}', *cells])
    return table('選び方を変えた結果。各列は向きが一致した数 / 倍率も満たした数' if ja else
                 'Alternative selections. Counts retaining direction / also meeting fold criterion',
                 ('下限', '倍率', '対象', '急速凍結', 'ガラス化') if ja else
                 ('Floor', 'Factor', 'Selected', 'Snap freezing', 'Vitrification'), rows)


def repeats(ja):
    rows = []
    for k, a, b in [('fresh', '新鮮時の別の測定', 'Fresh held out'), ('snap', '急速凍結', 'Snap freezing'),
                    ('vitrified', 'ガラス化', 'Vitrification')]:
        vals = d['technical'][k]
        low_high = [f'{vals[t][0]:.1%}–{vals[t][1]:.1%}' for t in ('direction', 'magnitude')]
        rows.append([a if ja else b, vals['combinations'], *low_high])
    return table('使う列を替えた全組み合わせの最小値と最大値' if ja else
                 'Extremes across choices of technical replicates',
                 ('評価する列', '組数', '向きが一致', '向きも2倍差も維持') if ja else
                 ('Test columns', 'Splits', 'Direction', 'Direction and ≥2×'), rows)


sections = [
    ('contrast', '新鮮な組織で大きい差を選び、保存後の値と比べる', 'Select large contrasts in fresh tissue and check them after storage',
     '<p>Wilczokらはマウスの海馬と大脳皮質で、RNAの配列を読み取った量を遺伝子ごとに調べました。原著の図7は、急速凍結では比較的安定し、ガラス化後に相対的に少なく読めたものを選んでいます。膜や分泌に関わるタンパク質の情報を担うRNAに著者らは注目しました。[[WILCZOK2026_RNA]]</p>'
     '<p><strong>本サイトでは、保存前からある脳領域の違いを調べました。</strong>同じ遺伝子を海馬と皮質で照合します。各列の合計を100万に換算し、各条件の3列を平均しました。新鮮な組織の両領域で値が1以上の13,345件を取り、そのうち片方の値がもう一方の2倍以上だった914件を選びました。</p>'
     + contrast(True)
     + '<p>ガラス化では、898件が差の向きを維持しました。そのうち237件は差が2倍より小さくなりました。これは領域を比べた結果です。たとえば海馬と皮質の両方で相対量が半分になると、領域間の比は変わりません。そこで各領域の値も調べます。</p>',
     '<p>Wilczok and colleagues measured RNA reads by gene in mouse hippocampus and cerebral cortex. Their Figure 7 focuses on transcripts relatively stable after snap freezing but under-represented after vitrification. The authors highlight transcripts encoding membrane and secretory-pathway proteins.[[WILCZOK2026_RNA]]</p>'
     '<p><strong>We ask which regional differences seen in fresh tissue persist.</strong> Match the same gene across regions. Scale each column to one million and average the three columns per condition. Of 13,345 genes with values of at least 1 in both fresh regions, 914 had at least a twofold contrast.</p>'
     + contrast(False)
     + '<p>After vitrification 898 retained the direction. Of those, 237 fell below a twofold difference. This compares regions. If both regional values halve, for example, their ratio stays the same. We therefore inspect the level in each region too.</p>'),
    ('levels', '領域間の比と、各領域の値を分ける', 'Separate regional ratios from regional levels',
     '<p>保存後の相対量を同じ領域の新鮮時で割ります。両領域で0.8〜1.25倍の範囲内だったのは、ガラス化で409件です。さらに元の向きに2倍以上の差を保つ条件も満たすと、357件になります。範囲はこの比較用に設定しました。</p>'
     + levels(True)
     + '<p>元の向きに2倍以上の差があり、少なくとも一方が範囲から外れた304件のうち、97件では両領域とも同じ側に外れました。領域の見分けに使える手がかりと、量そのものを復元する手がかりを分けて残す理由です。</p>'
     + detail('最初に選ぶ遺伝子の条件も変える', sensitivity(True)
              + '<p>下限は新鮮な各領域の100万あたりの値です。各行の倍率を、新鮮な組織での選択と保存後の比較の両方に用います。</p>'),
     '<p>Divide each stored value by the fresh value for that region. After vitrification 409 genes fall within 0.8–1.25× in both regions. Adding the twofold criterion in the original direction leaves 357. These tolerances are illustrative.</p>'
     + levels(False)
     + '<p>Of the 304 that retain a twofold contrast yet fall outside the band in at least one region, 97 lie beyond the same boundary in both regions. This motivates keeping evidence of regional separation and evidence of abundance fidelity distinct.</p>'
     + detail('Vary selection in the fresh sample', sensitivity(False)
              + '<p>The floor is per million in each fresh region. Apply the row’s fold criterion both at selection and after storage.</p>')),
    ('technical', '測定の繰り返しだけでどのくらい変わるか', 'How much can repeat measurements change the result?',
     '<p>原著では、3匹の組織を混ぜてから条件を分け、同じ材料を3回ずつ測りました。そこで新鮮な組織の各領域で2列だけを使って遺伝子を選び、残る1列で差を確認しました。評価用の列の選び方は3 × 3で9通りです。選ばれた遺伝子は909〜936件でした。[[WILCZOK2026_RNA]]</p>'
     '<p>保存後の資料についても各領域で2列ずつを選んで平均します。新鮮時の9通りと掛け合わせて各保存法81通りです。</p>'
     + repeats(True)
     + '<p>新鮮な試料同士でも、元の向きに2倍以上という条件を満たす割合は84.6〜87.7%です。境界に近い遺伝子では、測定の揺れだけで判定が変わり得ます。組み合わせ間で同じ列を何度も使うため、表は測定の選び方を変えた範囲です。</p>',
     '<p>The authors pooled tissue from three mice before allocating conditions. Each pool was measured three times. We select genes using two fresh columns in each region, then check them in the remaining column. The 3 × 3 choices of test columns give nine selections of 909–936 genes.[[WILCZOK2026_RNA]]</p>'
     '<p>For each stored condition average two columns per region in all nine ways. Combining these with the nine fresh selections gives 81 comparisons per storage method.</p>'
     + repeats(False)
     + '<p>Even across fresh repeats, 84.6–87.7% meet the twofold criterion in the same direction. Measurement variation can move near-threshold genes across the cutoff. These ranges reflect choices of columns that are reused across splits.</p>'),
    ('identity', '個体ごとの機能を推定するために残す情報', 'What to save for individual prediction',
     '<p>混ぜた組織の値が同じでも、個体ごとの値は異なり得ます。3匹が同量ずつ寄与する例では、あるRNAの量が順に1、2、3でも、3、2、1でも平均は2です。1匹目と3匹目のどちらで多いかを問うなら、混ぜる前に個体別の量を記録する必要があります。</p>'
     '<p><strong>次の検証案です。</strong>同じ個体の脳領域と細胞の識別子を残し、保存前に測った<a href="preservation.html#timescales">連続入力への応答</a>を予測します。領域平均を使う場合と、同じ個体の分子情報を加える場合を比べます。別の個体の記録に交換したときだけ精度が下がれば、個体ごとの情報を優先して残す根拠になります。</p>'
     '<p>この再集計が扱うのは、各列の総量に対する読み取り量です。生体内の分子数やタンパク質量を求めるには、抽出・読み取り過程の違いを測る基準と、別の測定法による照合が役立ちます。</p>',
     '<p>Identical pooled measurements can arise from different individuals. Under equal contributions, values of 1, 2, 3 and 3, 2, 1 both average to 2. Asking which of the first and third mice has more requires measurements linked to identifiers before pooling.</p>'
     '<p><strong>Proposed test.</strong> Keep regional and cell identifiers within each animal and predict its pre-storage <a href="preservation.html#timescales">response to an input train</a>. Compare a regional mean with a model adding molecular information from that animal. A gain specific to the true assignment over a swap between animals would favour retaining individual data.</p>'
     '<p>These counts are relative to column totals. Estimating in vivo molecule counts or protein levels also calls for standards tracking extraction and readout and checks by another measurement method.</p>'),
    ('method', '二つの表を照合し、再計算する', 'Match the two tables and rerun',
     '<p><a href="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE325022">GSE325022</a>の皮質表は18,235行、海馬表は18,389行です。両方にある18,235件のうち、行番号まで一致した記号は26件でした。遺伝子記号を使って照合し、測定の順序は各列の見出しから読みました。</p>'
     '<p>小数の値も残し、共通の記号に絞る前に列の合計で換算しました。共通の行だけで換算しても主表の件数は同じです。統計的な差を検定した遺伝子数とは区別してください。</p>'
     + run_links('ja', 'regions', ('R03', 'R04', 'R07', 'R11')),
     '<p>The <a href="https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE325022">GSE325022</a> tables contain 18,235 cortex rows and 18,389 hippocampus rows. Of 18,235 shared symbols, only 26 are at the same row number. Join by gene symbol and read the measurement order from column headers.</p>'
     '<p>Retain fractional counts and scale columns before restricting to common symbols. Scaling over shared rows only yields the same main counts. These are descriptive thresholds, distinct from differential expression tests.</p>'
     + run_links('en', 'regions', ('R03', 'R04', 'R07', 'R11'))),
]
