"""The same retrieval rule has different implications when a target can be missing."""
d = data('rejection')
title = ('元の細胞が候補に含まれないときの判断', 'When should a cell match be left open?')
lead = ('同じ細胞を探すとき、正しい相手が候補に含まれるのは1,496件中426件です。いったん保留する条件を変えて、正しく結べる件数と再点検の負担を比べます。',
        'Only 426 of 1,496 queries have a reference counterpart. Vary when to defer a match and compare the links recovered with the number to inspect.')
labels = {
    'always': ('必ず1位を選ぶ', 'Always take first'),
    'score': ('類似度が0.43以上', 'Similarity ≥ 0.43'),
    'gap': ('2位との差が0.06以上', 'Gap ≥ 0.06'),
    'reciprocal': ('互いに1位', 'Mutual first'),
    'both': ('互いに1位かつ差が0.06以上', 'Mutual first and gap ≥ 0.06'),
    'same_pick': ('応答と重みで同じ候補', 'Responses and weights agree'),
}
takeaways = [
    ('<a href="#absent">二つの方法で候補が一致した135件</a>のうち、106件は手作業の相手と一致しました。',
     'Two methods <a href="#absent">picked the same candidate 135 times</a>. The manual reference agreed in 106 cases.'),
    ('<a href="#budget">どこまで再点検するか</a>で、採用する条件が変わります。',
     'Which rule to use depends on the <a href="#budget">capacity for reviewing proposals</a>.'),
]


def counts(key, ja, title):
    rows = []
    for name, pair in labels.items():
        x = d[key][name]
        assert x['accepted'] == x['hits'] + x['wrong'] + x['absent_accepted']
        rows.append((pair[not ja], f'{x["accepted"]:,}', f'{x["hits"]:,}', f'{x["wrong"]:,}',
                     f'{x["absent_accepted"]:,}', f'{x["precision"]:.1%}', f'{x["recall"]:.1%}'))
    cols = (('条件', '採用', '一致', '相手違い', '相手が候補外', '適合率', '再現率') if ja else
            ('Rule', 'Accepted', 'Correct', 'Wrong choice', 'Counterpart absent', 'Precision', 'Recall'))
    return table(title, cols, rows)


def threshold(ja):
    rows = []
    for r in d['sensitivity']['gap']:
        if r['level'] not in (0, .03, .06, .10, .20):
            continue
        z = r['later']
        rows.append((f'{r["level"]:.2f}', f'{z["accepted"]:,}', f'{z["hits"]:,}', f'{z["precision"]:.1%}', f'{z["recall"]:.1%}'))
    metrics = ('採用', '一致', '適合率', '再現率') if ja else ('Accepted', 'Correct', 'Precision', 'Recall')
    return (compare('1位と2位の類似度の差の下限' if ja else 'Minimum gap between first and second',
                    metrics, [(r[0], r[1:]) for r in rows], 2)
            + table('撮像Cで差の下限だけを替えた場合' if ja else 'Vary only the gap cutoff in scan C',
                    (('差の下限' if ja else 'Gap'), *metrics), rows, True))


