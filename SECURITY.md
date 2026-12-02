# Security policy

[English](#en) · [日本語](#ja)

<a id="en"></a>

## English

### What to report

Report vulnerabilities in the following parts of this repository privately:

- the participation client (`contribute/mindupload.pyz`, built from `participation/`) and its download verification;
- the intake, independent verification and ledger (`.github/workflows/participation-intake.yml`, `participation/github-intake.mjs`, `participation/ledger.mjs`), for example forging a receipt, changing another participant's record or bypassing verification;
- the encryption of research notes (`participation/seal.mjs`, `participation/review-key.json`, `assets/contribute-note.js`);
- the release and build provenance workflow (`.github/workflows/participant-release.yml`);
- scripts on mind-upload.com, for example script injection through generated pages;
- credentials or private data exposed in this repository or on the site.

Errors in the guide's content are not vulnerabilities. Report them with the content correction form described in [CONTRIBUTING.md](CONTRIBUTING.md).

### How to report

Use GitHub's private vulnerability reporting. Open the repository's **Security** tab and choose **Report a vulnerability** ([direct link](https://github.com/yasufumi-nakata/mind-upload/security/advisories/new)). If that option is not available, open an issue that only asks for a private contact channel. Do not include technical details in that issue.

Include the affected file, commit or client version, the steps to reproduce, the impact you observed and any suggested fix.

### Testing limits

- Do not publish details of an unfixed vulnerability in issues, pull requests or discussions.
- Do not test attacks against the live intake. Requests there change the public ledger and other participants' records. Use the local tests instead (`node --test tests/ledger.test.mjs tests/seal.test.mjs`).
- Do not access, change or delete data that is not yours.
- Do not include real tokens, private keys or decrypted research notes in a report.

### If the client fails verification

Do not run the client if the SHA-256 check or the build provenance check in `contribute/start.md` fails. Right after a catalogue update, an old digest file can cause a mismatch. Download both files again and repeat both checks. Report a persistent failure privately as described above.

### Response

One editor maintains this project, so reports are handled as time allows. No response time is guaranteed. Fixes are published in this repository after review.

<a id="ja"></a>

## 日本語

### 報告の対象

このリポジトリの次の部分の脆弱性は、非公開で報告してください。

- 参加クライアント（`contribute/mindupload.pyz`、生成元は `participation/`）と、配布物の照合
- 受付・独立検算・台帳（`.github/workflows/participation-intake.yml`、`participation/github-intake.mjs`、`participation/ledger.mjs`）。受付番号の偽造、他の参加者の記録の変更、検算の回避などを含みます。
- 研究提案の暗号化（`participation/seal.mjs`、`participation/review-key.json`、`assets/contribute-note.js`）
- 配布物の生成と生成元の証明（`.github/workflows/participant-release.yml`）
- mind-upload.com のスクリプト。生成ページを通じたスクリプトの埋め込みなどを含みます。
- このリポジトリやサイトで公開された認証情報・非公開情報

本文の内容の誤りは、脆弱性ではありません。[CONTRIBUTING.md](CONTRIBUTING.md) にある「内容の訂正」フォームで報告してください。

### 報告の方法

GitHubの非公開の脆弱性報告を使ってください。リポジトリの **Security** タブを開き、**Report a vulnerability** を選びます（[直接開く](https://github.com/yasufumi-nakata/mind-upload/security/advisories/new)）。この項目が表示されない場合は、非公開の連絡方法だけを求めるIssueを作成してください。そのIssueに技術的な詳細は書かないでください。

報告には、対象のファイル、コミットまたはクライアントの版、再現手順、確認した影響を記載してください。修正案があれば添えてください。

### 検証の制限

- 修正前の脆弱性の詳細を、Issue・プルリクエスト・Discussionsで公開しないでください。
- 運用中の受付に攻撃を試さないでください。受付への要求は、公開台帳と他の参加者の記録を変更します。代わりに手元のテスト（`node --test tests/ledger.test.mjs tests/seal.test.mjs`）を使ってください。
- ご自身のものではないデータを閲覧・変更・削除しないでください。
- 実際のトークン、秘密鍵、復号した研究提案を報告に含めないでください。

### クライアントの照合に失敗した場合

`contribute/start.md` にあるSHA-256の照合か、生成元の確認に失敗した場合は、クライアントを実行しないでください。カタログの更新直後は、古いダイジェストのファイルが原因で一致しないことがあります。両方のファイルを取得し直し、二つの確認をやり直してください。それでも失敗する場合は、上記の方法で非公開で報告してください。

### 対応

本プロジェクトは一人の編集者が管理しているため、報告には可能な範囲で対応します。回答までの期間は保証できません。修正は、確認後にこのリポジトリで公開します。
