"""What can be inferred about a memory trace from a pooled synapse count?"""
d = data('retention')
title = ('枝の同じ位置に棘が戻ると、同じ経験を思い出せるか',
         'Can a spine at the same site support recall of the same experience?')
lead = (
    'マウスは人工冬眠を経ても、学習した場所を区別できました。海馬の画像からその個体の記憶を読み取るには、棘が戻った位置と、その棘へ信号を送る相手をどう結び付ければよいでしょうか。',
    'Mice still distinguished learned contexts after artificial hibernation. To read an individual memory from images of the hippocampus, how should we link the site where a spine reappeared to the cell sending it a signal?')
takeaways = [
    ('<a href="#sites">同じ枝を追った画像</a>から、構造の回復を測る二つの分母を区別します。',
     'Images of <a href="#sites">the same branch over time</a> suggest two denominators for recovery.'),
    ('<a href="#weights">12個中4個と60個中2個</a>という集計から、マウスごとの割合が取り得る範囲を計算します。',
     'Use <a href="#weights">4 of 12 versus 2 of 60</a> to bound the mean across mice.'),
    ('<a href="#recall">どの場所を覚えたか</a>を、初回の行動を伏せて予測する実験を提案します。',
     'Predict <a href="#recall">which place was learned</a> before seeing the first test response.'),
]


def span(a, b, ja):
    left, right = (f'{v:.1f}'.replace('-', '−') for v in (a, b))
    if left == right:
        return left
    return left + ('〜' if ja else ' to ') + right


def limits(ja):
    variants = []
    for r in d['equal_mouse_sensitivity']:
        cap = r['max_sample_ratio']
        label = ({1: '同数', 2: '2倍以内', 4: '4倍以内', None: '上限を置かない'} if ja else
                 {1: 'Equal counts', 2: 'At most 2×', 4: 'At most 4×', None: 'Unrestricted'})[cap]
        rates = [span(r[key]['lo_pct'], r[key]['hi_pct'], ja) + '%' for key in ('clustered', 'random')]
        delta = span(*r['difference_pp'], ja) + ('ポイント' if ja else ' pp')
        variants.append((label, rates + [delta]))
    heads = ('標識した棘の集まり', '無作為に選んだ棘', '差') if ja else ('Tagged clusters', 'Random sample', 'Difference')
    return (compare('各群で1匹あたりの観察数にどこまで偏りを許すか' if ja else
                    'Allowed imbalance in spines per mouse within each group', heads, variants, 1)
            + table('各個体の割合を同じ重みで平均したときの範囲' if ja else
                    'Possible equally weighted means across mice. Differences in percentage points (pp).',
                    [('最多と最少の比' if ja else 'Largest / smallest'), *heads],
                    [[name, *numbers] for name, numbers in variants]))


def worked(ja):
    r = d['equal_mouse_sensitivity'][1]
    a = ' + '.join(r['clustered']['example_lo'])
    b = ' + '.join(r['random']['example_hi'])
    return (f'<p>例えば、標識した側で（{a}）÷ 2 なら25.0%です。無作為に選んだ側で（{b}）÷ 3 なら5.6%です。差の下限は丸める前の値で19.4ポイントです。いずれも総数と両立する仮の配分です。</p>' if ja else
            f'<p>For example, ({a}) / 2 gives 25.0% for the tagged spines. For the random sample, ({b}) / 3 gives 5.6%. The lower bound from the unrounded values is 19.4 percentage points. These allocations are hypothetical.</p>')


