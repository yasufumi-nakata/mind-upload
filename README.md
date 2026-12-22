# Mind Uploading Research Guide

This site's purpose is to help turn the idea of mind uploading into a concrete research programme: show the foundations already available, the routes worth pursuing, the experiments that connect them, and what each successful step would make possible. Readers should be able to see where the field stands and how they can help it advance. The editorial principles are recorded in [AGENTS.md](AGENTS.md).

Source for [mind-upload.com](https://mind-upload.com/) and its [Japanese edition](https://mind-upload.com/ja/), a personal research guide written and edited by [yasufumi-nakata](https://github.com/yasufumi-nakata). Carboncopies Foundation material is cited as a source; the Foundation is not the publisher or editorial supervisor of this site. The December 2026 edition covers the technical foundations of whole-brain emulation, experimental evidence, validation, research projects, and a searchable literature catalogue. Philosophy and institutional ethics are outside this edition's scope; review, consent and sample access appear only as prerequisites for research data acquisition. The 2050 roadmap is a conditional research plan with editorial review windows, not a forecast or an official organisational schedule.

## Editing and preview

Edit the bilingual text in `content/site_content.py`, the shared six-domain dashboard and five planning windows in `content/dashboard.py`, the complementary research routes in `content/routes.py`, the shared stages, stable task IDs and achievement rubric in `content/research_plan.py`, terminology in `content/terms.py`, and bibliographic records in `content/references.json`. Do not edit generated HTML directly.

```sh
python3 scripts/build_site.py
python3 scripts/check_site.py
python3 -m unittest discover -s tests
node --test tests/*.test.mjs
python3 -m http.server 8099
```

Open `http://localhost:8099/` or `http://localhost:8099/ja/`. Python 3's standard library is sufficient for building and checking the site. The test suite needs Python 3.10 or later and Node.js 22 or later; CI uses Python 3.13 and Node.js 24. The optional `scripts/render_share_image.py` image regeneration requires Matplotlib; ordinary builds use the existing image. The decorative neural field behind the page title bands, `assets/hero-field.svg`, is drawn by the optional `scripts/render_hero_field.py` (standard library only); ordinary builds use the committed file. The site itself has no package dependencies or external JavaScript services.

## Structure

Each language has 61 pages. The [research note index](https://mind-upload.com/experiments/) and 41 notes complement nine research-guide chapters, the project directory, eight project overviews and the participation page. The directories are at [Research projects](https://mind-upload.com/projects/) and [研究プロジェクト一覧](https://mind-upload.com/ja/projects/). Each overview has its own child directory. The project descriptions and current stages live in `content/site_content.py`, while `content/paths.py` defines public URLs. HumanFlux is included within Biological & Neuroscience Resources. Legacy philosophy and scenario URLs redirect to validation and the technical roadmap. `assets/research.js` implements bibliography filtering and research calculators; `assets/projects.js` adds optional category filtering to the project directory. All project links and descriptions remain available without JavaScript. `assets/figures/` contains credited scientific figures and original explanatory diagrams.

The generator resolves `[[REFERENCE_ID]]` to numbered references local to each page, renders `{{FIGURE_ID}}` with captions, exports BibTeX/JSON and `CITATION.cff`, and updates the sitemap and language metadata. Set the edition date only in `content/edition.py`; individual source access dates remain in their reference records. Use `{{edition_date}}` for edition dates inside page bodies. Verify calculators, library filters, navigation, and representative desktop/mobile layouts in Chrome after substantial changes. CI runs the regression checks, rebuilds, rejects generated-file drift, and checks the site.

## Editorial and source policy

- Support experimental claims with primary papers and organizational claims with official pages.
- Distinguish experiments, theoretical models, preprints, historical proposals, and our own suggested research designs.
- Record the organism, anatomical boundary, measured variables, and validation conditions. A structural connectome does not establish complete functional emulation.
- Publish only sources whose acquired full text was read and whose claims were checked. The 23 December 2026 edition includes 97 scholarly sources, reports and corrections plus 11 web sources. Each catalogue entry identifies the scope of review, including which figures, captions and supplements were examined.
- Exclude unavailable material and stored-but-unread papers from public claims, references and BibTeX/JSON. The private storage inventory is separate. This is a scoped guide, not an exhaustive systematic review or an experimental replication.
- Keep full texts, private collection manifests, browser logs, and Drive identifiers outside the public repository. Public records link to legitimate distribution sources.
- Keep English and Japanese claims, citations, figure credits, and metadata synchronized.

The 6 November update addresses Issues #282–292. A focused Scopus query of 20 candidate DOIs returned 19 records. Eleven additional sources were adopted after full-text review from legitimate distribution sources. Search matches and download notifications alone do not establish retrieval or review. White (1986) is attributed through the reviewed Cook (2019) account; the unreviewed White original and Markram (2015) candidate are not new catalogue entries. This update adds no experimental results or simulations.

The 9 November update adds six scoped full-text reviews after 35 cross-domain queries. The [search method](docs/literature-search-2026-11-09.md) records scope, inclusion decisions and limits. The index launched with 67 adopted sources. The current [literature index](data/literature-index.json) links all 108 sources to their citations in both languages. DOI normalization, duplicate detection and review-scope validation run during every build. Six proposed experiments connect these findings to existing task IDs; they are designs, not new experimental results.

## Research notes on whole-brain reconstruction / 全脳再現の実験ノート

Search the [41 research notes](https://mind-upload.com/experiments/#find) by task number, title, keyword, first author or DOI. The 12 tasks span six domains. Each note distinguishes observations in cited papers from this site’s computations. See the [reproduction instructions](analysis/README.md) for inputs, scripts and expected results.

[日本語の実験ノート41本](https://mind-upload.com/ja/experiments/#find)は全脳再現に向けた6領域12課題を扱っています。課題番号、表題、キーワード、筆頭著者、DOIで検索できます。原著の観察と本サイトで計算した値を区別し、[再計算の手順](analysis/README.md)から入力・スクリプト・照合先の結果をたどれます。

Edit notes in `content/experiments/`. The programs in `analysis/` produce the aggregates in `data/experiments/`. The normal site build reads these files offline. See [CONTRIBUTING.md](CONTRIBUTING.md#en) for checks when revising results.

実験ノートの原稿は `content/experiments/` にあります。`analysis/` のコードで計算した集計値を `data/experiments/` に置きます。通常のサイト生成ではその値をオフラインで読み込みます。結果を改訂するときは[編集手順](CONTRIBUTING.md#ja)をご覧ください。

## Reproducing the odor-memory examples

The 21 December update follows a targeted imozuru search and citation tracing. Six peer-reviewed papers and one preprint connect [odor preference and learning](https://mind-upload.com/science.html#odor-memory) to [two proposed prediction tests](https://mind-upload.com/validation.html#odor-test). The analyses use public data. They are exploratory checks of behavior, with the existing achievement rubric and scores retained.

- The [larval choice comparison](https://mind-upload.com/action.html#odor-choice) uses three sheets from [Lesar et al., Figure 4, source data 1](https://doi.org/10.7554/eLife.70317). Run `python3 assets/examples/odor_choice.py --fetch` (Python 3.10+, standard library) or pass the original workbook path instead. Compare the JSON with `content/odor_choice.json`. The renderer in `content/choice_figure.py` uses only aggregates. The ordinary site build works offline.
- For the [adult reversal comparison](https://mind-upload.com/science.html#odor-memory), download [Smith et al.’s original ZIP](https://doi.org/10.5281/zenodo.4458572) outside the repository. Run `python3 assets/examples/reversal.py /path/to/individualityLearningV2.zip` in a separate environment with NumPy and SciPy 1.9 or newer. The script checks the file digest and reads Figure 1 positions in memory. It reports how movement criteria affect the correlation.

## Contributing

Corrections, source suggestions, translation fixes, research proposals and code changes are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and choose a form in [GitHub Issues](https://github.com/yasufumi-nakata/mind-upload/issues/new/choose). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md), and follow the [code of conduct](CODE_OF_CONDUCT.md). To run computing tasks for the research projects, use the [participation page](https://mind-upload.com/contribute/).

## Hosting and rights

GitHub Pages serves `main` from the repository root. `CNAME` preserves `mind-upload.com`. Check the deployed revision and actual public pages after pushing.

Figure sources and reuse conditions are documented in [assets/figures/README.md](assets/figures/README.md) and individual captions. Third-party CC BY figures retain their attribution; their licenses do not license the rest of this repository. No blanket repository license is granted here.

Use [CITATION.cff](CITATION.cff) to cite the guide, adding the specific page, access date and a commit permalink when a fixed version is needed. No DOI is assigned. Questions and correction requests belong in [GitHub Issues](https://github.com/yasufumi-nakata/mind-upload/issues/new/choose), with the affected statement and supporting evidence. Accepted changes remain visible in the commit history. Earlier editions and third-party materials should be consulted with their own attached terms.

## 日本語

12月21日の更新では、imozuruでショウジョウバエの学習と個体差の文献を調べ、引用関係をたどりました。査読論文6本とプレプリント1本を加え、[元の経験とその後の選択を分ける検証案](https://mind-upload.com/ja/validation.html#odor-test)を掲載しました。行動記録の再解析は探索的な比較です。達成率の配点・判定は従来どおりです。

- [幼虫の翌日の選択](https://mind-upload.com/ja/action.html#odor-choice)は、Python 3.10以降で `python3 assets/examples/odor_choice.py --fetch` を実行して再計算できます。[Lesarらの図4の元データ1](https://doi.org/10.7554/eLife.70317)の3シートを使い、結果を `content/odor_choice.json` と照合します。表示には集計値だけを使います。
- [成虫の逆転学習](https://mind-upload.com/ja/science.html#odor-memory)は、[Smithらの公開ZIP](https://doi.org/10.5281/zenodo.4458572)をリポジトリの外に保存します。NumPyとSciPy 1.9以降が入った環境で `python3 assets/examples/reversal.py /path/to/individualityLearningV2.zip` を実行すると、移動距離の条件ごとに図1eの相関を比較できます。

理念は「SFを現実にするために、マインドアップロードの実現へ向けた技術的な道筋を示すこと」です。現在の成果から出発し、複数の研究ルート、残る実証、次に行える研究、その成功が開く可能性を分かりやすく示します。実現までの距離を具体的な段階と接続で示し，公開した実証条件を満たした分を「達成率（本サイト基準）」として算出します。配点は編集上の判断で，成功確率・作業量・残り年数を表しません。未評価の配点も100点の分母に残し，必須条件を合計点と別に確認します。詳しい編集方針は [AGENTS.md](AGENTS.md) に記載しています。

日英それぞれに61ページあります。研究ガイド9章、研究プロジェクト一覧、個別の研究プロジェクト8件、参加ページ、[実験ノートの索引](https://mind-upload.com/ja/experiments/)と41本のノートで構成しています。[研究プロジェクト一覧](https://mind-upload.com/ja/projects/)から各案件の現在地と参加方法を確認できます。

yasufumi-nakataが執筆・編集する個人の技術研究ガイドです。Carboncopies Foundationの公開資料を引用元として扱います。2026年12月23日版は、論文・技術報告・訂正など97件とウェブ資料11件を掲載しています。未取得資料と保管のみの未読資料は公開引用から除外し、図説明・図像・別添補足の確認範囲を区別しています。11月6日の追補はIssue #282–292に対応し、追加11資料を採用しました。11月7日の追補はIssue #293–307に対応し，Scopusの7件の書誌照合と原典の確認を経て4資料を追加しました。11月9日の追補では英日35検索式の探索から6件を追加し、当時の67件で引用箇所の索引を公開しました。DOIの重複検査と、既存の研究課題に対応する六つの実験案も加えました。現在の[文献索引](data/literature-index.json)は108件すべての日英の引用箇所を示します。探索方法と採用基準・限界は [検索方法](docs/literature-search-2026-11-09.md) を参照してください。未読候補は公開引用へ混ぜていません。本文は `content/site_content.py`，正式題名 `SITE_TITLE` と版の日付は `content/edition.py`，引用情報は `content/references.json` で管理します。本サイト全体への包括的な再利用許諾は付与していません。公開前に英日対応、引用、図版、リンク、画面を確認してください。訂正・文献の提案・翻訳・研究の提案・プルリクエストの手順は [CONTRIBUTING.md](CONTRIBUTING.md) に記載しています。


The rubric starts at 10/100 points (version 1.0, 7 November 2026): four bounded foundational achievements. M1–M4 do not yet meet all criteria in the reviewed evidence; later items totaling 55 points remain unassessed in this scoped audit. `score()` derives current and conditional increments from stable IDs. Stage completion also requires all preceding mandatory items; points elsewhere cannot replace them. The same data generate Japanese/English summaries and `data/progress.json`. Evidence changes and rubric/weight changes must be logged separately.

`{{site_title}}` uses the shared formal title. `{{edition_date}}` expands to Japanese or English display dates; ISO dates remain in machine-readable metadata. Historical change entries retain their actual dates. The glossary and first-use explanations are generated from the term registry; bibliography titles and existing links are protected.
