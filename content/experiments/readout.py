"""Link traces to observations with a numerical check that spans two releases."""
d = data('readout')
title = ('活動記録の列はどの細胞に対応するか', 'Which cell does a column of activity belong to?')
lead = ('撮像した細胞を配線図で見つけるには、まず応答の表の列を細胞の番号に結びます。同じ映像を繰り返し見せたときのばらつきから、25,628列の並びを検算します。',
        'Placing activity on a wiring map starts with linking columns to cell identifiers. We checked 25,628 columns using variability across repeated presentations of the same movies.')
takeaways = [
    ('<a href="#numbers">数値のある25,078列</a>で、公開された指標を反復記録から再計算します。',
     'Recompute a released statistic from individual trials for <a href="#numbers">all 25,078 columns with a finite reference</a>.'),
    ('<a href="#shift">列を一つずらす試験</a>で、並び順の違いを見つけられるか確かめます。',
     'Test whether the check detects <a href="#shift">a one-column shift</a>.'),
]
fnn = 'https://github.com/cajal/fnn/blob/8f34c6753bd818c8fcd1daa91499a057252bea7e/'
trace_order = 'https://github.com/cajal/foundation/blob/f29631092e7e0205cfef2500a8f189f08e4ca174/foundation/exports/microns.py'
url = 'https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/'
sources = url + 'foundation_model/readme_v3.md'
config = fnn + 'data/train_digital_twin/config.yaml'
evaluator = fnn + 'fnn/evaluate/__init__.py'
statistics = url + 'digital_twin_properties/v2/README.md'


def counts(ja):
    rows = []
    for key, x in d.items():
        a = x['as_release']
        rows.append((key.replace('_', ' / '), ' · '.join(map(str, x['repeats'])), f'{x["columns"]:,}',
                     f'{a["within"]:,} / {a["shared"]:,}', f'{a["missing_same"]:,}'))
    return table('1匹のマウスに同じ映像6本を提示。反復数は映像番号0から5の順です。' if ja else
                 'One mouse, six repeated movies. The six counts are for videos 0 through 5.',
                 ('セッション / 撮像', '反復数', '列数', '許容差内 / 比較可能', '両方で値なし') if ja else
                 ('Session / scan', 'Repeats', 'Columns', 'Within tolerance / finite', 'Undefined in both'), rows)


def compare_order(ja):
    items = []
    for key, labels in [('as_release', ('配布時の順番', 'Published order')), ('shifted', ('1列ずらす', 'Move one column')),
                        ('full_300', ('冒頭10点も含める', 'Include first 10 points'))]:
        r = [x[key] for x in d.values()]
        items.append((labels[not ja], f'{sum(x["within"] for x in r):,} / {sum(x["shared"] for x in r):,}',
                      f'{sum(x["missing_different"] for x in r):,}',
                      ' · '.join(f'{x["median"]:.2e}' for x in r)))
    metrics = (('許容差内 / 比較可能', '片側だけ値なし', '差の絶対値の中央値（撮像順）') if ja else
               ('Within tolerance / finite', 'Undefined on one side only', 'Median absolute difference by scan'))
    return (compare('計算の条件' if ja else 'Choose a check', metrics, [(r[0], r[1:]) for r in items])
            + table('3回の撮像の合計と撮像別の差' if ja else 'Totals over three scans and differences per scan',
                    (('条件' if ja else 'Condition'), *metrics), items))


