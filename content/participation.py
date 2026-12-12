"""Public, bilingual participation instructions built from the versioned task catalogue."""
from html import escape
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((_ROOT / 'participation/catalog.json').read_text(encoding='utf-8'))
CARDS = {card['id']: card for card in CATALOG['projects'] if not card.get('retired')}
REPOSITORY = 'https://github.com/yasufumi-nakata/mind-upload'
LEDGER = 'https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/participation-ledger'
STATUS_URL = LEDGER + '/status.json'
CHALLENGES = json.loads((_ROOT / 'participation/challenges.json').read_text(encoding='utf-8'))['challenges']
CHALLENGES_URL = LEDGER + '/challenges.json'
PROMPTS = {
    'ja': 'https://mind-upload.com/contribute/start.md に従い、公開中の7案件の課題を1巡計算してください。サイトの記述や研究課題を変える根拠があるときだけ提案を添え、案件別に件数・受付番号・検算結果を報告してください。',
    'en': 'Read https://mind-upload.com/contribute/start.md and run one round of the available tasks across all seven projects. Add a note only when the evidence would change a statement on the site or a research task, then report the counts, receipts and verification results for each project.',
}


def participation_intro(lang):
    """Three ways to take part, each with its own next action; the agent instruction stays the primary one."""
    ja = lang == 'ja'
    label = 'この一文をLLMに渡してください' if ja else 'Give this instruction to your AI agent'
    copy = '指示をコピー' if ja else 'Copy instruction'
    guide = 'エージェント用ガイド' if ja else 'Agent guide'
    local = '自分で実行する' if ja else 'Run it yourself'
    status = '案件と受付状況' if ja else 'Tasks and availability'
    browser = 'ブラウザーで提案を送る' if ja else 'Submit a note in the browser'
    effect = '参加の効果' if ja else 'What participation achieves'
    challenges = '分解して解く課題' if ja else 'Open challenges'
    if ja:
        modes = (
            ('方法 01 · LLMに任せる（指示は1文）', 'LLMが課題を1巡計算します',
             '下の1文を手元のLLMに渡すと、公開中の課題を1巡計算し、案件別に検算結果を報告します。'),
            ('方法 02 · ブラウザーで試す（環境構築は不要）', '課題を解く／提案を送る',
             'このページで、状態を分けるマスクを手元で確かめられます。検算済みのケースには、暗号化した提案を送れます。'),
            ('方法 03 · 手元のPythonクライアントと公開台帳', '自分の計算機で実行する',
             'mindupload.pyzをご自身の端末で実行できます。案件ごとの受付状況は公開台帳から確認できます。'),
        )
    else:
        modes = (
            ('Option 01 · Delegate to your AI agent (one instruction)', 'Your agent runs one round of tasks',
             'Give your AI agent the instruction below. It runs one round of the available tasks and reports the verification results for each project.'),
            ('Option 02 · Try it in the browser (no install)', 'Solve a challenge or submit a note',
             'Check on this page which states a mask separates. On a verified case, you can submit an encrypted note.'),
            ('Option 03 · Python client and public register', 'Run it on your own computer',
             'Run mindupload.pyz on your device. The public register shows availability for each project.'),
        )
    prompt = (
        f'<div class="join-prompt"><h2>{label}</h2>'
        f'<p id="agent-instruction" tabindex="-1">{escape(PROMPTS[lang])}</p>'
        f'<div class="join-actions"><button type="button" data-copy-instruction hidden>{copy}</button>'
        f'<a href="/contribute/start.md">{guide}</a></div><span class="join-feedback" role="status" data-copy-feedback></span></div>'
    )
    actions = (
        prompt,
        f'<div class="join-actions"><a class="button button-secondary" href="#challenges">{challenges} ↓</a>'
        f'<a href="#browser">{browser} ↓</a></div>',
        f'<div class="join-actions"><a class="button button-secondary" href="#client">{local} ↓</a>'
        f'<a href="#work">{status} ↓</a><a href="#effect">{effect} ↓</a></div>',
    )
    cards = ''.join(
        f'<article class="join-mode{" join-mode-primary" if i == 0 else ""}"><span class="join-mode-step">{step}</span>'
        f'<h2>{title}</h2><p>{text}</p>{action}</article>'
        for i, ((step, title, text), action) in enumerate(zip(modes, actions)))
    return f'<div class="join-modes" data-no-terms="true">{cards}</div>'


