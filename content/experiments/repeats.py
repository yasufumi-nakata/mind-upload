"""Forecasting a later evoked signal, with controls for shrinkage and recording state."""
d = data('repeats')
title = ('同じ刺激の記録は、次の応答をどこまで予測するか', 'How well does a previous response predict the next one?')
lead = (
    '線虫の同じ細胞を繰り返し刺激したとき、初回の記録はどれだけ役立つでしょうか。比較相手を替えるだけで、同じ予測が50記録中40勝にも11勝にもなります。',
    'Does a previous response help when the same cell is stimulated again? The same forecast wins in 40 of 50 recordings against one baseline and 11 against another.')
takeaways = [
    ('<a href="#benchmark">他個体の平均、別の刺激、平均を縮めた値</a>の3通りと比べます。対照により、何を確かめられるかが変わります。',
     '<a href="#benchmark">Compare three baselines</a> to ask different questions about the same prediction.'),
    ('<a href="#refit">参照群だけで重みを決めた比較</a>では、刺激の間隔を広げると、どちらが優れるかが群の分け方で変わります。',
     '<a href="#refit">Learn weights only in the reference group.</a> With long gaps the direction of the advantage depends on the split.'),
]
ref = '[[ISSUE283_RANDI2023]]'
archive = 'https://osf.io/download/9mecf/'
export = 'https://github.com/leiferlab/pumpprobe/blob/1dbc5e0a2b609d54bc9b1c90c73d4e3bf183d3c7/pumpprobe/Funatlas.py#L279-L308'


def benchmark(ja):
    rec = d['primary']
    y = rec['response']
    v = y['mixed']['0.2']
    metrics = (['同じ刺激を加えた予測の誤差', '対照の誤差', '予測の誤差が小さい記録'] if ja else
               ['Forecast using the same input', 'Baseline error', 'Recordings with lower forecast error'])
    rows, options = [], []
    for label, loss, key in [
        (('他個体の平均', 'Peer mean'), y['peer'], 'same_beats_mean'),
        (('別の刺激を2割混ぜる', 'Mix in 20% of another input'), v['other'], 'same_beats_other'),
        (('平均を一律に8割へ縮める', 'Scale the mean by 0.8'), v['shrink'], 'same_beats_shrink')]:
        name = label[0 if ja else 1]
        won = f'{v[key]} / {rec["scored_records"]}'
        rows.append([name, f'{loss:.5f}', won])
        options.append([name, [f'{v["same"]:.5f}', f'{loss:.5f}', won]])
    return compare('対照を選ぶ' if ja else 'Choose a baseline', metrics, options) + table(
        '初回を2割加えた予測の誤差は0.48594です。誤差が小さいほど良い結果です。' if ja else
        'The forecast using 20% of the first response has error 0.48594. Lower is better.',
        ['対照', '対照の誤差', '対照より改善'] if ja else ['Baseline', 'Baseline error', 'Forecast wins'], rows, True)


def mixtures(ja):
    rows = []
    for w, m in d['primary']['response']['mixed'].items():
        rows.append([f'{float(w):.0%}'] + [f'{m[k]:.5f}' for k in ('same', 'other', 'shrink')])
    return table('平均の一部を三つの候補で置き換えたときの平均二乗誤差' if ja else 'Mean squared error when replacing part of the peer mean',
                 ('置換率', '同じ刺激', '別の刺激', 'ゼロ') if ja else ('Weight', 'Same', 'Other', 'Zero'), rows, True)


