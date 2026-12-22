"""Transfer a recorded response only after selecting a candidate on other information."""
d = data('movies')
title = ('細胞を選んだあと、別の映像への応答を予測する',
         'After choosing a cell, predict its response to other movies')
lead = ('映像3本で候補を選び、残り3本でその細胞の応答を確かめます。元の細胞、隣の細胞、集団平均のどの記録が別の撮像でも手がかりになるでしょうか。',
        'Choose a cell using three movies and test on three others. Compare the same cell, its neighbour and a population average across scans.')
names = {'4_7-7_5': 'A → B', '4_7-8_5': 'A → C', '7_5-8_5': 'B → C'}
labels = {
    'reference': ('手作業で同じ核', 'Same manual nucleus'),
    'feature': ('学習した特徴が近い', 'Nearest learned features'),
    'response': ('映像3本の応答が近い', 'Closest response on three movies'),
    'nearest': ('最寄りの別の核', 'Nearest other nucleus'),
    'location': ('視野内の位置が近い', 'Nearest visual location'),
    'population': ('同じ核を除いた平均', 'Mean excluding the same nucleus'),
    'permuted': ('同じ核で映像の順を変更', 'Same nucleus, movies rotated'),
}
takeaways = [
    ('<a href="#test">426個の核で調べた相関の中央値</a>は同じ核で0.463、最寄りの別の核で0.053です。',
     '<a href="#test">Across 426 nuclei</a>, median correlation is 0.463 for the same nucleus and 0.053 for its nearest alternative.'),
    ('<a href="#different">選んだ核が食い違う82件</a>を取り出して、応答まで変わったかを調べます。',
     'Look at <a href="#different">82 disagreements</a> to see how the response changes.'),
]


def scores(ja):
    items = []
    for key, label in labels.items():
        items.append((label[not ja], *(f'{p["fixed"]["summary"][key]["median"]:.3f}' for p in d.values())))
    heads = tuple(f'{names[k]} ({p["n"]})' for k, p in d.items())
    return (compare('予測に使う記録' if ja else 'Choose the source record', heads,
                    [(r[0], r[1:]) for r in items])
            + table('核ごとに求めた相関係数の中央値。括弧内は核の数です。' if ja else
                    'Median correlation over nuclei. Parentheses give the number of nuclei.',
                    (('選び方' if ja else 'Source'), *heads), items))


def ranges(ja):
    lines = []
    for k, t in d.items():
        row = [names[k]]
        for label in ('reference', 'feature', 'response', 'nearest'):
            vals = [v[label] for v in t['panels']]
            row.append(f'{min(vals):.3f} – {max(vals):.3f}')
        lines.append(row)
    return table('映像の分け方20通りでの中央値の最小値と最大値' if ja else
                 'Smallest and largest medians across 20 movie splits',
                 ('撮像', '同じ核', '特徴', '応答', '最寄りの核') if ja else
                 ('Scans', 'Same nucleus', 'Features', 'Responses', 'Neighbour'), lines)


