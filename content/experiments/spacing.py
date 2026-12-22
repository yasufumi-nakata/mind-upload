"""A scaled volume, local gaps and the positions of vesicles."""
d = data('spacing')
g = d['gaps']
v = d['vesicles']
title = ('脳組織の縮みを補正すると、どの距離まで戻せるか',
         'How much of a synapse’s neighbourhood can a volume correction recover?')
lead = ('シナプス密度の差は、組織の体積が変わるだけでも生じます。同じ補正を、隣の膜までの距離や小胞の位置にも使えるでしょうか。マウスの大脳皮質で三つの尺度を比べます。',
        'A change in tissue volume alone can shift synapse density. Could the same correction recover distances to neighbouring membranes or the locations of vesicles? We compare three scales in mouse cortex.')
takeaways = [
    ('<a href="#bulk">体積の差を考慮</a>すると、化学固定群のシナプス密度は凍結固定群の約1.39倍から0.98倍になります。',
     '<a href="#bulk">Allowing for the volume difference</a> takes the chemical-to-cryo synapse density ratio from about 1.39 to 0.98.'),
    ('<a href="#neighbours">周囲の膜まで50 nm未満</a>の測定は凍結固定群で74件中3件です。化学固定群では一様に拡大しても73件中47件あります。',
     'The <a href="#neighbours">nearest membrane was under 50 nm away</a> for 3 of 74 cryo-fixed observations. Even after uniform expansion, 47 of 73 chemically fixed observations meet that cutoff.'),
]


def neighbours(ja):
    labels = ('凍結固定', '化学固定', '化学固定を一様に拡大') if ja else ('Cryo', 'Chemical', 'Uniformly expanded chemical')
    scopes = g['cryo'], g['chemical'], g['chemical_isotropic']
    rows = []
    for cutoff in g['cryo']['below_nm']:
        label = f'{cutoff} nm未満' if ja else f'< {cutoff} nm'
        values = [f'{s["below_nm"][cutoff]}/{s["n"]}' for s in scopes]
        rows.append([label, *values])
    control = compare('膜がどの距離にあるときに数えるか' if ja else 'Nearest membrane cutoff',
                      labels, [(r[0], r[1:]) for r in rows], 1)
    return control + table('シナプスの縁から最も近い膜までの距離' if ja else
                           'Distance from the synaptic edge to the closest membrane',
                           ('距離' if ja else 'Distance', *labels),
                           [[r[0].replace('<', '&lt;'), *r[1:]] for r in rows], True)


def shells(ja):
    rows = []
    for i in range(5):
        a, b = [v[k]['cumulative'][i] for k in ('cryo', 'chemical')]
        rows.append([f'{(i + 1)*30} nm', f'{a:.2f}', f'{b:.2f}', f'{a/b:.2f}'])
    cols = ('合計する範囲', '凍結固定', '化学固定', '凍結 / 化学') if ja else (
        'Distance limit', 'Cryo', 'Chemical', 'Cryo / chemical')
    return table('シナプス前膜からの距離と小胞の累積密度（個/µm）' if ja else
                 'Cumulative vesicles per µm by distance from the presynaptic membrane',
                 cols, rows, True)


