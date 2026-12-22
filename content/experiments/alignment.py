"""Compare membership, reference agreement and across-scan continuity."""
d = data('alignment')
ref = '[[6TNZ57MZ]]'
link = 'https://tutorial.microns-explorer.org/annotation-tables.html#automated-coregistration'
title = ('自動で対応付けた細胞を別の撮像でも追えるか', 'Can automatic matching follow the same cell across scans?')
lead = ('マウスの活動記録を配線図に載せるとき、1回の対応が合うことと、2回とも同じ細胞に戻ることには差があります。3,861組の再測定でその差を調べます。',
        'Placing one recording on a wiring map and returning two recordings to the same cell are different tests. Compare them across 3,861 pairs in a mouse.')
takeaways = [
    ('<a href="#intersection">二つの手法の一致</a>と公開された統合表で、使える範囲が変わります。',
     'The <a href="#intersection">intersection of two methods</a> and the published combined table cover different observations.'),
    ('<a href="#pairs">両方とも元の核に戻る組</a>と、別の核にそろって移る組を分けて数えます。',
     'Count <a href="#pairs">pairs returning to the reference nucleus</a> separately from pairs that move together to a different one.'),
]

labels = {
    'fiducials': ('基準点', 'Landmarks'), 'vessels': ('血管', 'Vessels'),
    'intersection': ('両手法が一致', 'Intersection'), 'combined': ('統合表', 'Combined'),
    'intersection_70': ('一致・距離差で選別', 'Intersection + gap filter'),
}


def methods(ja, version='1078'):
    rows = []
    for key in ('fiducials', 'vessels', 'intersection', 'combined'):
        x = d[version]['methods'][key]
        rows.append((labels[key][not ja], f'{x["rows"]:,}', f'{x["targets"]:,}',
                     f'{x["hits"]:,} / {x["union_attempts"]:,} ({x["precision"]:.2%})'))
    return table(f'版{version}。全体の件数と、手作業で照合できる範囲での適合率' if ja else
                 f'Version {version}. Full table and precision on the reference comparison',
                 ('手法', '観測', '核', '一致 / 照合の対象') if ja else
                 ('Method', 'Records', 'Nuclei', 'Matches / attempts'), rows)


def pairs(ja):
    rows, opts = [], []
    for version in ('1078', '1507'):
        for key, name in labels.items():
            x = d[version]['methods'][key]
            label = f'{version} · {name[not ja]}'
            vals = [f'{x[n]:,}' for n in ('both_correct', 'coassigned_elsewhere', 'split', 'lost')]
            assert sum(x[n] for n in ('both_correct', 'coassigned_elsewhere', 'split', 'lost')) == d[version]['pairs']
            if version == '1507':
                rows.append((name[not ja], *vals))
            opts.append((label, [f'{x["hits"]:,} / {x["shared"]:,} ({x["agreement"]:.2%})',
                                  f'{x["both_correct"]:,} / {x["available"]:,} ({x["both_correct"]/x["available"]:.2%})',
                                  f'{x["both_correct"]:,} / 3,861 ({x["both_correct"]/3861:.2%})']))
    return (compare('版と対応の条件を選ぶ' if ja else 'Choose a snapshot and matching rule',
                    ('観測1件の一致率', '比較できた組のうち両方一致', '元の全組のうち両方一致') if ja else
                    ('Agreement per shared record', 'Both match among available pairs', 'Both match among all reference pairs'),
                    opts, 8)
            + table('版1507。各行で同じ3,861組の行き先を追います。' if ja else
                    'Version 1507. Each row accounts for the same 3,861 reference pairs.',
                    ('条件', '両方が元の核', '同じ別の核', '別々の核', '片方以上が対象外') if ja else
                    ('Rule', 'Both at reference', 'Same other nucleus', 'Split', 'One or both absent'), rows))


