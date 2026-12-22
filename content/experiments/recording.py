"""Calibration under a fixed reporting deadline. No model inference in the browser."""
d = data('recording')
A = '[[HUANG2021_SPIKES]]'
B = '[[RUPPRECHT2021_CASCADE]]'
repo = 'https://github.com/HelmchenLabSoftware/Cascade/'
version = '5c5ccef3e45e1bf8b9bf0ae62a23a0f5d1550299'
records = repo + 'tree/' + version + '/Ground_truth'
reader = repo + 'blob/' + version + '/cascade2p/utils.py#L208-L266'
title = ('発火を読み取るために何ミリ秒待てるか', 'How long can a spike readout afford to wait?')
lead = ('脳の活動を後から復元するときは、発火の後に明るくなる信号も使えます。身体に信号を返すときには締切があります。マウスの視覚野の80記録で、待つ時間と読み取りの精度を比べます。',
        'A reconstruction can use fluorescence that rises after a spike. A signal sent back to a body has a deadline. Compare readout quality and waiting time in 80 recordings from mouse visual cortex.')
takeaways = [
    ('<a href="#deadline">100ミリ秒の区間に発火があったか</a>を判定します。区間の幅と判定までの待ち時間を別々に変えます。',
     '<a href="#deadline">Was there a spike in a 100 ms interval?</a> Vary interval width and the delay before reporting separately.'),
    ('<a href="#alarms">何回の通知が正しいか</a>を確かめます。まれな発火では、小さな誤検出率でも誤った通知が多くなります。',
     '<a href="#alarms">How many alerts are correct?</a> For rare events even a small false-positive rate can generate many false alerts.'),
]


def auc_grid(ja):
    grid = {(r['width'], r['lag']): r for r in d['grid']}
    widths, lags = (50, 100, 200, 500, 1000), (0, 50, 100, 200, 500)
    labels = (('判別の指標 AUC', '発火を検出した割合', '発火なしで誤検出した割合', '時刻をずらした対照のAUC') if ja else
              ('Discrimination AUC', 'Sensitivity', 'False-positive rate', 'Time-shifted AUC'))
    choices, rows = [], []
    for w in widths:
        row = [f'{w}']
        for lag in lags:
            m = grid[w, lag]['median']
            auc = f'{m["auc"]:.3f}'
            row.append(auc)
            name = f'{w} ms の区間 · {lag} ms 待つ' if ja else f'{w} ms window · {lag} ms wait'
            choices.append((name, [auc, f'{m["tpr"]:.1%}', f'{m["fpr"]:.1%}', f'{m["shift"]:.3f}']))
        rows.append(row)
    return compare('区間と待ち時間' if ja else 'Interval and wait', labels, choices, 5) + table(
        '行は発火を数える区間の幅、列は待ち時間です。単位はミリ秒、値は80記録のAUCの中央値です。' if ja else
        'Median AUC in 80 recordings. Rows give interval width and columns give waiting time, both in milliseconds.',
        [('幅' if ja else 'Width'), *[f'+{x}' for x in lags]], rows, True)


def alerts(ja):
    rows, options = [], []
    for x in d['operating']:
        count = x['tp'] + x['fp']
        ratio = f'{x["tp"]/count:.1%}'
        q = f'{x["calibration"]:.0%}'
        rows.append([f'{x["lag"]} ms', q, f'{x["tp"]:,}', f'{x["fp"]:,}', ratio])
        if x['lag'] == 100:
            options.append((q, [f'{count:,}', ratio, f'{6080-x["tp"]:,} / 6,080',
                                f'{x["median_fpr"]:.2%}']))
    return compare('100 ms 待つ場合の較正用分位点' if ja else 'Calibration quantile with a 100 ms wait',
                   ['通知の数', '正しい通知の割合', '見逃した区間', '記録別の誤検出率の中央値'] if ja else
                   ['Alerts', 'Correct alerts', 'Missed intervals', 'Median false-positive rate'], options) + table(
        '100ミリ秒幅での通知を全記録で合計します' if ja else 'Alerts pooled across recordings for 100 ms intervals',
        ['待ち時間', '分位点', '正しい通知', '誤った通知', '正しい割合'] if ja else
        ['Wait', 'Quantile', 'True', 'False', 'Precision'], rows, True)


