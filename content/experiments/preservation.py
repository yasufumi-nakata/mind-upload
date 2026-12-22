"""R07. Preserve the experimental unit as well as the tissue."""
d = data('preservation')
m = d['mouse']

title = ('保存した脳組織から何を読み取れるか', 'What can we read from preserved brain tissue?')
lead = ('保存後のマウス海馬で、刺激に応じたシナプスの増強が約1時間後にも測れました。個体の機能を復元するには、どの経路がどう変わったかも知りたいところです。原著の平均値を経路別に読み直します。',
        'In preserved mouse hippocampal tissue, stimulation still produced measurable synaptic potentiation about an hour later. To reconstruct an individual’s function we also want to know how each pathway changed. We revisit the published averages by pathway.')
takeaways = [
    ('<a href="#pathways">二つの経路で差の向きが逆</a>でした。保存群と対照群の差を等しく重み付けすると、符号付きで1.65ポイント、絶対値で21.27ポイントです。',
     '<a href="#pathways">The differences have opposite signs.</a> With equal pathway weights the signed difference is 1.65 percentage points and the mean absolute difference is 21.27 points.'),
    ('<a href="#denominator">脳を頭蓋内で保存した30回</a>のうち、記録可能とされたのは10回です。どの標本で各機能を調べたかをたどれます。',
     '<a href="#denominator">Of 30 in situ attempts</a>, 10 were classified as recordable. Trace the samples used for each functional endpoint.'),
    ('<a href="#images">別の研究の電子顕微鏡画像166枚</a>で、評価者と採点基準が判定に与える影響を計算しました。',
     'On <a href="#images">166 electron micrographs in a separate study</a>, we examine the effect of graders and thresholds.'),
]


def signed(v, digits=2):
    return (f'{v:+.{digits}f}' if round(v, digits) else f'{0:.{digits}f}').replace('-', '−')


def long_term(ja):
    def format_group(values):
        avg, sem, slices, mice = values
        return f'{avg:.2f} ± {sem:.2f}<br>({slices} / {mice})'
    samples = {'CA1_slice': ('CA1・切片', 'CA1, slice'),
               'DG_slice': ('歯状回・切片', 'DG, slice'),
               'DG_in_situ': ('歯状回・頭蓋内', 'DG, in situ')}
    rows = [(samples[k][0 if ja else 1], format_group(r['reference']), format_group(r['preserved']),
             signed(r['delta_points'])) for k, r in m['LTP'].items()]
    return table('刺激後51〜60分の応答。平均 ± 標準誤差、括弧は切片数 / マウス数' if ja else
                 'Responses at 51–60 min. Mean ± SEM, with slices / mice in parentheses',
                 ('経路・保存時の状態', '対照（%）', '保存後（%）', '差（ポイント）') if ja else
                 ('Pathway, preparation', 'Control (%)', 'Preserved (%)', 'Gap (points)'), rows)


def weights(ja):
    labels = ('CA1の重み', '符号付きの平均差', '絶対値の平均') if ja else (
        'CA1 weight', 'Mean signed difference', 'Mean absolute difference')
    rows = []
    for r in m['slice_weighting']:
        tag = f'{100 * r["CA1_weight"]:.2f}'.removesuffix('.00') + '%'
        rows.append([tag, signed(r['signed'], 3).rstrip('0').rstrip('.')
                     if r['signed'] else '0', f'{r["absolute"]:.3f}'.rstrip('0').rstrip('.')])
    options = [(a, [b, c]) for a, b, c in rows]
    return (compare('切片の比較でCA1にどれだけ重みを置くか' if ja else 'CA1 weight in the slice comparison',
                    labels[1:], options, 2)
            + table('切片での差のまとめ方（ポイント）' if ja else 'Combining slice differences (percentage points)',
                    labels, rows, True))


