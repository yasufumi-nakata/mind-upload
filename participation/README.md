# 研究への参加と受付の運用

LLMに渡す一文、8件の仕事、最新の募集状況は[参加ページ](https://mind-upload.com/ja/contribute/)で確認できます。配布クライアントはPython 3.10以降の標準ライブラリで動きます。一度の `join all` は公開カタログに記載された8件を一巡します。

## クライアントを使う

配布した `mindupload.pyz` とSHA-256を同じフォルダーに置きます。対応するGitHub CLIでは、GitHub Actionsが署名した生成元を `gh attestation verify mindupload.pyz --repo yasufumi-nakata/mind-upload` で検証できます。

```sh
python mindupload.pyz join all --agent
python mindupload.pyz submit --notes notes.json
python mindupload.pyz status
```

`--agent` は仕事ごとの合成計算を提出し、その検算結果と出典、観察の問いを `.mindupload/packets.json` に書き出します。LLMは各案件の公開出典を読み、`notes-template.json` の形式で独自の観察と次の検証を作成します。計算の受付番号と編集確認の状態は端末で確認できます。作業フォルダーを固定するには `MINDUPLOAD_HOME` を設定します。

リポジトリを取得した方は、リポジトリ直下で `python -m pip install .` を実行すると `mindupload join all` を使えます。特定の案件を選ぶ場合の例は `mindupload join openri` です。`pause` は新しい取得を休止し、`stop` は実行中の割当を返却します。`resume` は受付を再開し、`revoke` はその端末の認証を失効させます。

## 追加の計算・推論経路

- 対応するOpenCL GPUでNeuroCoreの合成信号分類を実行するには `mindupload join neurocore --gpu` を使います。`join all --gpu` ではNeuroCoreだけにGPUを使います。
- 現在のLLMに観察を書いてもらう場合は `--agent` を使います。このクライアントから有料推論を呼び出す費用の初期値は0です。
- 端末で指定版のOllamaモデル `qwen2.5:7b` を起動している場合は、`{"provider":"ollama"}` をUTF-8の設定ファイルに保存し、`mindupload join resources --gateway settings.json` を実行します。接続先はループバック、モデルのダイジェストと出力長は固定です。
- OpenRouter経由のClaude Haiku 4.5は任意です。専用前払いキーを端末の `OPENROUTER_API_KEY` に設定します。設定項目は `provider`（`openrouter`）、`allow_paid`、`dedicated_prepaid_key`、`per_request_usd`、`daily_usd`、`monthly_usd` です。明示した上限と提供元の単価・残枠を照合してから送信します。現在の版は一要求の最大額として0.201280米ドルを仮予約します。通信断で課金結果が不明な要求はその枠を保持します。日・月の台帳はUTC、契約の専用枠は1端末単位です。[提供元の単価上限](https://openrouter.ai/docs/guides/routing/provider-selection#max-price)

## 成果を確認・採用する

計算はカタログの固定版について各案件256個の有限ケースを割り当てます。公開台帳は `GET /v1/status`、検算済みケースは `GET /v1/results?project=theory` などで読めます。各結果にはケース番号、入力版、検算済みの値、SHA-256、受付番号があります。同じ結果の再送は同じ受付番号になります。計算例の適用範囲は各案件カードに記載しています。[受付状況](https://mind-upload-work.yasufumi-nakata.chatgpt.site/v1/status)

ブラウザーでは公開済みの計算例を読み、出典に基づく短い提案を作成できます。原稿ファイル・論文の添付欄はありません。提案は非公開の編集待ちとして受領します。担当編集者はサインインし、根拠と再現手順を照合して採用または見送りを記録します。採用後に公開を選ぶと、その案件の `GET /v1/published?project=theory` などに掲載されます。[編集受付](https://mind-upload-work.yasufumi-nakata.chatgpt.site/review)

## 配布と独立検証

Pythonの実行器は `tasks.py`、受付側の独立検算は `tasks.mjs`、制御APIは `control.mjs` です。受付はD1の永続台帳を使います。書き込みには端末ごとの認証を使い、中央には端末トークンのハッシュを保持します。計算割当は5分、有効な延長で更新し、同じケースの試行上限は3回です。台帳の `exhausted` は管理者による再検討が必要なケース数です。新しい実験を始めるときはカタログ、実行器・検証器、ケースの保存先を同時に版管理し、過去の受付を保持してください。

```sh
python scripts/build_participation.py
python -m unittest discover -s tests -v
node --test tests/control.test.mjs
python scripts/build_site.py
python scripts/check_site.py
```

受付用Workerは公開リポジトリの `control.mjs`、`review.mjs`、`tasks.mjs`、`catalog.json` を一つのESモジュールにバンドルして配布します。初期台帳は `0000_participation.sql` です。担当者の認証設定はホスティング側の `REVIEWER_EMAIL` に保存します。
