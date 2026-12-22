"""Leave out one sender at a time and compare recipient and spatial controls."""
d = data('partners')
title = ('記録の抜けた細胞を、接続相手と近所のどちらから補うか',
         'Can connected cells or neighbours better fill a gap in a recording?')
lead = ('同じマウスの配線図と映像への応答を重ねます。送り手を1細胞ずつ隠し、受け手を選ぶ利点を二つの場所で確かめます。',
        'Combine wiring and movie responses from one mouse. Mask each sender in turn and compare its recipients with two groups of neighbours.')
takeaways = [
    ('<a href="#place">219細胞のうち152細胞</a>で、受け手からの推定は受け手の近所を上回ります。送り手の近所を上回るのは94細胞です。',
     'For <a href="#place">152 of 219 cells</a>, recipients outperform their own neighbours. They beat the sender’s neighbours for 94 cells.'),
    ('<a href="#mask">送り手自身が混ざる</a>と、同じ重み付けでも相関の中央値は0.185から0.904に変わります。',
     '<a href="#mask">Letting the sender back in</a> raises the median correlation from 0.185 to 0.904 under the same weighting rule.'),
]
labels = {
    'selected': ('受け手全員を等しく', 'Recipients, equal weights'),
    'matched': ('受け手の近所', 'Near recipients'),
    'nearest': ('送り手の近所', 'Near sender'),
    'population': ('送り手以外の全細胞', 'All other cells'),
    'weighted': ('受け手を接触数で重み付け', 'Recipients by contact count'),
    'rotated': ('受け手の映像順をずらす', 'Recipients, movies rotated'),
}
panels = {
    'all': ('受け手が1細胞以上', 'At least one recipient'),
    'min5': ('5細胞以上', 'At least five'),
    'min10': ('10細胞以上', 'At least ten'),
    'min20': ('20細胞以上', 'At least twenty'),
    'listed': ('Dingらの表1に掲載', 'In Ding et al. Table 1'),
    'others': ('同表以外の送り手', 'Other senders'),
}


def scores(ja):
    rows = []
    for name, label in labels.items():
        a = d['all'][name]
        rows.append((label[not ja], f'{a["median"]:.3f}', '—' if name == 'selected' else
                     f'{a["baseline_higher"]} / {a["baseline_lower"]} / {a["n"] - a["baseline_higher"] - a["baseline_lower"]}'))
    return table('219細胞を一つずつ隠した結果。最後の列は、受け手を等しく扱う方が高い、低い、同点の順です。' if ja else
                 'Mask 219 senders one at a time. The last column counts when equal recipient weighting scores higher, lower or ties.',
                 ('推定に使う記録', '相関の中央値', '高い / 低い / 同点') if ja else
                 ('Signals used', 'Median correlation', 'Higher / lower / tied'), rows)


def sensitivity(ja):
    rows = []
    for name, label in panels.items():
        group = d[name]
        rows.append((label[not ja], f'{group["senders"]}',
                     *(f'{group[k]["median"]:.3f}' for k in ['selected', 'matched', 'nearest'])))
    head = ('条件', '送り手の数', '受け手', '受け手の近所', '送り手の近所') if ja else (
        'Group', 'Senders', 'Recipients', 'Near recipients', 'Near sender')
    return (compare('含める送り手を選ぶ' if ja else 'Choose which senders to include',
                    head[1:], [(a[0], a[1:]) for a in rows])
            + table('条件ごとの相関の中央値。上の4行は標本が重なります。' if ja else
                    'Median correlations. The first four samples overlap.', head, rows))


