"""Two detectors on one brain. Distinguish pairs, matched paths and fixed capacity."""
d = data('redetection')
a, b, rows, cap = d['first'], d['second'], d['comparison'], d['fixed_size']
base = 'https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections'
title = ('同じ脳のシナプスを検出し直すと、同じ経路が残るか',
         'Do the same routes survive a second synapse detector?')
lead = (
    '1個体の脳で細胞の区切りを固定し、シナプスを見つける方法を替えます。少なくとも一方にある接続のうち、両方にあるのは66.45%です。中継点も同じ2段の経路では54.73%になります。各方向に接点が5か所以上ある場合です。',
    'Hold the cells of one fly fixed and switch synapse detectors. At five contacts per directed pair, 66.45% of connections found by either method are shared. For two steps through the same relay the share is 54.73%.')
takeaways = [
    ('<a href="#units">原著の本文と図に出てくる二つの数</a>を、公開ファイルから数え直せます。',
     'Reproduce <a href="#units">two different counts in the text and figure</a> from one public file.'),
    ('<a href="#overlap">何を分母にするか</a>によって、接点数の基準を厳しくしたときの見え方が変わります。',
     '<a href="#overlap">Change the denominator</a> and see how that changes the trend at stricter cutoffs.'),
    ('<a href="#budget">同じ本数の接続で回路を作る場合</a>は、同数の候補をどれだけ選ぶかで一致度に幅が出ます。',
     'Compute the limits imposed by ties <a href="#budget">when two circuits have room for the same number of edges</a>.'),
]


def units(ja):
    return table('同一の版783で数えた接点と細胞の組' if ja else 'Counts on the same v783 snapshot',
                 ('数える単位', 'Buhmann', 'Princeton') if ja else ('Unit', 'Buhmann', 'Princeton'),
                 [(s if ja else t, f'{a[k]:,}', f'{b[k]:,}') for k, s, t in (
                     ('contacts', '接点', 'Contacts'), ('rows', '方向付きの組と領域', 'Directed pairs by region'),
                     ('pairs', '方向付きの組', 'Directed pairs'), ('pairs_at_five', '5か所以上の組', 'Pairs with ≥5 contacts'),
                     ('contacts_at_five', 'その組の接点', 'Their contacts'))], True)


def overlap(ja):
    labels = (('Buhmannのうち共通', 'Princetonのうち共通', 'どちらかにある組のうち共通', '2段の経路のうち共通')
              if ja else ('Share of Buhmann', 'Share of Princeton', 'Share of union', 'Share of two-step union'))
    shares = [(str(r['minimum']), *[f'{value:.2%}' for value in
               (r['both']/r['first'], r['both']/r['second'], r['jaccard'], r['walk_jaccard'])]) for r in rows]
    return (compare('1方向の接点数の下限を選ぶ' if ja else 'Choose a contact threshold per direction',
                    labels, [(r[0], r[1:]) for r in shares], 2)
            + table('両方で見つかった割合' if ja else 'Fraction shared by both detectors',
                    ['最低数' if ja else 'Minimum', *labels], shares)
            + detail('方向付きの組を実数で確かめる' if ja else 'Inspect the raw pair counts',
                     table('接点を合計してから最低数で区切った結果' if ja else 'After summing contacts over regions',
                           ('最低数', 'Buhmannのみ', '共通', 'Princetonのみ') if ja else
                           ('Minimum', 'Only Buhmann', 'Both', 'Only Princeton'),
                           [(r['minimum'], *[f'{r[k]:,}' for k in ('only_first', 'both', 'only_second')]) for r in rows])))


def budget(ja):
    k = cap['budget']
    return table('接点6か所で並ぶ候補を選ぶ両極端' if ja else 'Two extremes for ties at six contacts',
                 ('同数での優先順', '共通の組', '片側ごとの入れ替わり', '両方にある割合') if ja else
                 ('Tie priority', 'Shared', 'Replaced per set', 'Share of union'),
                 [(name, f'{n:,}', f'{k-n:,}', f'{j:.2%}') for name, n, j in zip(
                    ('元の表にない組から', '元の表にある組から') if ja else
                    ('New pairs first', 'Original pairs first'), cap['overlap'], cap['jaccard_range'])])


