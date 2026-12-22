"""Preserving the joint distribution of anatomical measurements."""
d = data('spines')
groups = d['cryo'], d['chemical']
title = ('スパインの長さと太さを別々に保存すると何が変わるか',
         'What is lost if we save spine length and width separately?')
lead = ('マウスの大脳皮質で測った266個のスパインを使います。長さも断面積もすべて残し、どの長さと断面積が対になるかだけを変えます。推定した電気抵抗がどれほど動くかを計算できます。',
        'Take 266 dendritic spines measured in mouse cortex. Keep every length and every area. Change only which length belongs to which area, then see how much the estimated electrical resistance can move.')
takeaways = [
    ('<a href="#shape">凍結固定した116個</a>で、個別に計算した抵抗の平均は109.7 MΩです。平均の形から計算すると52.5 MΩです。',
     'Across <a href="#shape">116 cryo-fixed spines</a>, estimated resistance averages 109.7 MΩ. A spine with the mean dimensions gives 52.5 MΩ.'),
    ('<a href="#assignment">対応だけが失われたとき</a>に可能な平均抵抗の最小値と最大値を、並べ替えで求めます。',
     'Find the smallest and largest mean resistance <a href="#assignment">when only the pairing is lost</a>.'),
    ('<a href="#current">入力の強さを変える</a>と、どの条件で形の詳細が効くかを簡単な電気回路で調べられます。',
     '<a href="#current">Vary the input conductance</a> to see when geometry matters in a simple circuit.'),
]


def geometry(ja):
    cols = ('測る量', '凍結固定', '化学固定') if ja else ('Quantity', 'Cryo-fixed', 'Chemically fixed')
    def values(a, b, f):
        return (a if ja else b, *(f(s) for s in groups))
    return table('長さと断面積から計算した頸部の抵抗' if ja else 'Neck resistance from length and area', cols, [
        values('スパイン数 / マウス数', 'Spines / mice', lambda q: f'{q["spines"]} / {q["mice"]}'),
        values('平均の長さ（µm）', 'Mean length (µm)', lambda q: f'{q["mean_length_um"]:.3f}'),
        values('平均の断面積（µm²）', 'Mean area (µm²)', lambda q: f'{q["mean_area_um2"]:.5f}'),
        values('平均の形の抵抗（MΩ）', 'Resistance of mean geometry (MΩ)',
               lambda q: f'{q["mean_Mohm"]["representative"]:.1f}'),
        values('抵抗の平均（MΩ）', 'Mean resistance (MΩ)', lambda q: f'{q["mean_Mohm"]["actual"]:.1f}'),
        values('抵抗の中央値（MΩ）', 'Median resistance (MΩ)', lambda q: f'{q["median_Mohm"]:.1f}'),
        values('100 MΩを超えた個数', 'Above 100 MΩ', lambda q: q["above_100_Mohm"]),
    ], True)


def pairing(ja):
    rows = []
    for k, j, e in [('lower', '長い順に太い頸部を対応', 'Longest with widest'),
                    ('actual', '元の組み合わせ', 'Original pairings'),
                    ('random_expected', '無作為に並べたときの期待値', 'Expected under random pairing'),
                    ('upper', '長い順に細い頸部を対応', 'Longest with narrowest')]:
        rows.append((j if ja else e, *(f'{s["mean_Mohm"][k]:.2f}' for s in groups)))
    return table('対応を変えたときの平均抵抗（MΩ）' if ja else 'Mean resistance under different assignments (MΩ)',
                 ('長さと断面積の組', '凍結固定', '化学固定') if ja else
                 ('Length and area', 'Cryo-fixed', 'Chemically fixed'), rows, True)


def plot(ja):
    names = ('凍結固定', '化学固定') if ja else ('Cryo-fixed', 'Chemical')
    desc = ('凍結固定は61.09〜179.23 MΩ、元の組み合わせは109.67 MΩです。化学固定は30.23〜59.77 MΩ、元の組み合わせは44.08 MΩです。'
            if ja else 'Cryo-fixed 61.09 to 179.23 MΩ, original 109.67. Chemical 30.23 to 59.77 MΩ, original 44.08.')
    out = []
    def x(r):
        return 25 + 1.87 * r
    for y, label, group in zip((54, 139), names, groups):
        v = group['mean_Mohm']
        x1, x2, z, p = (x(v[key]) for key in ('lower', 'upper', 'actual', 'representative'))
        out.append(f'<text x="20" y="{y-22}">{label}</text>'
                   f'<path stroke="currentColor" stroke-width="2.6" d="M{x1} {y-8}v16m0 -8H{x2}m0 -8v16"/>'
                   f'<circle cx="{z}" cy="{y}" r="7" class="saved"/><path fill="none" stroke="currentColor" '
                   f'stroke-width="2" d="M{p} {y-7}l-7 7 7 7 7 -7Z"/>'
                   f'<text x="{x2}" y="{y+27}" text-anchor="end">{v["upper"]:.1f}</text>'
                   f'<text x="{x1}" y="{y+27}" text-anchor="start">{v["lower"]:.1f}</text>')
    for tick in range(0, 201, 50):
        out.append(f'<path class="axis" d="M{x(tick)} 181v7"/>'
                   f'<text x="{x(tick)}" y="207" text-anchor="middle">{tick}</text>')
    caption = ('横軸は平均抵抗（MΩ）です。線は対応の違いで動く範囲、丸は実際の対応、ひし形は平均の形で計算した値です。'
               if ja else 'Mean resistance in MΩ. Lines span all pairings. Circles use the original pairings. '
               'Diamonds use mean geometry.')
    return ('<figure class="ex-figure"><svg class="ex-trend" role="img" viewBox="0 0 424 218" '
            f'aria-label="{desc}" data-no-terms="true" xmlns="http://www.w3.org/2000/svg">'
            + '<path class="axis" d="M25 181H399"/>' + ''.join(out)
            + f'</svg><figcaption>{caption}</figcaption></figure>')


