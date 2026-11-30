"""Public, bilingual participation instructions built from the versioned task catalogue."""
from html import escape
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((_ROOT / 'participation/catalog.json').read_text(encoding='utf-8'))
CARDS = {card['id']: card for card in CATALOG['projects']}
SERVICE = 'https://mind-upload-work.yasufumi-nakata.chatgpt.site'
STATUS_URL = SERVICE + '/v1/status'
PROMPTS = {
    'ja': 'https://mind-upload.com/contribute/start.md を読み、8件すべてに1件ずつ貢献して、受付番号と検証結果を報告してください。',
    'en': 'Read https://mind-upload.com/contribute/start.md, contribute one work unit to each of the eight projects, and report the receipt and verification result for each.',
}


def participation_intro(lang):
    ja = lang == 'ja'
    label = 'この一文をLLMに渡してください' if ja else 'Give this instruction to your AI agent'
    copy = '指示をコピー' if ja else 'Copy instruction'
    guide = 'エージェント用ガイド' if ja else 'Agent guide'
    local = '自分で実行する' if ja else 'Run it yourself'
    status = '案件と受付状況' if ja else 'Tasks and availability'
    browser = 'ブラウザーで提案を送る' if ja else 'Submit a note in the browser'
    form_url = SERVICE + '/participate' + ('' if ja else '?lang=en')
    return (
        f'<div class="join-prompt"><h2>{label}</h2>'
        f'<p id="agent-instruction" tabindex="-1">{escape(PROMPTS[lang])}</p>'
        f'<div class="join-actions"><button type="button" data-copy-instruction hidden>{copy}</button>'
        f'<a href="/contribute/start.md">{guide}</a></div><span class="join-feedback" role="status" data-copy-feedback></span></div>'
        f'<nav class="join-shortcuts" aria-label="{status}"><a href="{form_url}">{browser}</a><a href="#client">{local}</a>'
        f'<a href="#work">{status}</a></nav>'
    )


def client_instructions(lang):
    if lang == 'ja':
        return (
            '<ol class="join-steps"><li><a href="/contribute/mindupload.pyz" download>参加クライアントをダウンロード</a>し、'
            '<a href="/contribute/mindupload.pyz.sha256">SHA-256</a>を照合します。Python 3.10以降で動きます。</li>'
            '<li>保存したフォルダーで <code>python mindupload.pyz join all</code> を実行してください。'
            'クライアントをインストール済みの場合は <code>mindupload join all</code> でも参加できます。'
            'この1回で、受付中のプロジェクトから1件ずつCPUの仕事を受け取ります。'
            '端末を登録し、計算して提出すると、検算結果と受付番号が返ります。</li>'
            '<li>LLMの提案も添える場合は、開始時に <code>join all --agent</code> を指定します。'
            '端末に保存された課題の出典と計算結果を読み、観察と次の検証を書いて、'
            '<code>python mindupload.pyz submit --notes notes.json</code> で提出します。'
            '<a href="/contribute/start.md">提出形式と手順を読む</a></li></ol>'
            '<p>初期設定は1巡のCPU実行です。GPUと外部の有料APIは参加者が個別に有効化します。'
            '対応する設定は <code>python mindupload.pyz join --help</code> で確認できます。'
            '提案には指定された公開資料の参照箇所と、参加者自身の観察・検証案を記入します。'
            '<a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/participation/README.md">GPU・LLM接続と予算設定</a></p>'
            '<p>受付番号は <code>python mindupload.pyz status</code> で確認できます。'
            '次の取得を休止するには <code>pause</code>、実行の停止には <code>stop</code> を指定します。</p>'
        )
    return (
        '<ol class="join-steps"><li><a href="/contribute/mindupload.pyz" download>Download the client</a> '
        'and check its <a href="/contribute/mindupload.pyz.sha256">SHA-256 checksum</a>. It requires Python 3.10 or later.</li>'
        '<li>In the download directory, run <code>python mindupload.pyz join all</code>, or use <code>mindupload join all</code> '
        'if the client is already installed. This registers the device, '
        'takes one available CPU task per project, computes it, and submits the result. Each checked submission has a receipt.</li>'
        '<li>To add an agent’s research suggestions, start with <code>join all --agent</code>. '
        'Read each saved packet and its public source. Write an observation and a next check, '
        'then run <code>python mindupload.pyz submit --notes notes.json</code>. '
        '<a href="/contribute/start.md">See the submission format and steps</a>.</li></ol>'
        '<p>The default is one CPU round. GPU use and paid API calls require separate participant settings. '
        'See the available options with <code>python mindupload.pyz join --help</code>. '
        'For a note, identify the specified public source passage and write your own observation and proposed check. '
        '<a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/participation/README.md">GPU, provider and budget settings</a>.</p>'
        '<p>View receipts with <code>python mindupload.pyz status</code>. Use <code>pause</code> to suspend new tasks '
        'or <code>stop</code> to request that work stop.</p>'
    )


def project_entry(project_id, lang):
    ja = lang == 'ja'
    card = CARDS[project_id]
    prefix = '/ja/' if ja else '/'
    link = '参加方法と受付状況' if ja else 'How to join and check availability'
    return (
        f'<p>{escape(card["work_" + lang])}</p>'
        f'<p><code>python mindupload.pyz join {escape(project_id)}</code></p>'
        f'<p><a href="{prefix}contribute/#work-{escape(project_id)}">{link}</a></p>'
    )


def live_work(lang):
    ja = lang == 'ja'
    prefix = '/ja/' if ja else '/'
    explain = (
        '受付では提出された計算を別の実装で検算します。計算が一致した仕事を「検算済み」に数えます。'
        '出典の読み方や次の実験についての提案は、編集者が個別に確認します。'
        if ja else 'The service repeats each submitted calculation in a separate implementation. Matching results count as verified. '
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
    for card in CATALOG['projects']:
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
            f'<a href="{SERVICE}/v1/results?project={slug}">{results}</a>'
            f'<a href="{SERVICE}/v1/published?project={slug}">{published}</a></div></article>'
        )
    default = '最新件数は公開台帳で確認できます。' if ja else 'Live counts are available from the public register.'
    refresh = '件数を更新' if ja else 'Refresh counts'
    link = '公開台帳（JSON）' if ja else 'Public register (JSON)'
    return (
        f'<p>{explain}</p><div class="join-status-toolbar"><p id="join-status" role="status">{default}</p>'
        f'<button type="button" data-refresh-status hidden>{refresh}</button><a href="{STATUS_URL}">{link}</a></div>'
        f'<div class="join-task-grid" data-status-url="{STATUS_URL}" data-plan-version="{escape(CATALOG["version"], quote=True)}">{"".join(panel)}</div>'
    )
