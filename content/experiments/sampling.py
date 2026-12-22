"""An exact all-subset response curve needs only two correlation summaries per sender."""
d = data('sampling')
s = d['8']
title = ('受け手の記録を1細胞から8細胞に増やす効果', 'What do eight recipient recordings add over one?')
lead = ('受け手を増やすと、送り手と共通する反応も、受け手同士で共通する反応も増えます。二つの相関から、記録の数と推定精度の関係を計算できます。',
        'More recipients bring both responses shared with the sender and fluctuations shared among themselves. Two correlations determine how a pooled score changes with sample size.')
takeaways = [
    ('<a href="#curve">同じ165細胞</a>で使える受け手を1細胞から8細胞に増やすと、相関の中央値は0.059から0.145になります。',
     'Across <a href="#curve">the same 165 senders</a>, increasing the available recipients from one to eight raises median correlation from 0.059 to 0.145.'),
    ('<a href="#formula">二つの相関を使う式</a>で、何通りもの組み合わせを一度に扱えます。',
     '<a href="#formula">A two-correlation formula</a> accounts for all subsets at once.'),
]
lines = [('nearest', '送り手の近所', 'Near sender', 'reset', '7 5'),
         ('recipients', '受け手', 'Recipients', 'saved', ''),
         ('matched', '受け手の近所', 'Near recipients', 'observed', '2 5')]
sizes = [1, 2, 4, 8]


def figure(ja):
    x = [54, 126, 198, 270]

    def y(score):
        return 202 - score * 910

    drawing = []
    for tick in (0, .05, .10, .15, .20):
        at = y(tick)
        drawing.append(f'<path class="axis" d="M47 {at}H276"/><text x="40" y="{at+5}" text-anchor="end">{tick:.2f}</text>')
    for name, jp, en, css, dash in lines:
        points = [(t, y(s[name]['median']['k' + str(k)])) for t, k in zip(x, sizes)]
        path = ' '.join(f'{t},{h:.1f}' for t, h in points)
        style = f' stroke-dasharray="{dash}"' if dash else ''
        drawing.append(f'<polyline class="{css}" points="{path}"{style}/>')
        for t, h in points:
            if name == 'recipients':
                drawing.append(f'<circle class="saved" cx="{t}" cy="{h:.1f}" r="4"/>')
            if name == 'nearest':
                drawing.append(f'<rect class="reset" x="{t-4}" y="{h-4:.1f}" width="8" height="8"/>')
        drawing.append(f'<text x="282" y="{points[-1][1]+5:.1f}">{jp if ja else en}</text>')
    for t, k in zip(x, sizes):
        drawing.append(f'<text x="{t}" y="225" text-anchor="middle">{k}</text>')
    desc = ('どの群でも記録を増やすと相関が上がります。送り手の近所、受け手、受け手の近所の順に高くなります。'
            if ja else 'Scores rise in all groups. Cells near the sender rank first, recipients second and cells near recipients third.')
    caption = ('横軸は一度に使う細胞の数です。右へ1目盛り進むと倍になります。縦軸は相関の中央値です。' if ja else
               'Each step right doubles the number of cells used together. The vertical axis is median correlation.')
    return ('<figure class="ex-figure"><svg class="ex-trend" role="img" viewBox="0 0 410 236" '
            f'aria-label="{desc}" data-no-terms="true" xmlns="http://www.w3.org/2000/svg">'
            + ''.join(drawing) + f'</svg><figcaption>{caption}</figcaption></figure>')


def compare_sizes(ja):
    rows = [(str(k), *(f'{s[name]["median"]["k" + str(k)]:.3f}' for name, *_ in lines)) for k in sizes]
    labels = [item[1 if ja else 2] for item in lines]
    return (compare('使える細胞の数' if ja else 'Available cells', labels, [(r[0], r[1:]) for r in rows], 3)
            + table('すべての組をつないだ相関の中央値' if ja else 'Median correlation after concatenating all subsets',
                    ('細胞数' if ja else 'Cells', *labels), rows, True))


def samples(ja):
    return table('使う数に応じて送り手も選び直した場合' if ja else 'Reselect senders at each minimum coverage',
                 ('細胞数', '送り手の数', '受け手', '送り手の近所', '受け手が上回る例') if ja else
                 ('Cells', 'Senders', 'Recipients', 'Near sender', 'Recipients ahead'),
                 [(k, row['senders'], f'{row["recipients"]["median"]["k" + k]:.3f}',
                   f'{row["nearest"]["median"]["k" + k]:.3f}', row['relative_to_nearest']['k' + k]['higher'])
                  for k, row in d.items()])