def times(ja):
    # Equal-width blocks allow direct comparison between the time used for the
    # target and the time used to form the readout. Text below carries the units.
    labels = (['基準', '対象区間', '待つ時間', '即時', '待つ'] if ja else
              ['Base', 'Target', 'Wait', 'Now', 'Later'])
    cells = ''.join(f'<span>{x}</span>' for x in ('−50', '0', '50', '100', '150', '200'))
    return ('<figure class="ex-figure" data-no-terms="true">'
            f'<div class="ex-clock" aria-hidden="true"><div>{cells}</div>'
            f'<b>{labels[0]}</b><b>{labels[1]}</b><b>{labels[2]}</b>'
            f'<strong>{labels[3]}</strong><strong>{labels[4]}</strong></div><figcaption>' +
            ('時刻はミリ秒です。区間は0から100まで、基準の蛍光は直前の50ミリ秒です。即時なら50〜100、さらに100ミリ秒待つなら150〜200の蛍光を使います。本サイトの計算方法を図にしました。' if ja else
             'Time in ms. The target spans 0 to 100, with a 50 ms baseline just before it. The immediate readout uses 50–100, and a 100 ms wait uses 150–200. Diagram of our analysis.') +
            '</figcaption></figure>')


sections = [
    ('deadline', 'R03　発火を数える区間と判定の締切', 'R03　Separate the event interval from the reporting deadline',
     '<p><strong>今から100ミリ秒前までに発火があったかを、いつなら読み取れるでしょうか。</strong>電気記録で正解を決め、蛍光の増え方を手掛かりにします。待ち時間を増やすと、答えが必要な時刻より後の信号が使えます。</p>'
     + times(True) +
     '<p>電気記録で発火のある区間と、発火のない区間を一つずつ選びます。前者で蛍光の増分が大きい確率をAUCと呼びます。同値は半分に数えます。偶然に並べると平均0.5、常に正しく順序を付けると1です。</p>'
     '<p><strong>本サイトの再解析</strong>では、区間幅を100ミリ秒に固定すると、即時のAUCの中央値は0.807です。100ミリ秒待つと0.847になり、80記録中60記録で上がりました。中央値の差と、各記録の差の中央値（+0.044）は別に計算しています。' + B + '</p>'
     + auc_grid(True) +
     '<p>待ち時間が長いほど有利とは限りません。この計算法では最後の50ミリ秒の蛍光を使います。遅らせるほど、読み取る時点が元の発火から離れ、次の発火も入り得ます。</p>'
     + detail('25条件の定義と対照',
            '<p>各記録を時刻で前半と後半に分け、両端の1秒を避けます。後半に重なりのない対象区間を作ります。各区間の始点直前50ミリ秒の平均を、判定の締切直前50ミリ秒の平均から引きます。左端を含み右端を除きます。</p>'
            '<p>幅ごとに、同じ発火ラベルのまま蛍光を読む時点を変えます。記録ごとに集計し、中央値を取ります。時刻の対照では、後半に並べた蛍光の増分を2秒分だけ循環移動します。100ミリ秒幅で即時なら対照のAUCは0.497でした。</p>'
            '<p>別々の区間で同じ蛍光標本を使うことがあります。個体数の代わりに区間数を使う有意差検定は避けます。AUCの計算に使った記録数は各条件80です。</p>'),
     '<p><strong>When can we tell whether there was a spike in the preceding 100 ms?</strong> Electrical measurements supply the answer. A rise in fluorescence supplies the clue. A longer wait allows the use of data acquired after the target interval.</p>'
     + times(False) +
     '<p>Choose one interval with a spike and one without. The area under the receiver operating characteristic curve (AUC) is the probability of a higher score for the first, giving half credit for ties. Random ranking averages 0.5. Perfect ranking gives 1.</p>'
     '<p><strong>In our reanalysis</strong>, the median AUC for 100 ms intervals is 0.807 at the end of the interval. With a 100 ms wait it is 0.847 and increases in 60 of 80 recordings. The difference of medians and the median of paired differences (+0.044) are separate calculations.' + B + '</p>'
     + auc_grid(False) +
     '<p>Waiting longer can hurt. This readout uses the last 50 ms of fluorescence. Delaying that window moves it away from the original spike and may let another spike enter.</p>'
     + detail('Define the 25 conditions and the control',
            '<p>Halve each recording by time, leaving one second clear at either end of each half. Make nonoverlapping target intervals in the later half. Subtract the mean fluorescence in the 50 ms just before the start from the mean in the 50 ms just before the deadline. Include left endpoints and exclude right endpoints.</p>'
            '<p>For a given width, move the fluorescence window while keeping event labels fixed. Compute each result per recording and take the median. Circularly shifting the fluorescence contrasts by two seconds in the later half gives a timing control. Its AUC is 0.497 for immediate reporting on 100 ms intervals.</p>'
            '<p>Different intervals can reuse fluorescence samples. We avoid tests that equate interval counts with independent animals. All AUC estimates use 80 recordings.</p>')),
    ('alarms', '発火の見逃しと誤った通知を数える', 'Count missed intervals and false alerts',
     '<p>身体を動かす制御器が「発火あり」と知らせを受け取ったとします。そのうち何回、受け取った信号を信用できるでしょうか。順位の良さに加えて、発火の頻度と判定基準が効きます。</p>'
     '<p>各記録の前半で、発火のない区間の蛍光の増分を小さい順に並べます。90%点を基準にする場合は、後半でこれを超えたら通知します。記録の後半にある100ミリ秒幅の65,087区間のうち、発火を含むのは6,080区間です。</p>'
     + alerts(True) +
     '<p>100ミリ秒待ち、基準を90%点から99%点に上げると、正しい通知の割合は39.0%から68.5%に上がります。同時に、発火を含むのに見逃した区間は1,847件から4,057件に増えます。</p>'
     '<p><strong>二つの集計単位を使い分けます。</strong>通知の負担を見積もるときは全区間を合計します。典型的な細胞の成績を知るときは、長い記録の影響を抑えるために記録別の中央値を使います。</p>'
     + detail('発火数と較正の影響を確かめる',
         '<p>待ち時間100ミリ秒、90%点で、発火が1回の区間の検出率の中央値は54.7%（80記録）、複数回なら92.9%（78記録）です。2記録では後半に複数回発火した対象区間がありませんでした。</p>'
         '<p>同じデータセットのほかの記録で決めた閾値の中央値を使うと、誤検出率の中央50%は8.1〜13.8%です。同じ記録の前半で決めると9.6〜12.7%です。全体の中央値だけでなく、記録ごとのばらつきが校正を選ぶ手掛かりになります。</p>'),
     '<p>When a controller receives a spike alert, how often can it trust that signal? Ranking quality matters, as do the event frequency and decision threshold.</p>'
     '<p>In the first half of each recording, sort the contrasts for intervals with no spikes. At the 90th percentile setting, report an alert in the second half whenever the contrast exceeds that threshold. Of 65,087 held-out 100 ms intervals, 6,080 contain at least one spike.</p>'
     + alerts(False) +
     '<p>With a 100 ms wait, moving from the 90th to the 99th percentile raises the fraction of correct alerts from 39.0% to 68.5%. Missed intervals containing a spike rise from 1,847 to 4,057.</p>'
     '<p><strong>Choose the unit for the question.</strong> Pool intervals to estimate the alert burden. Use the median across recordings to describe a typical readout without letting longer recordings dominate.</p>'
     + detail('Check the number of spikes and the role of calibration',
         '<p>With a 100 ms wait at the 90th percentile, median detection is 54.7% for one spike (80 recordings) and 92.9% for multiple spikes (78 recordings). Two recordings lack multi-spike intervals in the test half.</p>'
         '<p>Using the median threshold from other recordings in the same dataset gives an interquartile range of 8.1–13.8% for false-positive rates. Using each recording’s own early half gives 9.6–12.7%. The spread across recordings can guide calibration along with the overall median.</p>')),
    ('timing', '待つ間に次の発火が入った場合', 'When another spike arrives during the wait',
     '<p>待つと判別しやすくなるのは、最初の発火に伴う蛍光が立ち上がるからでしょうか。それとも、次の発火も数えたからでしょうか。結果を見た後、電気記録で後続の発火を判別して比較を追加しました。</p>'
     '<p>区間の直後100ミリ秒に発火がない場合に絞ると、評価対象は59,011区間になります。このうち4,059区間で、対象区間内に発火がありました。</p>'
     '<ul><li>即時に読むとAUCの中央値は0.829です。</li><li>50ミリ秒待つと0.884で、80記録中66記録で改善します。</li><li>100ミリ秒待つと0.843で、改善は43記録です。</li></ul>'
     '<p>100ミリ秒待ったときの改善は、対象の選び方に敏感です。対象区間の中の発火数や時刻も変わるため、差のすべてを後続の発火に帰すことはできません。この絞り込みには未来の電気記録を使うので、原因を調べるために限って使います。</p>'
     '<p><strong>次の実験案</strong>では同じ細胞について、対象区間の発火数と最後の発火からの時間をそろえます。その上で、後続の発火の有無を分けて比べます。差が続くなら信号の立ち上がりを利用する方法へ、差が縮むなら連続した発火を分離する方法へ進みます。</p>',
     '<p>Does waiting help because fluorescence rises after the original event, or because the readout also captures a later spike? After inspecting the results we added a diagnostic comparison using the electrical signal.</p>'
     '<p>Requiring the next 100 ms after the target to be spike-free leaves 59,011 test intervals. Of those, 4,059 have a spike inside the target.</p>'
     '<ul><li>Immediate reporting gives median AUC 0.829.</li><li>Waiting 50 ms gives 0.884, improving 66 of 80 recordings.</li><li>Waiting 100 ms gives 0.843, improving 43 recordings.</li></ul>'
     '<p>The gain at 100 ms is sensitive to selection. The number and timing of spikes within the target can change as well, so later spikes may explain only part of the difference. This diagnostic requires future electrical data.</p>'
     '<p><strong>Next experiment.</strong> Within each cell, match spike count and time since the last spike in the target. Then separate trials by the presence of a subsequent spike. If the advantage persists, test readouts of the rising signal. If it contracts, prioritize separating successive events.</p>'),
    ('samples', '原著の48細胞と再解析の80記録の関係', 'How the 48 published cells relate to the 80 recordings',
     '<p>Huang、Ledochowitschらは麻酔下のマウスの一次視覚野で、電気と蛍光を同じ細胞から記録しました。213細胞から品質などの条件で48細胞を選んでいます。同じ発火に対して画像を細かく取った場合と間引いた場合を比べました。' + A + '</p>'
     '<p>発火時刻を知って各細胞の検出器を調整できる条件では、画像を間引くと検出しにくくなりました。発火時刻を伏せて推定する条件では、もとの高解像度の画像でも単発の見逃しが多く、間引きによる差は小さくなります。' + A + '</p>'
     '<p>Rupprechtらは、同じ研究系統の公開記録を別の基準で選び直しました。マウス視覚野の4データセットには、順に23、25、6、26記録があります。計80記録の電気信号から付けられた発火時刻は19,412件です。二つの研究を独立した追試として足し合わせないようにします。' + B + '</p>'
     '<p>この研究が開発した推定法CASCADEでは、撮像速度や雑音を調整した記録から発火率を学びます。本サイトは同じ公開記録で、蛍光の差だけを使う判定法を試しました。上の数値はこの判定法の成績です。</p>'
     + detail('同じ記録を別の配布版と照合する',
         '<p>主解析は<a href="' + records + '">著者の配布版</a>のDS10〜13です。周囲の神経組織の蛍光を差し引いた時系列を使います。発火時刻の単位は<a href="' + reader + '">著者の読み込み処理</a>に合わせ、events_AP を10,000で割って秒に換算しました。</p>'
         '<p>比較用のX-DS09〜12の81件は、番号の並びが異なります。識別番号が共通の80件のうち、撮像時刻と発火時刻が両方とも一致する77件を比較しました。DS13では表1の系統名と配布ファイル名の表記が異なるので、系統別の判定は保留します。</p>'
         '<p>100ミリ秒幅の即時判定でAUCの中央値は主解析側0.808、比較側0.809です。それでも主解析側が高い記録は23件、低い記録は54件あります。100ミリ秒待つと40件と37件になります。前処理と判定時刻を組み合わせて選ぶ動機になります。</p>'),
     '<p>Huang, Ledochowitsch and colleagues recorded electrical signals and fluorescence from the same cells in primary visual cortex of anesthetized mice. They retained 48 of 213 cells after quality and other exclusions. They compared original and downsampled images of the same spiking events.' + A + '</p>'
     '<p>When known spike times could be used to tune each cell’s detector, downsampling impaired detection. With spike times hidden during inference, even the high-resolution images missed many single events, and downsampling made a smaller difference.' + A + '</p>'
     '<p>Rupprecht and colleagues curated public recordings from this research program under their own criteria. Their four mouse visual cortex datasets contain 23, 25, six and 26 recordings. In our count the 80 files contain 19,412 electrically identified spike times. The two studies share a data source, which matters when counting replications.' + B + '</p>'
     '<p>Their algorithm CASCADE learns rates from recordings matched for imaging speed and noise. Here we use the public time series to test a simple fluorescence contrast. The scores above belong to that readout.</p>'
     + detail('Compare different releases of a recording',
         '<p>We use DS10–13 in the <a href="' + records + '">authors’ archive</a>, with surrounding neuropil fluorescence subtracted. Following the <a href="' + reader + '">authors’ loader</a>, divide events_AP by 10,000 for seconds.</p>'
         '<p>The 81 X-DS09–12 files use different dataset numbers. Of 80 shared recording identifiers, 77 have exact matches for both frame and spike times. The DS13 mouse line label in Table 1 differs from the filename, so we group by dataset and leave genotype interpretation open.</p>'
         '<p>For 100 ms intervals with no wait, median AUC is 0.808 in the main series and 0.809 in the alternative. Yet the main score is higher in 23 recordings and lower in 54. With a 100 ms wait the split is 40 and 37. This motivates evaluating preprocessing and readout timing together.</p>')),
    ('loop', 'R10　身体へ信号を返す時刻を決める', 'R10　Budget the time to return a signal to the body',
     '<p>発火した時刻、最後に読んだ画像の時刻、モデルが動きを返す時刻を分けます。教師となる発火率を過去の発火だけで作っても、推定器が未来の蛍光を参照すれば、応答には待ち時間が必要です。' + B + '</p>'
     '<p><strong>仮に</strong>区間の始まりから150ミリ秒以内に動作を返し、信号の整形、計算、通信、出力に計30ミリ秒かかるとします。100ミリ秒の区間を見届けるなら、待てるのは20ミリ秒です。表で高い値を示した50ミリ秒待ちを採用するには、ほかの工程も含めて設計を変える必要があります。</p>'
     '<p>公開時系列はすでに基準蛍光の補正などを経ています。ここで制限したのは判定に渡す最後の標本の時刻です。次は画像の取り込みから出力までを実時間で測り、遅れと誤検出をそれぞれ加えたときの行動の変化を調べます。</p>'
     + run_links('ja', 'recording', ('R03', 'R10')) +
     '<p><a href="repeats.html#scoring">線虫の蛍光変化を発火数と分けて扱う理由</a>もご覧ください。</p>',
     '<p>Separate the spike time, the last frame read and the time a model returns an action. Even a target rate constructed only from past spikes requires a wait if the estimator looks at future fluorescence.' + B + '</p>'
     '<p><strong>Suppose</strong> action is due within 150 ms of interval onset and preprocessing, calculation, communication and output together take 30 ms. Observing a full 100 ms interval leaves 20 ms to wait. Using the high-scoring 50 ms delay in the table would require a different design.</p>'
     '<p>Published traces already include baseline processing. The constraint here is the time of the last sample supplied to the readout. Next measure real elapsed time from image capture to output and test behavioral changes when delays and false detections are introduced separately.</p>'
     + run_links('en', 'recording', ('R03', 'R10')) +
     '<p>See also <a href="repeats.html#scoring">why the worm analysis separates fluorescence changes from spike counts</a>.</p>'),
]
