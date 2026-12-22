"""Hold the sensory trains fixed across model versions and detection methods."""
d = data('transfer')
title = ('同じハエの脳を読み直すと、運動の予測はどれほど変わるか',
         'How does a second reading of one fly brain affect motor predictions?')
lead = (
    '同じ20細胞に、同じ59,414回の発火を与えます。配線を作るシナプス検出法を替えると、モデルの運動ニューロンの発火数は全30試行で増えました。何が増加を生んだかを順に確かめます。',
    'We supplied exactly 59,414 spikes to the same 20 input identifiers. Switching synapse detectors increased the simulated motor neuron’s spike count in all 30 trials. Separate the contributions of input selection, wiring version and gain.')
takeaways = [
    ('<a href="#inputs">21細胞を20細胞に絞る効果</a>を、配線の版を替える効果から分けます。',
     'Separate <a href="#inputs">removing one of 21 input IDs</a> from switching wiring releases.'),
    ('<a href="#detectors">同じ脳で検出法を替える</a>とき、結合の向きと符号をそろえる方法を示します。',
     '<a href="#detectors">Switch detectors within one brain</a> while keeping a common sign rule.'),
    ('<a href="#scale">全接点の強さの合計をそろえた後</a>に残る差を調べます。',
     'Test what remains after <a href="#scale">equalising total absolute weight</a>.'),
]


def results(ja):
    labels = ('630・従来', '783・従来', '783・新検出', '783・新検出＋補正') if ja else (
        '630 earlier', '783 earlier', '783 new', '783 new, scaled')
    series = [d[k] for k in ('v630', 'earlier', 'later', 'scaled')]
    items = []
    for label, r in zip(labels, series):
        items.append([label, f'{r["pairs"]:,}', f'{r["contacts"]:,}', f'{r["active_cells"]:,}',
                      f'{r["mn9"]:,}', f'{r["mn9"]/30:.2f}'])
    return table('共通する20細胞の発火を固定した30試行' if ja else
                 'Thirty trials clamping the 20 common inputs',
                 ('版・検出法', '接続', '接点', '発火した細胞', 'MN9合計', 'MN9平均（Hz）') if ja else
                 ('Model', 'Edges', 'Contacts', 'Active cells', 'MN9 total', 'MN9 mean (Hz)'), items)


def paired(ja):
    labels = ('固定する入力を21から20へ', '版630から783へ', '版783で検出法を変更', '検出法を変更して補正') if ja else (
        'Clamp 20 instead of 21', '630 to 783', 'New detector in 783', 'New detector and scaling')
    rows = []
    for label, key in zip(labels, ('remove_input', 'change_release', 'change_detector', 'change_and_scale')):
        r = d[key]
        rows.append([label, f'{r["difference"]:+,}', f'{r["more"]} / {r["fewer"]} / {30-r["more"]-r["fewer"]}',
                     f'{r["min"]:+} … {r["max"]:+}', f'{r["f1_10"]:.3f}'])
    return table('入力をそろえた試行ごとの変化。後ろ2行の基準は版783の従来法です。' if ja else
                 'Matched changes. The last two rows both use the earlier v783 detector as reference.',
                 ('操作', 'MN9合計の差', '増／減／同数', '1試行の差の範囲', '時刻のF1（±1 ms）') if ja else
                 ('Change', 'MN9 total change', 'More / fewer / tied', 'Trial range', 'Timing F1 within 1 ms'), rows)


def trial(ja):
    datasets = ['v630', 'earlier', 'later', 'scaled']
    labels = ('630', '783', '783・新検出', '783・補正') if ja else ('630', '783', '783 new', '783 scaled')
    vals = [(str(k+1), [str(d[r]['per_trial'][k]) for r in datasets]) for k in range(30)]
    return (compare('1秒間の発火数を試行ごとに比べる' if ja else 'Choose a trial to compare MN9 counts over one second',
                    labels, vals)
            + detail('全30試行の発火数' if ja else 'All 30 trial counts',
                     table('MN9の発火数' if ja else 'MN9 spike counts', ['試行' if ja else 'Trial', *labels],
                           [[n, *v] for n, v in vals], True)))


