"""Identify cells within an animal when a reference match is available."""
d = data('recognition')
title = ('別の撮像で同じ細胞を選び直せるか', 'Can we pick out the same cell in another scan?')
lead = ('マウス視覚野の1,269個の候補から、同じ細胞を選びます。映像のどこに反応するか、反応の時間変化、モデルが学習した特徴を比べます。',
        'Search 1,269 candidates in mouse visual cortex for the same cell. Compare where it responds in the visual field, its response over time and features learned by a model.')
takeaways = [
    ('<a href="#rank">426個で比較</a>すると、学習した特徴では344個が1位、391個が5位以内です。',
     '<a href="#rank">Of 426 queries</a>, learned features place the reference first for 344 and in the first five for 391.'),
    ('<a href="#local">近くの細胞だけに絞る</a>と、候補数と順位の意味が変わります。',
     '<a href="#local">Searching nearby cells</a> changes both the pool and the meaning of a rank.'),
]
names = {'4_7-7_5': 'B → A', '4_7-8_5': 'C → A', '7_5-8_5': 'C → B'}
methods = {'location': ('視野内の位置', 'Visual location'), 'response': ('映像3本の応答', 'Three movie responses'),
           'feature': ('学習した特徴', 'Learned features')}
props = 'https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/digital_twin_properties/v2/README.md'


def rows(ja):
    lines, opts = [], []
    for key, pair in d['pairs'].items():
        for m, values in methods.items():
            v = pair['methods'][m]
            label = names[key] + ' · ' + values[not ja]
            result = (f'{v["top1"]} / {pair["queries"]}', f'{v["top5"]} / {pair["queries"]}', f'{v["median_rank"]:g}')
            lines.append((label, f'{pair["candidates"]:,}', *result))
            opts.append((label, result))
    cols = ('1位', '5位以内', '順位の中央値') if ja else ('First', 'Top five', 'Median rank')
    return (compare('照合する向きと手がかり' if ja else 'Query direction and cue', cols, opts, 5)
            + table('前の文字が照会する撮像、後の文字が候補を探す撮像です。' if ja else
                    'The first letter is the query scan. The second supplies the candidates.',
                    (('撮像・手がかり', '候補数') if ja else ('Scans and cue', 'Candidates')) + cols, lines))


def nearby(ja):
    table_rows = []
    for key, p in d['pairs'].items():
        f = p['methods']['feature']
        table_rows.append((names[key], f'{p["median_neighbors"]:g}', f'{f["local_top1"]} / {p["with_neighbors"]}',
                           f'{f["local_under5pct"]} / {p["with_neighbors"]}',
                           f'{f["among_singles"]} / {p["single_queries"]}'))
    return table('近傍での照合と、両撮像で記録が1件ずつの核を使った別集計' if ja else
                 'Local search and a separate all-candidate check on singly recorded targets',
                 ('撮像', '周囲の別の核数の中央値', '近傍で1位', '上回る別の核が5%未満', '各1件・全候補で1位') if ja else
                 ('Scans', 'Median neighbours', 'First locally', 'Under 5% beat reference', 'First globally, single records'), table_rows)


