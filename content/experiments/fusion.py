"""Compare the costs of two imperfect matching cues on the same observations."""
d = data('fusion')
title = ('細胞の位置と応答を組み合わせると何件を拾えるか',
         'How many links do anatomy and function recover together?')
lead = ('10回の撮像にある13,002件の記録を使い、位置合わせと学習した特徴を同じ条件で比べます。両者の一致を求めると、どの対応を再点検する必要があるでしょうか。',
        'Compare registration and learned features on the same 13,002 observations in ten scans. Which links should we revisit if we require the methods to agree?')
takeaways = [
    ('<a href="#trade">両者の一致を求める</a>と、624組の候補から手作業と同じ532組を回収できます。',
     '<a href="#trade">Requiring agreement</a> recovers 532 manual pairs among 624 proposals.'),
    ('<a href="#review">片方だけが提案した組</a>を分けると、どこから再点検すればよいかが分かります。',
     '<a href="#review">Separate proposals unique to one method</a> to prioritize reinspection.'),
]
labels = {
    'anatomy': ('位置合わせ', 'Registration'), 'function': ('学習した特徴', 'Features'),
    'agree': ('両方が提案', 'Both'), 'either': ('少なくとも一方', 'Either'),
    'anatomy_only': ('位置合わせだけ', 'Registration only'), 'function_only': ('特徴だけ', 'Features only'),
}


def summary(result, ja):
    rows = []
    for name, pair in labels.items():
        v = result['aggregate'][name]
        rows.append((pair[not ja], f'{v["links"]:,}', f'{v["hits"]:,}', f'{v["precision"]:.2%}', f'{v["recall"]:.2%}',
                     f'{result["proposals_without_reference"][name]:,}'))
    return table('提案した組と手作業で同じ核に付いた組の比較' if ja else 'Proposals against pairs with a common manual nucleus',
                 ('条件', '提案', '一致', '適合率', '再現率', '共通の核が0個の撮像間での提案') if ja else
                 ('Rule', 'Proposed', 'Correct', 'Precision', 'Recall', 'Proposals across scans with zero shared nuclei'), rows)


def workflow(ja):
    groups = d['all_observations']['aggregate']
    cols = ('点検する候補', '手作業と一致', '一致1組あたりの点検数') if ja else ('To inspect', 'Reference matches', 'Checks per match')
    opts = []
    for name in ('agree', 'anatomy_only', 'function_only'):
        x = groups[name]
        opts.append((labels[name][not ja], [f'{x["links"]:,}', f'{x["hits"]:,}', f'{x["links"]/x["hits"]:.2f}']))
    return compare('条件ごとに全件を点検した場合' if ja else 'Inspect every proposal in a group', cols, opts)