def properties(ja):
    labels = ('CA1・対照', 'CA1・切片', '歯状回・対照', '歯状回・切片', '歯状回・頭蓋内') if ja else (
        'CA1 control', 'CA1 slice', 'DG control', 'DG slice', 'DG in situ')
    rows = [(label, q['table_n'], f'{q["resting_mV"]:.2f}'.replace('-', '−'),
             f'{q["capacitance_pF"]:.2f}', f'{q["spike_half_width_ms"]:.2f}')
            for label, q in zip(labels, m['properties'].values())]
    return table('別添表S7の細胞特性の平均' if ja else 'Mean cellular properties from Table S7',
                 ('条件', '表の細胞数', '静止膜電位（mV）', '膜容量（pF）', '発火の半値幅（ms）') if ja else
                 ('Group', 'Cells in table', 'Resting potential (mV)', 'Capacitance (pF)', 'Spike half-width (ms)'),
                 rows)


def grading(ja):
    labels = ('2人とも基準内（保存）', '2人とも基準内（対照）', '判定が分かれた枚数') if ja else (
        'Both within cutoff, stored', 'Both within cutoff, control', 'Split decisions')
    options, rows = [], []
    for key, q in d['dog']['all'].items():
        x, y = q['cryopreserved'], q['control']
        c = f'{key}以下' if ja else f'≤ {key}'
        vals = [f'{s["agree_below_or_at"]}/{s["images"]}' for s in (x, y)] + [f'{x["split"] + y["split"]}/166']
        rows.append([c, *vals])
        options.append((c, vals))
    return (compare('どの評点までを選ぶか' if ja else 'Highest grade to retain', labels, options, 1)
            + table('画像の採点基準を変えた比較' if ja else 'Image counts at each grading threshold',
                    ('評点' if ja else 'Grade', *labels), rows))


def subsets(ja):
    labels = ('灰白質', '白質') if ja else ('Grey matter', 'White matter')
    rows = []
    for label, key in zip(labels, ('grey', 'white')):
        v = d['dog'][key]['2']
        a, b = v['range_after_deletion']
        vals = [f'{100 * v[group]["fraction_by_specimen"]:.1f}%' for group in ('cryopreserved', 'control')]
        rows.append([label, *vals, signed(100*v['gap'], 1),
                     signed(100*a, 1) + (' 〜 ' if ja else ' to ') + signed(100*b, 1)])
    return table('2人とも2以下とした画像の割合。標本を等しく重み付け' if ja else
                 'Percentage rated ≤ 2 by both graders, with equal specimen weights',
                 ('領域', '保存', '対照', '差（ポイント）', '各群1標本を除いた差') if ja else
                 ('Region', 'Stored', 'Control', 'Gap (points)', 'Gap omitting one per arm'), rows)