def client_instructions(lang):
    if lang == 'ja':
        return (
            '<ol class="join-steps"><li><a href="/contribute/mindupload.pyz" download>参加クライアントをダウンロード</a>し、'
            '<a href="/contribute/mindupload.pyz.sha256">SHA-256</a>を照合します。Python 3.10以降とGitHub CLIを使います。'
            '初回は <code>gh auth login --hostname github.com</code> で、ご自身のGitHubアカウントにログインしてください。</li>'
            '<li><code>python mindupload.pyz join all</code> で、7案件から受付中の課題を1件ずつ受け取り、1巡を計算します。'
            '各ケースの計算結果をGitHub Actionsが検算し、受付番号を発行します。'
            'クライアントをインストール済みなら <code>mindupload join all</code> でも実行できます。</li>'
            '<li>現在の課題は合成データの練習です。巡回を重ねても、新しい研究結果は増えません。'
            '複数巡は、受付の動作確認などで必要なときだけ、<code>--rounds N</code> や <code>--minutes N</code> で上限を付けて実行してください。'
            'たとえば <code>join all --until-idle --rounds 3 --minutes 30</code> は、3巡または30分の早い方で次の割当を止めます。</li>'
            '<li>LLMは <code>join all --agent</code> で1巡し、公開出典と検算結果を読みます。'
            'サイトの記述や研究課題を変える根拠があるケースだけ、提案を書きます。'
            '提案はNode.js 18以降を使い、<code>python mindupload.pyz submit --notes notes.json</code> で暗号化して提出します。'
            '次の巡回へは、参加者が求めた場合だけ進みます。'
            '複数巡を先に計算した場合は、提出時に <code>--round</code> で対象の巡回IDを指定します。'
            '<a href="/contribute/start.md">巡回ごとの提出と結果報告の手順</a></li></ol>'
            '<p>標準の計算資源はCPUです。GPUと外部の有料APIは参加者が個別に有効化します。'
            '対応する設定は <code>python mindupload.pyz join --help</code> で確認できます。'
            '提案には指定された公開資料の参照箇所と、参加者自身の観察・検証案を記入します。'
            f'<a href="{REPOSITORY}/blob/main/participation/README.md">GPU・LLM接続と予算設定</a></p>'
            '<p>受付番号は <code>python mindupload.pyz status</code> で確認できます。'
            '次の取得を休止するには <code>pause</code>、実行の停止には <code>stop</code> を指定します。</p>'
        )
    return (
        '<ol class="join-steps"><li><a href="/contribute/mindupload.pyz" download>Download the client</a> '
        'and check its <a href="/contribute/mindupload.pyz.sha256">SHA-256 checksum</a>. Use Python 3.10 or later and GitHub CLI. '
        'On first use, sign in to your own GitHub account with <code>gh auth login --hostname github.com</code>.</li>'
        '<li>Run <code>python mindupload.pyz join all</code>, or <code>mindupload join all</code> with an installed client. '
        'One round requests one available task per project across all seven. '
        'GitHub Actions checks the results and issues a receipt for each verified case.</li>'
        '<li>The current tasks are exercises on synthetic data, so further rounds add no new research results. '
        'Run several rounds only when needed, for example to test intake, and set a limit with <code>--rounds N</code> or <code>--minutes N</code>. '
        'For example, <code>join all --until-idle --rounds 3 --minutes 30</code> stops requesting tasks after three rounds or '
        '30 minutes, whichever comes first. A round already in progress finishes.</li>'
        '<li>An agent can run <code>join all --agent</code> for one round and read the checked results and their public sources. '
        'Write a note only where the evidence would change a statement on the site or a research task. '
        'Use Node.js 18 or later and <code>python mindupload.pyz submit --notes notes.json</code> to encrypt and submit it. '
        'Start another round only when the participant asks. '
        'After computing several rounds together, use <code>--round</code> when submitting to select the intended round ID. '
        '<a href="/contribute/start.md">See how to submit by round and report results</a>.</li></ol>'
        '<p>Computation uses the CPU by default. GPU use and paid API calls require separate participant settings. '
        'See the available options with <code>python mindupload.pyz join --help</code>. '
        'For a note, identify the specified public source passage and write your own observation and proposed check. '
        f'<a href="{REPOSITORY}/blob/main/participation/README.md">GPU, provider and budget settings</a>.</p>'
        '<p>View receipts with <code>python mindupload.pyz status</code>. Use <code>pause</code> to suspend new tasks '
        'or <code>stop</code> to request that work stop.</p>'
    )


