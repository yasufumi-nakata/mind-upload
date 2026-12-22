"""Negative control for joining connectome data at a shared cell."""
d = data('identity')
a, b = d['model_630'], d['model_783']
example = b['example_at_five']
assert example == a['example_at_five']
x, relay_a, relay_b, y = example['ids']
shared = example['rounded_relay']
model = 'https://github.com/philshiu/Drosophila_brain_model/tree/91bdd1e7dcf193f3e7ca5a8933497fcef63b7960'
title = ('細胞番号の丸めで、別々の配線がつながる仕組み',
         'How rounding cell identifiers can connect separate circuits')
lead = (
    'ハエの脳で、同じ接続表を二つの方法で読みます。中継細胞の番号だけを丸めると、接続数も接点数も同じまま、見かけの2段の経路が約2,546万本増える条件があります。',
    'Read one fly wiring table in two ways. Rounding only the relay identifier can add 25.46 million apparent two-step walks while leaving every connection and contact count intact.')
takeaways = [
    ('<a href="#one">2細胞が一つの番号になる例</a>を、同じ脳の2版で追います。',
     'Follow <a href="#one">two cells that become one key</a> in two versions of the same brain.'),
    ('<a href="#count">どれだけの経路が加わるか</a>を、残す接点数ごとに計算します。',
     '<a href="#count">Count the added walks</a> at five different cutoffs.'),
    ('<a href="#protect">復元した回路を渡すとき</a>、総数と一緒に照合する項目を選べます。',
     'Choose what to check alongside the totals <a href="#protect">when handing off a circuit</a>.'),
]


def labels(ja):
    return table('同じ番号に丸められる細胞を数える' if ja else 'Cells sharing a key after rounding',
                 ('表', '細胞', '丸めた番号の種類', '番号が重なる細胞') if ja else
                 ('List', 'Cells', 'Rounded keys', 'Cells in collisions'),
                 [(name, f'{r["neurons"]:,}', f'{r["keys"]:,}', f'{r["cells_sharing"]:,}')
                  for name, r in zip(('公開 783', 'モデル 783', 'モデル 630') if ja else
                                     ('Release 783', 'Model 783', 'Model 630'), (d['public_783'], b, a))])


def diagram(ja):
    tags = ('送信元 X', '受信先 Y') if ja else ('Source X', 'Target Y')
    fig = [('A', tags[0], '6 →', 'M₁', '', '·'), ('B', '·', '', 'M₂', '5 →', tags[1]),
           ('丸め後' if ja else 'Rounded', tags[0], '6 →', 'M', '5 →', tags[1])]
    cap = ('AとBは中継点の異なる別々の接続です。M₁とM₂を同じMとして照合した行にだけ、XからYまでの矢印が続きます。'
           if ja else 'A and B are edges with different relays. An apparent route from X to Y arises only when M₁ and M₂ are joined as M.')
    lines = []
    for lab, s, first, r, second, t in fig:
        def edge(w):
            return f'<span class="edge">{w}</span>' if w else '<span></span>'
        lines.append(f'<div class="ex-path" aria-hidden="true"><strong>{lab}</strong><b>{s}</b>{edge(first)}'
                     f'<b>{r}</b>{edge(second)}<b>{t}</b></div>')
    return '<figure class="ex-figure">' + ''.join(lines) + f'<figcaption>{cap}</figcaption></figure>'


def counts(ja):
    rows = []
    for m, v in ((783, b), (630, a)):
        for row in v['by_threshold']:
            rows.append((f'{m} ≥ {row["minimum"]}', f'{row["genuine"]:,}', f'{row["additional"]:,}',
                         f'{row["fraction_added"]:.2%}'))
    return (compare('版と接点数の下限を選ぶ' if ja else 'Choose a version and minimum contacts',
                    ('整数で照合', '丸めで追加', '丸め後の全体に占める追加分') if ja else
                    ('Exact walks', 'Added by rounding', 'Added fraction of rounded result'),
                    [(row[0], row[1:]) for row in rows], 2)
            + table('2段の経路の本数。往復も含みます。' if ja else 'Two-step walks including returns',
                    ('版・最低数', '整数で照合', '追加分', '追加分の割合') if ja else
                    ('Version and cutoff', 'Exact', 'Added', 'Share added'), rows))