sections = [
    ('bulk', '単位体積あたりのシナプス数を換算する', 'Rescale the number of synapses per unit volume',
     '<p>Korogodらは、マウスの体性感覚野で新鮮な切片と化学固定した切片の寸法を比較しました。化学固定後の体積は約3割小さいと報告しています。別の比較では、電子顕微鏡でシナプス密度を測りました。化学固定した組織では、凍結固定した組織より高い密度です。著者らはこの違いを組織の収縮と結び付けました。[[KOROGOD2015_FIXATION]]</p>'
     '<p><strong>本サイトでの換算です。</strong>図1の明細から、化学固定群の寸法を新鮮な切片の寸法で割ります。皮質の厚さで0.847倍、前後方向で0.827倍、左右方向と対角線を含む測定で1.004倍です。著者の概算にならい、3比率を掛けた0.703を体積比の目安にしました。</p>'
     '<p>図2の各群4匹の明細から求めた平均密度は、化学固定群で0.8700個/µm³、凍結固定群で0.6275個/µm³です。シナプスの個数が保たれ、凍結固定で新鮮な切片と同じ体積になると仮定します。化学固定群を元の体積に換算すると、0.8700 × 0.703 ≈ <strong>0.612個/µm³</strong>です。</p>'
     '<p>二つの群の値は近づきます。寸法には皮質全体、密度には細胞体と血管を避けた場所を使っているため、この一致は大きさの目安です。次は局所の距離でも同じ換算が役立つかを調べます。</p>',
     '<p>Korogod and colleagues compared fresh and chemically fixed mouse somatosensory cortex and reported about 30% less volume after chemical fixation. A separate electron microscopy comparison found higher synapse density with chemical than with cryo fixation. The authors related that difference to tissue shrinkage.[[KOROGOD2015_FIXATION]]</p>'
     '<p><strong>Site calculation.</strong> In Figure 1 data, chemical-to-fresh mean ratios are 0.847 for cortical depth, 0.827 along the rostrocaudal axis and 1.004 for the mediolateral set including diagonals. Following the paper’s approximation, multiply the three ratios for a volume proxy of 0.703.</p>'
     '<p>Mean densities from Figure 2, four mice per group, are 0.8700 and 0.6275 synapses/µm³ under chemical and cryo fixation respectively. Assume the number of synapses stays fixed and cryo fixation preserves the fresh volume. Returning the chemical estimate to that volume gives 0.8700 × 0.703 ≈ <strong>0.612 synapses/µm³</strong>.</p>'
     '<p>The values approach one another. Dimensions cover the cortex, while counts avoid cell bodies and vessels. This is a scale check. We next ask whether a similar correction captures local spacing.</p>'),
    ('neighbours', '同じ補正を隣の膜までの距離で試す', 'Test the correction on nearest-membrane distances',
     '<p>シナプスの縁から周囲の最も近い細胞膜までの距離を調べます。一様に縮むと仮定したとき、長さの比は体積比の立方根で約0.889です。これは比較用に置いた仮定で、実際の収縮率は測る方向で違います。</p>'
     '<p>図2の明細で化学固定群の平均は53.0 nmです。0.889で割っても59.6 nmで、凍結固定群の165.8 nmと隔たりがあります。近い距離にある件数でも差を確かめられます。各群の測定は3匹から得られました。[[KOROGOD2015_FIXATION]]</p>'
     + neighbours(True)
     + '<p>50 nmは、近くに膜があると数えるための例です。伝達物質が届く範囲を予測するには、細胞間の空間のつながりや、伝達物質を回収する仕組みも必要になります。</p>'
     + detail('原著の集計欄とセルから計算した値を比べる',
              '<p>図2のC28〜C100を平均すると53.03 nm、集計欄C104は53.43 nmです。図1の凍結固定群の細胞外空間はK10〜K13の平均で15.85%、集計欄L17では15.45%です。化学固定群はどちらも2.47%です。</p>'
              '<p>ここでは明細を使いました。集計欄の53.43 nmを一様に拡大した値も約60.1 nmです。全体の体積を戻すだけでは局所の間隔に差が残るという読み方は共通です。</p>'),
     '<p>Measure the distance from the synaptic edge to the nearest surrounding cell membrane. Uniform shrinkage would give a linear factor of approximately 0.889, the cube root of our volume ratio. This is a comparison model. The measured shrinkage varies by axis.</p>'
     '<p>The chemical mean is 53.0 nm in the Figure 2 rows. Dividing by 0.889 gives 59.6 nm, still far from the cryo mean of 165.8 nm. Count short distances to see the difference another way. Each group includes measurements from three mice.[[KOROGOD2015_FIXATION]]</p>'
     + neighbours(False)
     + '<p>The 50 nm cutoff is an example of how to count nearby membranes. Predicting transmitter spread would also require extracellular paths and uptake mechanisms.</p>'
     + detail('Compare workbook rows with summary cells',
              '<p>The mean of C28–C100 in Figure 2 is 53.03 nm. C104 reports 53.43 nm. Cryo extracellular space in Figure 1 averages 15.85% over K10–K13. L17 reports 15.45%. Both estimates for chemically fixed tissue are 2.47%.</p>'
              '<p>We use the rows. Expanding the 53.43 nm summary instead gives about 60.1 nm. Either calculation leaves a local spacing difference after bulk correction.</p>')),
    ('vesicles', '小胞を膜から何nmまで数えるか', 'How far from the membrane should we count vesicles?',
     '<p>シナプス小胞は、神経伝達物質を包む小さな袋です。原著の図5は、放出側の膜から30 nm刻みで小胞の分布を比べています。各群3匹から得たデータです。[[KOROGOD2015_FIXATION]]</p>'
     '<p>本サイトでは、著者が長さあたりに換算した密度を、膜に近い区間から順に合計しました。凍結固定群の34行と化学固定群の35行を、それぞれ群内で等しく重み付けしました。</p>'
     + shells(True)
     + '<p>150 nmまで数えると両群とも約38個/µmです。一方、最初の30 nmでは約3.49倍の差があります。最初の区間に小胞がない測定は、凍結固定群で34件中2件、化学固定群で35件中14件でした。</p>'
     '<p><strong>本サイトの推論です。</strong>小胞の総数から次の放出を推定するモデルと、膜の近くにある数も使うモデルでは、画像に求める精度が変わります。距離が近い小胞のうち実際に放出できる割合は、機能の記録で較正する量です。</p>',
     '<p>Synaptic vesicles are small packets containing neurotransmitter. Figure 5 compares their distribution in 30 nm bins from the release side of the synapse, using three mice per group.[[KOROGOD2015_FIXATION]]</p>'
     '<p>We accumulate the authors’ length-normalised densities from the nearest bin outwards and average the 34 cryo and 35 chemical rows with equal weights within each group.</p>'
     + shells(False)
     + '<p>Both groups have about 38 vesicles/µm out to 150 nm. Within the first 30 nm the ratio is about 3.49. That bin is empty in 2 of 34 cryo rows and 14 of 35 chemical rows.</p>'
     '<p><strong>Site inference.</strong> A release model using total counts and one also using near-membrane counts place different demands on image precision. The fraction of nearby vesicles ready to release requires calibration against functional recordings.</p>'),
    ('test', '用意した標本ごとに補正を確かめる', 'Calibrate for the preparation in use',
     '<p>Idziakらの培養海馬切片では、固定前と90分後の同じ組織を調べられました。図2では、細胞外空間の割合と幅は観察中に比較的安定していました。図4で変化したスパインの幅と比べると、同じ標本の中でも確かめるべき量が違います。[[IDZIAK2023_PAIRED]]</p>'
     '<p>皮質と培養海馬、血管を通す固定と切片を浸す固定、電子顕微鏡と光学顕微鏡では、測定する条件が違います。二つの研究から、共通の倍率を当てはめる前に、どこで補正が効くかを調べる理由が分かります。</p>'
     '<p><strong>次に比べるモデルです。</strong>同じ部位で、全体の寸法だけを合わせたモデルと、膜間の距離や小胞の分布も使うモデルを作ります。最初の入力への応答を合わせ、<a href="preservation.html#timescales">短い刺激列の途中の応答</a>で比較します。改善が続く量を、<a href="spines.html#assignment">スパインごとの情報</a>とともに保存候補に加えます。</p>'
     + run_links('ja', 'spacing', ('R01', 'R03', 'R04', 'R07')),
     '<p>Idziak and colleagues followed the same cultured hippocampal tissue before and 90 minutes after fixation. In Figure 2, extracellular fraction and width remained relatively stable over that interval. The change in spine width in Figure 4 makes the choice of readout important even within a preparation.[[IDZIAK2023_PAIRED]]</p>'
     '<p>Cortex and cultured hippocampus, perfusion and immersion, and electron and light microscopy differ in several ways. Together these results motivate testing which measurements a correction actually recovers before transferring a scale factor.</p>'
     '<p><strong>Next comparison.</strong> At the same sites, compare models matched on overall dimensions with models also using gaps and vesicle distribution. Match the first response and evaluate <a href="preservation.html#timescales">responses within short trains</a>. Retain features that consistently help, along with <a href="spines.html#assignment">spine-specific measurements</a>.</p>'
     + run_links('en', 'spacing', ('R01', 'R03', 'R04', 'R07'))),
]