sections = [
    ('cue', '学習した特徴を細胞の照合に使う理由', 'Why use learned features for matching?',
     '<p>元の個体の記録を使って回路を復元するとき、別々の日に得た応答が同じ細胞のものかを判断する必要があります。Wangらはマウスの視覚応答を予測するモデルで、映像から取り出した特徴を細胞ごとに異なる重みで組み合わせました。別の撮像でも、同じ細胞の重みは周囲の細胞より似ている傾向を示しました。[[ADD197]]</p>'
     '<p>原著の拡張データ図6fでは、調べた1,013個のうち919個で、同じ細胞よりも重みが似ていた近傍の別の細胞は5%未満でした。本サイトでは、候補を広げたときに正しい対応が何位に入るかを調べます。</p>'
     f'<p>同じマウスの撮像をA（4 / 7）、B（7 / 5）、C（8 / 5）と呼びます。括弧内はセッションと撮像番号です。<a href="{props}">学習済みモデルの表</a>と<a href="readout.html">応答の列</a>を手作業の核番号に結びました。各撮像で使えた核は順に1,269個、876個、1,496個です。3回を通じて2,880個、すべての回に現れる核は132個です。[[6TNZ57MZ]]</p>',
     '<p>Combining an individual’s recordings requires deciding whether responses across sessions belong to the same cell. In the mouse visual model of Wang et al., each cell uses a different weighted combination of features extracted from movies. The weights tended to be more similar for the same cell across scans than for its neighbours.[[ADD197]]</p>'
     '<p>In Extended Data Fig. 6f, fewer than 5% of nearby alternatives had more similar weights than the same cell for 919 of 1,013 cells. We ask how highly the reference ranks when the search expands.</p>'
     f'<p>Call the scans from one mouse A (4 / 7), B (7 / 5) and C (8 / 5), using session / scan. We linked <a href="{props}">trained model parameters</a> and <a href="readout.html">response columns</a> to manual nucleus IDs. The three scans supplied 1,269, 876 and 1,496 nuclei, respectively. Their union contains 2,880 nuclei. All three share 132.[[6TNZ57MZ]]</p>'),
    ('rank', '1,269個から選ぶときの順位', 'Ranking a reference among 1,269 candidates',
     '<p>ここでは照会する核が候補に含まれる場合を調べます。例として、CとAで共通の426個を1個ずつCから照会します。Aで記録した全1,269個から、次の方法でそれぞれ一番近いものを選びます。複数の照会が同じ候補を選ぶこともあります。</p>'
     '<ul><li>モデルが推定した視野内の位置を、平面上の距離で比べます。</li><li>映像番号0～2で反復を平均し、応答の時間変化を相関で比べます。</li><li>学習した512個の重みを一つのベクトルにして、向きを比べます。向きが近いほどコサイン類似度が高くなります。</li></ul>'
     + rows(True)
     + '<p>CからAでは、視野内の位置で3個、映像3本の応答で115個、重みの向きで344個が手作業と一致しました。学習済みの重みには、モデルが訓練時に経験した別の映像への応答も反映されます。ここで比べたのは、それぞれの情報を使えるときの照合結果です。</p>',
     '<p>First restrict queries to nuclei represented in the candidate scan. For example, query each of the 426 shared nuclei from C against all 1,269 candidates in A. Select the closest candidate independently under each rule. Multiple queries may select one candidate.</p>'
     '<ul><li>Compare model estimates of visual field position by Euclidean distance.</li><li>Average repeats for movies 0–2 and correlate the response time courses.</li><li>Compare the directions of two vectors of 512 learned weights. More closely aligned vectors have higher cosine similarity.</li></ul>'
     + rows(False)
     + '<p>From C to A, the reference ranked first for 3 queries with location, 115 with three responses and 344 with weights. The pre-trained weights also reflect responses to other movies during training. These rules use different amounts of information.</p>'),
    ('local', '近くの細胞に限ると何が変わるか', 'What changes in a local search?',
     '<p>本サイトでは、核の位置が100マイクロメートル以内にある候補で、重みの向きを比べ直しました。CからAの場合、ほかの候補が36個なら、1個に先を越されても1 / 36は5%未満です。近傍で1位の386個と、上回る候補が5%未満の407個を分けて読めます。</p>'
     + nearby(True)
     + '<p>近傍の計算では、手作業の対応から核の位置を与えています。原著の細胞体間の距離による比較に着想を得た、本サイトの条件です。撮像Cで同じ核に2件の記録がある85個は、各記録の特徴と反復平均の応答をそれぞれ平均しました。表の右端では、両側で1件ずつの照会だけに絞っています。[[ADD197]]</p>',
     '<p>We repeated the weight comparison within 100 micrometres of each query nucleus. For C to A, with 36 alternative neighbours, one better candidate still gives 1 / 36, below 5%. This separates the 386 first-place queries from 407 that pass the fraction criterion.</p>'
     + nearby(False)
     + '<p>The local comparison uses nuclear positions from manual matches. It is a site-defined variation on the authors’ soma-distance comparison. We averaged the features and repeat-mean responses separately for the 85 nuclei with two records in scan C. The last column limits queries to one recording per nucleus on both sides.[[ADD197]]</p>'),
    ('verify', '照合のあとに分かれる二つの試験', 'Two tests after a candidate is selected',
     '<p>映像3本の応答と学習した重みが、CからAで同じ候補を選んだ106件は、すべて手作業と一致しました。ここで効いている前提は、候補の中に正しい相手がいることです。<a href="rejection.html">正しい相手が候補にない場合も含める</a>と、確認する件数が変わります。</p>'
     '<p>もう一つの試験は、選んだ細胞が<a href="movies.html">残り3本の映像にどう反応したか</a>です。候補の順位と、次に使う応答の精度を別々に調べられます。</p>'
     + run_links('ja', 'recognition', ('R04', 'R11', 'R12')),
     '<p>The three responses and learned weights chose the same candidate for 106 C-to-A queries. All 106 agreed with manual assignments, conditional on a counterpart existing. <a href="rejection.html">Include queries without a counterpart</a> to see the review burden change.</p>'
     '<p>The other test asks <a href="movies.html">how the selected cell responded to the remaining three movies</a>. Measure rank and the accuracy of the transferred response separately.</p>'
     + run_links('en', 'recognition', ('R04', 'R11', 'R12'))),
]
