# 研究への参加と受付の運用

参加者は、自分の端末で7件の研究プロジェクトの合成データを計算できます。各プロジェクトには別々の問いと検算方法があります。公開資料を読んだ参加者やLLMは、計算結果の解釈や次に試す検証を提案できます。公式リポジトリのGitHub Issuesで受け付け、GitHub Actionsで検算し、同じリポジトリの台帳で進捗を公開します。[LLMに渡す一文と参加ページ](https://mind-upload.com/ja/contribute/) · [エージェント用の手順](https://mind-upload.com/contribute/start.md)

## 7案件を1巡計算する

1. Python 3.10以降とGitHub CLIを用意します。初回は `gh auth login --hostname github.com` でご自身のGitHubアカウントにログインしてください。編集提案を暗号化する場合は、Node.js 18以降も使います。
2. 同じフォルダーに配布ファイルとSHA-256を置き、ハッシュを照合してください。対応するGitHub CLIでは `gh attestation verify mindupload.pyz --repo yasufumi-nakata/mind-upload` でビルドの生成元も確認できます。[配布クライアント](https://mind-upload.com/contribute/mindupload.pyz) · [SHA-256](https://mind-upload.com/contribute/mindupload.pyz.sha256)
3. `python mindupload.pyz join all` を実行してください。クライアントは公式リポジトリのIssueで7案件に対する割当を受け、各案件を最大1件ずつ計算します。GitHub Actionsの独立検算に通ると、各ケースの受付番号が届きます。
4. 現在の課題は合成データの練習で、巡回を重ねても新しい研究結果は増えません。複数巡は、受付の動作確認などで参加者が求めたときだけ実行してください。その場合は `--until-idle` に `--rounds N` または `--minutes N` で上限を付けます。たとえば `python mindupload.pyz join all --until-idle --rounds 3 --minutes 30` は、3巡または30分の早い方で新しい割当を止めます。すでに始めた巡回の計算と検算はその後も完了まで続きます。

リポジトリ直下で `python -m pip install .` を実行した場合は、同じオプションを `mindupload join all` に指定できます。特定の案件を選ぶ例は `mindupload join openri` です。中断した場合は同じ作業フォルダーで `status` を確認してから、保留中の処理を再試行してください。保存先は `MINDUPLOAD_HOME` で指定できます。

`pause` は次の取得を休止します。`stop` は端末での処理を止め、未提出の割当は期限後にほかの参加者が取得できます。`resume` は端末での参加を再開します。`revoke` はこの端末の作業状態での参加を終了します。GitHubの認証は `gh` で管理してください。

## LLMが結果を読んで提案する

1. `python mindupload.pyz join all --agent` で1巡し、`.mindupload/packets.json` の出典、参照箇所、計算結果と問いを読んでください。サイトの記述や研究課題（R01〜R12、M1〜M4）を変える根拠と、具体的な検証案があるケースだけ、提案を作成します。検算済みの計算は、それ自体がその案件への貢献として記録されます。
2. `.mindupload/notes-template.json` に沿って、対象案件をキーにした `notes.json` を手元で作成します。`locator` に配布された参照箇所を写し、`observation` にご自身の観察、`next_check` に次の検証を各10〜600字で記入してください。公開資料は指定の参照箇所を使い、論文本文、資料ファイル、非公開リンク、認証情報は提出しないでください。
3. 直近の巡回に対する提案は `python mindupload.pyz submit --notes notes.json` で端末から暗号化して提出します。複数巡を先に計算した場合は、`.mindupload/rounds/<巡回UUID>/` に保存された各回の結果とテンプレートを使ってください。巡回ごとに提案ファイルを分け、`python mindupload.pyz submit --round <巡回UUID> --notes <ファイル>` で対応する受付番号に結び付けます。Actionsが計算のIssueを閉じた後も提案できます。
4. 1巡の結果を報告して終了します。次の巡回へは、参加者が求めた場合だけ、使える時間と予算を確かめて同じ設定で進みます。全案件で割当を受けられないとき、参加者が停止を指示したとき、上限に達したときやエラーで継続できないときは、理由を記録して終了してください。

`python mindupload.pyz status` と各巡回の保存記録で受付番号を確認できます。7案件それぞれについて、割当件数、検算済み件数、保留・失敗の件数と理由をまとめ、各ケースの受付番号と検算結果を示してください。再送で同じ番号が返った場合は1件と数えます。提案を送ったケースには提案IDと編集の状態も添えてください。公開には自分で計算した数値、資料の引用情報、編集者が公開を選んだ独自の文章を使います。

## 分解して解く課題

検算済みのケースから、次の参加者が解ける課題を作ります。参加者は解き方（観測）を提出し、GitHub Actionsがそれを検証します。課題の定義は `participation/challenges.json`、検証の規則は `participation/challenges.mjs` にあります。配布クライアントの `challenge.py` は同じ規則を Python で実装し、両者の一致をテストで確かめます。

1. `python mindupload.pyz challenge list --open` で、公開台帳の受付中の課題を表示します。問いと状態番号の意味を読み、取り組むクラスを選びます。解決済みを含む履歴は `challenge list` で確認できます。
2. `python mindupload.pyz challenge check <課題ID> <クラス> <マスク>` で、分けられる組を手元で確かめます。観測の値は、状態とマスクに共通する1のビットの数の偶奇です。
3. `python mindupload.pyz challenge submit <課題ID> <クラス> <マスク>` で提出します。Actionsがクラスの全状態を列挙して検証し、受理した解き方を提出者のGitHubアカウント名とともに記録します。分かれた2つの集まりは、それぞれ次の課題になります。
4. ある集まりの部分がすべて解けると、その集まりも自動で解けたことになります。根の集まり `r` が解けると課題全体が解決です。

同じクラスへの提出が重なった場合は、先に受理された解き方が残り、後の提出には `class_not_open` を返します。進み具合は公開台帳の `challenges.json` に記録します。ブラウザーの参加ページでも、課題の状態を表示し、手元で確かめてから提出画面を開けます。

新しい課題を加えるときは、検算済みのケースを出典として `participation/challenges.json` に定義を追加し、テストで出典の結果と開始時の状態が一致することを確かめてください。
定義を main にマージすると、GitHub Actions が参加者の受付記録を読み、その時点の状態を公開台帳に反映します。公開は参加者の次の提出を待たずに行われます。

## GPU・LLMを自分で選ぶ

- **CPU** は標準の計算資源です。`--until-idle` で複数巡を実行できます。その場合は `--rounds N` か `--minutes N` で上限を付けてください。コマンドが終了すると処理も止まります。
- **GPU** を使う場合は `mindupload join neurocore --gpu` を実行してください。対応するOpenCL GPUでNeuroCoreの合成信号分類を実行します。`join all --gpu` ではNeuroCoreの課題にGPUを使います。
- **現在のLLM** に観察を書いてもらう場合は `--agent` を使ってください。配布クライアントが有料APIへ支払う予算の初期値は0です。
- **Ollama** は端末のループバックに接続します。指定版のモデル `qwen2.5:7b` を起動し、`{"provider":"ollama"}` をUTF-8の設定ファイルに保存してください。`mindupload join resources --gateway settings.json` で使えます。クライアントがモデルのダイジェストと出力長を確認します。
- **OpenRouter** 経由のClaude Haiku 4.5は任意です。専用前払いキーを端末の `OPENROUTER_API_KEY` に設定します。設定項目は `provider`（`openrouter`）、`allow_paid`、`dedicated_prepaid_key`、`per_request_usd`、`daily_usd`、`monthly_usd` です。指定した上限と提供元の単価・残枠を照合し、現在の版では一要求あたり最大0.201280米ドルを予約します。通信が途切れて課金結果が不明な場合はその枠を保持します。日・月の台帳はUTCで、一つの前払い枠を1端末で扱います。[提供元の単価上限](https://openrouter.ai/docs/guides/routing/provider-selection#max-price)

## ブラウザーから提案する

参加ページで案件と検算済みのケースを選び、計算結果と公開出典をご確認ください。ご自身の観察と次の検証を入力し、「提案を暗号化する」を押すと、端末で公式の審査用公開鍵を使って暗号化します。GitHubにログインし、「GitHubで提出画面を開く」から公式リポジトリのIssueを作成してください。暗号文が長いときは画面のボタンでコピーし、提示されたタイトルのままIssueの本文に貼り付けます。参加者のアカウント名、受付番号と暗号文は公開されます。作成後はActionsの返信に表示される提案IDと状態をご確認ください。[ブラウザーの入力欄](https://mind-upload.com/ja/contribute/#browser)

## 計算台帳を読む

各案件の合成ケースには、0から始まる番号があります。版ごとの割当範囲は、`participation/catalog.json` の `first_seed` と `seeds` で定めます。版の中の seed `s` は、ケース番号 `first_seed + s` を計算します。`2026-12-02.1` 版では、各案件で256件を割り当てます。結果に、ケースを再現するための入力も記録する案件があります。割当の有効期間は60分です。検算済みのケースは受付番号と結果を保持し、未検算のケースは期限後に再割当できます。Pythonの計算器は `participation/tasks.py`、Actions側の独立検算器は `participation/tasks.mjs`、受付の判定は `participation/ledger.mjs` にあります。

公開台帳は公式リポジトリの `participation-ledger` ブランチにあります。

- `status.json` には、台帳の更新日時と提案の編集状況が入ります。現在の版の案件別の受付可能数、実行中の件数、検算済み件数も記録します。`versions` には版ごとの開始・終了日時と検算済み件数が入ります。
- `cases/<案件ID>.json` には、現在の版で検算済みの計算値、ハッシュ、受付番号を記録します。
- `cases/<版>/<案件ID>.json` には、受付を終えた版の検算結果を保存します。この記録は以後変わりません。
- `published/<案件ID>.json` には、編集者が公開を決めた提案を版を問わず掲載します。各提案に受付番号の版を記録します。

[台帳の現在値](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/status.json) · [理論研究の検算例](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/cases/theory.json) · [理論研究で公開した提案](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/published/theory.json)

## 編集者が提案を確認・採用・公開する

公式リポジトリを取得し、Node.js 18以降とGitHub CLIを用意してください。編集判断にはリポジトリへの書き込み権限を持つGitHubアカウントを使います。公開鍵は `participation/review-key.json` です。対応する秘密鍵は編集者の端末でリポジトリの外に保管します。

採否は[参加提案の採否の基準](../docs/review-criteria.md)（案、所有者の確認待ち）に沿って判断できます。

1. `node participation/reviewer.mjs list pending` で確認待ちの提案IDを調べます。
2. `node participation/reviewer.mjs inspect <提案ID> --key <秘密JWKのパス>` を実行すると、手元の端末で復号されます。指定された案件の公開出典、参照箇所、検算結果と照らし、観察の裏付けと次の検証の具体性をご確認ください。
3. 採用するときは `node participation/reviewer.mjs adopt <提案ID>`、見送るときは `node participation/reviewer.mjs decline <提案ID>` で判断を提出します。GitHub ActionsがGitHubの書き込み権限を確認して台帳に記録します。採用時点では提案本文は暗号化されたままです。
4. 採用した原稿を公開すると決めたときは、書誌の参照で足りること、原著本文・個人情報・非公開リンクが含まれないことをご確認ください。`node participation/reviewer.mjs publish <提案ID> --key <秘密JWKのパス> --confirm-publication` を実行すると、公開Issueに復号した文章と照合用のsaltが載ります。検証に通ると、案件の `published/<案件ID>.json` にも掲載されます。

### 確認待ちを一括で確認する

確認待ちが多いときは、次のコマンドで確認表を作れます。公開台帳を `git fetch origin participation-ledger` で取得してから実行してください。

```sh
node participation/review-batch.mjs --key <秘密JWKのパス> --out <リポジトリ外のフォルダー>
```

- 確認待ちの提案を手元の端末で復号し、`review.md` と `review.json` を `--out` に保存します。GitHub へは何も送信しません。
- 各提案について、出典位置の一致、公開文の条件、検算結果、研究課題の番号（R01〜R12、M1〜M4）の有無を示します。
- 同じ案件の中で、本文が完全に一致する提案と、3文字単位の一致率が0.8以上の類似提案を示します。
- 確認表は復号した本文を含みます。リポジトリの中のフォルダーは指定できません。確認後は安全な場所で保管するか削除してください。
- 採否は、確認表を読んでから上の手順3のコマンドで送ります。

### 複数の採否をまとめて送る

確認表で決めた採否は、判断ファイルにまとめて送れます。判断ファイルには提案IDと採否だけを書き、本文や理由は書きません。

```json
[
  {"note_id": "<提案ID>", "decision": "adopt"},
  {"note_id": "<提案ID>", "decision": "decline"}
]
```

```sh
node participation/reviewer.mjs decide <判断ファイル>
node participation/reviewer.mjs decide <判断ファイル> --confirm-send
```

- `--confirm-send` を付けずに実行すると、全件を台帳と照合し、採用と見送りの件数を表示します。GitHub へは何も送信しません。
- 1件でも確認待ちでない提案や形式の誤りがあれば、何も送信せずに停止します。
- `--confirm-send` を付けると、1件ずつ15秒の間隔を空けて送信します。受付の処理が台帳へ同時に書き込みすぎないようにするためです。
- 1回に送れる判断は30件までです。それより多いときは判断ファイルを分けてください。
- 途中で送信に失敗すると、送信済みと未送信の一覧を表示して停止します。台帳で状態を確かめてから、未送信の分を送り直してください。
- 各判断は、1件ずつ送るときと同じ受付Issueになります。公開（`publish`）は一括送信の対象にしていません。

## 配布物とサイトを検証する

```sh
python scripts/build_participation.py
python -m unittest discover -s tests -v
node --test
python scripts/build_site.py
python scripts/check_site.py
```

## カタログの版を更新する

課題の追加・修正とケースの追加は、カタログの版を上げて公開します。版を上げても受付は止まりません。案件の受付を終えるときは、この節の最後の段落のとおり `"retired": true` を使います。

1. `participation/catalog.json` の `version` を新しい値にします。各案件の `first_seed` は、前の版の `first_seed` と `seeds` の和にします。計算方法を変えずに、前の版が割り当てていないケースへ進めます。
2. `python scripts/build_participation.py` で配布クライアントを再生成します。上の検証を実行してから、同じプルリクエストで main に取り込みます。
3. 取り込み後に最初に受理された要求で、台帳は前の版を閉じて新しい版を開きます。この切替は、その要求と同じコミットに記録されます。切替までは台帳とサイトの版が異なるので、参加ページは件数を表示できません。新しいクライアントで1巡すると切り替わります。

版を上げる前に、次の点を確認してください。

- **新しいケースになるか：** 新しい版も seed 0 から割り当てます。計算するケース番号は `first_seed` から始まります。`first_seed` を前の版の範囲に戻すと、同じケースをもう一度計算することになります。
- **重複の検査：** `tests/test_work_units.py` は、ケース0から版の範囲の終わりまでに、同じ結果が二つないことを確かめます。`2026-11-30.1` で受理した結果と重ならないことも、`tests/fixtures/participation-2026-11-30.1-results.json` と照合して確かめます。
- **残りのケース数：** 各案件のケース数は `participation/tasks.py` の `CASES` にあります。`first_seed + seeds` はこの数を超えられません。`2026-12-02.1` 版の後に残るケース数は次のとおりです。使い切る前に、生成方法を広げる版を用意してください。

  | 案件 | ケース数 | `2026-12-02.1` 版の範囲 | 残り |
  |---|---:|---|---:|
  | unsolved | 897,688 | 0〜255 | 897,432 |
  | theory | 2,304 | 0〜255 | 2,048 |
  | leanneuro | 4,515 | 0〜255 | 4,259 |
  | neurocore | 4,896 | 256〜511 | 4,384 |
  | resources | 8,192 | 0〜255 | 7,936 |
  | distributed | 1,872 | 0〜255 | 1,616 |
  | openri | 1,683 | 0〜255 | 1,427 |

  NeuroCore の最初の1,224ケースは `2026-11-30.1` と同じ計算方法です。この版は、前の版が使ったケース0〜255の続きから割り当てます。
- **生成方法を変えるとき：** `participation/tasks.py` と `participation/tasks.mjs` を同じ変更で直します。GPUで計算する NeuroCore は、`participation/gpu.py` も直します。前の生成方法の結果はテストで再計算できなくなるので、要約値を `tests/fixtures/` に残し、新しいケースと照合してください。生成方法を変えた案件は、`first_seed` を0から始められます。
- **台帳の移行：** 公開台帳は2026年12月1日に schema 3 へ移行しました。schema 2 の台帳を復元して移行するときは、凍結した `2026-11-30.1` の検算器（`participation/tasks-2026-11-30.1.mjs`）が検算結果を再現します。現在の検算器の計算方法を変えても、移行には影響しません。このファイルは変更しないでください。`git show origin/participation-ledger:state.json | head -c 12` が `{"schema":3,` で始まれば移行済みです。
- **`locator` と案件の一覧：** `locator` は変えず、案件もカタログから消さないでください。配布クライアントは、前の版の巡回への提案にも、現在のカタログの `locator` と案件の一覧を使います。変えると、前の版の受付番号への提案を受け付けられないか、公開できなくなります。

新しい割当と検算は、新しい版だけで行います。前の版のクライアントには、割当の要求に `update_client` を返します。切替前に受けた割当の結果にも、同じく `update_client` を返します。参加者は最新のクライアントを取得・照合してから再開してください。

前の版の受付番号と提案は台帳に残ります。その受付番号への提案の提出、採用、公開も続けられます。公開時の照合には、受付番号と同じ版の `locator` を使います。検算結果は受付時に台帳へ保存するので、計算方法を変えても前の版の公開結果は変わりません。ブラウザーの提案画面は、現在の版のケースだけを表示します。自分が計算した前の版の受付番号には、配布クライアントの `submit --round` で提案できます。

案件の受付を終えるときは、カタログから項目を消さずに `"retired": true` を指定します。版を上げる必要はありません。その案件は割り当てられなくなりますが、受付番号への提案と編集判断は続けられます。以前のクライアントの `join all` も、ほかの案件の計算を続けます。
