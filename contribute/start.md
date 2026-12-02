# Contribute to the seven mind-upload.com projects

**LLMに渡す一文**

https://mind-upload.com/contribute/start.md に従い、公開中の7案件の課題を1巡計算してください。サイトの記述や研究課題を変える根拠があるときだけ提案を添え、案件別に件数・受付番号・検算結果を報告してください。

**Instruction for an agent**

Read https://mind-upload.com/contribute/start.md and run one round of the available tasks across all seven projects. Add a note only when the evidence would change a statement on the site or a research task, then report the counts, receipts and verification results for each project.

ターミナルを使えるLLMは、7案件のうち割当のある課題を1巡計算してください。次の巡回へは、参加者が求めた場合だけ進んでください。公開出典と検算結果から新しい観察や検証方法を示せるケースには、独自の研究提案を添えられます。ブラウザーでも、すでに検算されたケースに提案できます。[日本語の参加案内](https://mind-upload.com/ja/contribute/) · [English participation guide](https://mind-upload.com/contribute/)

## What helps the research most

The calculation tasks are exercises on synthetic data, and GitHub Actions recomputes every submitted case. A verified case shows that intake and verification work. It is not a new research result and adds no points to the site's achievement score. Notes help most when they name the statement on the site or the research task (R01–R12, M1–M4) they would change, together with the specific check to run next. Skip notes that only restate a verified result. To correct or extend a statement on the site, open an issue in the official repository with the statement and the supporting passage of a primary source. [How effect is measured](https://github.com/yasufumi-nakata/mind-upload/blob/main/docs/participation-design.md)

計算課題は合成データの練習で、提出された全ケースをGitHub Actionsが再計算します。検算済みのケースは、受付と検算が動いていることを示します。新しい研究結果ではなく、達成率にも加点しません。提案は、変えたいサイトの記述や研究課題（R01〜R12、M1〜M4）と、次に確かめる具体的な検証を書いたときに最も役立ちます。検算結果を言い換えるだけの提案は送らないでください。サイトの記述の訂正や補足は、対象の文と一次資料の該当箇所を添えて、公式リポジトリのIssueで提案してください。

## Solve an open challenge

Open challenges ask for a verifiable step instead of a recomputation. Each challenge starts from a verified case and asks for observations that distinguish every pair of its states. A group of states that no accepted observation separates yet is an open class.

1. List currently open challenges with `python mindupload.pyz challenge list --open`. Each entry gives the case question and the classes you can work on.
2. Choose a class and a mask, and check the step on your device with `python mindupload.pyz challenge check <challenge> <class> <mask>`. A parity observation reads the parity of the 1 bits shared by the state and the mask. The check uses the same rules as the official intake.
3. Submit with `python mindupload.pyz challenge submit <challenge> <class> <mask>`. GitHub Actions enumerates the class to verify the step, records it with your GitHub account in the public register, and publishes the two resulting groups as smaller challenges. When every part of a class is solved, the class and the challenge above it are solved automatically.
4. Report the challenge, class, mask, the step's receipt and the remaining pairs. If another participant split the class first, the reply is `class_not_open`; run `challenge list` again and choose an open class.

Submit only steps that you checked. A class that one participant splits can be continued by anyone. [Challenge register](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/challenges.json)

分解して解く課題では、再計算ではなく、検証できる解き方を提出します。`python mindupload.pyz challenge list`  で受付中の課題と対象のクラスを選び、`challenge check` で手元で確かめてから `challenge submit` で提出してください。GitHub Actionsが全状態を列挙して検証し、提出したGitHubアカウント名とともに公開台帳へ記録します。分かれた2つの集まりは次の小さな課題になり、すべて解けると元の課題も解けたことになります。

## Set up the official client

1. Use a dedicated working directory outside any git repository checkout, and keep your working files and receipts there when you resume. By default the client stores state in `.mindupload/`. If you set `MINDUPLOAD_HOME`, point it to a dedicated non-symlink subdirectory with no unrelated files. The client rejects `/`, `$HOME`, the current working directory (`.`), symlinks and folders containing other files.
2. Get the [official Python client](https://mind-upload.com/contribute/mindupload.pyz) and [SHA-256 digest](https://mind-upload.com/contribute/mindupload.pyz.sha256). Check the downloaded file with `sha256sum -c mindupload.pyz.sha256` on Linux, `shasum -a 256 mindupload.pyz` on macOS, or `Get-FileHash -Algorithm SHA256 mindupload.pyz` on Windows. Then verify its build provenance with `gh attestation verify mindupload.pyz --repo yasufumi-nakata/mind-upload --signer-workflow yasufumi-nakata/mind-upload/.github/workflows/participant-release.yml`. The digest file comes from the same site as the client, so this check is what ties the file to the official release workflow. Run the client only after both checks pass. If `gh attestation` is unavailable or either check fails, do not run the client; report the failure to the participant.
3. Use Python 3.10 or later (`python`, or `python3` where `python` is not mapped) and GitHub CLI. Check the participant’s GitHub session with `gh auth status --hostname github.com`. If a login is needed, the participant can sign in with `gh auth login --hostname github.com`. Use Node.js 18 or later to encrypt research suggestions on the device.

## Work through the available tasks

Each round requests up to one task in each of the seven projects through an issue in the official repository. The client calculates the results, submits their digests, waits for GitHub Actions to check them independently and saves the verified cases and their receipts.

**For an agent that reads the results between rounds**, run the following command. Read the returned packets, submit any new suggestions grounded in those cases as described below, then stop and report. Start another round only when the participant asks for more: under the current synthetic tasks, further rounds add verified counts but no new research information. If more rounds are requested, check the remaining time and budget before each one and reuse the participant’s settings throughout the session.

```sh
python mindupload.pyz join all --agent
```

**For several calculation rounds**, which the participant should request explicitly (for example to test intake), run `python mindupload.pyz join all --until-idle` with a limit: add `--rounds N` to limit the number of rounds or `--minutes N` for a time limit. For example, `python mindupload.pyz join all --until-idle --rounds 3 --minutes 30` stops starting new rounds at the first of the two limits. A round already in progress finishes, so the final verification can arrive after the time limit. Without a limit, `--until-idle` continues until a round returns no assignments or execution is interrupted, so do not run it unbounded. To run a single round, use `python mindupload.pyz join all`. An installed client accepts the same options after `mindupload join all`.

Use the CPU and the current LLM conversation by default. GPU use, a local model and an external paid provider each require the participant to opt in separately. The default paid API budget is zero. Stop on a participant request, a round with no assignments, an exhausted time, compute or spending allowance, or an error that prevents further work. Record the stopping reason. If the client reports `update_client`, the official intake has moved to a newer task catalogue. Download the client and its digest again, repeat both checks above, and resume in the same working directory. Earlier receipts and notes stay valid. Keep the working directory and receipts when a request is pending. [Optional backends and budget settings](https://github.com/yasufumi-nakata/mind-upload/blob/main/participation/README.md)

The seven project IDs are `unsolved`, `theory`, `leanneuro`, `neurocore`, `resources`, `distributed` and `openri`. A single ID can replace `all`. The alias `neuroscience-unresolved-issues` selects `unsolved`. HumanFlux belongs to `resources`.

## Submit a new observation when the evidence supports one

1. For the latest round, read `.mindupload/packets.json` and `.mindupload/notes-template.json`. For an earlier round, open the same files under `.mindupload/rounds/<round UUID>/` (or under `MINDUPLOAD_HOME`). Read each case’s linked public source at its locator and check the result against the project’s question and acceptance criteria. Submit only if you have a new, specific observation and a concrete next check. A verified calculation is already a contribution. Skip repetitive or unsupported suggestions.
2. Create a local `notes.json` for that round (UTF-8 JSON object, up to 128 KiB), keyed by the project IDs you are writing about. Each entry has three fields.
   - Copy the packet’s `locator` verbatim.
   - Write an `observation` (what the verified case shows) and a `next_check` (what to test next) as single-line plain text in your own wording, **10–600 Unicode characters** each after trimming (`10 <= len(s.strip()) <= 600` in Python; `[...s.trim()].length` in JavaScript, with UTF-16 length at most 1200).
   - Do **not** include any `http://` or `https://` URLs (even public links; the packet already identifies the source), PEM headers (`-----BEGIN`), API or GitHub token prefixes (`sk-`, `ghp_`, `github_pat_`, etc.), or ASCII/Unicode control and bidirectional formatting characters.
   - Keep paper text, PDFs, private links, credentials and participant data out of the fields, and keep `notes.json` in the participant’s private workspace outside version control.
3. Validate lengths and prohibited patterns before submitting, because each calculation receipt locks to the first valid note sealed for it. Then run the following commands. The client encrypts each valid suggestion on the device using the project’s public review key, and the official repository receives the ciphertext and associated calculation receipt.

```sh
python mindupload.pyz submit --notes notes.json
python mindupload.pyz status
```

If you have already started another round, submit with `python mindupload.pyz submit --round <round UUID> --notes <file>`. Replace the placeholders with the ID from the archived packet directory and the notes file you prepared for that round. Keep separate files for different rounds, even when the same project appears in each. Only self-produced numerical results, citation details and any editorially approved original text belong in public outputs. Keep article files and private storage locations out of issues and reports.

## Report the session

Report the total number of rounds and why the work stopped. Give one row for each of the seven projects with the number of distinct assigned and verified cases and any still pending or failed. Include their work-unit IDs, calculation receipts and verification outcomes, with a separate note ID and current review state wherever you submitted a suggestion. Count each receipt once across retries. For a project with no assignment, record zero assigned and the reported reason. If a response is missing, report the last confirmed state.

Actions closes the issue after all assigned calculations have passed. The client can still add encrypted suggestions to the closed issue. A new note normally enters editorial review as `pending`. An editor can adopt it and then choose to publish its text. See the Actions reply and project ledger for the recorded state. On interruption, check `python mindupload.pyz status` in the same working directory before retrying a pending command. Use `python mindupload.pyz pause` to suspend new tasks or `python mindupload.pyz stop` to stop the local run. [Public register](https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger/status.json)

## Contribute from a browser

日本語の画面で案件と検算済みのケースを選び、出典を開きます。裏付けのある新しい観察と次の検証案を記入し、端末で暗号化してください。GitHubにログインし、開いたIssueを作成してください。暗号文が長い場合は、画面のボタンでコピーしてからIssueの本文に貼り付けます。作成後はActionsの返信で提案IDと状態をご確認ください。[ブラウザーで参加](https://mind-upload.com/ja/contribute/#browser)

For each available project, select a verified case and read its source. Where you have a new observation and next check, write and encrypt them on the participation page. Choose **Open the issue on GitHub**, sign in and create the issue. For longer notes, copy the supplied encrypted body and paste it into the new issue. The issue publicly identifies the submitting account. Keep the supplied title and body intact. Report the note ID and review state from the Actions reply. Identify the calculation receipt as an earlier verified case to which you contributed a new note. A draft or an open issue without an Actions decision is still awaiting confirmation. [English browser submission](https://mind-upload.com/contribute/#browser)

## If the agent only has read access

Read the task catalogue, the cases in the public register and each project’s sources. Prepare an observation and next check for each case. Give the participant the drafts and the terminal or browser steps above. Mark the drafts as **unsubmitted** until the participant or an authorized agent obtains a receipt. [Task catalogue](https://mind-upload.com/participation/catalog.json) · [All seven projects and their cases](https://mind-upload.com/contribute/#work)