sections = [
    ('absent', '106件の一致をどう読むか', 'What do 106 agreements tell us?',
     '<p><a href="recognition.html#rank">前の試験</a>では、マウス視覚野の撮像CからAを照会しました。Aにも記録のある426個に絞ると、映像3本の応答と学習した重みが同じ細胞を選んだ106件すべてが手作業の核番号と一致しました。[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>次は、Cに記録のある1,496個すべてを照会します。Aの候補に手作業の相手がない1,070個のうち、29個でも両手法が同じ候補を選びました。したがって、採用した対応が手作業と一致する割合は<strong>106 / 135（78.5%）</strong>です。相手がいた426個のうち見つけた割合は<strong>106 / 426（24.9%）</strong>です。</p>'
     '<p>ここでいう「相手がない」は、使った表の中でのことです。撮像範囲、信号の選別、手作業の対応の範囲で候補が決まります。別の細胞と結ぶ必要があるかを調べる前に、まずその場所が記録に含まれるかを調べられます。</p>',
     '<p>In the <a href="recognition.html#rank">preceding test</a>, we queried mouse visual cortex scan C against A. Restricting queries to 426 with a counterpart in A gave 106 cases in which three movie responses and learned weights agreed. All 106 matched the manual nucleus.[[6TNZ57MZ]][[ADD197]]</p>'
     '<p>Now query all 1,496 nuclei from C. Among 1,070 lacking a reference counterpart in A, the two methods still selected the same candidate for 29. The fraction of accepted links matching the reference is <strong>106 / 135 (78.5%)</strong>. The fraction recovered among the 426 available links is <strong>106 / 426 (24.9%)</strong>.</p>'
     '<p>Absence here refers to the tables in use. Imaging coverage, signal selection and manual matching all limit the candidate pool. Check coverage of the location before looking for an alternative assignment.</p>'),
    ('threshold', '1位を採用する条件を一つの撮像で決める', 'Choose acceptance rules on a separate scan',
     '<p>本サイトでは、候補を撮像Aの1,269個に固定しました。まずBの876個を照会し、学習した重みの類似度に下限を置きます。別の規則では、1位と2位の類似度の差に下限を置きます。いずれも下限を0から1まで0.01刻みで選びました。採用した対応のうち正しい割合を適合率、見つけるべき対応を回収した割合を再現率と呼びます。</p>'
     '<p>両者の調和平均（F1）が最大になる値は、類似度で0.43、差で0.06でした。Bで選んだ値をCに適用しました。逆に照会しても互いが1位になる条件も、探索的に比べました。</p>'
     + counts('later', True, '撮像Cでの1,496件。手作業の相手がいるのは426件です。')
     + detail('条件を選んだ撮像と、そこで見た核を外した再集計',
              counts('development', True, '撮像Bの876件。相手がいるのは200件です。')
              + counts('absent_in_development', True, '撮像CからBに現れた核を外した1,229件。相手がいるのは294件です。')
              + '<p>3回の撮像には132個の核が共通します。Bに現れた核を照会から外した場合も、候補はAに固定しています。すべて同じマウスの記録です。</p>'),
     '<p>Keep the 1,269 candidates in scan A fixed. First query all 876 nuclei from B. Set a minimum similarity of learned weights, or separately a minimum gap between the two highest similarities. Search cutoffs from 0 to 1 by 0.01. Precision is the fraction of accepted matches that are correct. Recall is the fraction of available links recovered.</p>'
     '<p>The harmonic mean of precision and recall (F1) peaked at a similarity cutoff of 0.43 and a gap cutoff of 0.06. We transferred these cutoffs from B to C. We also explored requiring first place in both directions.</p>'
     + counts('later', False, 'All 1,496 queries from C. A counterpart is present for 426.')
     + detail('Selection scan and a check excluding its nuclei from the queries',
              counts('development', False, '876 queries from scan B with 200 counterparts.')
              + counts('absent_in_development', False, '1,229 queries from C absent from B, with 294 counterparts.')
              + '<p>All three scans share 132 nuclei. After excluding nuclei from B as queries we still use the complete A candidate pool. All records come from one mouse.</p>')),
    ('budget', '再点検できる件数に合わせて候補を絞る', 'Fit the decision to review capacity',
     '<p>撮像Cで2位との差だけを使い、採用した対応をすべて人が見直すと仮定します。下限を0.06から0.10へ上げると、点検する件数は436件から266件に減ります。手作業と一致する件数は279件から218件になります。170件の点検を省くと、61件の一致もいったん保留になります。</p>'
     + threshold(True)
     + '<p>対応が一つ抜ける影響と、別の細胞を誤って結ぶ影響を、次の応答予測で比べるのが本サイトの提案です。さらに<a href="catalogue.html">視野の重なりが違う撮像</a>にこの条件をそのまま移し、必要な確認量を見積もれます。</p>'
     + run_links('ja', 'rejection', ('R04', 'R11')),
     '<p>Suppose each accepted link in C receives human review. Raising the gap cutoff from 0.06 to 0.10 reduces the number of checks from 436 to 266 and correct links from 279 to 218. Saving 170 reviews defers 61 reference matches.</p>'
     + threshold(False)
     + '<p>We propose measuring how one missing link and one incorrect link affect response predictions. Apply the same rule to <a href="catalogue.html">scans with different overlap</a> to estimate how much checking will be needed.</p>'
     + run_links('en', 'rejection', ('R04', 'R11'))),
]
