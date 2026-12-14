# リポジトリの毎日の管理

最終更新：2026年12月2日

## 目的

mind-upload.com と公式リポジトリの状態を毎日点検し、問題を早く見つけます。参加の効果を記録し、[参加の設計と効果の記録](participation-design.md)の改善計画を小さな単位で進めます。

## 実行の方法

- 予約タスク `mind-upload-daily-maintenance`（毎日7時ごろ、日本時間）が、この手順に従います。アプリが閉じている時刻に予定が来た場合は、次の起動時に実行されます。
- 作業は、その日だけの作業ツリー `.claude/worktrees/daily-<YYYYMMDD>` で行います。元のチェックアウトと、ほかのセッションの作業ツリーは変更しません。
- Python 3.10 以上と Node.js 18 以上を使います。既定の `python3` が 3.9 の端末では、uv などで用意した 3.10 以上を指定します。
- 1回の実行は60分以内を目安にします。終わらなかった作業は報告に書き、翌日に続けます。

## 毎日の手順

1. **同期**：`git fetch --prune origin` を実行します。元のチェックアウトの `main` に未コミットの変更がなければ、`git merge --ff-only origin/main` で早送りします。
2. **公開の状態**：次を確認します。
   - `gh api repos/yasufumi-nakata/mind-upload/pages/builds/latest` のビルド状態とコミット
   - `main` の CI（`gh run list --branch main`）
   - 公開ページと `origin/main` の一致（トップ、日本語版トップ、参加ページ、`sitemap.xml` などを SHA-256 で照合）
   - `https://mind-upload.com/` の応答、`http://` の転送、`www` の名前解決、証明書の有効期限
3. **生成と検査**：`origin/main` から作った作業ツリーで、次を実行します。
   - `python -m unittest discover -s tests`
   - `node --test tests/*.test.mjs`
   - `python scripts/build_site.py` の後に `git status --short` が空であること
   - `python scripts/check_site.py`
4. **参加の状態**：`git fetch origin participation-ledger` の後に `python scripts/participation_metrics.py` を実行し、前日の報告と比べます。受付の Workflow（`participation-intake.yml`）の失敗も確認します。分解して解く課題（`challenges.json`）の残りの組、受理された解き方、新しい貢献者も確認します。課題が解決したら、次の課題の候補を報告に書きます（定義の追加は改善計画 E15）。
5. **PR と Issue**：開いている PR の CI・マージ可否・経過日数と、前回の報告以降の新しい Issue を確認します。対応案は報告にだけ書きます。
6. **改善の前進**：改善計画で「自動可」とした未完了の項目から、前提を満たすものを1件まで選びます。ブランチ `daily/<YYYYMMDD>-<ID>` で実装し、上の検査を通してから PR を作成します。開いている PR が変更中のファイルには触れません。毎日の管理が作成した未マージの PR が2件以上ある日は、新しい PR を作らず報告だけにします。
7. **報告**：`.claude/ops/daily/<YYYY-MM-DD>.md`（Git の管理外）に報告を保存し、同じ内容を実行の最後に日本語で示します。

## してよいこと

- 読み取りだけの確認、手元での生成・検査・テスト
- 改善計画の「自動可」の項目について、ブランチの作成・push と PR の作成（1日1件まで）
- 手元の報告ファイルの作成と更新

## 所有者の許可が必要なこと

次の操作は行わず、報告の「判断が必要な事項」に書きます。

- `main` へのマージ・push、PR のマージやクローズ
- Issue へのコメント、ラベルの変更、クローズ
- 参加提案の採用・見送り・公開（`reviewer.mjs adopt`・`decline`・`decide`・`publish`）
- GitHub・Cloudflare・DNS の設定の変更
- ブランチ・作業ツリー・stash の削除（その日に自分が作った作業ツリーを除きます）
- 外部データのダウンロード、有料 API の利用
- 秘密鍵や認証情報の所在の探索

## 異常時の扱い

- `main` の CI の失敗、Pages のビルドの失敗、公開ページの不一致や応答の異常は、報告の先頭に「要対応」として書きます。原因が明らかで小さい修正なら、修正の PR を作成します。
- 証明書の有効期限が21日を切ったら報告します。
- 中断した場合は、その日の報告に進捗を記録します。翌日の実行が報告を読み、続きから進めます。

## 報告の形式

```
# 毎日の管理 <YYYY-MM-DD>

## 要対応
## 公開の状態
## 生成と検査
## 参加の状態（前日との差）
## PR と Issue
## 改善の前進（作成した PR）
## 判断が必要な事項
## 次回に続ける作業
```

## 予約の変更

予約の時刻・内容の変更と停止は、Claude アプリの「Scheduled」から行えます。手順を変えたときは、この文書と予約の指示を同じ内容にそろえてください。