sections = [
    ('inputs', '同じ入力を与えるために番号と時刻を合わせる', 'Align input identifiers and times',
     '<p>実験の出発点は、Shiuらの版630の使用例を<a href="replay.html">再計算した結果</a>です。入力を指定するノートと、版783の追加データを同じ公開時点で取得しました。以下の比較は本サイトのモデル実験です。[[V4GV7JAJ]]</p>'
     '<p>入力21個のうち20個は両版に同じ細胞番号があります。残る <code>720575940620900446</code> は版630で確認できます。そこでまず版630を使い、この1細胞もほかの細胞と同じ規則で計算するように変えます。外部から時刻を指定するのは20細胞です。</p>'
     '<p>100 Hz条件の30試行で、運動ニューロンMN9の発火は2,011回から1,859回に変わりました。この20細胞の発火をそのまま版783に与えると1,911回です。最初の差は−152回、次の差は＋52回です。細胞番号が替わったときの生物学的な対応を調べるには、版の間で枝がどう分かれたかもたどります。</p>',
     '<p>Start from the <a href="replay.html">replayed v630 example</a> of Shiu and colleagues. We used the input notebook and additional v783 data from the same repository commit. All comparisons below are site experiments on the model.[[V4GV7JAJ]]</p>'
     '<p>Of 21 input cells, 20 have exact ID matches across both versions. The last, <code>720575940620900446</code>, is present in v630. First stay in v630 and release that cell to evolve by the usual model dynamics. We now specify external spike times for 20 cells.</p>'
     '<p>Over the 30 nominal 100 Hz trials, motor neuron MN9 goes from 2,011 spikes to 1,859. Giving v783 those same 20 trains produces 1,911. The first change is −152 and the next is +52. To identify the biological counterparts of changed IDs, one would also need to trace branch splits and merges across versions.</p>'),
    ('detectors', '版783のまま、検出された接点を入れ替える', 'Switch detected contacts within version 783',
     '<p>Yuらの査読前原稿にある二つの検出法を使います。Buhmann法の表とShiuらの版783の表が全接続で一致することを<a href="redetection.html#units">照合しました</a>。次にPrinceton法の接点を同じ向きの細胞対ごとに合計し、配線を入れ替えました。接点が1か所の接続も含めます。[[YU2025_SYN]][[V4GV7JAJ]]</p>'
     '<p>出力の符号は、元の計算用の表で同じ細胞から出る接続が全て同じ符号を持つことを確かめてから引き継ぎました。新しい表で初めて出力を持つ1,001細胞については、符号を指定するための別の情報が必要です。今回はこれらの細胞から出る10,490組、70,058接点を除いて比べます。</p>'
     + results(True) + trial(True)
     + '<p>新しい表を使うと30試行でMN9の発火が1,467回増えました。全試行で増加し、1試行の差は30〜69回です。発火の多さが実際のハエにどちらが近いかを調べるには、同じ刺激に対する運動ニューロンの記録を照合先にします。</p>',
     '<p>Use the two detectors in the preprint by Yu and colleagues. We <a href="redetection.html#units">checked agreement</a> of every directed pair and count between the Buhmann table and the Shiu v783 input. Next replace the wiring with Princeton counts summed over regions for each directed pair, retaining single-contact edges.[[YU2025_SYN]][[V4GV7JAJ]]</p>'
     '<p>We verified that all edges from a given source had the same sign in the original model table and reused that sign. In the new table 1,001 sources with outgoing edges lack such a sign. We exclude their 10,490 outgoing pairs and 70,058 contacts in this comparison.</p>'
     + results(False) + trial(False)
     + '<p>The new table adds 1,467 MN9 spikes across the 30 trials. Every trial increases, by 30 to 69 spikes. Assessing which rate is closer to a real fly requires motor neuron recordings under matched stimulation.</p>'),
    ('scale', '接点の総数の差を補正した後に残る変化', 'After correcting for the total number of contacts',
     '<p>新しい表の1接点当たりの強さに54,492,922 ÷ 76,874,441を掛け、全接続の強さの絶対値の和をそろえました。この補正にMN9の発火数は使いません。</p>'
     + paired(True)
     + '<p>補正後も全30試行で増え、合計は＋746回です。接点の総数をそろえても、よく発火する送信元に接点が集まる度合いや、興奮と抑制の届く時刻が変わり得ます。この計算から分かるのは、全体を同じ比率で補正した後に残る差の大きさです。</p>'
     '<p>次の<a href="calibration.html">強さを推定し直す実験</a>では、応答の一部を使ってこの倍率を決め直します。残りの試行や、途中の細胞の出力を止めたときの差を比較します。</p>'
     + run_links('ja', 'transfer', ('R01', 'R02', 'R05', 'R11')),
     '<p>Multiply strength per contact in the new table by 54,492,922 ÷ 76,874,441 to equalise total absolute connection weight. This correction uses no MN9 outcomes.</p>'
     + paired(False)
     + '<p>All 30 trials still increase, by 746 spikes in total. Equal total weight permits differences in how contacts concentrate on active sources and in the timing of excitation and inhibition. This calculation measures the residual after a single global rescaling.</p>'
     '<p>In the <a href="calibration.html">next experiment</a> we fit the scale to a subset of responses and compare the remaining trials and the effects of silencing selected cells.</p>'
     + run_links('en', 'transfer', ('R01', 'R02', 'R05', 'R11'))),
]