def shared(ja):
    rows = []
    for key in ('fiducials', 'vessels', 'combined'):
        x = d['1507']['methods'][key + '_shared']
        rows.append((labels[key][not ja], f'{x["hits"]:,}', f'{x["both_correct"]:,}', f'{x["split"]:,}',
                     f'{x["extra"]:,} / {x["auto_pairs"]:,}'))
    return table('同じ18,611件・3,669組で比べる場合。右端は自動で結んだ全組に対する内訳です。' if ja else
                 'Same 18,611 observations and 3,669 reference pairs. Last column uses pairs proposed by each method.',
                 ('方法', '記録の一致数', '両方一致', '別々の核', '手作業で別の核 / 自動で同じ核') if ja else
                 ('Method', 'Records matched', 'Both match', 'Split', 'Different in reference / joined automatically'), rows)


def risks(ja):
    result = []
    for key, label in labels.items():
        x = d['1507']['methods'][key]
        result.append((label[not ja], f'{x["shared"]:,}', f'{x["overlap_by_auto_id"]:.2%}'))
    return table('自動の核番号でまとめて学習用に80%の確率で割り当てた場合' if ja else
                 'Group by automated nucleus ID and assign each group to training with probability 80%',
                 ('条件', '照合できた観測', '評価側での重なりの確率') if ja else
                 ('Rule', 'Shared observations', 'Chance of overlap at test'), result)


