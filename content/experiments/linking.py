"""Retrospective linking in CA1. Group effects, individual order and protocol transfer."""
d = data('linking')
title = ('別の日の経験が結び付く強さを、1匹ずつ予測できるか',
         'Can we predict how strongly each mouse links experiences across days?')
lead = (
    'ある場所で過ごした2日後に、別の場所で強い経験をします。元の場所に戻ったとき、行動がどれだけ変わるでしょうか。マウス海馬の活動から、後日の反応を予測してみます。',
    'A mouse visits one place and has a salient experience elsewhere two days later. Can activity in the hippocampus predict how it will respond when it returns to the first place?')
takeaways = [
    ('<a href="#observations">学習の後に同時に活動した細胞</a>と、後日の行動を、同じマウスの番号で結びます。',
     'Match <a href="#observations">cells active together after learning</a> to later behavior by mouse ID.'),
    ('同じ条件の2匹で<a href="#pairs">神経活動と行動の順位がそろうか</a>を調べます。',
     'Compare <a href="#pairs">rank order in activity and behavior</a> between mice in the same condition.'),
    ('<a href="#transfer">別の9匹に移す</a>と、条件ごとの平均を使うほうが誤差が小さくなりました。',
     'In <a href="#transfer">nine mice from another experiment</a>, condition means gave smaller errors.'),
]


def fraction(p):
    return f'{p["agree"]}/{p["pairs"]}'


def orders(ja):
    rows = []
    for key, experiment in [('first_hour', 'A'), ('wake', 'B')]:
        block = d[key]
        for g, group in zip(('low', 'high'), (('弱', '強') if ja else ('Lower', 'Higher'))):
            row = block['by_condition'][g]
            rows.append([f'{experiment} · {group}', row['n'], f'{row["x"]:+.2f}', f'{row["y"]:+.2f}', fraction(row)])
    return table('強度別の平均差（ポイント）と、同じ条件での順位の一致' if ja else
                 'Mean contrasts in percentage points and ordering within conditions',
                 ('実験と強度', '匹数', '活動の差', '行動の差', '一致した組') if ja else
                 ('Experiment and intensity', 'Mice', 'Activity', 'Behavior', 'Concordant pairs'), rows)


def shuffle(ja):
    rows = []
    for label, block in zip(('A', 'B'), (d['first_hour'], d['wake'])):
        sep = '〜' if ja else ' to '
        rows.append([label, fraction(block['within']), fraction(block['between']),
                     f'{block["within_permutations"]:,}', sep.join(map(str, block['central_95']))])
    return table('個体の対応を条件の中だけで入れ替える' if ja else 'Exchange mouse identities only within conditions',
                 ('実験', '同じ強度', '異なる強度', '総入替数', '同じ強度で偶然一致する組数の中央95%') if ja else
                 ('Experiment', 'Same intensity', 'Different intensities', 'Permutations',
                  'Central 95% of matched orders expected within conditions'), rows)


def error(ja):
    labels = (('Aで1匹ずつ伏せる', 'Bで1匹ずつ伏せる', 'Aで学びBで評価', 'Bで学びAで評価') if ja else
              ('Hold out each mouse in A', 'Hold out each mouse in B', 'Fit A, test B', 'Fit B, test A'))
    variants = []
    for k, name in zip(('A_loo', 'B_loo', 'A_to_B', 'B_to_A'), labels):
        e = d['errors'][k]
        variants.append((name, [f'{e["baseline_mae_pp"]:.2f}', f'{e["with_neural_mae_pp"]:.2f}',
                                f'{e["improved"]}/{e["n"]}']))
    metrics = ('条件だけ', '条件と活動', '改善した個体') if ja else ('Condition alone', 'Plus activity', 'Mice improved')
    return (compare('予測の検証方法を選ぶ' if ja else 'Select the test of prediction', metrics, variants, 2)
            + table('動きを止めた時間の割合を予測した平均絶対誤差（ポイント）' if ja else
                    'Mean absolute error for the freezing contrast in percentage points',
                    ['検証' if ja else 'Evaluation', *metrics], [[k, *v] for k, v in variants]))