def counts(ja):
    z = d['primary']
    return table('最終評価までに残る範囲' if ja else 'From records to the scored subset',
                 ('対象', '数') if ja else ('Set', 'Count'),
                 [(label[0 if ja else 1], f'{value:,}') for label, value in [
                     (('列数が一致する110記録内の刺激', 'Stimulus entries in 110 aligned recordings'), d['offered']),
                     (('細胞の名前と時刻の条件を満たす刺激', 'Eligible labels and stimulus times'), d['eligible_stimuli']),
                     (('評価群で値を計算できる記録と細胞対の組', 'Observed recording–pair combinations in the test split'), z['observed']),
                     (('同じ刺激が繰り返された組', 'Combinations with repeats'), z['repeated']),
                     (('比較用の別刺激もある組', 'With a suitable alternate stimulus'), z['matched_alternative']),
                     (('参照群で3記録以上ある評価対象', 'Scored with at least three reference recordings'), z['scored']),
                     (('重複を除いた細胞対', 'Distinct ordered cell pairs'), z['unique_pairs'])]], True)


def calibrated(ja):
    rows = []
    for caption, key in [(('奇数で評価', 'Test odd'), 'primary'), (('偶数で評価', 'Test even'), 'reverse'),
                         (('奇数・5分以上', 'Odd, ≥5 min'), 'gap_300'),
                         (('偶数・5分以上', 'Even, ≥5 min'), 'gap_300_reverse'),
                         (('奇数・余白補正を含む', 'Odd, with padding removed'), 'with_padding')]:
        a = d[key]
        fit = a['calibrated']
        add = fit['response']['both']
        rows.append([caption[0 if ja else 1], f'{a["scored"]:,}', f'{add["better_than_other"]} / {a["scored_records"]}',
                     f'{add["gain_over_other"]:+.5f}', f'{fit["preceding"]["both"]["gain_over_other"]:+.5f}'])
    return table('初回を加えたときの誤差の減少量。正の値は予測の改善です。' if ja else
                 'Error reduction when adding the first response. Positive values favor inclusion.',
                 ['評価群', '比較数', '刺激後に改善した記録', '刺激後', '刺激前の対照'] if ja else
                 ['Test group', 'Comparisons', 'Wins after stimulus', 'After', 'Before (control)'], rows)


