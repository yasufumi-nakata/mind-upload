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
    ('<a href="#priority">あと2個の核から波形を補えるとしたら</a>、どの2個で最も多くの比較がそろうかを計算しました。',
     '<a href="#priority">If we could recover two more traces</a>, which two would complete the most comparisons?'),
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


def availability(ja):
    rows = []
    for key, name in names.items():
        c = d[key]['coverage']
        rows.append([name, c['manual'], c['only_first'], c['only_second'], c['both'], c['needed_nuclei']])
    return table('両方で手作業の対応がある核を、配布された応答の列で分けました。' if ja else
                 'Nuclei manually matched in both scans, grouped by availability of released responses.',
                 ('撮像', '手作業', '前者のみ', '後者のみ', '両方', '比較に必要な追加数') if ja else
                 ('Scans', 'Manual', 'First only', 'Second only', 'Both', 'Extra nuclei needed'), rows)


def targets(ja):
    rows = []
    for item in d['4_7-8_5']['coverage']['priorities']:
        scan = 'A (4 / 7)' if item['needed_in'] == 'first' else 'C (8 / 5)'
        role = ('送り手', 'Sender') if item['is_sender'] else ('受け手', 'Recipient')
        rows.append([item['nucleus'], scan, role[not ja], ', '.join(map(str, item['for_senders']))])
    return table('MICrONS版1507の核番号（target_id）。右端は、その波形があれば比較がそろう送り手です。' if ja else
                 'Nucleus identifiers (target_id) in MICrONS release 1507. The last column lists the senders each trace would complete.',
                 ('核番号', '波形を探す撮像', '役割', '該当する送り手の核番号') if ja else
                 ('Nucleus', 'Scan to revisit', 'Role', 'Sender nuclei'), rows)


def distribution(ja):
    counts = d['4_7-8_5']['coverage']['two_trace_gains']
    label = ('追加の比較', '核の組数') if ja else ('Added tests', 'Pairs of nuclei')
    values = ', '.join(f'{k} → {v}' for k, v in counts.items())
    description = ('増える比較の数と、それに該当する核の組数。' if ja else
                   'Additional complete comparisons and the number of nucleus pairs giving that gain. ') + values
    bars = [f'<text x="4" y="18">{label[0]}</text><text x="326" y="18" text-anchor="end">{label[1]}</text>']
    for i, (gain, n) in enumerate(counts.items()):
        y = 43 + 31 * i
        width = 230 * n / max(counts.values())
        bars.append(f'<text x="23" y="{y+5}" text-anchor="middle">{gain}</text>'
                    f'<rect x="45" y="{y-8}" width="{width:.2f}" height="16" fill="var(--accent)"/>'
                    f'<text x="325" y="{y+5}" text-anchor="end">{n}</text>')
    caption = ('32個から2個を選ぶ496通りです。300通りでは、波形がそろう送り手は35細胞のままです。'
               '4例増えて39細胞になるのは1通りです。' if ja else
               'Of 496 ways to choose two of 32 nuclei, 300 leave the count at 35 senders. '
               'One pair adds four comparisons and brings the count to 39.')
    return ('<figure class="ex-figure"><svg class="ex-trend" role="img" viewBox="0 0 330 186" '
            f'aria-label="{description}" data-no-terms="true" xmlns="http://www.w3.org/2000/svg">'
            + ''.join(bars) + f'</svg><figcaption>{caption}</figcaption></figure>')


def priority(ja):
    c = d['4_7-8_5']['coverage']
    labels = (('配線で選ぶとそろう数', '無作為の平均', '配線で選んだ後の残り') if ja else
              ('From wiring', 'Random mean', 'Still missing after prioritizing'))
    choices = []
    for row in c['curve']:
        if row['n'] > c['needed_nuclei'] and row['n'] != len(c['curve']) - 1:
            continue
        count = row['prioritized']
        choices.append((str(row['n']), [str(count), f'{row["uniform_mean"]:.2f}', str(c['manual_senders'] - count)]))
    return (compare('AとCで補う核の数' if ja else 'Nuclei to recover for A and C', labels, choices, 2)
            + table('44細胞のうち、比較に使う波形がそろう送り手の数。最後の列は波形をさらに必要とする送り手です。' if ja else
                    'Senders with every required trace, out of 44. The last column counts senders still missing a trace.',
                    ('追加する核' if ja else 'Added nuclei', *labels), [[key, *v] for key, v in choices]))