def circuit(ja):
    keys = (('凍結固定の平均', '化学固定の平均', '8割未満の個数（凍結 / 化学）') if ja else
            ('Cryo mean', 'Chemical mean', 'Below 80% (cryo / chemical)'))
    rows = []
    for a, b in zip(*[g['steady'] for g in groups]):
        rows.append([f'{a["g_nS"]} nS', f'{100*a["mean_fraction"]:.1f}%', f'{100*b["mean_fraction"]:.1f}%',
                     f'{a["below_80pct"]} / {b["below_80pct"]}'])
    return (compare('シナプスのコンダクタンスを選ぶ' if ja else 'Synaptic conductance',
                    keys, [(r[0], r[1:]) for r in rows], 2)
            + table('頸部抵抗をゼロとした場合に対する電流の割合' if ja else
                    'Current relative to a zero-resistance neck', ('g', *keys), rows))


sections = [
    ('shape', '平均の形から計算する場合と、1個ずつ計算する場合', 'Average the anatomy or average the estimates?',
     '<p>樹状突起から出た小さな突起をスパインと呼びます。シナプスから入力を受ける頭部と、樹状突起の本体をつなぐ細い部分が頸部です。ここで電流が流れにくいと、頭部と本体の間に電位差が生じます。</p>'
     '<p>Tamadaらは、マウスの大脳皮質の連続した電子顕微鏡画像から、スパインの三次元形状を再構成しました。図2の元データで頸部の長さと平均断面積を読み、原著の式で抵抗を推定すると、図5の元データと全266個で一致しました。丸めによる差は各0.000001 MΩ未満です。[[TAMADA2020_SPINES]]</p>'
     + geometry(True)
     + '<p><strong>本サイトの計算です。</strong>長さをL（µm）、断面積をA（µm²）とします。抵抗率を原著と同じ109 Ω cmと置くと、抵抗R（MΩ）は1.09 × L ÷ Aです。断面積が半分なら抵抗は2倍です。細い頸部が少数あるだけでも、形を平均してから計算した値と差が生じます。</p>',
     '<p>A dendritic spine is a small protrusion. Its thin neck links the head receiving synaptic input to the parent dendrite. Current through a resistive neck creates a voltage difference between them.</p>'
     '<p>Tamada and colleagues reconstructed three-dimensional shapes from serial electron micrographs of mouse cortex. Applying their formula to length and mean cross-sectional area in Figure 2 source data reproduced the Figure 5 estimates for all 266 spines. Each rounding difference was below 0.000001 MΩ.[[TAMADA2020_SPINES]]</p>'
     + geometry(False)
     + '<p><strong>Site calculation.</strong> Let L be length in µm and A be area in µm². At the paper’s assumed resistivity of 109 Ω cm, R in MΩ is 1.09 × L / A. Halving the area doubles the resistance. A few thin necks can create a large difference between the two averages.</p>'),
    ('assignment', '同じスパインに属する測定値を結び付ける理由', 'Why preserve the identity of each spine?',
     '<p>形を一つに平均する代わりに、長さの一覧と断面積の一覧を別々に保管したとします。照合用の番号が消えると、各一覧の分布は元のままでも、結び付け方によって推定が変わります。</p>'
     + plot(True) + pairing(True)
     + '<p>凍結固定群では、二つの一覧をどう対応させても平均抵抗は少なくとも61.09 MΩです。平均の形から得た52.55 MΩは、この下限も下回ります。平均の形で置き換えることと、二つの一覧で近似することは違う情報を残します。</p>'
     '<p>この幅は、群内のマウスや部位を問わず自由に組み替えた場合の数学的な限界です。実際に取り得る形の範囲や、母平均の信頼区間とは区別できます。個体や樹状突起の枝を識別する番号があれば、許す組み合わせをさらに絞れます。</p>'
     + detail('最小値と最大値が並べ替えで決まる理由',
              '<p>長い頸部と短い頸部を選びます。長い方を細い断面と組ませると、反対の組に比べて、抵抗の合計が「1.09 × 長さの差 × 断面積の逆数の差」だけ増えます。差は両方とも大きい値から小さい値を引きます。</p>'
              '<p>この入れ替えを繰り返すと、長い順に細いものを対応させたときが最大、太いものを対応させたときが最小です。無作為に全組み合わせを等確率で選ぶ場合、期待値は1.09 × 長さの平均 × 断面積の逆数の平均です。</p>'),
     '<p>Suppose we retain a list of every length and another list of every area. If we lose the matching identifiers, both distributions stay intact but the resistance estimates depend on how we match them.</p>'
     + plot(False) + pairing(False)
     + '<p>For cryo-fixed tissue, every pairing gives a mean of at least 61.09 MΩ. The 52.55 MΩ obtained from the mean dimensions falls below even this bound. Replacing the population with one mean shape discards more than storing both lists separately.</p>'
     '<p>These are mathematical limits under unrestricted permutations within each preparation, even across mice and sites. They describe neither biological plausibility nor sampling uncertainty. Keeping animal and branch identifiers would further constrain possible pairings.</p>'
     + detail('Why sorting gives sharp limits',
              '<p>Take two lengths. Pairing the longer with the smaller area increases the sum of resistances by 1.09 times the difference in lengths times the difference in reciprocal areas, both taken larger minus smaller.</p>'
              '<p>Repeated exchanges give the maximum when the longest necks get the smallest areas and the minimum when they get the largest. Under uniform random pairing the expected mean is 1.09 times the mean length times the mean reciprocal area.</p>')),
    ('current', '抵抗の違いは電流にどれだけ効くか', 'How much does resistance change the current?',
     '<p><strong>仮定を置いた回路例です。</strong>樹状突起の電位を一定に保ち、頭部ではシナプスだけが電流を供給するとします。電流の通りやすさを表すコンダクタンスをg（nS）とします。入力が一定で電位が落ち着くと、頸部抵抗をゼロとした場合に対する電流の比は 1 ÷ (1 ＋ gR/1000) です。</p>'
     + circuit(True)
     + '<p>各スパインに同じgを当てはめた計算です。1 nSでは凍結固定群で116個中14個、化学固定群で150個中0個が基準電流の8割を下回ります。8割は比較のために選んだ値です。実際の電流には、膜の容量、ほかのイオンの通り道、入力の時間変化も関わります。</p>',
     '<p><strong>Illustrative circuit.</strong> Clamp dendritic voltage and supply current only through a synapse on the spine head. Let g in nS measure its conductance. With constant input at steady state, the ratio to the current with zero neck resistance is 1 / (1 + gR/1000).</p>'
     + circuit(False)
     + '<p>Apply the same g to every spine. At 1 nS, 14 of 116 in the cryo-fixed set and 0 of 150 in the chemical set fall below 80% of reference current. The 80% cutoff is illustrative. Real currents also depend on capacitance, other channels and input timing.</p>'),
    ('paired', '固定前の形を推定するための比較', 'How to estimate geometry before fixation',
     '<p>この2群は別のマウスです。凍結固定群の値を化学固定群の各スパインが生きていたときの値として使うには、同じ場所の対応が要ります。[[TAMADA2020_SPINES]]</p>'
     '<p>Idziakらは、マウスの培養海馬切片を超解像顕微鏡で固定の前後に観察しました。図4では、頭部と頸部を区別しやすい形を選び、固定群86個のスパインで比較しました。90分後に、頸部に沿って測った幅の中央値が増えました。最も細い部分の幅では差が小さく、統計的に明確な変化を得たのは中央値の方です。[[IDZIAK2023_PAIRED]]</p>'
     '<p><strong>次の検証案です。</strong>同じ枝に属するスパインの番号を残し、固定前の幅を予測する方法を別の個体で評価します。一律に倍率を掛ける方法と、頸部に沿う断面積の変化を残す方法を比べます。細い部分が推定を左右するなら、短い区間ごとに抵抗を計算して足す方法も候補です。</p>'
     '<p>この比較で誤差が小さければ、次は同じ場所の電気記録を伏せて予測します。太さから先へ進む際には、<a href="spacing.html#neighbours">シナプス周囲の空間の変形</a>も別に評価できます。</p>'
     + run_links('ja', 'spines', ('R01', 'R04', 'R05', 'R07')),
     '<p>The two groups contain different mice. Using the cryo-fixed group as a reference for the living shape of an individual chemically fixed spine requires matching the same site.[[TAMADA2020_SPINES]]</p>'
     '<p>Idziak and colleagues imaged the same cultured mouse hippocampal tissue with super-resolution microscopy before and after fixation. Figure 4 includes 86 spines with distinct head and neck compartments in the fixation arm. Median width along the neck increased after 90 minutes. The evidence for a change in minimum width was weaker.[[IDZIAK2023_PAIRED]]</p>'
     '<p><strong>Suggested test.</strong> Preserve identifiers on each branch and predict pre-fixation widths in held-out animals. Compare one scale factor with a profile of cross sections along the neck. If the narrowest regions drive error, sum the resistances of short segments in series.</p>'
     '<p>If errors stay small, predict held-out electrical recordings at those sites. Separately test <a href="spacing.html#neighbours">distortions of the space around each synapse</a>.</p>'
     + run_links('en', 'spines', ('R01', 'R04', 'R05', 'R07'))),
]