def files(ja):
    texts = ('領域別の元表（圧縮CSV）', '検出法の説明') if ja else ('Regional inputs (gzipped CSV)', 'Detector documentation')
    return (f'<p>{texts[0]}　<a href="{base}_no_threshold.csv.gz">Buhmann</a> · '
            f'<a href="{base}_princeton_no_threshold.csv.gz">Princeton</a> · '
            f'<a href="https://codex.flywire.ai/about_flywire">{texts[1]}</a></p>')


sections = [
    ('check', '検出の正しさを人が調べた範囲', 'What experts checked in the images',
     '<p>同じショウジョウバエの脳で配線図が変わる理由を調べます。電子顕微鏡の画像を細胞ごとに分けた結果を固定します。どこに信号を渡す接点があるかを、Buhmann法とPrinceton法で比べます。[[ADD196]][[YU2025_SYN]]</p>'
     '<p>Yuらの査読前原稿第1版の図3では、検出が難しい細胞を含む12区画と対照4区画を使いました。人が記録した接点を基準に、両端の区画番号と500 nm以内の位置で判定します。全16区画でPrinceton法がより多くの正解を拾いました。[[YU2025_SYN]]</p>'
     '<p>別に、Princeton法が見つけた接点から無作為に1,000件を選んだ評価では、専門家が90.4%を正しい組と判定しました。受け手の検出や割り当ての誤りは7.3%、判断が分かれるものは2.3%でした。ここからは、検出の違いが回路の入力にどう伝わるかを本サイトで計算します。[[YU2025_SYN]]</p>',
     '<p>Start from a single adult fly and hold the segmentation of its electron micrographs fixed. Compare which contacts carry signals between cells according to the Buhmann and Princeton detectors.[[ADD196]][[YU2025_SYN]]</p>'
     '<p>Figure 3 of the first preprint by Yu and colleagues used 12 challenging volumes and four controls. The team matched segment IDs at both ends and searched within 500 nm of a human annotation. Princeton recovered a higher fraction of annotated contacts in all 16 volumes.[[YU2025_SYN]]</p>'
     '<p>Separately, experts reviewed 1,000 random Princeton predictions. They judged 90.4% correct, 7.3% errors in postsynaptic detection or assignment, and 2.3% uncertain. The following site analysis asks how detector changes propagate into circuit inputs.[[YU2025_SYN]]</p>'),
    ('units', '2,228万行から1,977万組への集計', 'From 22.3 million rows to 19.8 million pairs',
     '<p>第1版10頁の本文にはPrinceton法で22,285,323、同じ頁の図5の上部には19,773,733という数があります。12頁のファイル説明に沿って、FlyWireの公開データベースCodexから両方を再現できます。[[YU2025_SYN]]</p>'
     + units(True)
     + '<p>前者は<strong>送信元、受信先、領域</strong>の行数に一致します。後者は<strong>送信元と受信先</strong>でまとめた組数に一致します。両端の細胞番号が同じ行をまとめても、接点の合計76,944,499は変わりません。Buhmann法の15,091,983は組数と一致します。</p>'
     '<p>両方式とも、領域をまたいで合計して5か所以上の組を選ぶと、別に配布された5か所以上の表と全組の接点数が合いました。<a href="flydata.html#order">3か所と2か所に分かれる例</a>で、適用する順序を確かめられます。</p>',
     '<p>Page 10 of v1 gives 22,285,323 for Princeton in the text and 19,773,733 above the plot in Figure 5. Using the file definition on page 12, we can reproduce both numbers from the FlyWire database Codex.[[YU2025_SYN]]</p>'
     + units(False)
     + '<p>The first equals the number of <strong>source, target and region</strong> rows. The second counts distinct <strong>source and target</strong> pairs. Summing over regions preserves all 76,944,499 contacts. The Buhmann value of 15,091,983 matches the number of pairs.</p>'
     '<p>For both detectors, summing first and then selecting pairs with five or more contacts reproduces every pair and count in the corresponding thresholded file. Check the order on <a href="flydata.html#order">a three-plus-two example</a>.</p>'),
    ('overlap', '接続の一致と中継経路の一致', 'Agreement of connections and two-step walks',
     '<p>5か所以上でそろえると、両方にあるのは2,568,212組です。Buhmann法の95.10%がPrinceton法にもあります。逆向きに照合すると68.81%です。二つの方法を対等に比べるには、両方にある組数を、どちらかにある全3,864,761組で割ります。この割合をJaccard係数と呼びます。</p>'
     + overlap(True)
     + '<p>下限を5から20に上げると、Buhmann法で選んだ組が両方で見つかる割合は上がります。一方、どちらかにある組を分母に取ると共通の割合は下がります。どの方法が正しかったかは、片方だけが検出した場所の画像で調べられます。</p>'
     '<p>次はX → M → Yの3細胞の番号で照合します。各中継点Mで入る本数と出る本数を掛けて足します。Xに戻る経路も数えます。5か所以上で共通の経路は261,363,547本、どちらかにある経路は477,586,357本です。片方の表だけにある接続でも、中継点の相手が多いと多数の経路に関わります。</p>',
     '<p>At five contacts, 2,568,212 directed pairs are shared. Princeton contains 95.10% of Buhmann pairs. Buhmann contains 68.81% of Princeton pairs. A symmetric comparison divides the shared count by the 3,864,761 pairs present in either set. This is the Jaccard index.</p>'
     + overlap(False)
     + '<p>Raising the cutoff from five to twenty increases the fraction of Buhmann pairs also found by Princeton. Yet the shared fraction of the union falls. To assess correctness, review the image locations behind pairs unique to each method.</p>'
     '<p>Now match all three identifiers in X → M → Y. At each relay M, multiply incoming by outgoing counts and sum across relays, including returns to X. At five contacts, 261,363,547 walks occur in both sets out of 477,586,357 distinct walks in their union. An edge seen by just one detector can affect many walks if its relay has many partners.</p>'),
    ('budget', '計算に載せる接続数を同じにした場合', 'Give each model the same number of connections',
     '<p>検出数が多いほど分母が大きくなります。そこで本サイトでは、Buhmann法の5か所以上と同じ2,700,513組をPrinceton法から接点の多い順に選びます。7か所以上が2,479,721組です。残り220,792枠を、6か所で並ぶ522,351組から選びます。</p>'
     + budget(True)
     + '<p>同数の候補には元の表と共通の組が240,902組、ほかの組が281,449組あります。どちらだけでも残り枠を埋められます。最も重なりが大きくなる選び方でも、片側で342,454組が入れ替わります。表の幅は選び方から決まる上下限です。</p>',
     '<p>A detector that finds more pairs increases the denominator. We therefore fill the 2,700,513 slots in the Buhmann five-contact set with the strongest Princeton pairs. There are 2,479,721 pairs at seven or more contacts. Choose the remaining 220,792 slots from 522,351 tied at six.</p>'
     + budget(False)
     + '<p>Among the tied pairs, 240,902 are in the original set and 281,449 are outside it. Either group can fill the remaining slots. Even maximizing overlap replaces 342,454 pairs on each side. These are exact bounds over possible tie choices.</p>'),
    ('predict', '出力の差を見分ける中継細胞の選び方', 'Choose a relay that separates output predictions',
     '<p><strong>次の実験案です。</strong> 同じ細胞番号と刺激、同じ強さの換算規則を使い、配線だけを替えます。両モデルで応答が似る入力と、特定の中継細胞を抑えると予測が分かれる入力を選びます。予測を分ける接点を画像で再確認し、別に確保した介入応答と照らします。</p>'
     '<p>再確認した接続で差が縮めば、その領域の校正を優先できます。差が続けば、接点当たりの強さや刺激前の活動を実測した値に替えて比べます。配線の一致から機能の再現へ進むための切り分けです。</p>'
     + run_links('ja', 'redetection', ('R01', 'R02', 'R04', 'R05'), files(True)),
     '<p><strong>Proposed experiment.</strong> Keep cell IDs, stimuli and the rule for converting counts to weights fixed. Switch wiring only. Select one input with similar responses and another for which suppressing a relay separates model predictions. Review the decisive contacts in the images and test against reserved intervention responses.</p>'
     '<p>If reviewing the connections narrows the gap, prioritise that region for proofreading. If it persists, compare measured contact strengths and pre-stimulus activity as additional inputs. This separates wiring agreement from functional prediction.</p>'
     + run_links('en', 'redetection', ('R01', 'R02', 'R04', 'R05'), files(False))),
]
