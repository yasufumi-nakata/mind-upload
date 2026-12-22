"""A fixed matching rule exposed to a large change in overlap."""
d = data('catalogue')
title = ('撮像の重なりが変わると照合の精度はどう変わるか',
         'What happens when fewer cells overlap across scans?')
lead = ('マウス視覚野の10回の撮像を45通りに組み、同じ照合規則を使います。共通の細胞が少ない場所で、どの誤りを優先して調べればよいでしょうか。',
        'Test a fixed rule on 45 pairs of scans from mouse visual cortex. Which mismatches matter most where few cells overlap?')
takeaways = [
    ('<a href="#pool">54,076回の照会</a>を、相手が候補に含まれる頻度と結び付けます。',
     'Relate <a href="#pool">54,076 queries</a> to the availability of a counterpart.'),
    ('<a href="#base">誤って結ぶ率が小さくても</a>、候補外の細胞が多いと点検の負担が増えます。',
     '<a href="#base">Even a modest false match rate</a> can dominate the workload when counterparts are rare.'),
]
labels = {'always': ('必ず1位', 'First'), 'score': ('類似度 ≥ 0.43', 'Similarity ≥ 0.43'),
          'gap': ('差 ≥ 0.06', 'Gap ≥ 0.06'), 'reciprocal': ('互いに1位', 'Mutual first'),
          'both': ('互いに1位かつ差 ≥ 0.06', 'Mutual first and gap ≥ 0.06')}


def pooled(group, ja):
    items = []
    for name, title in labels.items():
        p = d[group]['aggregate'][name]
        items.append((title[not ja], f'{p["hits"]:,} / {p["accepted"]:,}', f'{p["precision"]:.2%}',
                      f'{p["recall"]:.2%}', f'{p["absent_accepted"]:,}'))
    caption = (('10回の全対象', 'All eligible nuclei in ten scans') if group == 'held_scans' else
               ('先に使った3回の核を除外', 'Exclude nuclei from the three earlier analyses'))
    return table(caption[not ja], ('条件', '一致 / 採用', '適合率', '再現率', '相手が候補外で採用') if ja else
                 ('Rule', 'Correct / accepted', 'Precision', 'Recall', 'Accepted with no counterpart'), items)


def individual(ja):
    items = []
    for k, p in d['held_scans']['pairs'].items():
        a, b = k.replace('_', '/').split('-')
        items.append((f'{b} → {a}', f'{p["targets"]:,}', f'{p["shared"]:,}', f'{p["proposed"]:,}',
                      f'{p["correct"]:,}', f'{p["absent"]:,}'))
    metrics = (('照会', '相手あり', '採用', '一致', '相手が候補外で採用') if ja else
               ('Queries', 'Available', 'Accepted', 'Correct', 'Accepted with no counterpart'))
    return (compare('撮像の組を選ぶ' if ja else 'Choose a query and candidate scan', metrics,
                    [(r[0], r[1:]) for r in items], next(i for i, r in enumerate(items) if r[0] == '6/7 → 6/6'))
            + detail('45通りの数値を読む' if ja else 'Read all 45 comparisons',
                     table('互いに1位で差が0.06以上の場合' if ja else 'Mutual first and a gap of at least 0.06',
                           (('照会 → 候補' if ja else 'Query → pool'), *metrics), items)))