sections = [
    ('records', '同じマウスの配線と映像の記録を重ねる', 'Link anatomy and movies in one mouse',
     '<p>Dingらは、映像への応答が似た細胞に接続が多いことを示しました。これを使って、一つの記録が抜けたときの波形を推定してみます。配線は記録を選ぶために使います。推定には受け手の実測記録も必要です。[[DING2025_WIRING]]</p>'
     '<p>本サイトでは、MICrONSのマウス1匹で<a href="readout.html">3回の撮像と6本の映像</a>を使います。版1507の配線図に対応する2,879個の核から、記録のある受け手を持つ送り手が219個見つかりました。送り手から受け手への組は4,256組、シナプスの検出は4,761件です。[[6TNZ57MZ]][[ADD197]]</p>'
     '<ol><li>各撮像で、カルシウム信号から推定した活動を映像ごとに反復平均します。冒頭10時点を除き、6本分の計1,740時点をつなぎます。</li><li>平均を引き、波形の二乗和を1にそろえます。複数の撮像があれば、撮像ごとの波形を足して再び長さを1にします。</li><li>送り手の全記録を隠します。配線表で直接の受け手を選び、その平均波形と隠した波形のピアソン相関係数を計算します。</li></ol>'
     '<p>この試験では同じ刺激に対する記録の欠けた部分を補います。受け手と送り手の両方に影響する視覚刺激や、同じ撮像で共有する変動も相関に入ります。</p>',
     '<p>Ding et al. found that cells with similar visual responses connect preferentially. Can we use this to impute a missing waveform? Wiring selects the records. Imputation also requires recordings of the recipients.[[DING2025_WIRING]]</p>'
     '<p>We took <a href="readout.html">three scans and six movies</a> from one MICrONS mouse. Of 2,879 nuclei mapped to the wiring in release 1507, 219 had at least one recorded recipient. We counted 4,256 directed pairs and 4,761 synapse detections.[[6TNZ57MZ]][[ADD197]]</p>'
     '<ol><li>Within each scan, average activity inferred from calcium signals over repeats of each movie. Drop the first ten samples of each movie and join the remaining 1,740 samples.</li><li>Centre each trace and scale it to unit sum of squares. For a nucleus in multiple scans, sum the normalized traces and normalize the result again.</li><li>Hide every record of the sender. Use the wiring table to select direct recipients. Score their mean trace against the hidden trace by Pearson correlation.</li></ol>'
     '<p>This fills gaps for the same stimuli. Correlation can reflect a shared stimulus or fluctuations common to a scan.</p>'),
    ('place', '比較する細胞をどこから選ぶか', 'Which neighbourhood supplies the comparison?',
     '<p>送り手Aが、離れた場所のBとCに入力するとします。BとCのそばから1細胞ずつ選ぶと、行き先が近い場合の比較になります。Aのそばから2細胞選ぶと、記録の抜けた場所で周囲を使う方法と比べられます。</p>'
     + scores(True)
     + '<p>受け手は、受け手の近所に比べて219細胞中152細胞で高く、細胞ごとに引いた差の中央値は+0.045でした。送り手の近所と比べると94細胞で高く、差の中央値は−0.026です。<strong>配線上の相手を知る価値は、すでにどこを測れたかで変わります。</strong></p>'
     + detail('受け手と同じ数の比較相手を選ぶ方法',
              '<p>どちらの対照群も、送り手自身とその直接の受け手を外します。受け手の近所では、各受け手と同じ視覚野の区分で、記録のある撮像の組も同じ細胞を選びました。核の間の三次元距離の合計が最小になるよう、重複を避けて割り当てます。距離の中央値は21.2 µmです。</p>'
              '<p>送り手の近所では、残った全候補から送り手の核に近い順に選びます。領域と撮像の組は自由です。別の対照として、受け手の平均波形を映像1本分ずらしました。軸索をどこまで調べたかで表に出る相手が変わるため、比較相手にも実際には接続があり得ます。</p>')
     + sensitivity(True)
     + '<p>一つの送り手で数えた受け手の中央値は15細胞です。下限を変えると送り手も変わります。そこで次は<a href="sampling.html">同じ165細胞で使う記録の数だけを変えます</a>。</p>',
     '<p>Suppose A projects to distant B and C. Pick one cell near each of B and C to compare similar destinations. Pick two near A to test a local way to fill the gap.</p>'
     + scores(False)
     + '<p>Recipients beat cells near the recipients for 152 of 219 senders, with a median paired difference of +0.045. Against cells near the sender, they win for 94, with a median paired difference of −0.026. <strong>The value of knowing the partners depends on where recordings are already available.</strong></p>'
     + detail('How to choose the same number of controls',
              '<p>Both control pools exclude the sender and all its observed direct recipients. For each recipient, match the visual area label and the set of available scans. Minimize total three-dimensional distance between nuclei without reusing controls within a sender. Median displacement is 21.2 µm.</p>'
              '<p>For the sender’s neighbourhood, select the closest remaining nuclei to the sender, allowing any area or scan set. As another control, rotate the mean recipient waveform by one movie. Coverage of axonal branches varies, so controls may have unobserved connections.</p>')
     + sensitivity(False)
     + '<p>The median sender has 15 recipients. Changing the minimum changes the senders. Next, <a href="sampling.html">vary the number of recordings while retaining the same 165 senders</a>.</p>'),
    ('mask', '隠した波形が答えに混ざるとき', 'What if the hidden signal re-enters the estimate?',
     '<p>配布表の2,089,627件中、送り手と受け手の構造の識別番号が一致する行は32,997件です。両端が同じ番号になる生物学的・技術的な理由は複数考えられます。この課題では、どの理由でも隠した波形そのものが答えに入ります。</p>'
     '<p>そこで、同じ番号の行と受け手の番号が0の1件を除きました。検算用に219細胞に関わる同じ番号の2,935行だけを戻すと、接触数で重み付けした相関の中央値が0.185から0.904まで上がります。218細胞にこの影響がありました。</p>'
     '<p>別の記録に含まれる変動も切り分けるため、<a href="across.html">同じ配線を保って撮像だけを入れ替えます</a>。その後、元の細胞をどこまで再現できたかを試すには、入力を変えた際の応答を独立に測る必要があります。</p>'
     + run_links('ja', 'partners', ('R04', 'R05', 'R11')),
     '<p>In 32,997 of 2,089,627 rows, sender and recipient have the same structural identifier. There are several possible biological or technical explanations. In this task any such row reintroduces the hidden waveform.</p>'
     '<p>We removed equal identifiers and one row with a zero recipient ID. As a leakage check, we restored only the 2,935 equal-ID rows for these senders. Median correlation with contact-count weighting rose from 0.185 to 0.904. This affected 218 senders.</p>'
     '<p>To examine shared variability, <a href="across.html">exchange scans while keeping the wiring fixed</a>. Testing recovery of a cell’s input–output function would then require independent measurements under altered inputs.</p>'
     + run_links('en', 'partners', ('R04', 'R05', 'R11'))),
]
