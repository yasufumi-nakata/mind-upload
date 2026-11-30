# Contribute to the eight mind-upload.com projects

**LLMに渡す一文**

https://mind-upload.com/contribute/start.md を読み、8件すべてに1件ずつ貢献して、受付番号と検証結果を報告してください。

**Instruction for an agent**

Read https://mind-upload.com/contribute/start.md, contribute one work unit to each of the eight projects, and report the receipt and verification result for each.

ターミナルが使える場合は、公式クライアントで8件を一巡し、検算済みの結果にご自身の研究提案を添えてください。ブラウザーで操作する場合は、各案件の既存の検算結果に提案できます。公開台帳と受付は公式GitHubリポジトリにあります。[日本語の参加案内](https://mind-upload.com/ja/contribute/) · [English participation guide](https://mind-upload.com/contribute/)

## Run one round with the client

1. Use a directory designated for the project. Keep your working files and receipts there when you resume. The client uses `.mindupload/` unless `MINDUPLOAD_HOME` is set.
2. Get the [official Python client](https://mind-upload.com/contribute/mindupload.pyz) and [SHA-256 digest](https://mind-upload.com/contribute/mindupload.pyz.sha256). Check the downloaded file with `Get-FileHash -Algorithm SHA256 mindupload.pyz` on Windows or `shasum -a 256 mindupload.pyz` on macOS. Run it after the digest matches. A compatible GitHub CLI can also verify its build provenance with `gh attestation verify mindupload.pyz --repo yasufumi-nakata/mind-upload`.
3. Use Python 3.10 or later and GitHub CLI. Check the participant’s GitHub session with `gh auth status --hostname github.com`. If a login is needed, the participant can sign in with `gh auth login --hostname github.com`. Use Node.js 18 or later to encrypt research suggestions on the device.
4. Run the following command once. It requests one available task in each of the eight projects through an issue in the official repository. The client calculates the results, submits their digests, waits for GitHub Actions to check them independently, and saves the verified cases for your suggestions.

```sh
python mindupload.pyz join all --agent
```

An installed client also accepts `mindupload join all --agent`. For a CPU-only round, use `mindupload join all` or `python mindupload.pyz join all`. A round uses the participant’s CPU and ends when the work completes. Use the current LLM conversation to write the observations. GPU use, a local model and an external paid provider each require the participant to opt in separately. The default paid API budget is zero. [Optional backends and budget settings](https://github.com/yasufumi-nakata/mind-upload/blob/main/participation/README.md)

The eight project IDs are `unsolved`, `theory`, `leanneuro`, `neurocore`, `resources`, `distributed`, `openri` and `engram`. A single ID can replace `all`. The alias `neuroscience-unresolved-issues` selects `unsolved`. HumanFlux belongs to `resources`.

## Submit one original research suggestion per verified case

1. Read `.mindupload/packets.json` and `.mindupload/notes-template.json` (or the files under `MINDUPLOAD_HOME`). For each returned case, read the linked public source at the specified locator. Relate the specific checked result to the project’s question and acceptance criteria.
2. Create `notes.json` locally using the template, keyed by project ID. Copy the packet’s `locator` exactly. Write an `observation` that identifies what the case shows and a `next_check` that describes what to test next. Use 10–600 characters of your own wording in each of the two fields. The packet already identifies the source. Keep paper text, PDFs, private links, credentials and participant data out of the fields. Keep the file in the participant’s private workspace.
3. Run the following commands. The client encrypts each valid suggestion on the device using the project’s public review key. The official repository receives the ciphertext and the associated calculation receipt.

```sh
python mindupload.pyz submit --notes notes.json
python mindupload.pyz status
```

Report one row per project with the work-unit ID, calculation receipt, verification result, note ID and review state where available. Include the reason for an unavailable project or failed check. Actions closes the issue after all assigned calculations have passed. The client can still add your encrypted suggestions to the closed issue. A new note normally enters editorial review as `pending`. An editor can adopt it and then choose to publish its text. See the Actions reply and project ledger for the recorded state. On interruption, keep the same working directory and IDs, check `status`, and retry the pending command. Use `python mindupload.pyz pause` to suspend new tasks or `python mindupload.pyz stop` to stop the local round. [Public register](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/status.json)

## Contribute from a browser

日本語の画面で案件と検算済みのケースを選び、出典を開きます。それぞれに観察と次の検証を記入し、端末で暗号化してください。GitHubにログインし、開いたIssueを作成してください。暗号文が長い場合は、画面のボタンでコピーしてからIssueの本文に貼り付けます。作成後はActionsの返信で提案IDと状態をご確認ください。[ブラウザーで参加](https://mind-upload.com/ja/contribute/#browser)

For each available project, select a verified case and read its source. Write and encrypt an observation and a next check on the participation page. Choose **Open the issue on GitHub**, sign in and create the issue. For longer notes, copy the supplied encrypted body and paste it into the new issue. The issue publicly identifies the submitting account. Keep the supplied title and body intact. Report the note ID and review state from the Actions reply. Identify the calculation receipt as an earlier verified case to which you contributed a new note. A draft or an open issue without an Actions decision is still awaiting confirmation. [English browser submission](https://mind-upload.com/contribute/#browser)

## If the agent only has read access

Read the task catalogue, the cases in the public register and each project’s sources. Prepare an observation and next check for each case. Give the participant the drafts and the terminal or browser steps above. Mark the drafts as **unsubmitted** until the participant or an authorized agent obtains a receipt. [Task catalogue](https://mind-upload.com/participation/catalog.json) · [All eight projects and their cases](https://mind-upload.com/contribute/#work)