sections = [
    ('pool', '54,076回の照会のうち、相手がいるのは何回か',
     'How often does the candidate pool contain a counterpart?',
     '<p>同じ脳を復元するなら、画像の重なりが大きな場所も小さな場所も扱います。<a href="rejection.html#threshold">照合の条件を調べた3回</a>を外し、同じマウスの残る10回で試しました。Wangらが公開したモデルの読み出し重みと、MICrONSの手作業の対応表を使う本サイトの比較です。[[ADD197]][[6TNZ57MZ]]</p>'
     '<p>撮像内で同じ核に付いた重みを平均しました。セッションと撮像番号の組が後の側から前の側を照会します。10回から選んだ45通りで同じ核が何度も現れます。固有の核は11,223個、照会は延べ54,076回です。</p>'
     '<p>手作業の相手が候補に含まれたのは1,546回（2.86%）です。先に見た撮像CからAでは426 / 1,496（28.48%）でした。互いに1位で、照会側の1位と2位の類似度の差が0.06以上という条件を固定します。採用した3,401件中、手作業と同じ核を選べたのは<strong>629件（18.49%）</strong>でした。</p>'
     + pooled('held_scans', True),
     '<p>Reconstructing one brain involves regions with different amounts of overlap. We set aside the <a href="rejection.html#threshold">three scans used to investigate the rules</a> and used the other ten from that mouse. This is a site analysis of readout weights released by Wang et al. and manual MICrONS matches.[[ADD197]][[6TNZ57MZ]]</p>'
     '<p>Average the weights of observations of one nucleus within a scan. Query from the higher session and scan index into the lower. The same nucleus can recur among 45 comparisons. The ten scans cover 11,223 distinct nuclei and produce 54,076 queries.</p>'
     '<p>A counterpart was present for 1,546 queries (2.86%) compared with 426 / 1,496 (28.48%) for C to A. Require mutual first place and a similarity gap of at least 0.06 on the query side. Of 3,401 accepted links, <strong>629 (18.49%)</strong> match the manual nucleus.</p>'
     + pooled('held_scans', False)),
    ('base', '候補外の細胞から生じる確認の負担', 'Review burden from absent counterparts',
     '<p>相手が候補にいるのに別の核を選んだ例は30件です。一方、相手が候補外の52,530件では、5.22%で何らかの相手が選ばれました。件数では2,742件になります。条件付きの率と、それがかかる件数を掛け合わせると、確認の多い場所が見えてきます。</p>'
     '<p>手作業で共通の核が0個の組は45通り中23通りありました。そこだけで26,558回の照会から1,270件の対応が提案されました。同じマウスの中で、モデルが似た特徴を割り当てる細胞が別の場所にもあることを調べる対照になります。</p>'
     + individual(True)
     + detail('最初の3回で測った核を両側から除くとどうなるか',
              '<p>最初の3回に現れた2,880個の核を候補側と照会側の両方から外しました。残り10回との共通分を外すと、核は10,925個、照会は延べ51,467回です。相手がいるのは1,524回です。</p>'
              + pooled('held_nuclei', True)),
     '<p>In 30 accepted cases, the reference was available but a different nucleus won. Among the 52,530 queries lacking a counterpart, 5.22% received a link. That amounts to 2,742 cases. Multiplying each conditional rate by its pool size identifies where review time will go.</p>'
     '<p>Of 45 scan pairs, 23 shared zero manual nuclei. These alone produced 1,270 proposals in 26,558 queries. They provide a control for finding similarly modelled cells elsewhere in the same animal.</p>'
     + individual(False)
     + detail('Exclude nuclei from the original three scans on both sides',
              '<p>We excluded the 2,880 nuclei from the first three analyses as candidates and queries wherever they recurred. The remaining pool covers 10,925 nuclei, 51,467 queries and 1,524 available counterparts.</p>'
              + pooled('held_nuclei', False))),
    ('next', '先に確かめたい撮像範囲と対応の手がかり', 'Check coverage before accepting a match',
     '<p>撮像の組によって視野、記録の質、採用された細胞も変わります。適合率の変化には、共通の細胞が現れる頻度と、相手がいる場合の選びやすさの両方が効きます。個体をまたぐ検証には、別のマウスと別に学習したモデルが必要です。</p>'
     '<p>次は、血管や細胞体を使って重なる場所を絞り、そこへ応答の類似度を足す方法です。<a href="fusion.html">位置合わせと学習した特徴の比較</a>では、手作業の核番号を照合結果の採点用に残して試します。</p>'
     + run_links('ja', 'catalogue', ('R04', 'R11', 'R12')),
     '<p>Scan pairs also differ in field of view, recording quality and selection. Precision depends on both counterpart frequency and retrieval difficulty when one is present. A cross-animal test would use another mouse and a separately trained model.</p>'
     '<p>Next, locate overlapping regions from vasculature and somata, then add functional similarity. In <a href="fusion.html">the comparison of registration and learned features</a> we reserve manual nucleus assignments for scoring the proposals.</p>'
     + run_links('en', 'catalogue', ('R04', 'R11', 'R12'))),
]