sections = [
    ('benchmark', 'R11　対照を替えて個体の情報を測る', 'R11　Change the baseline to isolate individual information',
     '<p>ある細胞を最初と最後に光で刺激したとき、同じ受け手の蛍光が上がるか下がるかを比べます。最後の試行を伏せて、同じ記録の初回と、他個体の平均から予測します。</p>'
     '<p>使うのはRandiらが線虫の信号伝播を調べるために公開した記録です。ここでは本サイトが別の問いを立て、刺激の前後5秒間を再集計しました。原著の30秒の平均や<a href="wiring.html#opacity">応答の検定</a>とは区別します。' + ref + '</p>'
     '<p><strong>固定した予測式</strong>は「他個体の平均 × 0.8 ＋ 初回の変化 × 0.2」です。各記録の中で予測のずれを二乗して平均し、評価できた50記録を等しく重み付けします。</p>'
     + benchmark(True) +
     '<p>平均だけに勝っても、理由は二つあります。自分の記録に情報がある場合と、少数の他個体から求めた平均をゼロへ近づけた効果です。そこで初回の変化の代わりにゼロを入れます。50記録中、初回を使う方が良かったのは11記録でした。</p>'
     '<p>同じ受け手を別の刺激で測った値を混ぜると、撮像条件や記録中の状態の一部をそろえられます。これと比べて初回が勝つのは25記録です。比較相手によって、個体の情報に見えた差が変わります。</p>'
     + detail('初回にどれだけ重みを置くか', mixtures(True) +
              '<p>置換率100%のゼロ予測は、毎回「上がる傾向と下がる傾向が同じ」と答えます。誤差は0.44061です。二乗誤差では、ばらつきの大きい少数の観測を信じすぎると、この単純な予測に負けることがあります。</p>'),
     '<p>When a cell is stimulated with light for the first and last time, does fluorescence in the same receiver tend to rise or fall? We withhold the last trial and forecast from the first and a mean from other animals.</p>'
     '<p>Randi and colleagues published the recordings to study signal propagation in worms. We ask a different question, summarizing five seconds on each side of the stimulus. This measure differs from the original 30-second average and <a href="wiring.html#opacity">test of evoked responses</a>.' + ref + '</p>'
     '<p><strong>The fixed forecast</strong> uses 0.8 times the peer mean plus 0.2 times the first change. Average squared deviations within each recording and then weight all 50 scored recordings equally.</p>'
     + benchmark(False) +
     '<p>There are two reasons to beat a peer mean. The earlier response might carry information, or scaling a noisy peer mean toward zero might help. Set the first response to zero to test the second explanation. The first response did better in 11 of 50 recordings.</p>'
     '<p>Mixing in a response of the same receiver to a different input can match some of the imaging conditions and recording state. The original forecast wins in 25 recordings against this alternative. The apparent individual advantage depends on the baseline.</p>'
     + detail('Vary the influence of the first trial', mixtures(False) +
              '<p>Replacing 100% with zero always predicts a balance of upward and downward changes. Its error is 0.44061. Under squared loss, putting too much trust in a few variable observations can lose to this simple prediction.</p>')),
    ('scoring', 'R03　蛍光の単位と時間窓をそろえる', 'R03　Define the fluorescence contrast and time window',
     '<p>強度の単位が違っても、一つの記録の中で前後の大小を比べられます。刺激の5秒前から0.5秒前までと、0.5秒後から5秒後までを0.5秒刻みで読みます。刺激時点は外します。</p>'
     '<ol><li>前の10点と後の10点から1点ずつ選びます。組み合わせは100通りです。</li><li>後の値が大きいときは +1、同じときは0、小さいときは −1 を付けます。</li><li>100個の値を平均します。例えば、上昇65回、同値5回、下降30回なら +0.35 です。</li></ol>'
     '<p>この値は蛍光の上がりやすさを表します。全ての値に同じ単調増加変換を施しても変わりません。応答の大きさや発火数は別の尺度で調べます。連続した時点を共有する100通りは、一つの試行の要約です。</p>'
     '<p><strong>刺激前の対照</strong>では、10〜5.5秒前と5〜0.5秒前を比べます。この時点でも初回を混ぜると、平均だけの場合より39 / 50記録で誤差が下がります。刺激前から続く動きや平均を縮めた効果を見分けるために使います。</p>',
     '<p>Within a recording we can compare values before and after stimulation even when intensity units differ. Use half-second samples from 5 to 0.5 seconds before and 0.5 to 5 seconds after. Omit the stimulus frame.</p>'
     '<ol><li>Take one of ten earlier points and one of ten later points, making 100 comparisons.</li><li>Score +1 when the later value is higher, zero for a tie and −1 when lower.</li><li>Average the 100 scores. For example, 65 rises, five ties and 30 falls give +0.35.</li></ol>'
     '<p>This measures the tendency for fluorescence to rise. It is invariant to a common strictly increasing transformation. Amplitude and spike count need other measures. The 100 comparisons share time points and summarize a single trial.</p>'
     '<p><strong>Pre-stimulus control.</strong> Compare the intervals from 10 to 5.5 and from 5 to 0.5 seconds before stimulation. Even here, mixing in the first trial improves on the peer mean in 39 / 50 recordings. This helps detect trends already present before stimulation or an effect of shrinking the mean.</p>'),
    ('selection', 'どの記録を比較に使えるか', 'Which recordings support the comparison?',
     '<p>野生型の113記録のうち、細胞名の行数と信号の列数がそろう110記録を使いました。先にファイル番号の偶数56記録を参照群、奇数54記録を評価群とします。分割はファイル単位です。' + ref + '</p>'
     + counts(True) +
     '<p>最終的な11,943件は、同じ細胞対を異なる記録で調べた分も含みます。同じ刺激で多くの細胞が観察されます。1件ずつを独立な個体と数えず、記録を単位に誤差を比較します。</p>'
     + detail('採用条件と除外理由',
         '<ul><li>公開行列の細胞名と一致し、記録内で一意な送り手と受け手を選びます。両者が同じ場合や、負の刺激先番号は除きます。</li>'
         '<li>直前20秒未満と直後5秒以内に別の刺激がある場合や、3区間のどこかに欠測がある場合を除きます。記録33の末尾に重複する時刻は、刺激先と時刻を一緒に並べ替えて判定します。</li>'
         '<li>各対で条件に合う最初と最後の刺激を20秒以上離して選びます。別刺激の対照は、最後の20秒以上前で、初回に時刻が最も近い別の送り手を使います。受け手は同じです。</li>'
         '<li>参照群では試行を記録ごとに平均し、3記録以上の平均を使います。初回から最後までの間隔の中央値は441.5秒で、別刺激から最後までは462秒です。</li>'
         '<li>記録11、20、23の余分な名前欄は順に39、2、1行で、すべて末尾の空白です。余白を除いて3記録も含めた場合を別に示します。</li></ul>'
         '<p>書き出し済みの蛍光信号には上流の処理が含まれます。ここで伏せるのは予測式に渡す最後の値です。カメラ入力からリアルタイムで動作するかは、前処理を時刻順に制約した試験で評価します。</p>'),
     '<p>Of the 113 wild-type recordings we use the 110 with equal label and signal column counts. Start with the 56 even-numbered files as references and the 54 odd-numbered files for evaluation. The split is by recording.' + ref + '</p>'
     + counts(False) +
     '<p>The final 11,943 comparisons include repeated cell pairs across recordings. Many cells share a stimulus. We compare errors at the level of recordings to avoid counting every comparison as an independent animal.</p>'
     + detail('Eligibility and exclusions',
         '<ul><li>Keep senders and receivers with literal atlas names unique in that recording. Exclude self-pairs and negative stimulus indices.</li>'
         '<li>Exclude stimuli with another less than 20 seconds before or within five seconds after. Require finite samples in all three windows. Jointly sort times and targets to handle the repeated timestamp at the end of record 33.</li>'
         '<li>Take the first and last qualifying stimuli for each pair, at least 20 seconds apart. For the alternate input, take the other sender closest in time to the first trial among those at least 20 seconds before the last, using the same receiver.</li>'
         '<li>Average trials within a reference recording and then average across at least three references. The median gap to the last trial is 441.5 seconds from the first and 462 seconds from the alternative.</li>'
         '<li>Files 11, 20 and 23 have 39, two and one surplus trailing blank labels respectively. A separate analysis trims those blanks and includes all three.</li></ul>'
         '<p>Exported fluorescence already includes upstream processing. We hold the last outcome out of the forecasting rule. Online operation from the camera requires its own test with time-restricted preprocessing.</p>')),
    ('refit', 'R05　参照群で重みを決めた場合', 'R05　Learn the weights in the reference group',
     '<p>固定の2割という重みで結果を見た後に、<strong>探索的な追加解析</strong>を行いました。参照群だけで係数を決め、同じ評価群で予測しました。結果を見てから加えた検査ですので、次の独立追試で使う候補とします。</p>'
     '<p>まず定数項、他個体の平均、別の刺激への応答で予測します。次に、同じ刺激の初回も使えるようにして、もう一度係数を決めます。最初の評価群では誤差が0.43735から0.43644へ減りました。改善は50記録中26記録です。</p>'
     + calibrated(True) +
     '<p>評価する群を入れ替えても、通常の時間間隔では平均誤差が減ります。間隔を5分以上にすると、群の分け方で差の符号が変わります。刺激前の比較ではいずれも誤差が増えます。長く続く個体差と近い時刻で共有する状態を分けて調べる理由です。</p>'
     + detail('係数の計算と5分の条件',
              '<p>参照群内で各記録を順に外し、残る記録から他個体の平均を求めます。最初の分割で学習に使うのは53記録の13,629件です。各記録に同じ重みを置いて二乗誤差を最小にします。</p>'
              '<p>4係数の予測は、約 0.0483 ＋ 0.1314 × 他個体の平均 ＋ 0.0583 × 初回 ＋ 0.0092 × 別刺激です。比較用のモデルは初回を除き、残る3係数を改めて推定します。刺激前の対照も別に推定します。</p>'
              '<p>5分条件は初回と別刺激の両方を最後から300秒以上離し、参照群も同じ条件で学習します。奇数の5分条件に残る組だけで、別刺激の選び方を元の20秒に戻しても差は −0.00082 です。比較する組も係数も変わるため、時間だけの効果と決めるには、同じ組で刺激間隔を割り付ける実験が要ります。</p>'),
     '<p>After inspecting the fixed 20% results we ran an <strong>exploratory follow-up</strong>. We fitted coefficients in the reference group alone and scored on the same evaluation group. This post-hoc comparison gives a candidate test for independent replication.</p>'
     '<p>First fit an intercept, the peer mean and the response to another stimulus. Then add the first response to the same input and refit. In the initial evaluation group the error falls from 0.43735 to 0.43644. The added response helps in 26 of 50 recordings.</p>'
     + calibrated(False) +
     '<p>Swapping the two groups preserves the mean benefit at the ordinary gap. At five minutes or more the direction depends on the split. Errors increase in every pre-stimulus comparison. This motivates separating enduring differences from state shared across nearby times.</p>'
     + detail('Coefficients and the five-minute condition',
              '<p>Within the reference split, leave each recording out of its own peer mean. The first fit uses 13,629 examples from 53 recordings. Minimize squared error with equal weight per recording.</p>'
              '<p>The four-term prediction is approximately 0.0483 + 0.1314 × peer mean + 0.0583 × first response + 0.0092 × other response. The baseline omits the first response and refits its remaining three terms. Fit the pre-stimulus control separately.</p>'
              '<p>The longer-gap analysis requires both earlier inputs to precede the last trial by at least 300 seconds, in both fitting and evaluation. Keeping the eligible pairs for the odd five-minute test but choosing the alternate stimulus by the 20-second rule gives −0.00082. Pairs and coefficients can both change. To isolate elapsed time, assign intervals within the same pairs.</p>')),
    ('replicate', 'R12　別の日と別の個体で確かめる', 'R12　Test another day and another animal',
     '<p><strong>次の検査案</strong>では、同じ個体の別の記録を評価用にします。個体名を伏せ、刺激の順番と間隔をそろえます。実際の個体に対応した予測と、同じ条件で個体名だけを交換した予測を、平均を縮めた対照とも比べます。</p>'
     '<p>日をまたいでも同じ個体の初回が有用なら、<a href="wiring.html#prediction">個体ごとの配線と介入応答</a>を結び付けます。同じ記録の中でだけ有用なら、撮像のずれや現在の神経状態を測り直す方が、次の予測には役立ちます。</p>'
     '<p>入力は<a href="' + archive + '">著者の野生型の記録（約523 MB）</a>と細胞名の行列です。各列は<a href="' + export + '">書き出しコード</a>で確認できます。</p>'
     + run_links('ja', 'repeats', ('R03', 'R05', 'R11', 'R12')),
     '<p><strong>Proposed next test.</strong> Reserve another recording from the same animal. Blind identities and match stimulus order and spacing. Compare correct animal assignments with swaps under matched conditions and with the shrunken mean.</p>'
     '<p>If an earlier response still helps across days, connect it to <a href="wiring.html#prediction">individual wiring and interventions</a>. If the benefit stays within one recording, recalibrating image drift or measuring the current neural state may contribute more to the next forecast.</p>'
     '<p>Inputs are the <a href="' + archive + '">authors’ wild-type recordings (about 523 MB)</a> and an atlas of cell names. Check the columns in the <a href="' + export + '">export code</a>.</p>'
     + run_links('en', 'repeats', ('R03', 'R05', 'R11', 'R12'))),
]