sections = [
    ('curve', '同じ送り手のまま、使える記録を増やす', 'Increase coverage for the same senders',
     '<p>記録できる細胞が倍になると、欠けた波形はどれだけ正確に戻るでしょうか。Dingらが調べた<a href="targets.html">共通の入力を受ける集団</a>に着目します。ここでは本サイトが同じマウスの配線と映像応答を結び付けて計算します。[[DING2025_WIRING]][[6TNZ57MZ]][[ADD197]]</p>'
     '<p><a href="partners.html">送り手を隠す試験</a>の219細胞から、受け手を8細胞以上測れた165細胞を選びました。送り手と受け手の組は計4,023組です。各送り手で、一度に使える記録の数を固定します。</p>'
     '<p>たとえば受け手が3細胞で、使えるのが2細胞なら、組み合わせは3通りです。各組の平均波形を順につなぎます。答えの波形も3回つないで、一つの相関を計算します。すべての組を同じ長さで使う採点法です。</p>'
     + figure(True) + compare_sizes(True)
     + '<p>8細胞を使うと、受け手を選ぶ方が、受け手の近所を選ぶ場合より125例で高くなりました。送り手の近所を選ぶ場合を上回ったのは68例です。近所の候補は<a href="partners.html#place">最初の試験</a>で決めた集合から同じ数だけ取ります。</p>',
     '<p>How much of a missing waveform returns when we can record twice as many cells? Ding et al. studied <a href="targets.html">groups with common input</a>. We combine wiring and movie responses from the same mouse in a separate calculation.[[DING2025_WIRING]][[6TNZ57MZ]][[ADD197]]</p>'
     '<p>Among 219 <a href="partners.html">masked senders</a>, we retain 165 with at least eight recorded recipients. These form 4,023 directed pairs. Fix the number of records available at a time for each sender.</p>'
     '<p>For instance, selecting two out of three recipients gives three possible pairs. Concatenate the three pair-average traces. Repeat the sender trace three times and compute a single correlation. Every subset contributes the same duration.</p>'
     + figure(False) + compare_sizes(False)
     + '<p>With eight cells, recipients beat their neighbours for 125 senders and the sender’s neighbours for 68. Control subsets of the same size come from the pools defined in the <a href="partners.html#place">original comparison</a>.</p>'),
    ('formula', '送り手との相関と、受け手同士の相関を使う', 'Separate similarity to the sender from similarity among recipients',
     '<p>各波形の平均を0、二乗和を1にそろえます。送り手と各受け手の相関の平均を <var>a</var>、異なる受け手同士の相関の平均を <var>b</var> とします。一度に <var>k</var> 細胞を使うとき、上の採点法による相関は次の式になります。</p>'
     '<p><strong><var>r</var>(<var>k</var>) = √<var>k</var> × <var>a</var> / √(1 + (<var>k</var> − 1) × <var>b</var>)</strong></p>'
     '<p>165細胞すべてで <var>b</var> は正で、中央値は0.044でした。<var>a</var> が正だった154細胞では、受け手を増やすと相関が上がります。ただし、<var>b</var> が大きいほど上昇は緩やかです。残る11細胞では、平均に含まれる逆向きの変動も強まります。</p>'
     + detail('式の導き方と検算',
              '<p>受け手の和を使っても平均を使っても、組の大きさが同じなら相関は変わりません。全組にわたって、送り手と和の内積を平均すると <var>ka</var> です。和の二乗長は、各波形自身の項が <var>k</var> 個、異なる波形の積が順序を含めて <var>k</var>(<var>k</var> − 1) 個です。全組での平均は <var>k</var> + <var>k</var>(<var>k</var> − 1)<var>b</var> になります。この平方根で内積の平均を割ります。</p>'
              '<p>各送り手で先頭8細胞を使い、空集合を除く255通りを大きさ別に列挙しました。波形を実際につないだ値と式の差は、どれも10のマイナス10乗未満です。組ごとに相関を求めてから平均すると、組ごとの波形の長さを別々に補正するため指標が変わります。</p>'),
     '<p>Centre each waveform and scale it to unit sum of squares. Let <var>a</var> be the mean sender–recipient correlation and <var>b</var> the mean correlation between distinct recipients. Pooling all subsets of <var>k</var> cells gives the following score.</p>'
     '<p><strong><var>r</var>(<var>k</var>) = √<var>k</var> × <var>a</var> / √(1 + (<var>k</var> − 1) × <var>b</var>)</strong></p>'
     '<p>All 165 senders had positive <var>b</var>, with a median of 0.044. Adding recipients raises the score for the 154 senders with positive <var>a</var>. Larger <var>b</var> attenuates that increase. In the other 11 cases pooling also amplifies the opposite trend.</p>'
     + detail('Derivation and numerical check',
              '<p>For fixed-size subsets, using sums or means gives the same correlation. Averaged over subsets, the dot product between the sender and the sum is <var>ka</var>. The squared length of the sum contains <var>k</var> self terms and <var>k</var>(<var>k</var> − 1) ordered cross terms. Its average is <var>k</var> + <var>k</var>(<var>k</var> − 1)<var>b</var>. Divide the average dot product by the square root of that expression.</p>'
              '<p>For the first eight recipients of each sender, we enumerated all 255 nonempty subsets by size. Direct concatenation agreed with the formula to within 10 to the power of −10 throughout. Averaging correlations computed separately for each subset would normalize each subset individually and give a different metric.</p>')),
    ('selection', '測れる細胞が多い例だけを選ぶ影響', 'What changes when coverage selects the sample?',
     '<p>16細胞を使える送り手は106細胞です。受け手を使った相関の中央値は0.181で、送り手の近所の0.169を超えます。一方、同じ送り手で比べると受け手が上回るのは47例です。二つの集団の中央値と、各送り手でどちらがよいかを分けて読めます。</p>'
     + samples(True)
     + '<p>次は、記録が少ない細胞を先に決めておきます。近所と接続相手の両方から推定し、別の撮像でも改善する場所に測定を追加する計画です。<a href="across.html">同じ細胞を別の撮像で確かめる例</a>がその出発点になります。</p>'
     + run_links('ja', 'sampling', ('R03', 'R04', 'R05')),
     '<p>There are 106 senders with at least 16 recipients. At 16 cells the recipient median is 0.181, above 0.169 for cells near the sender. Yet recipients win for only 47 individual senders. Group medians and within-sender comparisons answer different questions.</p>'
     + samples(False)
     + '<p>For a follow-up, preselect sparsely recorded cells, estimate their responses using both neighbours and partners, and allocate further measurements where the gain transfers across scans. Start by <a href="across.html">testing the same cells in another scan</a>.</p>'
     + run_links('en', 'sampling', ('R03', 'R04', 'R05'))),
]