terms = 'https://www.microns-explorer.org/terms-and-conditions'
policy = 'https://www.microns-explorer.org/citation-policy'
sections = [
    ('exchange', '同じ細胞の記録で四つの組を作る', 'Make four assignments using the same cells',
     '<p>マウスの視覚野では、<a href="partners.html">記録の抜けた送り手に近い細胞</a>が推定に役立ちました。近くの細胞は視野の近い場所に反応することがあります。同じ撮像中の体の状態や、近くの蛍光の混入も考えられます。そこで、記録を取った回を替えても利点が残るかを調べます。[[6TNZ57MZ]][[ADD197]][[DING2025_WIRING]]</p>'
     '<p>本サイトで使う3回の撮像をA（4 / 7）、B（7 / 5）、C（8 / 5）と呼びます。手作業でAとCの両方に対応付けた核は458個です。両方の<a href="readout.html#numbers">活動記録に列がある核</a>は426個です。この中に、送り手41細胞から受け手への145組、計160件のシナプス検出があります。</p>'
     '<ul><li><strong>同じ回</strong>。AでAの送り手を、CでCの送り手を補います。</li><li><strong>別の回</strong>。Aの記録でCの送り手を、Cの記録でAの送り手を補います。</li></ul>'
     '<p>どの組でも受け手と比較相手は同じ細胞に固定します。相手の数は送り手ごとにそろえます。受け手の近所は同じ領域で核の距離を合わせます。送り手の近所は送り手の核に近い順です。両方とも送り手と直接の受け手を除きます。</p>',
     '<p><a href="partners.html">Cells close to a masked sender</a> helped estimate its activity. Nearby neurons may respond to nearby visual locations. Shared behavioural state and fluorescence contamination during a scan are also possible. We test how far the advantage survives a scan change.[[6TNZ57MZ]][[ADD197]][[DING2025_WIRING]]</p>'
     '<p>We use scans A (4 / 7), B (7 / 5) and C (8 / 5). Manual assignments link 458 nuclei across A and C. Of these, 426 have <a href="readout.html#numbers">response columns</a> in both scans. Among them we find 41 senders with 145 directed pairs and 160 synapse detections.</p>'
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
     + '<p>近所の利点の一部は、別の撮像でも観測できます。次に、視野内の位置や応答の再現性もそろえた相手を用意すれば、何を保存するとその差が縮むかを調べられます。新しい映像への転用は<a href="movies.html">選択と採点に使う映像を分ける試験</a>へ進みます。</p>',
     '<p>Among 41 A/C senders, median correlation from recipients is 0.090 within scans and 0.049 across scans. Cells near the sender yield 0.135 and 0.101. Across scans, the sender’s neighbours score higher in 25 of 41 cases.</p>'
     + results(False, 'all_movies')
     + '<p>The sender’s own trace from the other scan yields a median correlation of <strong>0.524</strong>. It beats the other scan’s recipient estimate for 38 of 41 senders. The sender’s own record within the scan is the answer, shown by a dash.</p>'
     + detail('Removing movie means and counting senders',
              '<p>Subtract each cell’s time average separately for each movie, then normalize over all six movies. Median A/C correlation for the same sender is 0.489.</p>'
              + results(False, 'centered')
              + '<p>Shared coverage changes with the pair of scans. A and B yield 8 senders among 200 cells. B and C yield 17 among 267. All observations come from one mouse. A cell can appear in more than one comparison.</p>')
     + '<p>Part of the neighbourhood advantage is visible across scans. Controls matched for visual location and response reliability could identify which retained features close the gap. To test transfer across movies, <a href="movies.html">separate movies used for selection from those used for scoring</a>.</p>'),
    ('coverage', '記録が片方だけにある32個の核を追う', 'Follow the 32 nuclei with a trace in only one scan',
     '<p>次に、配線を使って再点検する記録を絞ります。対象は、手作業でAとCの両方に対応付けた458個の核です。配布された波形がAだけにあるのは15個、Cだけにあるのは17個です。ここでは各核について、片方の撮像で波形を一つ補えると仮定します。</p>'
     '<p><strong>本サイトの再集計です。</strong> MICrONS版1507の校正対象になった軸索から、この458個の間で検出された接続をたどります。送り手は44細胞で、受け手との組は163組です。各送り手と、この範囲で見つかった直接の受け手全ての波形を両方の撮像でそろえることを目標にします。[[6TNZ57MZ]][[ADD197]]</p>'
     '<ul><li><strong>35細胞</strong>では、使う波形がすでにそろっています。</li>'
     '<li><strong>6細胞</strong>では、現在の推定に使える受け手がいます。記録を補うと受け手が増えます。</li>'
     '<li><strong>3細胞</strong>は新たに比較できます。2細胞は送り手自身の波形、残る1細胞は受け手の波形が必要です。</li></ul>'
     '<p>この35細胞のうち33細胞で、別の回の送り手自身を使う方が高い相関を示しました。既存の波形と配線を固定すると、この35例の順位は変わりません。残る9例でどちらが高くなっても、送り手自身が上回る数は<strong>44細胞中33～42細胞</strong>に収まります。</p>'
     + detail('範囲を計算する条件とほかの撮像の組',
              '<p>両方の波形がある426個で作った41例を、受け手が変わらない35例と増える6例に分けました。現在の38例の内訳は33例と5例です。受け手が増える6例と新規3例を全て足すと上限は33＋9です。</p>'
              '<p>追加後も相関を計算できると仮定した保守的な範囲です。複数の送り手が受け手を共有するので、端の値を実現できるかは別に確かめます。範囲が表すのはこの1匹の記録の欠け方です。</p>'
              + availability(True)
              + '<p>手作業の核番号を配線図の細胞番号と結びます。応答の列が撮像ごとに1本以上あれば計算に使います。複数の列は撮像内で平均します。426個のうち1個は、撮像Cで対応する列が一部だけ見つかりました。この核は35例のどれにも含まれません。</p>'),
     '<p>Wiring can help prioritize recordings for review. Of 458 nuclei with manual assignments in both A and C, 15 have a released response in A alone and 17 in C alone. Suppose we can supply one missing waveform per nucleus in the other scan.</p>'
     '<p><strong>Our reanalysis.</strong> Within the 458 nuclei, the MICrONS release 1507 table of synapses from axons selected for proofreading gives 44 senders and 163 directed pairs. For each sender we want both scans of that cell and of every direct recipient detected in this set.[[6TNZ57MZ]][[ADD197]]</p>'
     '<ul><li><strong>35 senders</strong> already have all required traces.</li>'
     '<li><strong>6 senders</strong> have usable recipients today and would gain more.</li>'
     '<li><strong>3 senders</strong> would enter the comparison. Two need their own trace and one needs a recipient trace.</li></ul>'
     '<p>The same sender in the other scan outperformed the recipient estimate in 33 of the 35 complete cases. With existing traces and wiring fixed, those 35 rankings stay the same. Whichever estimate does better in the remaining nine cases, the same cell must win for <strong>33 to 42 of the 44 senders</strong>.</p>'
     + detail('Assumptions behind the bounds and coverage in other scan pairs',
              '<p>The 41 current senders among the 426 nuclei split into 35 with unchanged recipients and six with additional recipients. The 38 current wins split into 33 and five, respectively. Counting all six changing cases and three new ones gives the upper bound of 33 + 9.</p>'
              '<p>These conservative bounds assume correlations remain defined. Shared recipients could constrain which extremes are attainable. The bounds describe missing recordings in this one mouse.</p>'
              + availability(False)
              + '<p>We require a manual nucleus mapped to a wiring ID and at least one response column per scan. We average available columns within scans. One A/C nucleus has partial column coverage in C and contributes to none of the 35 fixed comparisons.</p>')),
    ('priority', '最初にどの2個の波形を探すか', 'Which two traces should we look for first?',
     '<p>波形を補いたい9例で、必要な核はそれぞれ1個です。複数の送り手に共通の受け手がいるので、<strong>7個の核</strong>で9例全てを比較できます。撮像Aの核番号370005と459990を先に調べると、それぞれ2例ずつ、合わせて4例で必要な波形がそろう可能性があります。</p>'
     + distribution(True) + priority(True)
     + detail('7個の核番号と、無作為に選んだ場合の計算',
              targets(True)
              + '<p>32個の中から重複なく2個を無作為に選ぶと、各核が選ばれる確率は2/32です。9例それぞれが必要とする核は一つなので、比較がそろう送り手の期待値は35＋9×2/32＝35.5625です。同じ核に依存する比較があっても、期待値は足し合わせられます。</p>'
              + '<p>複数の核を同時に補う必要がある場合は、候補の組み合わせごとに波形がそろう送り手を数えます。</p>'
              + f'<p>番号は<a href="{policy}">MICrONS Consortium</a>の手作業の対応表から取り、照合先と優先順を本サイトで計算しました。<a href="{terms}">元資料の利用条件（CC BY 4.0）</a>。[[6TNZ57MZ]]</p>')
     + '<p><strong>次の検証案です。</strong> 波形の候補を探す前に順番を固定します。元画像で採用できる記録が得られた割合と、それにより推定誤差が縮んだ量を分けて測ります。比較がそろっても誤差が大きい場合は、<a href="targets.html#strength">結合の強さ</a>や<a href="movies.html#test">評価に使う映像</a>を変えて原因を追います。</p>'
     + run_links('ja', 'across', ('R03', 'R04', 'R11')),
     '<p>Each of the nine comparisons needs one additional nucleus. Some senders share recipients, so <strong>seven nuclei</strong> cover all nine comparisons. In scan A, nuclei 370005 and 459990 would each complete two comparisons, adding four in total if the traces can be recovered.</p>'
     + distribution(False) + priority(False)
     + detail('Seven nucleus IDs and the calculation for a random choice',
              targets(False)
              + '<p>If we sample two of the 32 nuclei uniformly without replacement, each nucleus has probability 2/32 of selection. Each of nine comparisons requires just one nucleus. The expected count with all traces available is 35 + 9 × 2/32 = 35.5625. Expectations add even for comparisons that depend on the same nucleus.</p>'
              + '<p>Where comparisons require multiple missing nuclei, evaluate combinations of traces directly before using a ranking based on individual counts.</p>'
              + f'<p>IDs come from the <a href="{policy}">MICrONS Consortium</a> manual mapping. We computed the affected senders and the priority order. <a href="{terms}">Source terms (CC BY 4.0)</a>.[[6TNZ57MZ]]</p>')
     + '<p><strong>Next test.</strong> Freeze the priority order before searching the original images. Measure how often a trace can be recovered and how much prediction error falls. If coverage improves while error stays high, test <a href="targets.html#strength">connection strength</a> and <a href="movies.html#test">other movies</a> in turn.</p>'
     + run_links('en', 'across', ('R03', 'R04', 'R11'))),
]