sections = [
    ('measure', '同じ映像への応答を番号の確認に使う', 'Use repeated movies to check the mapping',
     '<p>同じ脳を二つの装置で測ると、活動記録の列、顕微鏡で見た領域、細胞核にそれぞれ番号が付きます。MICrONSのマウス17797では、手作業の対応表を通じて、観測領域から電子顕微鏡画像の核をたどれます。では、手元の表の第2列はどの領域でしょうか。[[6TNZ57MZ]]</p>'
     f'<p>Wangらの<a href="{sources}">配布ファイル</a>では、最初の撮像の先頭3列は観測番号1、3、4です。<a href="{trace_order}">書き出しコード</a>は記録の並び順を0から始まる列番号に変換しています。そこで撮像ごとの対応表を読み、活動の列と核の表をつなぎます。[[ADD197]]</p>'
     '<p>列がずれても全体の平均は変わりません。本サイトでは、同じ映像を見せたときに各細胞の反応がどれだけ安定するかを使いました。細胞ごとに違う数値を別の公開表と照合すれば、列の並べ違いを検出できます。</p>',
     '<p>Recording columns, imaged regions and nuclei carry different identifiers. In MICrONS mouse 17797, the manual table links an imaged region to a nucleus in the electron micrographs. Which region does the second column represent?[[6TNZ57MZ]]</p>'
     f'<p>In the <a href="{sources}">release from Wang et al.</a>, the first three columns of the first scan refer to units 1, 3 and 4. The <a href="{trace_order}">export code</a> turns trace order into a zero-based column index. We used the per-scan mapping to link columns to the nucleus table.[[ADD197]]</p>'
     '<p>Reordering columns preserves the grand average. To detect a shift, we recomputed how consistently each unit responded to the same movies and compared these individual values with a separate released table.</p>'),
    ('numbers', '3回の撮像で確かめた25,628列', 'Checking 25,628 columns from three scans',
     '<p>原著は、反復の平均から求めた応答にばらつきが残ることを考慮し、予測と観測の相関が届き得る上限を推定しています。この指標が <code>CCmax</code> です。ここでは指標を再計算し、細胞の番号を点検する目的に使います。[[ADD197]]</p>'
     f'<p>本サイトでは、撮像間で重なる細胞の多い3回を選びました。<a href="{config}">公開設定</a>に従い、各映像で300時点から冒頭の10時点を除きました。156回の提示に対応する処理済みの活動から計算し、<a href="{statistics}">別配布の表</a>との差の絶対値が0.00001未満なら一致としました。</p>'
     + counts(True)
     + '<p>比較できた25,078列がすべて一致しました。残る550列では両方で有限の値が得られない位置も一致しました。これらは複数の撮像を合わせた列数です。細胞ごとの解析では同じ核をもう一度まとめます。</p>'
     + detail('原著の式と配布コードの使い分け',
              f'<p>原著の式は同じ刺激を繰り返す回数を一つの数で表します。実際の配布表では映像ごとに6～10回の記録があります。<a href="{evaluator}">配布コード</a>に従い、各時点の反復数に応じて平均応答と各反復の分散から信号の分散を推定しました。反復が少ない映像の空欄は計算から外します。</p>'
              '<p>推定した信号の分散を平均応答の分散で割り、平方根を取ります。繰り返しの間での変動が大きいと、推定した信号の分散が負になることがあります。有限の推定値と値が定まらない位置を別に照合しました。[[ADD197]]</p>'),
     '<p>The paper estimates a ceiling on the correlation between prediction and observation, allowing for noise that remains after averaging repeats. We recomputed this statistic, <code>CCmax</code>, to check the unit mapping.[[ADD197]]</p>'
     f'<p>We chose three scans with substantial overlap in cell coverage. Following the <a href="{config}">released settings</a>, we discarded the first 10 of 300 samples per video. For 156 presentations we used the processed activity arrays. Our tolerance was an absolute difference below 0.00001 from the <a href="{statistics}">separate table</a>.</p>'
     + counts(False)
     + '<p>All 25,078 finite values agreed. The other 550 columns had undefined values in both sources, at the same positions. These are column counts across scans. A cell-level analysis groups repeated records by nucleus.</p>'
     + detail('How the formula and the code handle repeats',
              f'<p>The paper gives the formula with a common number of repeats. The available files contain 6 to 10 trials per movie. Following the <a href="{evaluator}">released code</a>, we estimated signal variance from the variance of the mean response and the variances of individual repeats, accounting for the count at each sample. Padding for absent repeats is excluded.</p>'
              '<p>The statistic is the square root of the ratio of estimated signal variance to the variance of the mean response. High variability across repeats can yield a negative signal variance estimate. We compared finite values and locations of undefined estimates separately.[[ADD197]]</p>')),
    ('shift', '列をずらす試験と時間の範囲を変える試験', 'Change the column order or time window',
     '<p>一つ目の対照では、撮像ごとに最後の列を先頭に移し、ほかの列を一つずつ右へ動かしました。二つ目は列の順番を保ち、冒頭の10時点を含める設定です。分母には両方で数値が得られる列を使います。</p>'
     + compare_order(True)
     + '<p>1列ずらすと許容差に入る列は0本です。冒頭の10時点を含めると、差の中央値は約0.003です。照合できる桁数が変わったとき、番号の取り違えと計算区間の違いを調べる目安になります。</p>'
     '<p>この試験で確認したのは配布された表どうしの対応です。<a href="pairing.html">記録と核の対応</a>を経て、次は<a href="recognition.html">別の撮像で同じ細胞を選べるか</a>を試します。</p>'
     + run_links('ja', 'readout', ('R03', 'R04', 'R11')),
     '<p>For one control, move the last column to the front within each scan and shift all others one place right. For a second, retain the order and include the first ten samples. Denominators count columns finite on both sides.</p>'
     + compare_order(False)
     + '<p>Zero columns fall within tolerance after the shift. Including the first ten samples gives a median difference around 0.003. These controls help diagnose a mapping change or a window change when agreement loses digits.</p>'
     '<p>This checks consistency between released tables. With the <a href="pairing.html">map from units to nuclei</a> we can ask <a href="recognition.html">which cell is which in a separate scan</a>.</p>'
     + run_links('en', 'readout', ('R03', 'R04', 'R11'))),
]