sections = [
    ('design', '前の撮像の応答を、別の撮像で試す', 'Transfer a recorded response across scans',
     '<p>ある映像を見せたときの反応が似た細胞は、ほかの映像でも同じように応答するでしょうか。MICrONSの研究チームは、手作業で対応付けた細胞が近くの細胞より高い応答の相関を示す例を報告しました。Wangらは、映像の特徴を読み出すモデルの重みを撮像間で比べました。[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>本サイトでは<a href="recognition.html">同じマウスの3回の撮像</a>を使います。Aは4 / 7、Bは7 / 5、Cは8 / 5です。例として、Cで観測した細胞をAの中から選び、Aでの記録を使ってCでの応答を予測します。対象は手作業で両方に対応がある細胞です。</p>'
     '<ol><li>各撮像で、映像ごとに<a href="readout.html">処理済みの活動記録</a>の反復平均を求めます。冒頭の10時点を除き、1本につき290時点を使います。</li><li>応答で相手を選ぶ条件では、映像番号0～2の時間変化の相関が最大の相手を選びます。ほかの条件では、学習した重みや核の位置などを使います。</li><li>相手を固定します。映像番号3～5について、Aでその相手が示した870時点の応答と、Cでの応答のピアソン相関係数を求めます。</li></ol>'
     '<p>映像は両撮像で同じです。別の撮像の記録で同じ刺激への反応を補えるかを問う試験です。相関係数は波形の似方を測り、応答の大きさに一律の倍率を掛けても変わりません。</p>',
     '<p>When two cells respond similarly to one movie, how well does that similarity transfer? The MICrONS team reported higher response correlations for manually matched cells than nearby alternatives. Wang et al. compared readout weights across scans.[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>We used <a href="recognition.html">three scans of one mouse</a>, A (4 / 7), B (7 / 5) and C (8 / 5). For example, find a C cell among the candidates in A, then use its earlier response to predict the one in C. Each target has a manual match in both scans.</p>'
     '<ol><li>Within each scan, average <a href="readout.html">processed activity</a> over repeats for each movie. Remove the first ten samples, leaving 290 per movie.</li><li>For response matching, choose the candidate with the highest time-course correlation on movies 0–2. Other rules use information such as learned weights or nuclear positions.</li><li>Freeze the choice. On movies 3–5, compute the Pearson correlation of the selected response in A with the target response in C over 870 samples.</li></ol>'
     '<p>Both scans used the same movies. This tests whether recordings can transfer across scans for repeated stimuli. Correlation captures waveform similarity and is unchanged by a uniform positive rescaling.</p>'),
    ('test', '元の細胞から予測する利点はどれだけあるか', 'What does retaining cell identity buy?',
     '<p>AからCで、同じ核に対応する記録の相関の中央値は<strong>0.463</strong>でした。別の核のうち立体的に最も近いものでは0.053です。426個中394個で、同じ核からの予測が最寄りの別の核を上回りました。</p>'
     + scores(True)
     + '<p>同じ核の情報を残しても、映像の順を1本ずつずらすと、相関の中央値は−0.049になります。集団平均はAの候補から手作業で同じ核とされた1個を除いて計算しました。視野内の位置は、モデルが見ている画面上での位置です。</p>'
     + detail('映像の組と、映像ごとの平均の影響を変える',
              '<p>6本から照合用の3本を選ぶ全20通りで、残り3本の予測を計算しました。同じ映像と同じ核を繰り返し使った感度分析です。各範囲は組の選び方による変動を示します。</p>'
              + ranges(True)
              + '<p>映像による平均的な強さの違いを取り除くため、採点する各映像で細胞ごとに時間平均を引きました。AからCで、同じ核では0.441、最寄りの別の核では0.048でした。</p>'),
     '<p>For A to C the median correlation was <strong>0.463</strong> with the same nucleus and 0.053 with the closest other nucleus in three dimensions. Same-nucleus transfer beat the neighbour for 394 of 426 targets.</p>'
     + scores(False)
     + '<p>Keeping the cell and rotating movie order by one place gives a median of −0.049. The population mean excludes the manual counterpart in A. Visual location is the model’s position on the stimulus screen.</p>'
     + detail('Vary the movies and remove average levels',
              '<p>For each of the 20 ways to select three movies from six, score transfer on the remaining three. This sensitivity analysis repeatedly uses the same movies and nuclei. The ranges capture variation with the split.</p>'
              + ranges(False)
              + '<p>To remove differences in mean activity between movies, subtract each cell’s temporal mean within each scored movie. For A to C this gives 0.441 with the same nucleus and 0.048 with the nearest alternative.</p>')),
    ('different', '候補が食い違った82件だけで比べる', 'Examine the 82 disagreements separately',
     '<p>学習した特徴で選んだ細胞と手作業の対応は、426件中344件で同じでした。同じ記録を使う344件では予測も同じです。そこで残る82件を調べました。手作業で選んだ記録の相関の中央値は0.302、特徴で選んだ記録では0.125です。61件は手作業の相手が上回り、21件は特徴で選んだ相手が上回りました。</p>'
     '<p>配線図の上で元の細胞に戻ることと、特定の映像への応答が似ることには差が出ます。次は、食い違いが大きい例について撮像範囲と核の位置を再点検します。さらに別の刺激や介入への応答も同じ対応で当たれば、<a href="fusion.html">再点検する順番</a>を機能への影響に基づいて決められます。</p>'
     + run_links('ja', 'movies', ('R03', 'R04', 'R11')),
     '<p>Features and the manual reference selected the same cell for 344 of 426 queries, yielding identical predictions by construction. Among the other 82, median correlation was 0.302 for manual matches and 0.125 for feature matches. Manual selection scored higher in 61 cases and feature selection in 21.</p>'
     '<p>Returning to the original cell on a wiring map and obtaining a similar response to selected movies can diverge. Reinspect coverage and nuclear positions for large disagreements. Further tests with other stimuli or interventions could help <a href="fusion.html">prioritize review</a> by functional impact.</p>'
     + run_links('en', 'movies', ('R03', 'R04', 'R11'))),
]