sections = [
    ('observations', '前の経験と後の行動を結ぶ二つの差',
     'Two contrasts linking an earlier experience with later behavior',
     '<p>Zakiらは、先に訪れた場所と初めての場所で、マウスが動きを止めた時間の割合を比べました。別の場所で強い嫌悪経験をした群は、先に訪れた場所でより長く止まりました。著者らは、学習後の休息中に二つの経験に関わる細胞が一緒に活動することが、記憶を結ぶ手掛かりだと考えました。[[ZAKI2025_LINKING]]</p>'
     '<p>本サイトでは、後から個体を復元したときに残したい特徴を、<strong>同じ条件を経験した個体同士の違い</strong>と考えました。著者が公開した図の数値から、1匹ずつ二つの差を計算します。</p>'
     '<dl><dt><strong>行動の差</strong></dt><dd>先に訪れた場所で動きを止めた時間の割合から、初めての場所での割合を引きます。場所を問わず動きを止める傾向を割り引けます。</dd>'
     '<dt><strong>活動の差</strong></dt><dd>海馬の多数の細胞が短時間に活動した出来事を数えます。両方の経験で活動した細胞群が、一方だけで活動した細胞群と一緒に参加した割合を求めます。先の場所だけの群と組んだ割合から、後の場所だけの群と組んだ割合を引きます。</dd></dl>'
     '<p><strong>実験A</strong>は後の経験に続く1時間を記録しました。図1fの行動22匹と図4eの活動15匹を、個体番号と強度で照合しました。一致した弱い条件の7匹と強い条件の8匹を使います。図1e〜gの行動指標も22匹分照合しました。[[ZAKI2025_LINKING]]</p>'
     '<p><strong>実験B</strong>は12時間にわたり10分の記録と20分の休止を繰り返しました。図5cの覚醒時の値を拡張データ図9cの行動と照合し、別の9匹を調べました。対象と記録条件が一緒に変わります。[[ZAKI2025_LINKING]]</p>',
     '<p>Zaki and colleagues measured freezing in a familiar place and in a novel place. Mice that had a strongly aversive experience elsewhere froze longer in the familiar place. The authors propose that co-activation of cells associated with both experiences during later rest helps link the memories.[[ZAKI2025_LINKING]]</p>'
     '<p>One feature we would like an emulation to preserve is <strong>variation between animals exposed to the same condition</strong>. We calculated two contrasts for each mouse from the authors’ figure data.</p>'
     '<dl><dt><strong>Behavior</strong></dt><dd>Subtract the percentage of time freezing in the novel context from that in the earlier, familiar context. This discounts a general tendency to freeze.</dd>'
     '<dt><strong>Activity</strong></dt><dd>Consider brief bursts of activity in the hippocampal population. Cells active in both experiences can participate together with cells active only in the earlier one or only in the later one. Take the percentage of bursts with the first combination minus the percentage with the second.</dd></dl>'
     '<p><strong>Experiment A</strong> recorded the hour after the later experience. We matched 22 behavioral records in panel 1f to 15 activity records in panel 4e by mouse ID and intensity. This retained seven lower-intensity and eight higher-intensity mice. We cross-checked behavioral measures in panels 1e–g for all 22.[[ZAKI2025_LINKING]]</p>'
     '<p><strong>Experiment B</strong> sampled ten minutes every half hour over twelve hours. We matched wake values from panel 5c to behavior in Extended Data 9c for nine other mice. Both the subjects and the recording conditions changed.[[ZAKI2025_LINKING]]</p>'),
    ('pairs', '群の平均と個体の順位が示すこと', 'Group averages and individual rankings',
     '<p><strong>本サイトの再解析です。</strong> 強い条件のほうが両方の差の平均が大きくなります。今度は同じ強度から2匹を選び、活動の差が大きいほうで行動の差も大きくなるか数えます。</p>'
     + orders(True)
     + '<p>実験Aの強い条件では28組中20組、弱い条件では21組中4組で順位がそろいます。二つを合わせた24/49だけを読むと、条件ごとに向きが異なることを見落とします。実験Bの強い条件では10組中5組です。</p>'
     + shuffle(True)
     + '<p>個体の対応を条件内で入れ替えると、強度ごとの平均はそのまま保たれます。同じ強度での一致数は、どちらの実験でも入れ替えた場合の中央95%に入ります。群ごとの傾向を捉えたうえで、個体の違いを説明する情報をさらに探せます。</p>'
     + detail('49組を15匹からどう数えたか', '<p>弱い条件では7×6÷2組、強い条件では8×7÷2組です。同じマウスが何度も登場します。活動の順位を固定して各強度内で行動を並べ替え、二つの一致数の和を求めます。7匹と8匹の並べ方は合わせて203,212,800通りです。順位を一つずつ挿入する計算で全通りを数え、両端の2.5%点と97.5%点を示しました。結び付きがなく条件内で交換できるという仮定を使っています。</p><p>元の対応から1匹ずつ外すと、同じ強度での一致率はAで42.9〜55.8%、Bで46.2〜66.7%です。これは対象の選び方への感度です。</p>'),
     '<p><strong>Site reanalysis.</strong> Both contrasts have larger means in the higher-intensity condition. Now take two mice in the same condition. How often does the one with the larger activity contrast also have the larger behavioral contrast?</p>'
     + orders(False)
     + '<p>In A, orders agree in 20 of 28 higher-intensity pairs and 4 of 21 lower-intensity pairs. Summarizing these as 24 of 49 hides their different directions. The higher-intensity group in B gives 5 of 10.</p>'
     + shuffle(False)
     + '<p>Reassigning behavior within intensity preserves both group averages. The within-condition totals in both experiments fall inside the central 95% of reordered counts. This leaves room to look for other information about individuals beyond the group trends.</p>'
     + detail('How 15 mice yield 49 pairs', '<p>There are 7 × 6 / 2 and 8 × 7 / 2 pairs, and each mouse appears several times. Fix the activity ranks, permute behavioral ranks within each intensity and add both counts. There are 203,212,800 assignments across groups of seven and eight. Inserting ranks one at a time counts all assignments. The table gives the 2.5th and 97.5th percentiles under exchangeability within each intensity in the absence of an association.</p><p>Omitting one mouse at a time from the original matches gives 42.9–55.8% concordance in A and 46.2–66.7% in B within intensity. These ranges measure sensitivity to sample composition.</p>')),
    ('transfer', '別の記録条件へ予測式を移す', 'Transferring a prediction to another recording protocol',
     '<p>まず、強度ごとの平均で行動の差を予測します。次に、個体の活動の差がその群の平均をどれだけ上回るかで予測を調整します。各個体で実際の行動との差を絶対値にして、全員で平均します。値が小さいほど正確です。</p>'
     + error(True)
     + '<p>Aの中で1匹ずつ伏せると、活動を加えて誤差が0.29ポイント縮まりました。Aで決めた式をBに移すと、4.17から7.98ポイントに広がりました。Bの活動の平均だけを使って基準を合わせ直しても、誤差は7.52ポイントです。</p>'
     + detail('補正の式と再計算', '<p>予測値 ＝ 学習用の同じ強度の行動平均 ＋ 傾き ×（その個体の活動の差 − 学習用の同じ強度の活動平均）。傾きは両強度で共通とし、学習用の二乗誤差の和が最小になるように決めます。Aでは−1.26、Bでは+0.26です。</p><p>同じ実験の中で評価するときは、毎回1匹を外して全係数を求め直します。基準を合わせ直す補助計算だけは、Bの全員の活動を使います。評価対象の行動は最後の採点に使います。</p>'),
     '<p>First predict the behavioral contrast from the mean for that intensity. Then adjust the prediction by how far each animal’s activity contrast sits above its group mean. Average the absolute error across mice. Lower is better.</p>'
     + error(False)
     + '<p>Holding out one mouse at a time in A reduces error by 0.29 percentage points with activity. Moving the fitted rule from A to B increases error from 4.17 to 7.98 points. Replacing just the activity averages with those in B gives 7.52 points.</p>'
     + detail('Adjustment and recomputation', '<p>Prediction = mean behavior for the training group + slope × (individual activity contrast − mean activity contrast for the training group). Both intensity groups share one slope fitted by least squares. The slope is −1.26 in A and +0.26 in B.</p><p>Within each experiment we refit all coefficients after leaving each mouse out. Only the extra check that replaces the activity averages uses neural summaries from all mice in B. Test behavior is reserved for scoring.</p>')),
    ('next', 'どの時点の脳を復元するか', 'Which point in a memory’s history should a model recover?',
     '<p><strong>本サイトの仮説です。</strong> 二つ目の経験の直後と、休息を経た後では、同じ場所の記憶から引き出される反応が変わるかもしれません。復元の目標に、どちらの時点かを加えます。</p>'
     '<p>同じ個体を同じ記録方法で追い、二つの時点から予測します。強度別に計算した予測を、同じ条件の別個体と記録を交換した場合と比べます。個体を替えても残る差は経験の条件で説明できます。対応が正しいときに増える予測力が、保存を優先する情報の候補です。</p>'
     '<p>次は、<a href="retention.html#recall">同じ相手から入力が戻るか</a>と、どの細胞がいつ一緒に活動するかを組み合わせます。構造の記録に時系列を加える価値を、同じ行動で比べられます。</p>'
     + run_links('ja', 'linking', ('R05', 'R06', 'R08', 'R11', 'R12')),
     '<p><strong>Site hypothesis.</strong> The same place memory might lead to different responses immediately after the second experience and after rest. Specify which point in time an emulation should recover.</p>'
     '<p>Track individuals under one recording protocol and predict from both times. Fit by intensity and compare with records exchanged between animals in the same condition. Effects that survive the exchange may reflect the experimental condition. Extra predictive power with the correct identity points to information worth preserving.</p>'
     '<p>Combine <a href="retention.html#recall">the identity of returning inputs</a> with which cells participate together and when. This measures how much a time series adds to a structural record for the same behavioral endpoint.</p>'
     + run_links('en', 'linking', ('R05', 'R06', 'R08', 'R11', 'R12'))),
]
