# Security policy

[English](#en) · [日本語](#ja)

<a id="en"></a>

## English

### What to report

Report vulnerabilities in the following parts of this repository privately:

- the participation client (`contribute/mindupload.pyz`, built from `participation/`) and its download verification;
- the intake, independent verification and ledger (`.github/workflows/participation-intake.yml`, `participation/github-intake.mjs`, `participation/ledger.mjs`), for example forging a receipt, changing another participant's record or bypassing verification;
- the encryption of research notes (`participation/seal.mjs`, `participation/review-key.json`, `assets/contribute-note.js`);
- the rest of `participation/`, including the task definitions (`participation/tasks.mjs`) and the editor's note review command (`participation/reviewer.mjs`);
- every GitHub Actions workflow in `.github/workflows/`, including the release and build provenance workflow (`.github/workflows/participant-release.yml`);
- scripts on mind-upload.com, for example script injection through generated pages;
- credentials or private data exposed in this repository or on the site.

Reports are accepted only for the latest `main` and the client currently published on mind-upload.com.

### Out of scope

- Errors in the guide's content. Report them with the content correction form described in [CONTRIBUTING.md](https://github.com/yasufumi-nakata/mind-upload/blob/main/CONTRIBUTING.md).
- Vulnerabilities in GitHub or GitHub Pages themselves. Report them to GitHub.
- Third-party sites that the guide links to.
- Social engineering of the editor or participants.
- Load testing and denial of service.

### How to report

Open the repository's **Security and quality** tab and choose **Report a vulnerability** ([direct link](https://github.com/yasufumi-nakata/mind-upload/security/advisories/new)). If the link does not open a private report form, open an issue that only asks for a private contact channel. Do not include any details of the vulnerability in that issue.

Include the affected file, commit or client version, the steps to reproduce, the impact you observed and any suggested fix.

### Testing limits

- Do not publish details of an unfixed vulnerability in issues, pull requests or discussions.
- You may take part normally with the official client and the participation page.
- Do not send crafted requests to the live intake or run load tests against it. Requests there change the public ledger and other participants' records. Test attacks with the local tests instead (`node --test tests/ledger.test.mjs tests/seal.test.mjs`).
- Do not access, change or delete data that is not yours.
- Do not include real tokens, private keys or decrypted research notes in a report.

### If the client fails verification

Do not run the client if the SHA-256 check or the build provenance check in `contribute/start.md` fails. Right after a catalogue update, an old digest file can cause a mismatch. Right after a release, the build provenance attestation may take some time to appear. Download both files again, wait a while if needed, and repeat both checks. Report a persistent failure privately as described above.

### Response

One editor maintains this project, so reports are handled as time allows. No response time is guaranteed. Fixes are published in this repository after review.

<a id="ja"></a>

## 日本語

### 報告の対象

このリポジトリの次の部分の脆弱性は、非公開で報告してください。

- 参加クライアント（`contribute/mindupload.pyz`、生成元は `participation/`）と、配布物の照合
- 受付・独立検算・台帳（`.github/workflows/participation-intake.yml`、`participation/github-intake.mjs`、`participation/ledger.mjs`）。受付番号の偽造、他の参加者の記録の変更、検算の回避などを含みます。
- 研究提案の暗号化（`participation/seal.mjs`、`participation/review-key.json`、`assets/contribute-note.js`）
- `participation/` のその他の部分。課題の定義（`participation/tasks.mjs`）と、編集者用の提案確認コマンド（`participation/reviewer.mjs`）を含みます。
- `.github/workflows/` にあるすべてのGitHub Actionsのワークフロー。配布物の生成と生成元の証明（`.github/workflows/participant-release.yml`）を含みます。
- mind-upload.com のスクリプト。生成ページを通じたスクリプトの埋め込みなどを含みます。
- このリポジトリやサイトで公開された認証情報・非公開情報

脆弱性の報告を受け付ける対象は、最新の `main` と、mind-upload.com で公開中のクライアントだけです。

### 対象外

- 本文の内容の誤り。[CONTRIBUTING.md](https://github.com/yasufumi-nakata/mind-upload/blob/main/CONTRIBUTING.md) にある「内容の訂正」フォームで報告してください。
- GitHubやGitHub Pages自体の脆弱性。GitHubへ報告してください。
- 本サイトがリンクする第三者のサイト
- 編集者や参加者へのソーシャルエンジニアリング
- 負荷試験とサービス妨害

### 報告の方法

リポジトリの **Security and quality** タブを開き、**Report a vulnerability** を選んでください（[直接開く](https://github.com/yasufumi-nakata/mind-upload/security/advisories/new)）。リンクから非公開の報告フォームが開かない場合は、非公開の連絡方法だけを求めるIssueを作成してください。そのIssueに脆弱性の詳細は書かないでください。

報告には、対象のファイル、コミットまたはクライアントの版、再現手順、確認した影響を記載してください。修正案があれば添えてください。

### 検証の制限

- 修正前の脆弱性の詳細を、Issue・プルリクエスト・Discussionsで公開しないでください。
- 公式のクライアントと参加ページを使った通常の参加は構いません。
- 運用中の受付に細工した要求を送ったり、負荷試験を行ったりしないでください。受付への要求は、公開台帳と他の参加者の記録を変更します。攻撃の検証には、手元のテスト（`node --test tests/ledger.test.mjs tests/seal.test.mjs`）を使ってください。
- ご自身のものではないデータを閲覧・変更・削除しないでください。
- 実際のトークン、秘密鍵、復号した研究提案を報告に含めないでください。

### クライアントの照合に失敗した場合

`contribute/start.md` にあるSHA-256の照合か、生成元の確認に失敗した場合は、クライアントを実行しないでください。カタログの更新直後は、古いダイジェストのファイルが原因で一致しないことがあります。新しい配布物の公開直後は、生成元の証明が表示されるまで時間がかかることがあります。両方のファイルを取得し直し、必要なら少し待ってから、二つの確認をやり直してください。それでも失敗する場合は、上記の方法で非公開で報告してください。

### 対応

本プロジェクトは一人の編集者が管理しているため、報告には可能な範囲で対応します。回答までの期間は保証できません。修正は、確認後にこのリポジトリで公開します。