sections = [
    ('one', '二つの中継細胞を取り違える例', 'A false link between two relays',
     '<p>1個体の回路を別の装置に移すとき、出発点と終点が同じでも、途中のどの細胞が働くかによって刺激への応答が変わり得ます。ここではファイルの読み方だけが違う対照を本サイトで作りました。原著のデータを手元で正確に読んだ後、意図的に丸めを入れます。[[V4GV7JAJ]]</p>'
     f'<p>送信元Xは <code>{x}</code>、受信先Yは <code>{y}</code> です。5か所以上の接点を持つ組に絞ると、XからYまで1段でも2段でも届きません。ところがXからM₁へは6か所、M₂からYへは5か所の接点があります。</p>'
     + diagram(True)
     + f'<p>M₁は <code>{relay_a}</code>、M₂は <code>{relay_b}</code> です。どちらも倍精度浮動小数点数に一度変換すると <code>{shared}</code> になります。版630と版783の両方で、この2本の接続から同じ見かけの経路ができます。</p>',
     '<p>When moving a circuit to a new device, a change of relay can affect responses even with identical endpoints. We constructed a control by first reading the original files exactly and then deliberately introducing rounding during a single join.[[V4GV7JAJ]]</p>'
     f'<p>Take X = <code>{x}</code> and Y = <code>{y}</code>. At five or more contacts per edge, X cannot reach Y in one or two steps. But X sends six contacts to M₁, and M₂ sends five to Y.</p>'
     + diagram(False)
     + f'<p>M₁ is <code>{relay_a}</code> and M₂ is <code>{relay_b}</code>. A single conversion to double precision rounds both to <code>{shared}</code>. The same apparent route appears in versions 630 and 783.</p>'),
    ('precision', '番号を丸めるとどの細胞が重なるか', 'Which identifiers collide?',
     '<p>細胞番号は18桁の整数です。この大きさの値を倍精度（binary64）で表すと、隣り合う表現可能な数の間隔は128になります。その間に入る別々の細胞が同じ値に丸まることがあります。1つの番号に重なる細胞をすべて数えました。</p>'
     + labels(True)
     + '<p>公開された版783と計算用の版783の違いは<a href="flydata.html#match">入出力のない616細胞</a>です。丸めで重なる細胞数は、表に含めた相手によって変わります。番号を保つと、この二つの違いを分けて調べられます。[[LIN2024_NETWORK]]</p>',
     '<p>Cell IDs here are 18-digit integers. At this magnitude, adjacent representable values in double precision (binary64) are 128 apart. Several distinct cells can round to one number. We count every cell sharing a rounded key.</p>'
     + labels(False)
     + '<p>The public and model lists for version 783 differ by <a href="flydata.html#match">616 cells with zero incident edges</a>. Which IDs collide depends on which other cells are in the list. Preserving the IDs lets us separate those effects.[[LIN2024_NETWORK]]</p>'),
    ('count', '中継点の照合だけを変えたときの経路数', 'Change only the join at the relay',
     '<p>1本目の受け手と2本目の送り手の番号が同じなら、2段の経路を1本と数えます。例えば入力2本、出力3本の中継点には2 × 3 = 6通りあります。出発点に戻る経路も含めます。同じ終点へ別の中継点を通るときは、別に数えます。</p>'
     + counts(True)
     + '<p>版783で各方向5か所以上を求めると、整数で285,584,422本、丸めた照合で311,045,271本です。増えた25,460,849本は後者の8.19%です。これは元データに特定の変換を施した場合の影響です。原著が報告した誤り率とは区別しています。</p>'
     + detail('全経路を並べずに計算する方法',
              '<p>同じ値に丸められる細胞をまとめます。その集まりに入る本数の和と、そこから出る本数の和を掛けます。そこから各細胞ごとの「入力数 × 出力数」の和を引くと、別々の細胞をつないだ分だけが残ります。全グループで足した値が表の追加分です。</p>'),
     '<p>A two-step walk is a pair of edges whose first target matches the next source. A relay with two inputs and three outputs contributes 2 × 3 = 6 walks. We include returns to the starting cell and count different relays between the same endpoints separately.</p>'
     + counts(False)
     + '<p>In version 783 at five or more contacts, exact integers give 285,584,422 walks. Rounding gives 311,045,271. The 25,460,849 added walks are 8.19% of the latter. This measures the effect of a deliberate conversion on the archived data. It does not estimate an error rate in the original work.</p>'
     + detail('Calculate without enumerating the walks',
              '<p>For cells sharing one key, multiply total incoming edges by total outgoing edges. Subtract the sum of each cell’s own incoming times outgoing count. What remains joins different cells. Sum over keys to obtain the added column.</p>')),
    ('protect', '受け渡し後に中継細胞を確かめる方法', 'Verify the relays after transfer',
     f'<p><a href="{model}">公開表</a>には細胞番号と、表の先頭を0として数えた行番号の両方があります。本サイトの計算では両端について、行番号をたどった先の細胞番号と接続表の値を全行で照合しました。[[V4GV7JAJ]]</p>'
     '<p>細胞番号は入出力の段階から64ビット整数か文字列として保ちます。モデルへ渡した後、番号の重複数と行の対応を照合し、上のXからYまでの経路が現れるかを試します。ここを通過したら、次は<a href="redetection.html">シナプス検出法を替えたときの変化</a>を調べられます。</p>'
     + run_links('ja', 'identity', ('R01', 'R02', 'R11')),
     f'<p>The <a href="{model}">public tables</a> give both cell IDs and zero-based row indexes. For both endpoints of every edge, we checked that following the index returned exactly the stored ID.[[V4GV7JAJ]]</p>'
     '<p>Read and write IDs as 64-bit integers or strings throughout. On the receiving side, check duplicates and row mappings, then test whether the spurious walk from X to Y appears. After that check, <a href="redetection.html">vary the synapse detector</a> to measure a separate source of variation.</p>'
     + run_links('en', 'identity', ('R01', 'R02', 'R11'))),
]