def project_entry(project_id, lang):
    ja = lang == 'ja'
    card = CARDS[project_id]
    prefix = '/ja/' if ja else '/'
    link = '参加方法と受付状況' if ja else 'How to join and check availability'
    open_tasks = ''.join(
        f'<p>{"分解して解く課題：" if ja else "Challenge: "}'
        f'<a href="{prefix}contribute/#challenge-{escape(c["id"])}">{escape(c["title_" + lang])}</a></p>'
        for c in CHALLENGES if c['project'] == project_id)
    return (
        f'<p>{escape(card["work_" + lang])}</p>'
        f'<p><code>python mindupload.pyz join {escape(project_id)}</code></p>'
        f'<p><a href="{prefix}contribute/#work-{escape(project_id)}">{link}</a></p>' + open_tasks
    )


def challenge_board(lang):
    """Open challenges: participants submit a step, the official intake verifies it, the rest stays open."""
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    cards = []
    for c in CHALLENGES:
        source = c['source']
        project = c['project']
        name = CARDS[project]['name_' + lang]
        revision = source.get('revision')
        if revision:
            register = f'https://raw.githubusercontent.com/yasufumi-nakata/mind-upload/{revision}/cases/{project}.json'
        else:
            register = f'{LEDGER}/cases/{source["version"]}/{project}.json'
        states = ', '.join(map(str, c['states']))
        label = '登録時の状態番号' if ja else 'State codes at registration'
        case_label = '検算済みのケース' if ja else 'Verified case'
        cards.append(
            f'<article class="join-task" id="challenge-{escape(c["id"])}"><h3>{escape(c["title_" + lang])}</h3>'
            f'<p>{escape(c["question_" + lang])}</p><p>{label} ({states})</p>'
            f'<p data-source-for="{escape(c["id"])}"><a href="{register}">{case_label} {escape(source["work_unit_id"])}</a>'
            f' · <a href="{prefix}projects/{project}/">{escape(name)}</a></p></article>')
    definitions = json.dumps({'challenges': CHALLENGES}, ensure_ascii=False).replace('<', '\\u003c')
    if ja:
        intro = (
            '<p>分解して解く課題では、参加者が自分のAIで解き方を作り、公式リポジトリのGitHub Actionsが検証します。'
            '受理された解き方は、提出したGitHubアカウント名とともに公開台帳に記録されます。</p>'
            '<p>観測を1つ加えて分けた状態の集まりは、それぞれが次の小さな課題になります。'
            '小さな課題がすべて解けると、元の課題も解けたことになります。'
            '検算器が答えを知っている計算とは異なり、提出された解き方そのものが新しい情報です。</p>'
            '<details class="method-details"><summary>観測値（偶奇）の計算方法と、クライアントで提出する手順</summary>'
            '<p>観測の値は、状態とマスクに共通する1のビットの数の偶奇です。'
            'たとえば状態5（2進数で101）とマスク4（100）の観測値は1です。</p>'
            '<ol class="join-steps"><li><code>python mindupload.pyz challenge list --open</code> で、受付中の課題と、まだ区別できない状態の集まり（クラス）を確かめます。</li>'
            '<li><code>python mindupload.pyz challenge check &lt;課題ID&gt; &lt;クラス&gt; &lt;マスク&gt;</code> で、分けられる組を手元で確かめます。</li>'
            '<li><code>python mindupload.pyz challenge submit &lt;課題ID&gt; &lt;クラス&gt; &lt;マスク&gt;</code> で提出します。'
            'GitHub Actionsが全状態を列挙して検証し、残った集まりを次の課題として公開します。</li></ol></details>'
        )
        status = '最新の進み具合は、公開台帳から読み込みます。'
        link = '課題の公開台帳（JSON）'
    else:
        intro = (
            '<p>In an open challenge, participants build a step with their own AI agent, and GitHub Actions in the official repository verifies it. '
            'An accepted step is recorded in the public register with the GitHub account that submitted it.</p>'
            '<p>Each group of states split by a new observation becomes a smaller challenge. '
            'When every smaller challenge is solved, the original challenge is solved too. '
            'Unlike calculations whose answers the verifier already knows, a submitted step is new information.</p>'
            '<details class="method-details"><summary>How an observation is computed, and how to submit with the client</summary>'
            '<p>An observation reads the parity of the 1 bits shared by the state and the mask. '
            'For example, state 5 (binary 101) and mask 4 (100) give 1.</p>'
            '<ol class="join-steps"><li>Run <code>python mindupload.pyz challenge list --open</code> to see open challenges and groups of states not yet distinguished (classes).</li>'
            '<li>Run <code>python mindupload.pyz challenge check &lt;challenge&gt; &lt;class&gt; &lt;mask&gt;</code> to see which pairs a mask separates.</li>'
            '<li>Submit with <code>python mindupload.pyz challenge submit &lt;challenge&gt; &lt;class&gt; &lt;mask&gt;</code>. '
            'GitHub Actions enumerates the states to verify it and publishes the remaining groups as the next challenges.</li></ol></details>'
        )
        status = 'The latest progress is read from the public register.'
        link = 'Challenge register (JSON)'
    return (
        intro + f'<div class="join-challenges" data-challenge-board data-board-url="{CHALLENGES_URL}">'
        f'<script type="application/json" data-challenge-definitions>{definitions}</script>'
        f'<p data-board-status role="status">{status}</p><div class="join-task-grid" data-board-list>{"".join(cards)}</div></div>'
        f'<p><a href="{CHALLENGES_URL}">{link}</a></p>'
    )


