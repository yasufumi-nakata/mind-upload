# Contributing to the Mind Uploading Research Guide

[English](#en) · [日本語](#ja)

<a id="en"></a>

## English

This repository holds the sources and generated files of [mind-upload.com](https://mind-upload.com/), a personal research guide written and edited by [yasufumi-nakata](https://github.com/yasufumi-nakata). The guide maps technical routes towards mind uploading: the foundations already available, the experiments that connect them, and what each step would make possible. Readers, researchers, translators and developers can all help it advance.

### Choose how to contribute

| To do this | Use |
| --- | --- |
| Report a factual error, an overstated claim or a mismatch with a cited source | [Content correction](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=01-content-correction.yml) |
| Suggest a paper, dataset or official source | [Source suggestion](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=02-source-suggestion.yml) |
| Point out an English–Japanese mismatch or a terminology problem | [Translation or terminology](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=03-translation.yml) |
| Propose the next measurement, experiment or development step | [Research proposal](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=04-research-proposal.yml) |
| Report a broken link, a layout or calculator problem, or an accessibility barrier | [Site problem](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=05-site-problem.yml) |
| Report a problem with the participation client or its replies | [Participation client problem](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=06-participation-client.yml) |
| Run computing tasks for the research projects | [Participation guide](https://mind-upload.com/contribute/) |
| Report a vulnerability | [Security policy](SECURITY.md), never a public issue |
| Change the text or code yourself | A pull request, as described below |

Use a blank issue for anything else. Do not create issues whose titles start with `[mindupload]` by hand. The participation client and the participation page create those issues, and GitHub Actions processes them automatically.

### Scope of the guide

The guide covers the technical side of whole-brain emulation and mind uploading. Its subjects are measurement, preservation, identification, computation, interaction with a body and validation. Philosophy and general ethics are outside its scope. Review, consent and sample access appear only as prerequisites for acquiring research data. The editorial principles are recorded in Japanese in [AGENTS.md](AGENTS.md).

### Evidence

- Support experimental claims with primary papers and claims about organisations with their official pages.
- Give the exact location, such as a page, figure, table or section. State whether you read the full text, the abstract only or a caption.
- Keep the original results, the authors' interpretation, models, preprints and this guide's own proposals distinct.
- Keep each claim at the strength of its evidence. A structural connectome or a local functional prediction does not establish the emulation of an individual.
- The guide cites only sources whose acquired full text the editor has read. A suggested source is adopted after that review, with its review scope recorded.
- If an AI tool helped you, check every claim and citation against the original source yourself. Do not submit unchecked reference lists.

### Material to keep out

- Full texts, PDFs, long quotations and third-party figures. Link to a legitimate distribution source instead, and quote only a short passage with its location.
- Access tokens, private keys, private storage links, local file paths and personal data.
- The text of unpublished research notes from the participation system.

### Set up and run the checks

Use Python 3.10 or later and Node.js 22 or later. CI uses Python 3.13 and Node.js 24. The site build needs only the Python standard library. Only the optional `scripts/render_share_image.py` needs Matplotlib.

Run the CI checks from the repository root:

```sh
python3 -m unittest discover -s tests -v
node --test tests/*.test.mjs
python3 scripts/build_site.py
git diff --exit-code
python3 scripts/check_site.py
```

`python3 scripts/build_site.py` regenerates the pages and data files from the sources. Commit the regenerated files together with your source changes. CI rebuilds the site and fails if the result differs from the committed files. After committing, run `git diff --exit-code` to confirm that nothing differs. To preview the site, run `python3 -m http.server 8099` and open `http://localhost:8099/` and `http://localhost:8099/ja/`.

### Where to edit

Edit the sources below. Do not edit generated files by hand.

| Source | Contents |
| --- | --- |
| `content/site_content.py` | Bilingual page text and the project overviews |
| `content/dashboard.py` | Six-domain dashboard and five planning windows |
| `content/routes.py` | Complementary research routes |
| `content/research_plan.py` | Stages, stable task IDs and the achievement rubric |
| `content/terms.py` | Terminology registry and glossary |
| `content/references.json` | Bibliographic records and their review scope |
| `content/edition.py` | Formal title and edition date |
| `content/participation.py` | Text of the participation pages |
| `scripts/build_site.py` | Page templates and the explanatory diagrams |
| `assets/` | Hand-written CSS and JavaScript, and figures credited in `assets/figures/README.md` |
| `participation/` | Participation client, task catalogue, intake and ledger |

The build generates the HTML pages, including those under `ja/`, `projects/` and `contribute/`. It also generates `assets/references.json`, `assets/references.bib`, `CITATION.cff`, `sitemap.xml`, `data/progress.json`, `data/literature-index.json` and the `-en.svg` and `-ja.svg` diagrams in `assets/figures/`. `python3 scripts/build_participation.py` generates `contribute/mindupload.pyz` and `contribute/mindupload.pyz.sha256`.

### References and terms

Suggest new sources through an issue. The editor adds a record only after reading its full text. A pull request that changes `content/references.json` must keep every record complete. Each record needs its bibliographic fields, `review_scope` in both languages, `citation_eligible` and `reading_status`. Cite a record from both language versions as `[[REFERENCE_ID]]`. The build and checks stop on unknown or unread sources, duplicate DOIs, missing review scopes, uncited records and citations that differ between the English and Japanese pages. Use the terms registered in `content/terms.py`, which also generates the glossary and first-use explanations.

### Pull requests

1. Open an issue first for a large change, such as a new page, a restructured section or a change to the rubric or its weights.
2. Create a branch from `main`, and limit each pull request to one purpose.
3. Change the English and Japanese text in the same pull request, with matching claims, citations and figures.
4. Run the checks above and commit the regenerated files.
5. Fill in the pull request template. Give sources and locations for changed claims. Add desktop and mobile screenshots for layout changes.
6. Keep evidence updates separate from changes to the rubric or its weights. A rubric or weight change also updates `RUBRIC_VERSION` in `content/research_plan.py`.
7. For changes to `participation/`, follow `participation/README.md` and regenerate the client with `python3 scripts/build_participation.py`. The release workflow checks that the client rebuilds identically.

The editor reviews and merges pull requests. GitHub Pages then publishes `main` to mind-upload.com.

### Corrections

Send correction requests with the content correction form. Identify the page, section and statement, and give your supporting evidence. Verified corrections are reflected in the text and revision record. When the evidence remains unresolved, the text states the uncertainty. The commit history shows every change and its difference from earlier versions. A pull request that makes a correction should reference its issue, for example with `Closes #123`.

### Rights and contribution terms

This repository grants no blanket license. Third-party papers and figures keep their own terms, which are recorded in `assets/figures/README.md` and in the captions. By submitting a contribution, you confirm that you have the right to submit it. Accepted contributions are published in this repository and on mind-upload.com as part of the guide. The editor may revise, shorten, reorganise or remove them. The Git history records who contributed each change.

### Conduct and security

Follow the [code of conduct](CODE_OF_CONDUCT.md). Report vulnerabilities as described in the [security policy](SECURITY.md).

<a id="ja"></a>

## 日本語

このリポジトリは、[mind-upload.com](https://mind-upload.com/) の原稿と生成ファイルを管理しています。本サイトは、[yasufumi-nakata](https://github.com/yasufumi-nakata) が執筆・編集する個人の研究ガイドです。マインドアップロードの実現へ向けて、今ある足場、それらをつなぐ実験、各段階で可能になることを示します。読者・研究者・翻訳者・開発者のどなたでも、前進に協力できます。

### 貢献の方法を選ぶ

| したいこと | 窓口 |
| --- | --- |
| 事実の誤り、根拠より強い主張、出典と合わない記述を報告する | [内容の訂正](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=01-content-correction.yml) |
| 論文・データセット・公式資料を提案する | [文献・資料の提案](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=02-source-suggestion.yml) |
| 英語版と日本語版の食い違いや、用語の問題を指摘する | [翻訳・用語](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=03-translation.yml) |
| 次に行う測定・実験・開発を提案する | [研究の提案](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=04-research-proposal.yml) |
| リンク切れ、表示や計算機の不具合、アクセシビリティの障壁を報告する | [サイトの不具合](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=05-site-problem.yml) |
| 参加クライアントやその返信の不具合を報告する | [参加クライアントの不具合](https://github.com/yasufumi-nakata/mind-upload/issues/new?template=06-participation-client.yml) |
| 研究プロジェクトの計算課題に参加する | [参加ページ](https://mind-upload.com/ja/contribute/) |
| 脆弱性を報告する | [セキュリティポリシー](SECURITY.md)（公開Issueには書かないでください） |
| 文章やコードを自分で直す | 下記の手順でプルリクエストを送る |

上記に当てはまらない内容は、空のIssueでお送りください。題名が `[mindupload]` で始まるIssueは、手作業で作らないでください。この題名のIssueは参加クライアントと参加ページが作成し、GitHub Actionsが自動で処理します。

### 本サイトが扱う範囲

本サイトは、全脳エミュレーションとマインドアップロードの技術的な側面を扱います。対象は、計測、保存、同定、計算、身体との相互作用、検証です。哲学と倫理の一般論は扱いません。審査・同意・試料提供は、研究データを取得する前提としてだけ扱います。編集方針は [AGENTS.md](AGENTS.md) に記載しています。

### 根拠の示し方

- 実験的な主張は一次資料で、団体に関する主張は公式ページで裏付けてください。
- 頁・図・表・節などの参照箇所を示してください。全文・要旨・図説明のどれを確認したかも添えてください。
- 原著の結果、著者の解釈、モデル、プレプリント、本サイトの提案を区別してください。
- 主張の強さを根拠に合わせてください。構造のコネクトームや局所的な機能予測だけでは、個体の再現を達成したとはいえません。
- 本サイトは、編集者が取得版の本文を読んだ資料だけを引用します。提案された資料は、その確認を経て、確認範囲とともに採用します。
- AIツールを使った場合も、すべての主張と書誌情報をご自身で原典と照合してください。照合していない文献リストは送らないでください。

### 含めないもの

- 論文本文、PDF、長い引用、第三者の図版。正規の配布先へのリンクを示し、引用は参照箇所付きの短い範囲にしてください。
- アクセストークン、秘密鍵、非公開の保存先リンク、手元のファイルパス、個人情報。
- 参加の仕組みで提出した、未公開の研究提案の本文。

### 環境の準備と検査

Python 3.10以降とNode.js 22以降を使ってください。CIはPython 3.13とNode.js 24で実行します。サイトの生成に必要なのは、Pythonの標準ライブラリだけです。任意の `scripts/render_share_image.py` だけがMatplotlibを使います。

リポジトリの直下で、CIと同じ検査を実行してください。

```sh
python3 -m unittest discover -s tests -v
node --test tests/*.test.mjs
python3 scripts/build_site.py
git diff --exit-code
python3 scripts/check_site.py
```

`python3 scripts/build_site.py` は、原稿からページとデータを再生成します。再生成したファイルは、原稿の変更と一緒にコミットしてください。CIはサイトを再生成し、コミットされたファイルと異なれば失敗します。コミット後に `git diff --exit-code` を実行し、差分がないことを確かめてください。表示を確認するには、`python3 -m http.server 8099` を実行して `http://localhost:8099/` と `http://localhost:8099/ja/` を開いてください。

### 編集するファイル

次の原稿を編集してください。生成されたファイルは直接編集しないでください。

| 原稿 | 内容 |
| --- | --- |
| `content/site_content.py` | 日英の本文とプロジェクトの紹介 |
| `content/dashboard.py` | 6領域の進捗表と5つの計画期間 |
| `content/routes.py` | 相補的な研究ルート |
| `content/research_plan.py` | 段階、課題ID、達成率の基準 |
| `content/terms.py` | 用語の登録と用語解説 |
| `content/references.json` | 書誌情報と確認範囲 |
| `content/edition.py` | 正式題名と版の日付 |
| `content/participation.py` | 参加ページの文章 |
| `scripts/build_site.py` | ページの雛形と説明図 |
| `assets/` | 手書きのCSS・JavaScriptと図版（出典は `assets/figures/README.md`） |
| `participation/` | 参加クライアント、課題カタログ、受付、台帳 |

生成されるのは、`ja/`・`projects/`・`contribute/` を含むHTMLページです。`assets/references.json`、`assets/references.bib`、`CITATION.cff`、`sitemap.xml`、`data/progress.json`、`data/literature-index.json` も生成されます。`assets/figures/` の `-en.svg` と `-ja.svg` の説明図も生成物です。`contribute/mindupload.pyz` と `contribute/mindupload.pyz.sha256` は、`python3 scripts/build_participation.py` で生成します。

### 文献と用語

新しい資料はIssueで提案してください。編集者は本文を読んでから書誌情報を追加します。`content/references.json` を変更するプルリクエストでは、各項目の記載をそろえてください。書誌事項、日英の `review_scope`、`citation_eligible`、`reading_status` が必要です。本文では `[[REFERENCE_ID]]` の形で、日英の両方から引用してください。生成と検査は、未登録・未読の資料、重複するDOI、確認範囲の欠落、引用されていない項目、日英で異なる引用を検出して止まります。用語は `content/terms.py` の登録に合わせてください。用語解説と初出の説明は、この登録から生成されます。

### プルリクエスト

1. 新しいページ、節の再構成、達成率の基準や配点の変更など、大きな変更は先にIssueで相談してください。
2. `main` からブランチを作り、プルリクエストは一つの目的に絞ってください。
3. 英語と日本語の本文は同じプルリクエストで変更し、主張・引用・図をそろえてください。
4. 上記の検査を実行し、再生成したファイルをコミットしてください。
5. プルリクエストのテンプレートに記入してください。主張を変えた場合は、資料と参照箇所を示してください。表示を変えた場合は、デスクトップとスマートフォンの画面写真を添えてください。
6. 証拠の更新と、基準・配点の変更は分けてください。基準や配点を変える場合は、`content/research_plan.py` の `RUBRIC_VERSION` も更新してください。
7. `participation/` を変更する場合は、`participation/README.md` の手順に従ってください。配布クライアントは `python3 scripts/build_participation.py` で再生成します。公開用のWorkflowが、同じ配布物を再生成できるかを検査します。

編集者が確認してマージします。マージ後は、GitHub Pagesが `main` を mind-upload.com に公開します。

### 訂正の受付

訂正の依頼は「内容の訂正」フォームでお送りください。該当ページ、節、問題の記述と根拠を記載してください。確認できた訂正は、本文と更新記録へ反映します。根拠が確定しない場合は、本文に不確実性を明記します。すべての変更と旧版との差分は、コミット履歴で確認できます。訂正のプルリクエストでは、`Closes #123` のように対象のIssueを示してください。

### 権利と寄稿の条件

このリポジトリには、包括的な再利用許諾を付与していません。第三者の論文や図版には、それぞれの条件が適用されます。図版の条件は、`assets/figures/README.md` と各図の説明に記録しています。寄稿を送ることで、その内容を提出する権利があることを確認したものとします。採用した寄稿は、本サイトの一部としてこのリポジトリと mind-upload.com で公開します。編集者は、寄稿を改稿・短縮・再構成・削除する場合があります。各変更の寄稿者は、Gitの履歴に記録されます。

### 行動規範とセキュリティ

[行動規範](CODE_OF_CONDUCT.md) に従ってください。脆弱性は、[セキュリティポリシー](SECURITY.md) の手順で報告してください。
