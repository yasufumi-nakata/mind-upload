# 実験ノートの計算を再現する / Reproduce the research notes

[日本語の実験ノート](https://mind-upload.com/ja/experiments/) · [Research notes in English](https://mind-upload.com/experiments/) · [集計値 / Results](../data/experiments/)

各節の名前はスクリプト名と掲載データ名に共通です。まず小さな例で結果を照合し、次に研究課題を一つ選んでください。原著の値を再現する計算、本サイトで考えた比較、仮定を変える試算の違いは、各ノートに記しました。

Each heading identifies a script and its published JSON. Start with the small checks below, then choose a question. Each note describes which observations come from the original work, what we recalculated and which comparisons vary an assumption.

## 実行方法 / Running the examples

リポジトリのルートで実行します。最初の2本は論文中の数値を使うので、Python標準ライブラリだけで動きます。

Run from the repository root. The first two examples use printed numbers and the Python standard library.

```sh
python3 analysis/replicate.py --list
python3 analysis/replicate.py retention power
```

以下はmacOS・Linux向けの例です。動作確認にはPython 3.12.13と[この版のライブラリ](requirements.txt)を使いました。サイトの閲覧、生成、通常の検査にこれらの追加ライブラリは不要です。

The following commands target macOS or Linux. We tested Python 3.12.13 with the [recorded package versions](requirements.txt). Only the optional analyses use these dependencies.

```sh
python3 -m venv "$HOME/.venvs/mind-upload"
. "$HOME/.venvs/mind-upload/bin/activate"
python3 -m pip install -r analysis/requirements.txt
CACHE="$HOME/.cache/mind-upload"
python3 analysis/replicate.py --cache "$CACHE" --fetch wiring
python3 analysis/replicate.py --cache "$CACHE" wiring
python3 analysis/wiring.py "$CACHE" > "$CACHE/my-wiring.json"
```

- `--fetch` で不足分だけを公開配布元から取得します。次からは保存済みのファイルを使います。スクリプトはSHA-256で版を照合し、不一致なら処理を止めます。元データはリポジトリ外に置いてください。ライセンスと引用条件は各配布元で確認できます。
- `replicate.py` はJSONのキー、配列の順序、件数、ラベルを照合します。浮動小数点数は絶対許容差10⁻⁹、相対許容差10⁻¹⁰で比較し、バイト一致も別に表示します。科学的な許容誤差は各研究で設定する値です。
- 複数の名前を空白で区切れます。全件は `python3 analysis/replicate.py --cache "$CACHE" --all --fetch` で順に実行します。共通入力を一度ずつ保存すると421ファイル、約4.63 GBです。計算中は展開用の空き容量とメモリも使います。
- `replay`、`dropout`、`transfer`、`calibration`、`restart` には、`c++` コマンドとして使えるC++17コンパイラも必要です。[計算本体](fly_replay.cpp)を一時ディレクトリにビルドします。`python3 analysis/test_replay.py` で小さな全細胞計算との一致を確認できます。
- 配布元が更新された場合は、コードに示す版の入力を記載のファイル名で置いてください。各節では参照した版や図を示します。正確なURLとハッシュ値は計算コード、共有モジュール、[発火記録](cascade-files.json)、[行動](choice-files.json)、[映像応答](movie-files.json)の一覧にあります。

- Use `--fetch` to retrieve missing public inputs once. Keep the cache outside the repository. Each input must match the recorded SHA-256 before parsing. Check each distributor’s licence and attribution conditions.
- `replicate.py` checks object keys, array order, counts and labels exactly. It allows numerical roundoff for floats with absolute tolerance 10⁻⁹ and relative tolerance 10⁻¹⁰ and reports byte equality separately. Scientific tolerances depend on the experiment.
- Pass several names separated by spaces or run `python3 analysis/replicate.py --cache "$CACHE" --all --fetch` sequentially. The shared cache holds 421 files, about 4.63 GB, plus working space and memory during analysis.
- For `replay`, `dropout`, `transfer`, `calibration` and `restart`, install a C++17 compiler available as `c++`. The runner builds the [local simulator](fly_replay.cpp) in a temporary directory. Use `python3 analysis/test_replay.py` to compare with a small dense implementation.
- If a distributor changes a file, place the specified release in the cache under the recorded filename. Exact URLs and hashes are in the scripts, shared modules and the manifests for [spikes](cascade-files.json), [behaviour](choice-files.json) and [movies](movie-files.json).

## wiring

[日本語](https://mind-upload.com/ja/experiments/wiring.html) · [English](https://mind-upload.com/experiments/wiring.html) · [wiring.py](wiring.py) · [JSON](../data/experiments/wiring.json) · 4 files · 21.31 MB

WitvlietらのD7・D8のシナプス表とRandiらの図2a・HDF5を細胞名で照合します。方向を保って個体ごとに中継を調べます。

Join Witvliet D7 and D8 to Randi Fig. 2a and the HDF5 file by cell name. Trace directed relays within each animal.

[Witvliet D (2021)](https://doi.org/10.1038/s41586-021-03778-8) · [Randi F (2023)](https://doi.org/10.1038/s41586-023-06683-4) · [Xu M (2013)](https://doi.org/10.1371/journal.pone.0054050) · [Creamer MS (2025)](https://www.biorxiv.org/content/10.1101/2024.09.22.614271v3)

## flydata

[日本語](https://mind-upload.com/ja/experiments/flydata.html) · [English](https://mind-upload.com/experiments/flydata.html) · [flydata.py](flydata.py) · [JSON](../data/experiments/flydata.json) · 4 files · 957.27 MB

FlyWire版783の校正済み表とShiuらの入力を比較します。領域をまたぐ接触を方向別の細胞対に集計します。

Compare proofread FlyWire release 783 with Shiu model inputs. Aggregate contacts by directed pair across regions.

[Dorkenwald S (2024)](https://doi.org/10.1038/s41586-024-07558-y) · [Lin A (2024)](https://doi.org/10.1038/s41586-024-07968-y) · [Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9)

## identity

[日本語](https://mind-upload.com/ja/experiments/identity.html) · [English](https://mind-upload.com/experiments/identity.html) · [identity.py](identity.py) · [JSON](../data/experiments/identity.json) · 5 files · 194.93 MB

版630・783の64ビット整数を保つ条件と、中継点だけ丸める条件で経路を数えます。

Compare 64-bit identifiers in 630 and 783 with rounding confined to relay joins.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9) · [Lin A (2024)](https://doi.org/10.1038/s41586-024-07968-y)

## redetection

[日本語](https://mind-upload.com/ja/experiments/redetection.html) · [English](https://mind-upload.com/experiments/redetection.html) · [redetection.py](redetection.py) · [JSON](../data/experiments/redetection.json) · 7 files · 712.33 MB

CodexのFAFB版783から二つの検出法の出力を比較します。閾値と採用する辺の総数を別々にそろえます。

Use the two Codex FAFB 783 detector exports. Match contact cutoff and edge budget separately.

[Dorkenwald S (2024)](https://doi.org/10.1038/s41586-024-07558-y) · [Yu S-C (2025)](https://www.biorxiv.org/content/10.1101/2025.07.11.664377v1)

## proofreading

[日本語](https://mind-upload.com/ja/experiments/proofreading.html) · [English](https://mind-upload.com/experiments/proofreading.html) · [proofreading.py](proofreading.py) · [JSON](../data/experiments/proofreading.json) · 5 files · 0.67 MB

FlyWireの図5と拡張データ図6に対応する5ファイルです。flycounts.pyで集計用の整数と容器だけを読み取ります。

Read five files for FlyWire Fig. 5 and Extended Data Fig. 6 with the restricted numeric reader in flycounts.py.

[Dorkenwald S (2022)](https://doi.org/10.1038/s41592-021-01330-0)

## edittime

[日本語](https://mind-upload.com/ja/experiments/edittime.html) · [English](https://mind-upload.com/experiments/edittime.html) · [edittime.py](edittime.py) · [JSON](../data/experiments/edittime.json) · 1 file · 1.35 MB

図3のpcg_vs_naive.csvで同じ分割依頼にかかった計算時間を比較します。

Compare compute time for matched split requests using pcg_vs_naive.csv from Fig. 3.

[Dorkenwald S (2022)](https://doi.org/10.1038/s41592-021-01330-0)

## repeats

[日本語](https://mind-upload.com/ja/experiments/repeats.html) · [English](https://mind-upload.com/experiments/repeats.html) · [repeats.py](repeats.py) · [JSON](../data/experiments/repeats.json) · 2 files · 541.36 MB

RandiらのOSF配布物9mecfと細胞名表を使います。野生型の処理済み記録をアーカイブから順に読みます。

Stream processed wild-type records from Randi OSF file 9mecf with names from the HDF5 release.

[Randi F (2023)](https://doi.org/10.1038/s41586-023-06683-4)

## recording

[日本語](https://mind-upload.com/ja/experiments/recording.html) · [English](https://mind-upload.com/experiments/recording.html) · [recording.py](recording.py) · [JSON](../data/experiments/recording.json) · 161 files · 61.36 MB

CASCADEの固定版5c5ccef3でDS10–13とX-DS09–12を比較します。発火時刻と撮像時刻の一致を確認します。

Use CASCADE revision 5c5ccef3, DS10–13 and X-DS09–12. Check both event times and imaging clocks.

[Rupprecht P (2021)](https://doi.org/10.1038/s41593-021-00895-5) · [Huang L (2021)](https://doi.org/10.7554/elife.51675)

## pairing

[日本語](https://mind-upload.com/ja/experiments/pairing.html) · [English](https://mind-upload.com/experiments/pairing.html) · [pairing.py](pairing.py) · [JSON](../data/experiments/pairing.json) · 3 files · 2.83 MB

MICrONSの手作業の対応表v4を版1078・1412・1507で読み、撮像と核の番号を追います。

Trace scan and nucleus keys through manual MICrONS v4 tables from releases 1078, 1412 and 1507.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w)

## alignment

[日本語](https://mind-upload.com/ja/experiments/alignment.html) · [English](https://mind-upload.com/experiments/alignment.html) · [alignment.py](alignment.py) · [JSON](../data/experiments/alignment.json) · 8 files · 28.16 MB

版1078・1507で二つの自動照合、両方が一致した組、著者の統合表を区別します。

Separate the two matching methods, their intersection and the reconciled table in 1078 and 1507.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w)

## readout

[日本語](https://mind-upload.com/ja/experiments/readout.html) · [English](https://mind-upload.com/experiments/readout.html) · [readout.py](readout.py) · [JSON](../data/experiments/readout.json) · 162 files · 1,850.42 MB

マウス17797の撮像4/7・7/5・8/5、6映像156提示を照合します。モデルのZIPからは列対応のCSVだけを読みます。

Recompute response reliability for scans 4/7, 7/5 and 8/5 of mouse 17797 across 156 presentations of six movies. Read only mapping CSV files inside the model ZIP.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## recognition

[日本語](https://mind-upload.com/ja/experiments/recognition.html) · [English](https://mind-upload.com/experiments/recognition.html) · [recognition.py](recognition.py) · [JSON](../data/experiments/recognition.json) · 167 files · 2,066.47 MB

同じ撮像と版1507を、読み出し重みの公開版v2と突き合わせます。核ごとにまとめて候補を選びます。

Match those recordings and release 1507 to the v2 readout weights. Aggregate by nucleus before selecting candidates.

[Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y) · [The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w)

## rejection

[日本語](https://mind-upload.com/ja/experiments/rejection.html) · [English](https://mind-upload.com/experiments/rejection.html) · [rejection.py](rejection.py) · [JSON](../data/experiments/rejection.json) · 167 files · 2,066.47 MB

撮像4/7を候補とし、7/5で固定した採用条件を8/5に移します。

Keep scan 4/7 as the catalogue. Freeze acceptance rules on 7/5 and apply them to 8/5.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## catalogue

[日本語](https://mind-upload.com/ja/experiments/catalogue.html) · [English](https://mind-upload.com/experiments/catalogue.html) · [catalogue.py](catalogue.py) · [JSON](../data/experiments/catalogue.json) · 5 files · 216.04 MB

読み出し重みv2の13撮像から検討に使った3撮像を除き、さらに既出の核を除いて再計算します。

Exclude the three development scans from 13 v2 readout scans, then remove previously seen nuclei as well.

[Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y) · [The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w)

## fusion

[日本語](https://mind-upload.com/ja/experiments/fusion.html) · [English](https://mind-upload.com/experiments/fusion.html) · [fusion.py](fusion.py) · [JSON](../data/experiments/fusion.json) · 5 files · 219.93 MB

版1507の自動統合表と読み出し重みv2を使い、同じ撮像単位の組にそろえて比較します。

Compare the 1507 combined table and v2 readouts on the same recorded unit pairs.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## movies

[日本語](https://mind-upload.com/ja/experiments/movies.html) · [English](https://mind-upload.com/experiments/movies.html) · [movies.py](movies.py) · [JSON](../data/experiments/movies.json) · 167 files · 2,066.47 MB

6本から照合用の3本を選ぶ20通りで、残る3本に対する別の撮像の応答を評価します。

Use all 20 three-of-six movie splits and score transfer to another scan on the three remaining movies.

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## targets

[日本語](https://mind-upload.com/ja/experiments/targets.html) · [English](https://mind-upload.com/experiments/targets.html) · [targets.py](targets.py) · [JSON](../data/experiments/targets.json) · 5 files · 6.37 MB

Dingらの補足表1・2・21・22と版1507の領域・校正情報を使います。p値の補正は表2・22の各12行が対象です。強い結合を選ぶ別の試算では、Cossellらの図3に対応する本文の45組、上位11組、78%を使います。各組の上限は仮定です。最小値を式と線形計画法で照合します。

Link Ding Supplementary Tables 1, 2, 21 and 22 to areas and proofreading in release 1507. Recheck multiplicity corrections over 12 rows per table in Tables 2 and 22. A separate sensitivity analysis uses 45 pairs, the top 11 and 78% from the text for Cossell Fig. 3. The caps are hypothetical. Compare the formula with a linear program.

[Ding Z (2025)](https://doi.org/10.1038/s41586-025-08840-3) · [The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Cossell L (2015), text for Fig. 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4843963/)

## partners

[日本語](https://mind-upload.com/ja/experiments/partners.html) · [English](https://mind-upload.com/experiments/partners.html) · [partners.py](partners.py) · [JSON](../data/experiments/partners.json) · 170 files · 1,937.92 MB

版1507の軸索校正済みシナプス表と3撮像を使います。同一番号と未対応の番号を除き、送り手を隠します。

Join the axon proofreading synapse table in 1507 to three scans. Exclude equal and unmapped IDs before masking each sender.

[Ding Z (2025)](https://doi.org/10.1038/s41586-025-08840-3) · [The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## sampling

[日本語](https://mind-upload.com/ja/experiments/sampling.html) · [English](https://mind-upload.com/experiments/sampling.html) · [sampling.py](sampling.py) · [JSON](../data/experiments/sampling.json) · 170 files · 1,937.92 MB

同じ入力で、使える相手の数を変えた全組の相関を計算します。各対象の8細胞で組を列挙して式を検算します。

Pool all subsets at each size. Check the identity by enumerating subsets of eight cells per eligible sender.

[Ding Z (2025)](https://doi.org/10.1038/s41586-025-08840-3) · [The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y)

## across

[日本語](https://mind-upload.com/ja/experiments/across.html) · [English](https://mind-upload.com/experiments/across.html) · [across.py](across.py) · [JSON](../data/experiments/across.json) · 170 files · 1,937.92 MB

手作業の対応表と配布された活動記録の列を照合します。両方に記録のある核で配線と対照を固定し、測定回を入れ替えます。さらに、片方の記録を補うとどの送り手で受け手がそろうかを数えます。

[優先して調べる核](https://mind-upload.com/ja/experiments/across.html#priority)は、版1507の手作業の表で核番号と撮像を選び、細胞番号で校正対象の接続表に結び付けました。活動記録の列は配布版の units.csv から選びます。JSON の coverage にある priorities は、補う核と関係する送り手の対応です。各比較に必要な追加の核が一つであることを確認して、影響する比較が多い順に並べました。

Match manual assignments to the released response columns. Swap scans while holding anatomy and controls fixed among nuclei with both traces. Count which sender comparisons could be completed by recovering a trace from just one scan.

For [priority nuclei](https://mind-upload.com/experiments/across.html#priority), select nucleus IDs and scans from the release 1507 manual table, join roots to synapses from axons selected for proofreading, and look up response columns via the released units.csv. In the JSON, coverage.priorities maps each missing nucleus to the senders that need it. We verify one missing nucleus per incomplete comparison before ranking by the number of affected comparisons.

[原資料の利用条件 / MICrONS source terms](https://www.microns-explorer.org/terms-and-conditions) · [引用方法 / Citation policy](https://www.microns-explorer.org/citation-policy)

[The MICrONS Consortium (2025)](https://doi.org/10.1038/s41586-025-08790-w) · [Wang EY (2025)](https://doi.org/10.1038/s41586-025-08829-y) · [Ding Z (2025)](https://doi.org/10.1038/s41586-025-08840-3)

## choices

[日本語](https://mind-upload.com/ja/experiments/choices.html) · [English](https://mind-upload.com/experiments/choices.html) · [choices.py](choices.py) · [JSON](../data/experiments/choices.json) · 36 files · 68.21 MB

IBLの2021年版図4と2023年末のBWM公開版2を使います。33個のセッション表で個体を照合します。

Use IBL 2021 Fig. 4 and 2023_Q4_IBL_et_al_BWM_2. Reconcile subjects using 33 session tables.

[The International Brain Laboratory (2021)](https://doi.org/10.7554/elife.63711) · [International Brain Laboratory (2025)](https://doi.org/10.1038/s41586-025-09235-0) · [Findling C (2025)](https://doi.org/10.1038/s41586-025-09226-1) · [International Brain Laboratory (2022)](https://doi.org/10.7554/elife.84310)

## horizon

[日本語](https://mind-upload.com/ja/experiments/horizon.html) · [English](https://mind-upload.com/experiments/horizon.html) · [horizon.py](horizon.py) · [JSON](../data/experiments/horizon.json) · 36 files · 68.21 MB

同じIBL入力と日付の分割を使い、途中の選択を隠します。刺激を固定し、起こりうる選択の列を合計します。

Keep the IBL inputs and day splits. Integrate over intermediate choices under fixed cues.

[The International Brain Laboratory (2021)](https://doi.org/10.7554/elife.63711) · [International Brain Laboratory (2025)](https://doi.org/10.1038/s41586-025-09235-0) · [Findling C (2025)](https://doi.org/10.1038/s41586-025-09226-1)

## preservation

[日本語](https://mind-upload.com/ja/experiments/preservation.html) · [English](https://mind-upload.com/experiments/preservation.html) · [preservation.py](preservation.py) · [JSON](../data/experiments/preservation.json) · 1 file · 2,445 bytes

公開された画像の評価表blinded.tsvと、Germanらの図2・4、補足表5・7から取った数値を使います。

Use blinded.tsv for image scores and the cited values from German Figs. 2 and 4 and Supplementary Tables 5 and 7.

[German A (2026)](https://doi.org/10.1073/pnas.2516848123) · [Garrood M (2026)](https://doi.org/10.1371/journal.pone.0344932)

## spines

[日本語](https://mind-upload.com/ja/experiments/spines.html) · [English](https://mind-upload.com/experiments/spines.html) · [spines.py](spines.py) · [JSON](../data/experiments/spines.json) · 2 files · 70,488 bytes

Tamadaらの図2・5の表で、長さと断面積を対応付けた場合と対応を替えた場合を比較します。

Use Tamada Figs. 2 and 5. Compare linked versus reassigned lengths and cross sections.

[Tamada H (2020)](https://doi.org/10.7554/elife.56384) · [Idziak A (2023)](https://doi.org/10.1523/eneuro.0104-23.2023)

## spacing

[日本語](https://mind-upload.com/ja/experiments/spacing.html) · [English](https://mind-upload.com/experiments/spacing.html) · [spacing.py](spacing.py) · [JSON](../data/experiments/spacing.json) · 3 files · 0.13 MB

Korogodらの表S1・S2・S5を個別に使います。組織全体の変形から局所の距離を予測する仮定を試します。

Use Korogod supplementary files 1, 2 and 5 separately to test the local implications of bulk rescaling.

[Korogod N (2015)](https://doi.org/10.7554/elife.05793) · [Idziak A (2023)](https://doi.org/10.1523/eneuro.0104-23.2023)

## regions

[日本語](https://mind-upload.com/ja/experiments/regions.html) · [English](https://mind-upload.com/experiments/regions.html) · [regions.py](regions.py) · [JSON](../data/experiments/regions.json) · 2 files · 1.89 MB

GSE325022の皮質と海馬の表を遺伝子記号で照合します。技術反復と組織を提供した個体を区別します。

Join GSE325022 cortex and hippocampus by gene symbol. Separate technical repeats from donor animals.

[Wilczok D (2026)](https://doi.org/10.1016/j.bbrep.2026.102782)

## retention

[日本語](https://mind-upload.com/ja/experiments/retention.html) · [English](https://mind-upload.com/experiments/retention.html) · [retention.py](retention.py) · [JSON](../data/experiments/retention.json) · 数値をコードに記載 / Printed inputs

Linらのプレプリント第1版の図5Mにある割合と分母から、個体ごとの配分で変わり得る範囲を求めます。

Use the percentages and denominators in Lin preprint v1 Fig. 5M. Enumerate possible per-mouse allocations.

[Lin YJ (2025)](https://www.biorxiv.org/content/10.64898/2025.12.09.692927v1) · [Uytiepo M (2025)](https://doi.org/10.1126/science.ado8316)

## linking

[日本語](https://mind-upload.com/ja/experiments/linking.html) · [English](https://mind-upload.com/experiments/linking.html) · [linking.py](linking.py) · [JSON](../data/experiments/linking.json) · 1 file · 2.01 MB

Zakiらの公開版a5081645の図1・4・5と拡張データ図9を個体番号で対応付けます。

Join Figs. 1, 4 and 5 and Extended Data Fig. 9 by subject in Zaki release a5081645.

[Zaki Y (2025)](https://doi.org/10.1038/s41586-024-08168-4)

## power

[日本語](https://mind-upload.com/ja/experiments/power.html) · [English](https://mind-upload.com/experiments/power.html) · [power.py](power.py) · [JSON](../data/experiments/power.json) · 数値をコードに記載 / Printed inputs

Rhodesらの表1・第3節とKurthらの表1を使います。印刷時の丸め幅と、待機電力を引く条件を変えます。

Use Rhodes Table 1 and section 3 and Kurth Table 1. Vary rounding and the idle baseline.

[Rhodes O (2020)](https://doi.org/10.1098/rsta.2019.0160) · [Kurth AC (2022)](https://doi.org/10.1088/2634-4386/ac55fc)

## runtime

[日本語](https://mind-upload.com/ja/experiments/runtime.html) · [English](https://mind-upload.com/experiments/runtime.html) · [runtime.py](runtime.py) · [JSON](../data/experiments/runtime.json) · 1 file · 11.98 MB

Zenodo 5637375の2021年版figures_subreal.zipを使います。ログから求めた時間と、後の論文が報告した集計を区別します。

Use the 2021 figures_subreal.zip from Zenodo 5637375. Distinguish archived timing logs from the later journal summary.

[Kurth AC (2022)](https://doi.org/10.1088/2634-4386/ac55fc)

## traffic

[日本語](https://mind-upload.com/ja/experiments/traffic.html) · [English](https://mind-upload.com/experiments/traffic.html) · [traffic.py](traffic.py) · [JSON](../data/experiments/traffic.json) · 4 files · 957.27 MB

版783の領域と接続を用い、各細胞が1回ずつ発火した場合の通信先を数えます。

Count logical destinations for one spike per cell under specified partitions of release 783.

[Fernandez-Musoles C (2019)](https://doi.org/10.3389/fninf.2019.00019) · [Lin A (2024)](https://doi.org/10.1038/s41586-024-07968-y) · [Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9)

## replay

[日本語](https://mind-upload.com/ja/experiments/replay.html) · [English](https://mind-upload.com/experiments/replay.html) · [replay.py](replay.py) · [JSON](../data/experiments/replay.json) · 9 files · 92.89 MB

Shiuらのコード版91bdd1e7の版630配線と5条件の発火記録を使います。21入力を固定し、残りの細胞で照合します。

Use v630 and five event files at Shiu commit 91bdd1e7. Clamp 21 inputs and compare events elsewhere.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9)

## dropout

[日本語](https://mind-upload.com/ja/experiments/dropout.html) · [English](https://mind-upload.com/experiments/dropout.html) · [dropout.py](dropout.py) · [JSON](../data/experiments/dropout.json) · 5 files · 90.27 MB

版630の運動ニューロンMN9への229本を1本ずつ外します。前半15試行で順位を決めて後半15試行で調べます。

Delete each of 229 MN9 inputs in v630 individually. Rank on the first 15 trials and inspect the other 15.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9)

## transfer

[日本語](https://mind-upload.com/ja/experiments/transfer.html) · [English](https://mind-upload.com/experiments/transfer.html) · [transfer.py](transfer.py) · [JSON](../data/experiments/transfer.json) · 9 files · 471.76 MB

版630・783に共通の20入力を固定します。接続を検出する方法と、接触ごとの重みの影響を分けます。

Keep 20 shared inputs fixed across 630 and 783. Separate detector changes from per-contact gain.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9) · [Yu S-C (2025)](https://www.biorxiv.org/content/10.1101/2025.07.11.664377v1)

## calibration

[日本語](https://mind-upload.com/ja/experiments/calibration.html) · [English](https://mind-upload.com/experiments/calibration.html) · [calibration.py](calibration.py) · [JSON](../data/experiments/calibration.json) · 10 files · 472.71 MB

版783のモデル出力を目標に、前半15試行の合計に合わせた倍率を別の試行と介入で調べます。

Fit a gain on 15 trials to a v783 model total. Check other trials and interventions.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9) · [Yu S-C (2025)](https://www.biorxiv.org/content/10.1101/2025.07.11.664377v1)

## restart

[日本語](https://mind-upload.com/ja/experiments/restart.html) · [English](https://mind-upload.com/experiments/restart.html) · [restart.py](restart.py) · [JSON](../data/experiments/restart.json) · 5 files · 90.27 MB

版630で時刻を固定し、中断時に保存した情報から再開します。状態の要素を一つずつ外して比較します。

Restore v630 from a saved state at a specified tick. Omit each component in turn.

[Shiu PK (2024)](https://doi.org/10.1038/s41586-024-07763-9)

## feedback

[日本語](https://mind-upload.com/ja/experiments/feedback.html) · [English](https://mind-upload.com/experiments/feedback.html) · [feedback.py](feedback.py) · [JSON](../data/experiments/feedback.json) · 2 files · 1.38 MB

Markovらの図2の元表とZenodo 5052785の制御器の値を使います。著者コードv1.1と同じ5ミリ秒刻みです。

Use Markov Fig. 2 and controller parameters on Zenodo 5052785. Match the 5 ms update order in the v1.1 code.

[Markov DA (2021)](https://doi.org/10.1038/s41467-021-26988-0)

## matching

[日本語](https://mind-upload.com/ja/experiments/matching.html) · [English](https://mind-upload.com/experiments/matching.html) · [matching.py](matching.py) · [JSON](../data/experiments/matching.json) · 2 files · 1.38 MB

同じ100匹で制御器と個体の組み合わせを替えます。当てはめに使った個体内での比較です。

Exchange controller assignments among the 100 fish used for fitting. These rankings are within that panel.

[Markov DA (2021)](https://doi.org/10.1038/s41467-021-26988-0)

## bouts

[日本語](https://mind-upload.com/ja/experiments/bouts.html) · [English](https://mind-upload.com/experiments/bouts.html) · [bouts.py](bouts.py) · [JSON](../data/experiments/bouts.json) · 3 files · 102.82 MB

同じ資料に加え、Zenodo 5052785のbehavioral_data.zipから対象ファイルだけを範囲取得します。範囲取得が使えない場合は、下記のファイルをacute.matとして保存します。

Read one member of behavioral_data.zip on Zenodo 5052785 by HTTP range. As a fallback, extract the file below and name it acute.mat in the cache.

`behavioral_data/acute_reaction_experiment/WT_TL_group/pooled_data.mat` → `acute.mat`

[Markov DA (2021)](https://doi.org/10.1038/s41467-021-26988-0)

## adaptation

[日本語](https://mind-upload.com/ja/experiments/adaptation.html) · [English](https://mind-upload.com/experiments/adaptation.html) · [adaptation.py](adaptation.py) · [JSON](../data/experiments/adaptation.json) · 1 file · 1.34 MB

Markovらの図4・5の元表から、240試行の記録を個体ごとに集計し、個体を単位として再抽出します。

Use Markov Figs. 4 and 5. Summarize the 240 trials per animal and resample animals within each arm.

[Markov DA (2021)](https://doi.org/10.1038/s41467-021-26988-0)

## future

[日本語](https://mind-upload.com/ja/experiments/future.html) · [English](https://mind-upload.com/experiments/future.html) · [future.py](future.py) · [JSON](../data/experiments/future.json) · 1 file · 1.34 MB

同じ表で、図4の203匹で推定した係数を固定し、図5の342匹の最後の10試行を予測します。

Freeze coefficients from 203 fish in Markov Fig. 4. Forecast the last ten trials in the 342 fish of Fig. 5.

[Markov DA (2021)](https://doi.org/10.1038/s41467-021-26988-0)