def browser_notes(lang):
    ja = lang == 'ja'
    select_project = 'プロジェクトを選択' if ja else 'Choose a project'
    select_case = '検算済みのケース' if ja else 'Verified case'
    choice = '選択してください' if ja else 'Select a project'
    options = [f'<option value="">{choice}</option>']
    for card in CARDS.values():
        slug = card['id']
        attrs = {
            'value': slug,
            'data-cases': f'{LEDGER}/cases/{slug}.json',
            'data-source': card['source'].replace('https://mind-upload.com/projects/', 'https://mind-upload.com/ja/projects/', 1) if ja else card['source'],
            'data-locator': card['locator'],
            'data-question': card['prompt_' + lang],
            'data-criteria': card['acceptance_' + lang],
        }
        encoded = ' '.join(f'{key}="{escape(value, quote=True)}"' for key, value in attrs.items())
        options.append(f'<option {encoded}>{escape(card["name_" + lang])}</option>')
    introduction = (
        '検算済みのケースと出典を選び、ご自身の観察と次の検証を各10〜600字で記入してください。'
        'このページで短文を暗号化してから、公式リポジトリのGitHub Issueに提出します。'
        '公開されるIssueにはGitHubのユーザー名と暗号文が載ります。論文本文や非公開資料のURLは入力しないでください。'
        '提案の文章は編集者が確認し、採用後に公開を決めます。'
        if ja else 'Choose a verified case and its public source. Write an observation and a proposed next check in your own words, 10–600 characters each. '
        'This page encrypts your note before you submit it to the official repository through a GitHub Issue. '
        'Your GitHub username and the encrypted packet are public. Keep article text and private links out of the note. '
        'Editors review the note and decide whether to publish its text after adoption.'
    )
    source = '根拠となる公開資料' if ja else 'Public source for this case'
    result = '計算条件・検算結果を見る' if ja else 'View the checked calculation'
    observation = 'ケースから読み取れること' if ja else 'Your observation'
    next_check = '次に行う検証' if ja else 'Proposed next check'
    prepare = '提案を暗号化する' if ja else 'Encrypt the note'
    new_issue = 'GitHubで提出画面を開く' if ja else 'Open the issue on GitHub'
    body_label = 'Issueに貼り付ける暗号文' if ja else 'Encrypted issue body'
    copy = '暗号文をコピー' if ja else 'Copy encrypted body'
    nojs = 'ブラウザーで暗号化するにはJavaScriptとWeb Cryptoが必要です。上のクライアントでも提出できます。' if ja else 'Browser encryption requires JavaScript and Web Crypto. You can also submit with the client above.'
    return (
        f'<p>{introduction}</p><noscript><p>{nojs}</p></noscript>'
        f'<div class="join-note" data-note-editor data-plan="{escape(CATALOG["version"], quote=True)}" hidden>'
        f'<label for="note-project">{select_project}</label><select id="note-project">{"".join(options)}</select>'
        '<p id="case-status" role="status"></p><div id="note-cases" hidden>'
        f'<label for="note-case">{select_case}</label><select id="note-case"></select>'
        f'<details><summary>{result}</summary><pre id="note-result"></pre></details>'
        f'<p><a id="note-source" target="_blank" rel="noopener noreferrer">{source}</a></p>'
        '<p id="note-question"></p><p id="note-criteria"></p>'
        f'<label for="note-observation">{observation}</label><textarea id="note-observation" rows="3" autocomplete="off" spellcheck="false"></textarea>'
        f'<label for="note-check">{next_check}</label><textarea id="note-check" rows="3" autocomplete="off" spellcheck="false"></textarea>'
        f'<p><button type="button" id="encrypt-note">{prepare}</button></p></div>'
        '<p id="note-status" role="status"></p><div id="note-draft" hidden>'
        f'<label for="note-body">{body_label}</label><textarea id="note-body" readonly rows="3"></textarea>'
        f'<div class="join-actions"><button type="button" id="copy-note">{copy}</button>'
        f'<a id="note-issue" rel="noopener noreferrer" target="_blank">{new_issue}</a></div></div></div>'
        f'<p id="note-fallback" hidden>{nojs}</p>'
    )