sections = [
    ('sites', '同じ位置、同じ接続、同じ行動をどう測るか',
     'Measuring the same site, the same connection and the same behavior',
     '<p>Linらはマウスの体温と代謝が一時的に下がる人工冬眠を用いました。回復後も、マウスは以前の経験に応じて場所ごとに動きを止める時間を変えました。迷路では覚えた報酬位置への選択も調べています。これは生きた脳が自ら回復する過程を追える実験です。以下の図番号と数値は、著者が公開した査読前の第1版に対応します。[[LIN2025_RETENTION]]</p>'
     '<p>海馬の神経細胞には、信号を受け取る枝から小さい突起が出ています。この突起を樹状突起棘と呼びます。著者らは3匹の枝7本を繰り返し撮影しました。図3Jでは、最初に見え、翌日に見えなくなり、3日後に同じ位置に現れる棘に注目しています。[[LIN2025_RETENTION]]</p>'
     '<ul><li><strong>消えた棘のうち何個が戻るか。</strong> 図3Kの説明では、戻った数を一度消えた数で割ります。初期状態をどこまで復元できるかに対応します。</li>'
     '<li><strong>新たに現れた棘のうち何個が元の位置にあるか。</strong> 回復後の画像から過去の接続を推定する際には、こちらも必要です。</li></ul>'
     '<p>例えば10個消え、6個現れ、そのうち5個が元の場所にあれば、最初の割合は50%、次は83%です。さらに、そこで同じ細胞からの入力が戻ったかを調べるには、相手側の軸索をたどります。</p>',
     '<p>Lin and colleagues studied a reversible reduction in mouse body temperature and metabolism. After recovery, the mice still differed in how long they froze in two contexts according to prior experience. The team also tested choices toward a learned reward location in a maze. This model follows recovery in a living brain. Panel labels and values below refer to the authors’ first preprint version.[[LIN2025_RETENTION]]</p>'
     '<p>A dendritic spine is a small projection on a receiving branch of a neuron. The team imaged seven branches in three mice repeatedly. Figure 3J marks a spine present initially, absent the next day and present at the same site three days after the first image.[[LIN2025_RETENTION]]</p>'
     '<ul><li><strong>How many lost spines returned?</strong> The caption to panel 3K divides the number that returned by the number lost. This asks how much of the original state can be recovered.</li>'
     '<li><strong>How many newly visible spines occupy old sites?</strong> This also matters when using a later image to infer earlier connections.</li></ul>'
     '<p>Suppose ten spines disappear and six appear, five at old sites. The answers are 50% and 83%. To ask whether the same cell supplies the input, trace the axon on the other side.</p>'),
    ('partners', '複数の棘に接続する終末を数える', 'Counting terminals that contact multiple spines',
     '<p>Uytiepoらは学習時に活動した細胞を標識し、1週間後にマウス海馬の配線を調べました。学習群では、複数の棘につながる終末が、標識された軸索で多く見つかりました。標識のない樹状突起も入力を受けていました。相手が誰かを調べる動機になります。[[LP5F3H2Q]]</p>'
     '<p>Linらの図5Mでは、棘の側から相手をたどっています。人工冬眠中に標識が集まった箇所を選ぶと、複数の棘につながる終末に接したのは2匹の12個中4個です。人工冬眠を経ていない3匹から無作為に選んだ棘では、60個中2個でした。[[LIN2025_RETENTION]]</p>'
     '<p><strong>分母を変えた計算例です。</strong> 5個の終末のうち1個が2本の棘に、残りが各1本につながるとします。終末から見れば複数に接続する割合は1/5です。棘から見ればその終末に当たる割合は2/6です。両方の数を記録すれば、分岐の多さと入力の広がりを分けて比較できます。</p>',
     '<p>Uytiepo and colleagues labeled neurons active during learning and examined mouse hippocampal wiring one week later. In the conditioned group, labeled axons had more terminals contacting multiple spines. Unlabeled dendrites also received inputs. This motivates tracing the identities of the partners.[[LP5F3H2Q]]</p>'
     '<p>Lin et al. traced the connection starting at a spine in panel 5M. Of 12 spines in tagged clusters during artificial hibernation in two mice, four contacted a terminal with multiple spine partners. Of 60 spines randomly sampled from three mice without artificial hibernation, two did.[[LIN2025_RETENTION]]</p>'
     '<p><strong>Example with two denominators.</strong> Suppose one of five terminals contacts two spines and each remaining terminal contacts one. One fifth of the terminals have multiple partners. Two of six spines contact such a terminal. Recording both counts separates branching at the sender from the distribution of inputs across receivers.</p>'),
    ('weights', '1匹ずつ同じ重みで数えると、差はどこまで動くか',
     'How much can the difference move when each mouse counts equally?',
     '<p><strong>本サイトの計算です。</strong> 図5Mの割合と標本数から上の整数を求めました。棘をまとめて比べると差は30ポイントです。次に、各群で1匹あたりの観察数の偏りを変えます。各個体には少なくとも1個を割り当て、総数と両立するすべての整数の組み合わせを調べました。</p>'
     + limits(True) + worked(True)
     + '<p>観察数の偏りを大きく許すと差の向きも変わり得ます。表は合計値から決まる範囲で、信頼区間とは意味が異なります。実際の個体別の分母と陽性数が分かれば、どの値になるかを直接計算できます。</p>'
     + detail('原著の計算を確かめる', f'<p>棘を単位にした2行2列の内訳は4対8と2対58です。フィッシャーの正確確率検定を両側で計算すると p = {d["fisher_spines"]:.4f} となり、図5Mの説明と一致します。個体内の相関と、棘を選ぶ条件の違いは別に評価します。[[LIN2025_RETENTION]]</p>'),
     '<p><strong>Site calculation.</strong> The percentages and denominators in panel 5M specify the integer counts above. Pooling spines gives a difference of 30 percentage points. We varied the allowed imbalance in the number of spines sampled per mouse in each group. We enumerated all integer allocations consistent with the totals and at least one spine per mouse.</p>'
     + limits(False) + worked(False)
     + '<p>With sufficient imbalance, the difference can change sign. The bounds describe possibilities consistent with the totals. They are distinct from confidence intervals. Counts of positive and inspected spines per mouse would give the actual mean.</p>'
     + detail('Reproducing the published calculation', f'<p>At spine level the two rows contain 4 versus 8 and 2 versus 58. A two-sided Fisher exact test gives p = {d["fisher_spines"]:.4f}, matching the caption to panel 5M. Within-animal dependence and selection of spines require separate assessment.[[LIN2025_RETENTION]]</p>')),
    ('recall', '復元した回路から、覚えた場所を予測する', 'Predict the learned place from the reconstructed circuit',
     '<p>著者らは、特定の結合が残る仕組みと、回復時に回路を組み直す仕組みが協調する可能性を論じています。図4Fで同じ場所の活動を比べた対象は、比較する両方の時点で場所に応じて活動する細胞です。別添の方法では、同じ3匹を人工冬眠あり、次に人工冬眠なしの順で調べています。[[LIN2025_RETENTION]]</p>'
     '<p><strong>本サイトの実験案です。</strong> 図5Mでは、脳の状態と棘の選び方が同時に変わります。両方の状態で無作為抽出と標識による抽出を行い、同じ基準で比べます。さらに個体ごとに覚える場所を変え、次の三つの予測を比べます。</p>'
     '<ol><li>回復後の棘の位置だけを使って、最初に向かう場所を予測します。</li><li>同じ終末からどの枝に入力が届くかを加えます。枝ごとの入力数を保って相手を入れ替えた予測と比べます。</li><li>回復中の変化を加えます。正解や報酬を与える前の初回を、別の個体で評価します。</li></ol>'
     '<p>相手の情報で予測が改善すれば、終末と枝の対応を保存対象に加えます。回復過程を加えたときに改善すれば、時間を追った測定が役立ちます。両方が同じ成績なら、二つのモデルが違う場所を選ぶ条件を次の試験に使えます。</p>'
     + run_links('ja', 'retention', ('R01', 'R04', 'R08', 'R11')),
     '<p>The authors discuss how retained connections might cooperate with processes that rebuild a circuit during recovery. In panel 4F, comparison of maps uses cells tuned to place at both time points. The supplementary methods describe the same three mice studied first with artificial hibernation and then without it.[[LIN2025_RETENTION]]</p>'
     '<p><strong>Proposed test.</strong> State and spine selection vary together in panel 5M. Use both random and label-based sampling in each state. Vary the learned location across animals and compare three predictions.</p>'
     '<ol><li>Predict the first location approached from post-recovery spine positions alone.</li><li>Add the branches receiving input from each terminal. Compare with exchanged partners that preserve the input count of each branch.</li><li>Add the trajectory during recovery. Evaluate the first response of held-out animals before revealing the correct answer or delivering a reward.</li></ol>'
     '<p>A gain from partner identity would support preserving the terminal-to-branch mapping. A gain from recovery trajectories would favor time-resolved measurements. If performance is tied, test a condition in which the two models choose different places.</p>'
     + run_links('en', 'retention', ('R01', 'R04', 'R08', 'R11'))),
]
