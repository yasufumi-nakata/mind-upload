"""Swap the scan supplying the proxy without altering the selected nuclei."""
d = data('across')
title = ('配線を同じに保ち、活動を測る回だけを替える', 'Keep the wiring fixed and switch recording sessions')
lead = ('記録が抜けた場所で周囲の細胞が役立つのは、一緒に測ったからでしょうか。2回とも見つかった細胞を使い、同時に記録した条件と撮像を替えた条件を比べます。',
        'Do neighbouring cells help because they were recorded together? Use cells found in both scans to compare signals from the same scan with signals from another scan.')
takeaways = [
    ('<a href="#exchange">2回とも追える426細胞</a>で、接続相手を使える送り手は41細胞です。',
     'Of <a href="#exchange">426 cells tracked twice</a>, 41 are senders with recorded partners.'),
    ('<a href="#choice">撮像を替えたとき</a>、同じ細胞の記録は、受け手の記録に比べ41例中38例で高い相関を示しました。',
     '<a href="#choice">Across scans</a>, the same cell’s trace beat the recipient estimate for 38 of 41 senders.'),
]
names = {'4_7-7_5': 'A / B', '4_7-8_5': 'A / C', '7_5-8_5': 'B / C'}


def results(ja, field):
    rows = []
    for code, p in d.items():
        for which, label in [('within', ('同じ回', 'Within')), ('across', ('別の回', 'Across'))]:
            r = p[field][which]
            rows.append([names[code], p['complete'], label[not ja],
                         *(f'{r[k]["median"]:.3f}' for k in ('recipients', 'matched', 'nearest')),
                         f'{r["same"]["median"]:.3f}' if which == 'across' else '—'])
    title = ('送り手ごとに二つの方向の相関を平均してから、中央値を求めました。' if ja else
             'Medians across senders after averaging the two directions for each sender.')
    if field == 'centered':
        title = ('各映像の時間平均を引いた後の相関の中央値' if ja else
                 'Median correlations after subtracting the mean within each movie')
    return table(title, ('撮像', '送り手の数', '記録', '受け手', '受け手の近所', '送り手の近所', '送り手自身') if ja else
                 ('Scans', 'Senders', 'Source', 'Recipients', 'Near recipients', 'Near sender', 'Sender itself'), rows)


sections = [
    ('exchange', '同じ細胞の記録で四つの組を作る', 'Make four assignments using the same cells',
     '<p>マウスの視覚野では、<a href="partners.html">記録の抜けた送り手に近い細胞</a>が推定に役立ちました。近くの細胞は視野の近い場所に反応することがあります。同じ撮像中の体の状態や、近くの蛍光の混入も考えられます。そこで、記録を取った回を替えても利点が残るかを調べます。[[6TNZ57MZ]][[ADD197]][[DING2025_WIRING]]</p>'
     '<p>本サイトで使う3回の撮像をA（4 / 7）、B（7 / 5）、C（8 / 5）と呼びます。AとCでは、両方に対応する核は426個です。この中に、送り手41細胞から受け手への145組、計160件のシナプス検出があります。</p>'
     '<ul><li><strong>同じ回</strong>。AでAの送り手を、CでCの送り手を補います。</li><li><strong>別の回</strong>。Aの記録でCの送り手を、Cの記録でAの送り手を補います。</li></ul>'
     '<p>どの組でも受け手と比較相手は同じ細胞に固定します。相手の数は送り手ごとにそろえます。受け手の近所は同じ領域で核の距離を合わせます。送り手の近所は送り手の核に近い順です。両方とも送り手と直接の受け手を除きます。</p>',
     '<p><a href="partners.html">Cells close to a masked sender</a> helped estimate its activity. Nearby neurons may respond to nearby visual locations. Shared behavioural state and fluorescence contamination during a scan are also possible. We test how far the advantage survives a scan change.[[6TNZ57MZ]][[ADD197]][[DING2025_WIRING]]</p>'
     '<p>We use scans A (4 / 7), B (7 / 5) and C (8 / 5). A and C share 426 nuclei, including 41 senders with 145 directed pairs and 160 synapse detections.</p>'
     '<ul><li><strong>Within.</strong> Estimate the A sender from A and the C sender from C.</li><li><strong>Across.</strong> Estimate the C sender from A and the A sender from C.</li></ul>'
     '<p>Fix recipients and controls across all four assignments. Use the same number per sender. For each recipient, match the area and minimize distances between nuclei. For the sender, take the closest nuclei. Both pools exclude the sender and its direct recipients.</p>'),
    ('choice', '撮像を替えて残る相関', 'Which correlations carry across scans?',
     '<p>AとCの41例で、受け手の記録から得る相関の中央値は同じ回で0.090、別の回で0.049です。送り手の近所では0.135と0.101です。別の回でも、送り手の近所の方が41例中25例で高くなりました。</p>'
     + results(True, 'all_movies')
     + '<p>送り手自身を別の回に測っていれば、AとCの相関の中央値は<strong>0.524</strong>です。41例中38例で、別の回の受け手から補うより高い相関を得られました。同じ回の送り手自身は答えなので、表では横線としました。</p>'
     + detail('映像の平均を引く方法と、標本数の読み方',
              '<p>映像ごとの反応の強弱を除くため、各細胞で映像1本ずつ平均を引いてから、6本を合わせて長さを1にします。AとCで別の回の送り手自身を使うと、相関の中央値は0.489です。</p>'
              + results(True, 'centered')
              + '<p>撮像の組で共通の細胞数が変わります。AとBで200細胞、BとCで267細胞からそれぞれ8細胞、17細胞の送り手を選びました。すべて同じ1匹で、一つの細胞が複数の比較に登場します。</p>')
     + '<p>近所の利点の一部は、別の撮像でも観測できます。次に、視野内の位置や応答の再現性もそろえた相手を用意すれば、何を保存するとその差が縮むかを調べられます。新しい映像への転用は<a href="movies.html">選択と採点に使う映像を分ける試験</a>へ進みます。</p>'
     + run_links('ja', 'across', ('R03', 'R04', 'R11')),
     '<p>Among 41 A/C senders, median correlation from recipients is 0.090 within scans and 0.049 across scans. Cells near the sender yield 0.135 and 0.101. Across scans, the sender’s neighbours score higher in 25 of 41 cases.</p>'
     + results(False, 'all_movies')
     + '<p>The sender’s own trace from the other scan yields a median correlation of <strong>0.524</strong>. It beats the other scan’s recipient estimate for 38 of 41 senders. The sender’s own record within the scan is the answer, shown by a dash.</p>'
     + detail('Removing movie means and counting senders',
              '<p>Subtract each cell’s time average separately for each movie, then normalize over all six movies. Median A/C correlation for the same sender is 0.489.</p>'
              + results(False, 'centered')
              + '<p>Shared coverage changes with the pair of scans. A and B yield 8 senders among 200 cells. B and C yield 17 among 267. All observations come from one mouse. A cell can appear in more than one comparison.</p>')
     + '<p>Part of the neighbourhood advantage is visible across scans. Controls matched for visual location and response reliability could identify which retained features close the gap. To test transfer across movies, <a href="movies.html">separate movies used for selection from those used for scoring</a>.</p>'
     + run_links('en', 'across', ('R03', 'R04', 'R11'))),
]