sections = [
    ('pathways', '新しい刺激に対する長期増強を経路別に読む', 'Long-term potentiation after a new stimulus',
     '<p>Germanらは、ガラス化保存したマウスの脳組織を温めてから刺激しました。ガラス化は、氷の結晶の形成を抑えて低温で組織を保存する方法です。著者らは、神経のつなぎ目で伝わる信号が刺激後も強い状態を保つ「長期増強」を調べました。[[GERMAN2026_VITRIFICATION]]</p>'
     '<p>下の100%は、各標本で増強を引き起こす刺激を与える前の応答です。保存前の値との比較には別の測定が要ります。上の2行は先に切り出して保存した切片、下の1行は頭蓋内で保存後に切り出した切片です。</p>'
     + long_term(True)
     + '<p>図2FのCA1ではシャッファー側枝から、歯状回では内側貫通路から入る信号を調べています。切片の群間差について原著が報告したP値は順に0.072と0.021です。図4Gの歯状回ではP値が0.949でした。表の3行目は図2Fの歯状回の対照平均を共通の参照値に使いました。</p>'
     '<p><strong>何を復元したいのでしょうか。</strong>この結果からは、保存後の回路が新たな入力に応じて変わる様子を調べられます。過去に何を学んだかを知るには、保存前に覚えた内容によって予測が変わる問いが役立ちます。</p>',
     '<p>German and colleagues warmed preserved mouse tissue before stimulating it. Vitrification limits ice crystal formation during cold storage. They tested long-term potentiation, a sustained increase in synaptic response after stimulation.[[GERMAN2026_VITRIFICATION]]</p>'
     '<p>Here, 100% denotes the response before inducing potentiation in each preparation. A comparison with its own pre-storage response would require an additional measurement. The first two rows use tissue sliced before storage. In the last row the brain was preserved within the skull and then sliced.</p>'
     + long_term(False)
     + '<p>Figure 2F tests Schaffer collateral input to CA1 and medial perforant path input to the dentate gyrus (DG). The paper reports P = 0.072 and 0.021 for these slice comparisons. Figure 4G reports P = 0.949 for DG. We use the DG control mean in Figure 2F as a common descriptive reference in row three.</p>'
     '<p><strong>What would we like to recover?</strong> These observations let us study how preserved circuits change in response to new input. To identify past learning, we need a question whose prediction depends on what the animal learned before storage.</p>'),
    ('averaging', '二つの差が打ち消し合う条件', 'How a scalar average can conceal two shifts',
     '<p>本サイトでは、上の切片2行の平均値を使って評価指標を比較しました。各経路の差は保存群から対照群を引いた値です。両経路を同じ重みで足すと、差の平均は（−19.62 ＋ 22.92）÷ 2 で、わずか＋1.65ポイントです。</p>'
     + weights(True)
     + '<p>CA1の重みを22.92 ÷ (22.92 ＋ 19.62) にすると、平均差がちょうどゼロになります。それでも差の絶対値を同じ重みで平均すると約21.14ポイントあります。これは原著の要約値を使った計算例です。各経路の生理学的な重要度は別に決める必要があります。</p>'
     '<p><strong>復元モデルの比較案です。</strong>総合値を使う場合も、入力経路を指定したときの誤差を一緒に残します。どちらの経路でも対照群の反復測定から決めた誤差範囲に収まれば、次は刺激の間隔を変えて試します。</p>',
     '<p>We compare metrics on the first two rows. Subtract control from preserved in each pathway. Equal weights yield a mean of (−19.62 + 22.92) / 2, just +1.65 points.</p>'
     + weights(False)
     + '<p>Weighting CA1 by 22.92 / (22.92 + 19.62) makes the signed mean exactly zero. The same weights give a mean absolute difference of about 21.14 points. This illustration uses published group means. Biological importance would require a separate choice of weights.</p>'
     '<p><strong>Proposed test.</strong> Retain errors by input pathway alongside any aggregate metric. If both lie within an error range established by repeat measurements of controls, vary stimulus timing next.</p>'),
    ('denominator', '30回の保存から、どの標本で機能を測れたか', 'From 30 attempts to individual measurements',
     '<p>頭蓋内で保存した試行を、原著の別添表S5から集計しました。表の最初の7項目が計13回、記録不能が7回、記録可能が10回です。[[GERMAN2026_VITRIFICATION]]</p>'
     '<ul><li>保存工程全体から見ると、記録可能な組織が得られたのは<strong>10/30回（33.3%）</strong>です。</li>'
     '<li>表の最後の2項目に限ると、<strong>10/17回（58.8%）</strong>です。工程の途中で別の転帰になった13回を除いた条件付きの値です。</li>'
     '<li>頭蓋内で保存した後に歯状回の長期増強を測ったのは<strong>4匹の9切片</strong>です。ここで数えているのは試行、個体、切片の三つです。</li></ul>'
     '<p>したがって「全体として何回使えるか」と「測定できた経路で応答がどう変わるか」には、それぞれ別の数値が答えます。個体の記憶を当てられる割合を求めるときは、さらに保存前の課題と同じ個体を追える記録が必要です。</p>',
     '<p>In supplementary Table S5, the first seven outcomes sum to 13 in situ attempts, followed by seven non-recordable and ten recordable attempts.[[GERMAN2026_VITRIFICATION]]</p>'
     '<ul><li>Across the full process, <strong>10/30 attempts (33.3%)</strong> yielded recordable tissue.</li>'
     '<li>Restricting the denominator to the last two categories gives <strong>10/17 (58.8%)</strong>. This conditions on excluding the 13 other outcomes.</li>'
     '<li>The in situ DG potentiation estimate uses <strong>nine slices from four mice</strong>. Attempts, animals and slices are three distinct units.</li></ul>'
     '<p>Different numbers answer how often a usable preparation results and how the measurable pathways respond. Estimating how often an individual memory can be predicted would also require a pre-storage task linked to the same animal.</p>'),
    ('timescales', '1時間後の応答と短い入力列を照合する', 'Compare the hour-scale response with a short train',
     '<p>頭蓋内で保存した歯状回では、長期増強の平均は対照の参照値と0.35ポイント差でした。一方、図4Fでは短い刺激列の2回目以降の相対応答が小さくなりました。同じ入力経路でも、どの時間幅の応答を評価するかで結果が変わります。[[GERMAN2026_VITRIFICATION]]</p>'
     + detail('細胞ごとの電気特性も見る', properties(True)
              + '<p>発火の半値幅は、活動電位がピークの半分を超えている時間です。表S7には頭蓋内で保存した歯状回の細胞数が11とあります。本文の静止膜電位と図4Cの発火では12です。表の数値は表内の個数と組み合わせました。</p>')
     + '<p>本サイトの仮説は、長期増強だけに合わせたモデルでは、短い入力列の途中で誤差が広がるというものです。単発の入力で応答の大きさを合わせ、連続入力を評価に回します。最初の応答からずれる場合は入力の強さと記録の較正を、途中からずれる場合は直前の活動で伝達が変わる仕組みを調べます。</p>',
     '<p>In DG after in situ storage, the mean potentiation differed by 0.35 points from the control reference. In Figure 4F, responses relative to the first were smaller from the second pulse onward in a short train. The readout depends on the timescale, even for the same input pathway.[[GERMAN2026_VITRIFICATION]]</p>'
     + detail('Inspect electrical properties of individual cells', properties(False)
              + '<p>Spike half-width is the duration above half amplitude. Table S7 labels the in situ DG group with 11 cells. The resting potential in the text and firing in Figure 4C use 12. We retain the table’s count with its entries.</p>')
     + '<p>Our hypothesis is that a model matched on long-term potentiation alone will accumulate errors within a brief train. Match amplitudes on single inputs and reserve trains for evaluation. A first-pulse mismatch motivates checking input strength and recording calibration. A later divergence points to mechanisms through which recent activity changes transmission.</p>'),
    ('images', '電子顕微鏡の画像をどの評点まで採用するか', 'Which micrographs would a grading rule retain?',
     '<p>今度は、固定してから低温で保存した試料を調べます。Garroodらは、ヒト3人の脳をコンピューター断層撮影（CT）で追跡しました。深部の白質は灰白質よりゆっくり信号が変わり、276日目には信号がほぼ一様になりました。電子顕微鏡で状態を比較したのはイヌの組織です。[[GARROOD2026_EM]]</p>'
     '<p>ここで使うのは改訂条件で調べたイヌ1頭の12標本です。2人が条件を伏せて、微細構造の保たれ方を1（最良）から5で採点しました。画像ごとに2人の平均をとり、標本ごとにまとめると、低温保存群で2.10、固定液の対照群で2.54です。原著では各群6標本の順位を比較し、P値は0.30でした。</p>'
     '<p>本サイトでは、画像を配線の追跡に回す前の選別を想定しました。採用する評点の上限を変えると、両者がともに採用する画像数と、判定が分かれる画像数はどうなるでしょうか。</p>'
     + grading(True)
     + '<p>上限を2にすると両者が選ぶ画像数には21枚の差があります。3にすると両群とも81枚です。どの上限が役立つかは、画像から細い枝をどれだけ正しく追えたかと突き合わせて決められます。</p>'
     + detail('画像の多い標本に結果が引っ張られないか', subsets(True)
              + '<p>領域ごとに、3標本ずつの各群から1標本を外す9通りを計算しました。灰白質では残す標本によって差の向きが変わります。右端は組み合わせによる変動幅で、母集団の信頼区間とは意味が異なります。</p>'),
     '<p>Now consider cold storage after fixation. Garrood and colleagues followed three human brains with computed tomography (CT). The signal in deep white matter changed more slowly than in grey matter and became approximately uniform by day 276. The electron microscopy comparison used dog tissue.[[GARROOD2026_EM]]</p>'
     '<p>We use the refined arm, with 12 specimens from a single dog. Two blinded graders scored ultrastructural preservation from 1 (best) to 5. Averaging within images and then within specimens gives 2.10 for cold storage and 2.54 for controls kept in fixative. The authors report P = 0.30 for a rank comparison of six specimens per group.</p>'
     '<p>We consider triage before tracing neurites. How many images would both graders keep and how often would the decisions split as the highest acceptable grade changes?</p>'
     + grading(False)
     + '<p>At a cutoff of 2, counts retained by both readers differ by 21. At 3, both arms retain 81 images. The useful threshold depends on tracing accuracy for thin branches in those images.</p>'
     + detail('Check the influence of image counts per specimen', subsets(False)
              + '<p>For each region we dropped one of the three specimens per arm in all nine combinations. For grey matter even the sign can change. The last column is the range over subsets, distinct from a population confidence interval.</p>')),
    ('trace', '画像の評点から配線の追跡精度へ', 'From grades to the accuracy of traced connections',
     '<p><strong>次の比較案です。</strong>採点済みの視野を連続切片に対応付け、評点を伏せて枝の続きを追います。別の読み手が隣の切片も使って確かめた分岐点で、見失った枝と誤ってつないだ枝を分けて数えます。領域と個体を替え、同じ評点から同じ精度を予測できるかを測ります。</p>'
     '<p>精度が安定した範囲では、誤りを<a href="wiring.html#relay">配線図で中継経路をたどる計算</a>に入れ、予測が変わりやすい枝から再確認できます。評点が同じでも領域によって差が出る場合は、枝の太さと切片間の変形を記録に加えます。</p>'
     '<p>長期増強の差は公表された平均値から計算しました。画像判定は<a href="https://github.com/andymckenzie/Aldehyde_based_cryopreservation">著者の採点表</a>から再計算できます。二つの研究は対象と保存法が異なり、ここでは機能と形態を別々に評価します。</p>'
     + run_links('ja', 'preservation', ('R07', 'R02', 'R08')),
     '<p><strong>Next comparison.</strong> Link graded fields to serial sections and trace branches blinded to grade. Have a second reader check branch points using neighbouring sections. Count lost branches separately from false joins. Test whether a grade predicts the same accuracy in other regions and animals.</p>'
     '<p>Where the relationship holds, propagate errors through the <a href="wiring.html#relay">relay analysis</a> to prioritise branches that change predictions. Where accuracy differs by region at the same grade, record branch calibre and between-section distortion.</p>'
     '<p>Potentiation differences use published means. Image decisions can be recalculated from the <a href="https://github.com/andymckenzie/Aldehyde_based_cryopreservation">authors’ rating sheet</a>. These studies use different specimens and storage methods. We assess function and morphology separately.</p>'
     + run_links('en', 'preservation', ('R07', 'R02', 'R08'))),
]