def live_work(lang):
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    explain = (
        '公式リポジトリのGitHub Actionsが、提出された計算を別の実装で検算します。計算が一致した仕事を「検算済み」に数えます。'
        '出典の読み方や次の実験についての提案は、編集者が個別に確認します。'
        if ja else 'GitHub Actions in the official repository repeats each submitted calculation in a separate implementation. Matching results count as verified. '
        'Editors review suggestions about sources and future experiments separately.'
    )
    labels = {
        'open': '受付可能' if ja else 'Available',
        'leased': '実行中' if ja else 'Assigned',
        'accepted': '検算済み' if ja else 'Verified',
        'review_pending': '提案の確認待ち' if ja else 'Notes awaiting review',
        'review_adopted': '採用提案（公開分を含む）' if ja else 'Notes adopted, incl. public',
        'published': '公開提案' if ja else 'Notes published',
    }
    panel = []
    for card in CARDS.values():
        slug = card['id']
        project_path = f'{prefix}projects/{slug}/'
        source = card['source']
        for canonical in (f'https://mind-upload.com/projects/{slug}/', f'https://mind-upload.com/ja/projects/{slug}/'):
            if source.startswith(canonical):
                source = project_path + source[len(canonical):]
                break
        counts = ''.join(
            f'<div><dt>{label}</dt><dd data-count="{key}"></dd></div>' for key, label in labels.items()
        )
        check = 'LLMに任せる問いと確認事項' if ja else 'Research question for the agent'
        source_label = '課題の根拠を読む' if ja else 'Read the project evidence'
        results = '計算結果' if ja else 'Checked results'
        published = '公開済みの提案' if ja else 'Published notes'
        unavailable = '最新件数は未取得です。' if ja else 'Live counts have not been loaded.'
        panel.append(
            f'<article class="join-task" id="work-{escape(slug)}" data-work-project="{escape(slug)}">'
            f'<h3><a href="{project_path}">{escape(card["name_" + lang])}</a></h3>'
            f'<p>{escape(card["work_" + lang])}</p>'
            f'<p class="join-unknown" data-work-unknown>{unavailable}</p>'
            f'<dl class="join-counts" data-work-counts hidden>{counts}</dl>'
            f'<details><summary>{check}</summary><p>{escape(card["prompt_" + lang])}</p>'
            f'<p>{escape(card["acceptance_" + lang])}</p></details>'
            f'<div class="join-artifacts"><a href="{escape(source, quote=True)}">{source_label}</a>'
            f'<a href="{LEDGER}/cases/{slug}.json">{results}</a>'
            f'<a href="{LEDGER}/published/{slug}.json">{published}</a></div></article>'
        )
    default = '最新件数は公開台帳で確認できます。' if ja else 'Live counts are available from the public register.'
    refresh = '件数を更新' if ja else 'Refresh counts'
    link = '公開台帳（JSON）' if ja else 'Public register (JSON)'
    return (
        f'<p>{explain}</p><div class="join-status-toolbar"><p id="join-status" role="status">{default}</p>'
        f'<button type="button" data-refresh-status hidden>{refresh}</button><a href="{STATUS_URL}">{link}</a></div>'
        f'<div class="join-task-grid" data-status-url="{STATUS_URL}" data-plan-version="{escape(CATALOG["version"], quote=True)}">{"".join(panel)}</div>'
    )