sections = [
    ('intersection', '論文の一致表と配布された統合表の使い分け', 'A strict intersection and a reconciled table',
     '<p>同じ脳で活動と形を測っても、撮像のたびに座標が変わります。MICrONSでは、細胞体や血管に置いた基準点を使う方法と、血管の形を合わせる方法で、活動の記録先を自動で探しました。原著が報告した手作業に対する適合率は順に83%、84%です。二つの方法が一致したものに絞ると89%です。[[6TNZ57MZ]]</p>'
     '<p>本サイトでは版1078の2表を、セッション、撮像、視野、観測領域、核の五つが一致する行で結びました。原著と同じ60,091件、29,620核を得ました。適合率も整数に丸めると3通りとも一致します。</p>'
     + methods(True)
     + f'<p>一方、<a href="{link}">配布元が統合した表</a>は、二つの方法を調整して広い範囲を覆います。版1078では一致した60,091件をすべて含み、さらに24,142件あります。版1507では基準点の表と統合表が第2版に変わります。</p>'
     + detail('適合率を計算するときの分母と版1507の件数',
              '<p>同じ撮像の同じ視野で、観測領域か核の少なくとも一方が手作業の表にもある自動対応を数えました。このうち両方が組として一致する割合が適合率です。原著の方法をこのように具体化した本サイトの再計算です。手作業の対象は応答の再現性が高い細胞が優先されています。[[6TNZ57MZ]]</p>'
              + methods(True, '1507')),
     '<p>Activity and anatomy from one brain come in different coordinates. MICrONS matched functional units by using landmarks on somata and vessels, and separately by aligning vessel shapes. The authors reported precisions against manual matches of 83% and 84%, rising to 89% for agreement between the two.[[6TNZ57MZ]]</p>'
     '<p>We joined two version 1078 tables on session, scan, field, unit and nucleus. This returns the published 60,091 observations and 29,620 nuclei. All three precisions agree after rounding to whole percentages.</p>'
     + methods(False)
     + f'<p>The <a href="{link}">distributed combined table</a> reconciles the two methods for broader coverage. In version 1078 it includes all 60,091 intersection entries plus another 24,142. Snapshot 1507 uses the second releases of the landmark and combined tables.</p>'
     + detail('Precision denominator and version 1507 counts',
              '<p>Count an automatic match if either its unit or its nucleus appears in the manual table in the same scan and field. Precision is the fraction with the exact pairing. This is our implementation of the paper’s comparison. Manual matching prioritized cells with more repeatable responses.[[6TNZ57MZ]]</p>'
              + methods(False, '1507'))),
    ('pairs', '2回とも元の核に結び付く割合', 'How many pairs keep both links to the reference?',
     '<p><a href="pairing.html#count">手作業の19,181件</a>から、別々の撮像で同じ核に付いた観測を2件ずつ組にしました。撮像を替えた前後を入れ替えても1組です。3回の撮像に1件ずつあれば3組になるため、3,861組には同じ核を使う組が含まれます。ここからは本サイト独自の比較です。</p>'
     '<p>版1507の統合表では3,071組が2回とも手作業と一致しました。さらに49組は、自動では2回とも同じ核に結び付きますが、手作業の核と異なります。応答の繰り返しだけで合否を決めると、この49組を見分ける手がかりが失われます。</p>'
     + pairs(True)
     + '<p>距離差は、次に近い候補までの距離から、選んだ核までの距離を引いた値です。二つの方法でそれぞれ全観測の下位30%を外し、両者の一致も求めました。これは本サイトで決めた条件です。観測ごとの一致率は94.92%です。一方、3,861組のうち両方が元の核に戻るのは1,730組です。</p>',
     '<p>From the <a href="pairing.html#count">19,181 manual links</a>, take every unordered pair of observations from different scans of one nucleus. One observation in each of three scans contributes three pairs, so some of the 3,861 pairs share a nucleus. The following comparison is our analysis.</p>'
     '<p>In the combined table for 1507, both observations return to the manual nucleus in 3,071 pairs. Another 49 pairs move together to a different nucleus. Judging success by repeatability alone would lose the distinction for these 49 pairs.</p>'
     + pairs(False)
     + '<p>The gap is the distance to the closest alternative minus the distance to the assigned nucleus. For a site-defined filter, remove the bottom 30% of gaps in each full automatic table separately and require agreement. Per-observation agreement reaches 94.92%. Both links return to the reference for 1,730 of the 3,861 original pairs.</p>'),
    ('common', '同じ観測だけで比べ、逆向きにも調べる', 'Hold observations fixed and reverse the question',
     '<p>各手法が選ぶ観測の違いを取り除くため、版1507で手作業、基準点、血管、統合表のすべてにある観測だけで集計し直しました。今度は自動で同じ核に付いた組から出発すると、手作業では別の核だった組も数えられます。</p>'
     + shared(True)
     + '<p>統合表で自動的に同じ核に付く3,576組のうち610組は、手作業では別々です。この違いには両方の表の不確かさが含まれます。比較は同じ1匹の画像を共有します。自動対応が食い違った場所を先に再点検するための集計です。</p>',
     '<p>To remove selection differences, restrict version 1507 to observations represented in all four tables, including the manual one. Starting instead from pairs joined automatically lets us count pairs assigned to different nuclei by hand.</p>'
     + shared(False)
     + '<p>Of the 3,576 pairs joined by the combined table, 610 have different manual nuclei. Disagreements include uncertainty in both tables. These comparisons share images from one animal. The counts can guide reinspection of ambiguous locations.</p>'),
    ('split', '自動の番号で分けた評価に残る重複', 'Overlap after splitting by an automatic ID',
     '<p>同じ細胞を別の番号に分けると、学習と評価の両方にその細胞が入る余地が残ります。自動の核番号を単位に分割し、<a href="pairing.html#split">同じ確率の計算</a>を手作業の核で確かめました。各行ではその手法と手作業で共通の観測を使います。</p>'
     + risks(True)
     + '<p>本サイトの提案は、初めて見る細胞の応答を試す前に、同じ核の候補を共有する観測をひとまとめにして分けることです。手作業で重なりと脱落を点検します。その上で予測に差が残れば、次は配線から戻せる応答の特徴を調べられます。</p>'
     + run_links('ja', 'alignment', ('R02', 'R04', 'R11')),
     '<p>Splitting a cell across multiple IDs allows its observations to occur in both training and test. We grouped by automatic ID and checked the <a href="pairing.html#split">same overlap probability</a> against manual nuclei. Each row uses the observations shared by that method and the manual table.</p>'
     + risks(False)
     + '<p>We propose grouping observations linked through candidate nuclei before splitting for a new-cell test. Check overlap and exclusions by hand. Any predictive advantage that survives those checks motivates a test of which response properties can be recovered from wiring.</p>'
     + run_links('en', 'alignment', ('R02', 'R04', 'R11'))),
]