sections = [
    ('unit', '手作業を採点に回し、照合を最初から試す', 'Reserve reference labels for scoring',
     '<p>別の撮像で同じ細胞を探すとき、位置と応答は相補的な手がかりです。<a href="catalogue.html">核単位の比較</a>では、同じ核への複数の観測を先に平均しました。今回は、この段階で手作業の答えを使わずに照合します。[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>同じマウスの10回の撮像から、手作業と位置合わせの統合表、学習した重みのすべてに載る13,002件を取り出しました。手作業の核番号は最後に開きます。45通りの撮像間で、異なる観測を1件ずつ取った組を採点します。手作業で同じ核に付いた組は1,594組です。</p>'
     '<ol><li><a href="alignment.html">位置合わせ</a>では、版1507の自動統合表で同じ核に付いた2件を結びます。</li><li><a href="recognition.html">学習した重み</a>では、互いに最も似ていて、照会側で2位との差が0.06以上なら結びます。照会はセッション、撮像番号の順で後の側から行います。</li></ol>',
     '<p>Position and responses are complementary cues when looking for a cell in another scan. The <a href="catalogue.html">nucleus-level comparison</a> averaged records for the same manual nucleus before matching. Now we start with the individual observations.[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>We used 13,002 observations covered by the manual table, the combined registration and the learned weights in ten scans of one mouse. We reveal manual assignments for scoring. Across 45 scan comparisons, each pair contains one observation from each scan. A total of 1,594 pairs share a manual nucleus.</p>'
     '<ol><li>For <a href="alignment.html">registration</a>, link observations assigned to the same nucleus in the automatic combined table from version 1507.</li><li>For <a href="recognition.html">learned weights</a>, require mutual first place by similarity and a gap of at least 0.06 to the runner-up on the query side. Query from the higher session and scan index.</li></ol>'),
    ('trade', '一致する候補を採用すると回収数がどう変わるか', 'How many reference links survive an agreement rule?',
     '<p>位置合わせで提案された1,537組のうち1,248組が手作業と一致しました。両者の一致を求めると適合率は81.20%から85.26%に上がります。回収できた組は1,248組から532組に減ります。</p>'
     + summary(d['all_observations'], True)
     + '<p>二つの記録が同じ細胞に属するかと、その細胞を配線図のどこに置くかは別の問いです。位置合わせの1,248組のうち4組は、同じ核にまとまりましたが、置き先が手作業とは別の核でした。</p>'
     + detail('先に調べた3回の撮像にあった核を両側から外す',
              '<p>対象は10回、12,677件、10,925核です。同じ核の組は1,572組です。この追加の集計では、比較対象を選ぶときにも手作業の核番号を使いました。</p>'
              + summary(d['new_nuclei'], True)),
     '<p>Of 1,537 pairs proposed by registration, 1,248 share a manual nucleus. Requiring both methods raises precision from 81.20% to 85.26% and reduces the recovered count from 1,248 to 532.</p>'
     + summary(d['all_observations'], False)
     + '<p>Do two records belong together, and where should we place them on the wiring map? Four of the 1,248 pairs from registration stayed together but moved to a different nucleus from the manual reference.</p>'
     + detail('Exclude nuclei from the three earlier scans on both sides',
              '<p>Ten scans now contain 12,677 observations of 10,925 nuclei with 1,572 reference pairs. This additional subset uses manual labels for selection as well as scoring.</p>'
              + summary(d['new_nuclei'], False))),
    ('review', '手作業で点検する順番を決める', 'Choose a review order',
     '<p>両方が提案した組を点検した後、どこに戻ると対応を多く拾えるでしょうか。位置合わせだけが提案した913組には716組、特徴だけが提案した2,820組には97組の一致が含まれていました。</p>'
     + workflow(True)
     + '<p>1件の点検にかかる時間を同じと仮定します。位置合わせだけの候補では一致1組につき1.28件、特徴だけの候補では29.07件の点検が必要です。前者から点検するのが本サイトの提案です。どちらも提案しなかった249組を調べるため、候補外からも無作為に標本を取ります。</p>'
     '<p>この順番は、1匹の手作業の対象範囲で得た案です。位置合わせと手作業は血管や細胞体の情報を共有します。別の試料で点検時間と修正後の応答を測ると、<a href="movies.html">応答予測に効く修正</a>を優先する順番と比べられます。[[6TNZ57MZ]]</p>'
     + run_links('ja', 'fusion', ('R02', 'R04', 'R11')),
     '<p>After checking proposals supported by both methods, where should reviewers return? Registration alone identified 716 reference links in 913 proposals. Features alone identified 97 in 2,820.</p>'
     + workflow(False)
     + '<p>Assuming equal time per check, the registration-only group costs 1.28 checks per reference match and the feature-only group 29.07. We propose reviewing the former first. Sample outside the proposals too, to investigate the 249 reference links missed by both.</p>'
     '<p>This ordering comes from the manually covered subset of one animal. Registration and manual matching share vascular and soma information. Measure review time and responses after corrections in another sample, then compare an order based on <a href="movies.html">impact on response prediction</a>.[[6TNZ57MZ]]</p>'
     + run_links('en', 'fusion', ('R02', 'R04', 'R11'))),
]
