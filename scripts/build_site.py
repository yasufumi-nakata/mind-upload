#!/usr/bin/env python3
"""Build the dependency-free bilingual reference site from editorial sources."""
import hashlib
import html
import importlib.util
import json
import re
import runpy
from html.parser import HTMLParser
from pathlib import Path
from diagrams import render as render_diagram

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('site_content', ROOT / 'content/site_content.py')
content = importlib.util.module_from_spec(spec)
spec.loader.exec_module(content)
PAGES = content.PAGES
PATHS = runpy.run_path(str(ROOT / 'content/paths.py'))
page_url = PATHS['page_url']
page_file = PATHS['page_file']
REFS = json.loads((ROOT / 'content/references.json').read_text())
LITERATURE = runpy.run_path(str(ROOT / 'content/literature_index.py'))
reference_errors = LITERATURE['validate_references'](REFS)
if reference_errors:
    raise ValueError('\n'.join(reference_errors))
for source_id, source in REFS.items():
    if not source.get('citation_eligible') or source.get('reading_status') != 'fulltext_reviewed':
        raise ValueError(f'Unreviewed or unavailable source cannot be published: {source_id}')
EDITION = runpy.run_path(str(ROOT / 'content/edition.py'))
DATE = EDITION['DATE']
SITE_TITLE = EDITION['SITE_TITLE']
# Browsers may keep an asset for hours, so its URL changes whenever any browser asset changes,
# not only with the edition date. Modules imported by the participation page are included.
def asset_version():
    digest = hashlib.sha256()
    paths = [*ROOT.glob('assets/*.js'), *ROOT.glob('assets/*.css'), ROOT / 'assets/og-image.png', ROOT / 'assets/hero-field.svg',
             *ROOT.glob('participation/*.mjs'), *ROOT.glob('participation/*.json')]
    for path in sorted(paths):
        digest.update(path.relative_to(ROOT).as_posix().encode('utf-8') + b'\0' + path.read_bytes() + b'\0')
    return EDITION['ASSET_VERSION'] + '-' + digest.hexdigest()[:8]


ASSET_VERSION = asset_version()
TERMINOLOGY = runpy.run_path(str(ROOT / 'content/terms.py'))
TERMS = TERMINOLOGY['TERMS']
BASE = 'https://mind-upload.com'
H = html.escape
# Header navigation: the five-chapter guide, site sections, then one action.
NAV_GROUPS = [
    ('guide', '基礎から順に読む', 'Core 5-chapter guide', [
        ('science', '1. 科学', '1. Science'), ('progress', '2. 到達点', '2. Evidence'),
        ('validation', '3. 検証', '3. Validation'), ('future', '4. 戦略', '4. Strategy'),
        ('action', '5. 実験案', '5. Experiments')]),
    ('hubs', '資料・プロジェクト・ゲーム', 'Resources, projects & game', [
        ('history', '達成率・年表', 'Score & History'), ('experiments/index', '実験ノート', 'Research notes'),
        ('projects/index', 'プロジェクト', 'Projects'), ('projects/engram/play/index', 'ゲーム', 'Game'),
        ('resources', '文献', 'Library'), ('carboncopies', 'Carboncopies', 'Carboncopies')]),
    ('action', '研究に参加', 'Participate', [
        ('contribute/index', '参加する', 'Contribute')]),
]
NAV = [item for _, _, _, items in NAV_GROUPS for item in items]
NAV_KEYS = {k for k, _, _ in NAV}
NAV_CLASS = {'carboncopies': 'nav-drawer-only', 'experiments/index': 'nav-drawer-only', 'contribute/index': 'nav-cta'}

# The guided reading order shown as a stepper in each chapter hero and as a pager at its end.
CHAPTER_FLOW = [
    ('science', '第1章', 'Ch. 1', '何を測るか（科学的基礎）', 'What to measure'),
    ('progress', '第2章', 'Ch. 2', 'どこまで実証されたか（到達点）', 'Demonstrated evidence'),
    ('validation', '第3章', 'Ch. 3', 'どう検証するか（個体対応）', 'How to validate'),
    ('future', '第4章', 'Ch. 4', '2050年への戦略と試算', 'Strategy & scale'),
    ('action', '第5章', 'Ch. 5', '最初の比較実験を始める', 'First experiments'),
]
CHAPTER_KEYS = [k for k, *_ in CHAPTER_FLOW]

DIAGRAMS = {
 'pipeline': ('測定と再現を結ぶ研究工程', 'The measurement-to-emulation pipeline',
              ['保存・計測', '回路の再構成', '状態・規則の推定', '実行と身体', '独立した検証'],
              ['Measure', 'Reconstruct', 'Infer state & rules', 'Run & embody', 'Validate'],
              '不足する情報を、検証結果から計測へ戻します', 'Use failures to decide what to measure next'),
 'state': ('脳モデルと観測過程', 'Brain model and observation process',
           ['状態 x(t)：電位・適応', '特性 θ(t)：接続・伝達', '規則 F・G：応答・学習', '観測 Hφ → y：信号への写像'],
           ['State x(t)', 'Properties θ(t)', 'Rules F & G', 'Observation Hφ → y'],
           '観測 y_k = Hφ(x≤t_k) + η_k をモデルの状態と区別します', 'Distinguish observations y_k = Hφ(x≤t_k) + η_k from model states'),
 'inverse': ('同じ観測に合う、複数のモデル', 'Different models can fit the same observations',
             ['観測データ', '候補モデル A / B / C', '新しい刺激・介入', '候補を比較'],
             ['Observed data', 'Models A / B / C', 'New interventions', 'Compare models'],
             '予測の一致だけで、内部機構が一意に決まるとは限りません', 'Predictive agreement need not identify a unique mechanism'),
 'memory': ('記憶の再現を調べる実験', 'An experiment for retained memory',
            ['同じ個体で学習', '構造と活動を測定', 'モデルを復元', '独立した想起課題'],
            ['Individual learns', 'Measure the brain', 'Reconstruct model', 'Independent recall'],
            '保持・忘却・再学習と、未学習の対照条件を比べます', 'Compare retention, forgetting, relearning, and untrained controls'),
 'preservation': ('保存から機能の復元まで', 'From preservation to restored function',
                  ['微細構造が残る', '必要な状態が残る', '情報を読み出せる', '機能を検証する'],
                  ['Structure retained', 'State retained', 'Information read', 'Function tested'],
                  '各矢印は、それぞれ別の実証を必要とします', 'Every arrow requires its own evidence'),
 'scopes': ('接続図を比較する前に、対象の境界をそろえます', 'Compare boundaries before comparing connectomes',
            ['局所体積', '脳全体', '中枢神経系', '身体との閉ループ'],
            ['Local volume', 'Whole brain', 'Central nervous system', 'Body–environment loop'],
            '領域の広さと機能再現の完成度は、異なる軸です', 'Anatomical coverage and functional fidelity are different axes'),
 'fidelity': ('忠実度は、目的とテストによって定まります', 'Fidelity depends on the target and the tests',
              ['何を保持するか', '測定の精度・費用', 'モデルの詳細度', 'テストで比較'],
              ['Define the target', 'Measurement budget', 'Model detail', 'Compare with tests'],
              '細かいモデルであること自体が、正しさの保証にはなりません', 'A more detailed model is not automatically a more correct model'),
 'validation': ('独立した証拠を組み合わせます', 'Combine independent kinds of evidence',
                ['構造', 'ダイナミクス', '因果応答', '学習・記憶', '身体・環境'],
                ['Structure', 'Dynamics', 'Causal response', 'Learning & memory', 'Embodiment'],
                '学習に使用していない条件で、元の系と対応を調べます', 'Test correspondence to the original on held-out conditions'),
 'roadmap': ('実証を積み上げる技術ロードマップ', 'A roadmap built from demonstrable capabilities',
             ['計測誤差を知る', '再構成誤差を知る', '識別可能性を調べる', '機能を検証する'],
             ['Measure errors', 'Trace reconstruction', 'Test identifiability', 'Validate function'],
             '失敗から必要なデータを決め、工程を繰り返します', 'Use failure to choose the next data, then iterate'),
 'carboncopies': ('Carboncopiesの研究プログラムの関係', 'How the Carboncopies research programmes connect',
                  ['Roadmap：課題を整理', 'BrainGenix：実験基盤', 'Challenge：方法を比較'],
                  ['Roadmap: requirements', 'BrainGenix: platform', 'Challenge: comparison'],
                  '公式情報をもとにした模式図です。達成度を示す図ではありません', 'Schematic based on official sources; not a maturity rating'),
 'individual': ('元の個体に固有の情報を、対照と比べます', 'Test information specific to the original individual',
                ['A由来のモデル', '他個体・平均モデル', '各モデルの予測', 'Aの未使用データと比較'],
                ['Model derived from A', 'Other / average models', 'Predictions from each model', 'Compare with held-out data from A'],
                '評価する記憶の答えを、モデルの学習へ持ち込まない設計にします', 'Keep the answers to memory tests out of model fitting'),
}

THEME_META = ('<meta name="color-scheme" content="light dark"><meta name="theme-color" content="#0a1122" media="(prefers-color-scheme: light)">'
              '<meta name="theme-color" content="#050608" media="(prefers-color-scheme: dark)">')
# The site mark: four nodes and their connections, drawn in the header and footer (favicon.svg uses the same figure).
BRAND_MARK = ('<svg class="brand-mark" viewBox="0 0 26 26" width="26" height="26" aria-hidden="true" focusable="false">'
              '<path d="M13 5.5 6 19h14L13 5.5v8.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" opacity=".8"/>'
              '<g fill="currentColor"><circle cx="13" cy="5.5" r="2.6"/><circle cx="6" cy="19" r="2.6"/><circle cx="20" cy="19" r="2.6"/>'
              '<circle cx="13" cy="14" r="1.9"/></g></svg>')
# Runs before the stylesheets so a stored theme applies without a flash of the other palette.
THEME_INIT = ("<script>(function(){try{var t=localStorage.getItem('mu-theme');"
              "if(t==='dark'||t==='light')document.documentElement.dataset.theme=t;}catch(e){}})();</script>")


def diagram_svg(key, lang):
    (ROOT / f'assets/figures/{key}-{lang}.svg').write_text(render_diagram(key, lang, DIAGRAMS[key]))

def figure(key, lang):
    if key in DIAGRAMS:
        title = DIAGRAMS[key][0 if lang == 'ja' else 1]
        src = f'/assets/figures/{key}-{lang}.svg'
        credit = '本サイト作成の概念図。' if lang == 'ja' else 'Original schematic by this site. '
        if key == 'carboncopies': credit += ' [[CCRESEARCH]][[CCCHALLENGE]][[CCROADMAP]]'
        elif key in ('fidelity','validation'): credit += ' [[XKB4CG64]]'
        elif key == 'inverse': credit += ' [[274IXB72]]'
        wh = 'width="1000" height="300"'
    elif key == 'flywire':
        title = 'FlyWireによる成体ハエ脳の接続再構成' if lang == 'ja' else 'FlyWire reconstruction of an adult fly brain'
        src = '/assets/figures/flywire-2024-fig1.webp'
        credit = ('Dorkenwald et al. (2024), Figure 1。' if lang == 'ja' else 'Dorkenwald et al. (2024), Figure 1. ')
        credit += ' <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. '
        credit += ('内容の変更なし。表示サイズのみ調整。[[ADD196]]' if lang == 'ja' else 'Unmodified content, resized for display. [[ADD196]]')
        wh = 'width="1417" height="1018"'
    elif key == 'liconn':
        title = 'LICONN：拡大と光学撮像による哺乳類組織の接続再構成' if lang == 'ja' else 'LICONN: expansion and optical reconstruction of mammalian tissue'
        src = '/assets/figures/liconn-2025-fig1.webp'
        credit = ('Tavakoli et al. (2025), Figure 1。' if lang == 'ja' else 'Tavakoli et al. (2025), Figure 1. ')
        credit += ' <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. '
        credit += ('出版社配信のWebP版。内容の変更なし。[[ADD198]]' if lang == 'ja' else 'Publisher-served WebP version; content unmodified. [[ADD198]]')
        wh = 'width="1616" height="2351"'
    else: raise ValueError(key)
    enlarge = '図を大きく表示' if lang == 'ja' else 'Open full-size figure'
    return f'<figure class="research-figure"><a href="{src}" aria-label="{H(enlarge+": "+title)}"><img src="{src}" alt="{H(title)}" {wh} loading="lazy" decoding="async"></a><figcaption><strong>{H(title)}</strong><br>{credit} <a href="{src}">{enlarge}</a></figcaption></figure>'

def citation_record(ref, lang='en', include_accessed=True):
    authors = ref.get('author_display') or ref.get('authors') or []
    author = ', '.join(authors[:6]) + (', et al.' if len(authors) > 6 else '')
    venue = ref.get('venue','')
    vi = str(ref.get('volume') or '')
    if ref.get('issue'): vi += '(' + str(ref['issue']) + ')'
    if ref.get('pages'): vi += (':' if vi else '') + str(ref['pages'])
    date = ref.get('year') or 'n.d.'
    title = H(ref['title'])
    if ref.get('url'): title = f'<a class="ref-link" href="{H(ref["url"],quote=True)}">{title}</a>'
    if ref.get('type') == 'bookSection':
        editor = '; '.join(ref.get('editor_display', []))
        editor_text = f' In: {H(editor)}, ed. ' if editor else ' In: '
        txt = f'{H(author.rstrip("."))}. {title}.' + editor_text + f'<i>{H(venue)}</i>. {H(ref.get("publisher", ""))}; {H(str(date))}'
    else:
        txt = f'{H(author.rstrip("."))}. {title}. <i>{H(venue)}</i>. {H(str(date))}'
    if vi: txt += ';' + H(vi)
    txt = txt.rstrip('.') + '.'
    if ref.get('doi'): txt += f' <a href="https://doi.org/{H(ref["doi"],quote=True)}">doi:{H(ref["doi"])}</a>.'
    if include_accessed and ref.get('type') == 'webpage': txt += (' 確認日：' if lang=='ja' else ' Accessed: ') + H(ref.get('accessed') or DATE) + '.'
    if ref.get('note'): txt += ' <span class="small">'+H(ref['note'])+'</span>'
    return txt

def publication_type(r, lang):
    labels = {'peer_reviewed': ('査読論文', 'Peer-reviewed article'),
              'correction': ('訂正記事', 'Correction'),
              'commentary': ('論説', 'Commentary'),
              'peer_reviewed_conference': ('査読会議論文', 'Peer-reviewed conference paper'),
              'preprint': ('プレプリント', 'Preprint'),
              'technical_report': ('技術報告・総説', 'Technical report / review'),
              'book_chapter': ('書籍の章', 'Book chapter'),
              'official_web': ('公式ウェブ資料', 'Official web resource')}
    if r.get('publication_status') in labels:
        return labels[r['publication_status']][0 if lang == 'ja' else 1]
    if r.get('type') == 'webpage': return 'ウェブ資料' if lang=='ja' else 'Web resource'
    if any(t in (r.get('venue','')+' '+r.get('url','')+' '+r.get('doi','')).lower() for t in ('arxiv','10.1101','10.64898','biorxiv')):
        return 'プレプリント／公開原稿' if lang=='ja' else 'Preprint / public manuscript'
    if r.get('type') in ('book','bookSection'): return '書籍・章' if lang=='ja' else 'Book / chapter'
    return '論文・技術資料' if lang=='ja' else 'Article / technical resource'

def library(lang):
    candidates = list(REFS.values())
    cats = sorted(set(r.get('category','') for r in candidates))
    label = '題名・著者・DOIで検索' if lang=='ja' else 'Search title, authors, or DOI'
    all_label = 'すべての分野' if lang=='ja' else 'All categories'
    cat_label = '分野' if lang=='ja' else 'Category'
    cat_translation = {'シミュレーション・計算基盤':'Simulation and computing','構造・コネクトミクス':'Structure and connectomics','理論・逆問題':'Theory and inverse problems','計測・顕微鏡':'Measurement and microscopy','同定・検証':'Identification and validation','神経プロテーゼ・BCI':'Neuroprosthetics and BCI','記憶・可塑性':'Memory and plasticity','保存・読み出し':'Preservation and readout','保存・生体状態':'Preservation and biological state','同定・検証・逆問題':'Identification, validation and inverse problems','理論・基礎':'Theory and foundations','計測・画像再構成':'Measurement and image reconstruction','閉ループ・神経補綴':'Closed-loop systems and neuroprosthetics'}
    def category_label(category):
        if category == 'organizations':
            return '公式・歴史ウェブ資料' if lang == 'ja' else 'Official & historical web sources'
        return category if lang == 'ja' else cat_translation.get(category, category)
    options = ''.join(f'<option value="{H(c)}">{H(category_label(c))}</option>' for c in cats)
    rows=[]
    for r in sorted(candidates,key=lambda r:(str(r.get('year','')),r['title']),reverse=True):
        cat=r.get('category','')
        scope = r.get('review_scope',{}).get(lang,'')
        scope_html = f'<p class="small review-scope">{H(scope)}</p>' if scope else ''
        accessed = r.get('accessed', '')
        accessed_html = ('確認日：' if lang == 'ja' else 'Reviewed: ') + (f'<time datetime="{H(accessed, quote=True)}">{H(accessed)}</time>' if accessed else ('未記録' if lang == 'ja' else 'not recorded'))
        cat_text, pub_text = category_label(cat), publication_type(r, lang)
        tags = f'<span>{H(cat_text)}</span>' + (f'<span>{H(pub_text)}</span>' if pub_text != cat_text else '')
        search_text = ' '.join([r['title'], *r.get('authors', []), *r.get('author_display', []), *r.get('search_aliases', []), r.get('doi') or '']).lower()
        rows.append(f'<li class="library-record" data-reference-id="{H(r["id"],quote=True)}" data-category="{H(cat)}" data-search="{H(search_text,quote=True)}"><p class="record-tags">{tags}</p><p>{citation_record(r,lang,include_accessed=False)}</p><p class="small">{accessed_html}</p>{scope_html}</li>')
    coverage = '一覧・検索・BibTeX／JSONには、論文・報告・公式／歴史ウェブ資料の同じ全件を収録しています。検索や分野の指定で絞っても、ダウンロードは全件です。' if lang == 'ja' else 'The catalogue, search, BibTeX and JSON cover the same complete set of papers, reports, and official or historical web sources. Downloads retain every record when search or category filters are applied.'
    return f'<p class="small">{coverage}</p><div class="library-controls"><label>{label}<input id="library-search" type="search" placeholder="connectome, Koene, 10.1038…"></label><label>{cat_label}<select id="library-category"><option value="">{all_label}</option>{options}</select></label></div><p id="library-count" role="status" aria-live="polite">{len(candidates)} '+('件' if lang=='ja' else 'records')+f'</p><p><a href="/assets/references.bib" download>BibTeX</a> · <a href="/assets/references.json" download>JSON</a></p><ol class="library-list">'+''.join(rows)+'</ol><p id="library-empty" hidden>'+('該当する文献がありません。検索語か分野を変更してください。' if lang=='ja' else 'No matching records. Change the query or category.')+'</p>'

def calculator(lang):
    fields=[('volume', '撮像体積 V (mm³)', 'Imaged volume V (mm³)',1,0.001,2000000,'any'),
            ('voxel-x', 'ボクセル幅 d<sub>x</sub> (nm)', 'Voxel width d<sub>x</sub> (nm)',10,1,1000,'any'),
            ('voxel-y', 'ボクセル幅 d<sub>y</sub> (nm)', 'Voxel width d<sub>y</sub> (nm)',10,1,1000,'any'),
            ('voxel-z', 'ボクセル厚 d<sub>z</sub> (nm)', 'Voxel depth d<sub>z</sub> (nm)',10,1,1000,'any'),
            ('bytes-voxel', 'ボクセル当たり b (byte)', 'Bytes per voxel b',1,1,16,1),
            ('synapses', 'シナプス数 S', 'Synapse count S',50000000,1,1e16,1),
            ('bytes-synapse', 'シナプス当たり状態量 m (byte)', 'State bytes per synapse m',16,1,4096,1),
            ('frequency', '1シナプス当たりの更新頻度 f (Hz)', 'Update frequency per synapse f (Hz)',1000,1,1000000,1)]
    labels=''.join(f'<label for="calc-{k}"><span>{ja if lang=="ja" else en}</span><input id="calc-{k}" type="number" value="{value:g}" min="{lo:g}" max="{hi:g}" step="{step}" required></label>' for k,ja,en,value,lo,hi,step in fields)
    return '<div class="calculator" id="scale-calculator"><div class="calc-fields">'+labels+'</div><div id="calc-result" role="status" aria-live="polite"></div><p class="small"><code>V × 10<sup>18</sup> / (d<sub>x</sub> × d<sub>y</sub> × d<sub>z</sub>) × b</code> '+('byte（無圧縮画像）' if lang=='ja' else 'bytes (raw image)')+'<br><code>S × m</code> '+('byte（シナプス状態のみ）' if lang=='ja' else 'bytes (synapse states only)')+'<br><code>S × f</code> '+('回/秒（密な更新。FLOPSではありません）' if lang=='ja' else 'updates/s (dense update count, not FLOPS)')+'</p></div>'

def glossary(lang):
    """Render the shared bilingual terminology with stable link targets."""
    toolbar = (f'<div class="glossary-toolbar" data-no-terms="true"><label class="glossary-search-label" for="glossary-filter">'
               f'<span>{"用語を検索" if lang == "ja" else "Filter terms"}</span><input id="glossary-filter" type="search" '
               f'placeholder="{"例: コネクトーム, WBE, EM…" if lang == "ja" else "e.g. connectome, WBE, EM…"}"></label>'
               f'<span id="glossary-count" class="glossary-count" role="status" aria-live="polite">{len(TERMS)} {"語" if lang == "ja" else "terms"}</span>'
               f'<a class="glossary-skip" href="#state">{"↑ 本文の先頭（第1節）へ移動" if lang == "ja" else "↑ Back to Chapter Start"}</a></div>')
    parts = [toolbar, '<dl class="glossary" data-term-glossary="true">']
    for term in TERMS:
        label = term['label'][lang]
        if lang == 'ja' and label != term['label']['en']:
            label += ' / ' + term['label']['en']
        if term['abbreviations']:
            label += ' (' + ', '.join(term['abbreviations']) + ')'
        citations = ''.join('[[' + key + ']]' for key in term['refs'])
        parts.append(f'<div class="glossary-entry"><dt id="term-{term["id"]}">{H(label)}</dt><dd>{H(term["definition"][lang])}{citations}</dd></div>')
    return ''.join(parts) + '</dl>'


def _term_pattern(lang):
    """Prefer the longest phrase; Latin token boundaries protect names/IDs."""
    entries = []
    for term in TERMS:
        for alias in dict.fromkeys((*term['aliases'][lang], *term['abbreviations'])):
            expression = re.escape(alias)
            if alias not in term['abbreviations']:
                expression = '(?i:' + expression + ')'
            if re.match(r'[A-Za-z0-9]', alias):
                expression = r'(?<![A-Za-z0-9_])' + expression
            if re.search(r'[A-Za-z0-9]$', alias):
                expression += r'(?![A-Za-z0-9_])'
            entries.append((alias, expression, term))
    entries.sort(key=lambda entry: len(entry[0]), reverse=True)
    pattern = '|'.join(f'(?P<t{i}>{entry[1]})' for i, entry in enumerate(entries))
    return re.compile(pattern), {f't{i}': entry[2] for i, entry in enumerate(entries)}


TERM_PATTERNS = {lang: _term_pattern(lang) for lang in ('ja', 'en')}


class TermAnnotator(HTMLParser):
    """Link a page's first prose use without rewriting markup or source titles."""
    PROTECTED = {'a', 'abbr', 'script', 'style', 'code', 'pre', 'svg', 'math',
                 'title', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'summary',
                 'figure', 'thead', 'th', 'button', 'label', 'select', 'textarea'}
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self, lang, seen=None, source=''):
        super().__init__(convert_charrefs=False)
        self.lang = lang
        self.seen = seen if seen is not None else set()
        self.parts, self.stack = [], []
        self.source = source
        self.line_offsets = [0]
        for line in source.splitlines(keepends=True):
            self.line_offsets.append(self.line_offsets[-1] + len(line))

    @property
    def protected(self):
        return bool(self.stack and self.stack[-1][1])

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        blocked = (self.protected or tag in self.PROTECTED or
                   'data-no-terms' in a or 'data-term-glossary' in a or
                   a.get('id') in {'references', 'citation-rights'} or
                   bool({'library-record', 'refs'} & set(a.get('class', '').split())))
        self.parts.append(self.get_starttag_text())
        if tag not in self.VOID:
            self.stack.append((tag, blocked))

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append(f'</{tag}>')
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.protected:
            self.parts.append(data)
            return
        pattern, lookup = TERM_PATTERNS[self.lang]

        def annotate(match):
            term = lookup[match.lastgroup]
            if term['id'] in self.seen:
                return match[0]
            self.seen.add(term['id'])
            word = match[0]
            abbreviations = term['abbreviations']
            if abbreviations:
                line, column = self.getpos()
                tail = self.source[self.line_offsets[line - 1] + column + match.end():][:500]
                # Inline emphasis may separate a full name from its existing
                # parenthetical abbreviation. Do not add the abbreviation twice.
                tail = re.sub(r'</?(?:a|abbr|b|em|i|span|strong|sub|sup)(?:\s[^>]*)?>', '', tail)
                tail = html.unescape(tail)
                following = re.match(r'\s*[（(]([^）)]{1,160})[）)]', tail)
                explanation = following[1].casefold() if following else ''
                if word in abbreviations:
                    explained = any(alias.casefold() in explanation for alias in
                                    (*term['aliases'][self.lang], term['expansion'][self.lang]))
                    if not explained:
                        name = term['expansion'][self.lang]
                        word = f'{name}（{word}）' if self.lang == 'ja' else f'{name} ({word})'
                elif not (any(abbr.casefold() in explanation for abbr in abbreviations) or
                          re.match(r'\s*(?:' + '|'.join(map(re.escape, abbreviations)) + r')(?![A-Za-z0-9_])', tail)):
                    word += f'（{abbreviations[0]}）' if self.lang == 'ja' else f' ({abbreviations[0]})'
            prefix = '/ja/' if self.lang == 'ja' else '/'
            return (f'<a class="term-link" data-term="{term["id"]}" '
                    f'href="{prefix}science.html#term-{term["id"]}" '
                    f'title="{H(term["definition"][self.lang], quote=True)}">{H(word)}</a>')

        self.parts.append(pattern.sub(annotate, data))

    def handle_entityref(self, name):
        self.parts.append('&' + name + ';')

    def handle_charref(self, name):
        self.parts.append('&#' + name + ';')

    def handle_comment(self, data):
        self.parts.append('<!--' + data + '-->')

    def handle_decl(self, decl):
        self.parts.append('<!' + decl + '>')


def annotate_terms(body, lang, seen=None):
    parser = TermAnnotator(lang, seen, body)
    parser.feed(body)
    parser.close()
    return ''.join(parser.parts)


def expand_body(body,lang):
    body = body.replace('{{edition_date}}', H(EDITION['DATE_JA' if lang == 'ja' else 'DATE_EN']))
    body = body.replace('{{site_title}}', H(SITE_TITLE))
    renderers = {'library': library, 'calculator': calculator, 'glossary': glossary}
    return re.sub(r'\{\{([a-z_]+)\}\}', lambda m: renderers[m[1]](lang) if m[1] in renderers else figure(m[1],lang),body)

def nav_link(k, ja, en, key, lang, is_project, grouped):
    current = k == key or (is_project and key not in NAV_KEYS and k == 'projects/index')
    cls = NAV_CLASS.get(k) if grouped else None
    return (f'<a href="{page_url(k, lang)}"' + (f' class="{cls}"' if cls else '')
            + (' aria-current="page"' if current else '') + f'>{H(ja if lang == "ja" else en)}</a>')


def header_nav(key, lang, is_project):
    """Grouped header links; the drawer shows each group's title, the desktop bar a divider."""
    return ''.join(
        f'<div class="nav-group nav-group-{gid}"><span class="nav-group-title" data-no-terms="true">{H(ja if lang == "ja" else en)}</span>'
        + ''.join(nav_link(k, kja, ken, key, lang, is_project, True) for k, kja, ken in items) + '</div>'
        for gid, ja, en, items in NAV_GROUPS)


CHAPTER_STEP_JA = ['何を測るか', 'どこまで実証されたか', 'どう検証するか', '2050年への戦略', '最初の比較実験']


def chapter_stepper(key, lang):
    if key not in CHAPTER_KEYS:
        return ''
    links = ''.join(
        f'<a href="{page_url(k, lang)}"' + (' aria-current="step"' if k == key else '')
        + f'><span class="step-num">{i + 1}.</span> <span class="step-label">{H(CHAPTER_STEP_JA[i] if lang == "ja" else en)}</span></a>'
        for i, (k, _cja, _cen, _ja, en) in enumerate(CHAPTER_FLOW))
    label = 'ガイドの読書ステップ' if lang == 'ja' else 'Guide reading steps'
    return f'<nav class="chapter-stepper" aria-label="{label}" data-no-terms="true">{links}</nav>'


def chapter_pager(key, lang):
    if key not in CHAPTER_KEYS:
        return ''
    i = CHAPTER_KEYS.index(key)
    links = ''
    if i > 0:
        k, cja, cen, ja, en = CHAPTER_FLOW[i - 1]
        links += (f'<a class="pager-prev" href="{page_url(k, lang)}"><span class="pager-dir">{"← 前の章へ" if lang == "ja" else "← Previous chapter"}</span>'
                  f'<strong>{cja if lang == "ja" else cen} {H(ja if lang == "ja" else en)}</strong></a>')
    if i + 1 < len(CHAPTER_FLOW):
        k, cja, cen, ja, en = CHAPTER_FLOW[i + 1]
        links += (f'<a class="pager-next" href="{page_url(k, lang)}"><span class="pager-dir">{"次の章へ →" if lang == "ja" else "Next chapter →"}</span>'
                  f'<strong>{cja if lang == "ja" else cen} {H(ja if lang == "ja" else en)}</strong></a>')
    else:
        links += (f'<a class="pager-next" href="{page_url("contribute/index", lang)}"><span class="pager-dir">{"次のステップ →" if lang == "ja" else "Next step →"}</span>'
                  f'<strong>{"LLM・計算機で研究に参加する" if lang == "ja" else "Contribute with an agent or computer"}</strong></a>')
    label = '前後の章へ移動' if lang == 'ja' else 'Previous and next chapters'
    return f'<nav class="chapter-pager" aria-label="{label}" data-no-terms="true">{links}</nav>'


def page_takeaways(items, key, lang):
    if not items:
        return ''
    extra_jump = ''
    if key == 'science':
        extra_jump = f'<p class="takeaways-jump"><a href="#glossary">{"用語解説（" + str(len(TERMS)) + "語・検索付き）へ移動 ↓" if lang == "ja" else "Jump to Glossary (" + str(len(TERMS)) + " terms) ↓"}</a></p>'
    return (f'<aside class="page-takeaways" aria-label="{"このページの要点" if lang == "ja" else "Key takeaways"}" data-no-terms="true">'
            f'<h2 class="takeaways-title">{"このページの結論（まず押さえる3点）" if lang == "ja" else "Key takeaways at a glance"}</h2>'
            f'<ul>{"".join(f"<li>{item}</li>" for item in items)}</ul>{extra_jump}</aside>')


def build_page(key,p,lang):
    prefix='/ja/' if lang=='ja' else '/'
    path=page_url(key,lang)
    enpath=page_url(key,'en')
    japath=page_url(key,'ja')
    is_project=key.startswith('projects/')
    title=p['title'][lang];desc=p['lead'][lang]
    terms_seen = set()
    lead = annotate_terms(H(desc), lang, terms_seen)
    used=[]
    def cite(m):
        k=m[1]
        if k not in REFS: raise KeyError(f'Missing reference {k} in {key}')
        if k not in used: used.append(k)
        return f'<sup class="cite"><a href="#ref-{k}" aria-label="{H(REFS[k]["title"],quote=True)}">[{used.index(k)+1}]</a></sup>'
    takeaways = [re.sub(r'\[\[([A-Z0-9_]+)\]\]', cite, item) for item in (p.get('takeaways', {}).get(lang) or [])]
    sections=[]
    for section in p['sections']:
        body=re.sub(r'\[\[([A-Z0-9_]+)\]\]',cite,expand_body(section['body'][lang],lang))
        if section['id'] != 'citation-rights':
            body=annotate_terms(body,lang,terms_seen)
        sections.append(f'<section id="{section["id"]}"><h2>{H(section["title"][lang])}</h2>{body}</section>')
    refs=('<section id="references"><h2>'+('参考文献' if lang=='ja' else 'References')+'</h2><ol class="refs">'+''.join(f'<li id="ref-{k}">{citation_record(REFS[k],lang)}</li>' for k in used)+'</ol></section>') if used else ''
    nav=''.join(nav_link(k, ja, en, key, lang, is_project, False) for k, ja, en in NAV)
    primary_nav = header_nav(key, lang, is_project)
    has_sidebar_toc = key != 'index' and not p.get('project_index')
    refs_item = f'<li><a href="#references">{"参考文献" if lang == "ja" else "References"}</a></li>' if used else ''
    # The contents stay open in the HTML. Their label is the summary: the rail's heading on wide screens,
    # and the row that folds them away on narrow ones (site.js).
    toc_label = 'このページの内容' if lang == 'ja' else 'On this page'
    toc=(f'<details class="toc-details" open><summary class="toc-summary" data-no-terms="true">{toc_label}</summary>'
         '<nav class="toc" aria-label="'+('目次' if lang=='ja' else 'On this page')+'"><ol>'+''.join(f'<li><a href="#{s["id"]}">{H(s["title"][lang])}</a></li>' for s in p['sections'])+refs_item+'</ol></nav></details>')
    if not has_sidebar_toc:
        toc = ''
    schema={'@context':'https://schema.org','@type':'WebSite' if key=='index' else 'Article','name':SITE_TITLE if key=='index' else title,'headline':title,'description':desc,'url':BASE+path,'inLanguage':lang,'dateModified':DATE,'author':{'@type':'Person','name':'yasufumi-nakata','url':'https://github.com/yasufumi-nakata'},'isPartOf':{'@type':'WebSite','name':SITE_TITLE,'url':BASE+'/'},'citation':[REFS[k]['url'] for k in used if REFS[k].get('url')]}
    other='/ja/' if lang=='en' else '/'
    badge=('研究ガイド · ' + EDITION['EDITION_JA']) if lang=='ja' else ('Research guide · ' + EDITION['EDITION_EN'])
    project_assets = f'<link rel="stylesheet" href="/assets/projects.css?v={ASSET_VERSION}"><script src="/assets/projects.js?v={ASSET_VERSION}" defer></script>' if is_project else ''
    if key == 'contribute/index':
        project_assets = f'<link rel="stylesheet" href="/assets/contribute.css?v={ASSET_VERSION}"><script src="/assets/contribute.js?v={ASSET_VERSION}" defer></script>'
    breadcrumb = project_heading = ''
    if key.startswith('experiments/'):
        project_assets = f'<link rel="stylesheet" href="/assets/experiments.css?v={ASSET_VERSION}"><script src="/assets/experiments.js?v={ASSET_VERSION}" defer></script>'
        badge = '全脳エミュレーションの実験ノート' if lang == 'ja' else 'Whole-brain emulation research notes'
        if key != 'experiments/index':
            label = '12課題の実験ノート' if lang == 'ja' else 'All research notes'
            breadcrumb = f'<div class="ex-trail"><a href="{prefix}experiments/">← {label}</a></div>'
    if is_project:
        badge = '研究開発プロジェクト' if lang == 'ja' else 'Research & development projects'
    if p.get('project'):
        project_text = p['project'][lang]
        badge = H(project_text['status'])
        label = 'プロジェクト一覧' if lang == 'ja' else 'All projects'
        breadcrumb = f'<nav class="project-breadcrumb" aria-label="{"パンくず" if lang == "ja" else "Breadcrumb"}"><a href="{prefix}projects/">{label}</a><span aria-hidden="true">/</span><span>{H(title)}</span></nav>'
        if project_text['subtitle'] != title:
            project_heading += f'<p class="project-subtitle">{H(project_text["subtitle"])}</p>'
        project_heading += f'<p class="project-tagline">{H(project_text["tagline"])}</p>'
    meta_description = ('目的・現在の取り組み・研究範囲を紹介' if lang == 'ja' else 'Purpose, current work, and research scope') if is_project else ('研究論文・技術報告・公式情報を区別して解説' if lang == 'ja' else 'Research, technical reviews and official statements distinguished')
    intro = p.get('intro', {}).get(lang, '')
    footer='yasufumi-nakataによる個人サイトです。Carboncopies Foundationの公開資料を引用し、実証研究・理論・公開計画を区別して紹介しています。同財団の公式サイトではありません。' if lang=='ja' else 'A personal site by yasufumi-nakata, citing public materials from the Carboncopies Foundation. Experiments, theory and published plans are distinguished. This is not an official Foundation website.'
    footer_links=f'<a href="{prefix}resources.html#repository">'+('作成者・ソース' if lang=='ja' else 'Author &amp; source')+f'</a> · <a href="{prefix}resources.html#citation-rights">'+('引用・利用条件' if lang=='ja' else 'Citation &amp; reuse')+'</a> · <a href="/CITATION.cff">CITATION.cff</a>'
    theme_label = '配色テーマを切り替え' if lang == 'ja' else 'Toggle color theme'
    hero_open = f'''<section class="ch-hero">{breadcrumb}<span class="badge">{badge}</span><h1>{H(title)}</h1>{project_heading}<p class="lead">{lead}</p><div class="ch-meta"><span>{'更新日' if lang=='ja' else 'Updated'}: {H(EDITION['DATE_JA' if lang=='ja' else 'DATE_EN'])}</span><span>{meta_description}</span></div>'''
    stepper = chapter_stepper(key, lang)
    # The dark title band holds the title, the lead and (on the home page) the current position;
    # actions and filters follow it on the reading surface.
    hero_extra = p.get('hero', {}).get(lang, '')
    intro_block = f'<div class="page-intro">{intro}</div>' if intro else ''
    if has_sidebar_toc:
        pager = chapter_pager(key, lang)
        glossary_at = next((i for i, sec in enumerate(p['sections']) if sec['id'] == 'glossary'), len(sections))
        chapter_body = ''.join(sections[:glossary_at]) + pager + ''.join(sections[glossary_at:])
        main = f'<main id="main">{hero_open}{hero_extra}{stepper}</section>{intro_block}<div class="monograph-layout"><aside class="monograph-toc">{toc}</aside><div class="monograph-content">{page_takeaways(takeaways, key, lang)}{chapter_body}{refs}</div></div></main>'
    else:
        main = f'<main id="main">{hero_open}{hero_extra}{toc}{stepper}</section>{intro_block}<div class="hub-content">{page_takeaways(takeaways, key, lang)}{"".join(sections)}{refs}</div></main>'
    out=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H(title)} | Mind Uploading</title><meta name="description" content="{H(desc,quote=True)}">
<link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="en" href="{BASE+enpath}"><link rel="alternate" hreflang="ja" href="{BASE+japath}"><link rel="alternate" hreflang="x-default" href="{BASE+enpath}">
<meta property="og:title" content="{H(title,quote=True)}"><meta property="og:description" content="{H(desc,quote=True)}"><meta property="og:type" content="{'website' if key=='index' else 'article'}"><meta property="og:url" content="{BASE+path}"><meta property="og:locale" content="{'ja_JP' if lang=='ja' else 'en_US'}"><meta property="og:image" content="{BASE}/assets/og-image.png?v={ASSET_VERSION}"><meta property="og:image:alt" content="{H(SITE_TITLE,quote=True)}"><meta name="twitter:card" content="summary_large_image">{THEME_META}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">{THEME_INIT}<link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSION}"><link rel="stylesheet" href="/assets/research.css?v={ASSET_VERSION}"><link rel="stylesheet" href="/assets/routes.css?v={ASSET_VERSION}">{project_assets}<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script src="/assets/site.js?v={ASSET_VERSION}" defer></script><script src="/assets/research.js?v={ASSET_VERSION}" defer></script></head>
<body id="top" data-page="{key}"{' class="project-page"' if is_project else ''}><a class="skip-link" href="#main">{'本文へ移動' if lang=='ja' else 'Skip to content'}</a><div id="progress"></div>
<header class="site-header"><div class="nav-inner"><a class="brand" href="{prefix}">{BRAND_MARK}<span class="brand-text">Mind Uploading</span></a><nav class="primary-nav" id="primary-nav" aria-label="{'主要ページ' if lang=='ja' else 'Main pages'}">{primary_nav}</nav><div class="header-tools"><div class="lang-switch" role="group" aria-label="Language / 言語"><a href="{enpath}" hreflang="en" {'aria-current="true"' if lang=='en' else ''}>EN</a><a href="{japath}" hreflang="ja" lang="ja" {'aria-current="true"' if lang=='ja' else ''}>日本語</a></div><button type="button" class="theme-toggle" id="theme-toggle" aria-label="{theme_label}" title="{theme_label}"><svg class="icon-sun" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg><svg class="icon-moon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg></button><button type="button" class="nav-toggle" aria-controls="primary-nav" aria-label="{'メニュー' if lang=='ja' else 'Menu'}" aria-expanded="false"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3 5.5h14M3 10h14M3 14.5h14"/></svg></button></div></div></header>
{main}
<footer class="site-footer"><div class="footer-inner"><a class="brand" href="{prefix}">{BRAND_MARK}<span class="brand-text">Mind Uploading</span></a><p>{footer}</p><nav class="footer-nav">{nav}</nav><p class="small">{footer_links}</p><p class="small">{'図版の出典・利用条件は各図の下に記載しています。' if lang=='ja' else 'Figure sources and reuse terms appear in each caption.'} · <a href="#top">{'ページ上部へ' if lang=='ja' else 'Back to top'}</a></p></div></footer></body></html>'''
    dest=ROOT/page_file(key,lang)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(out)
    return path

def bibtex_text(value, preserve_braces=False):
    """Escape prose once, while retaining explicit name groups when requested."""
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%',
                    '_': r'\_', '#': r'\#', '{': r'\{', '}': r'\}'}
    if preserve_braces:
        replacements.pop('{')
        replacements.pop('}')
    return ''.join(replacements.get(char, char) for char in str(value))


def bibtex_entry(key, ref):
    """Export interoperable BibTeX without changing identifier field contents."""
    preprint = ref.get('publication_status') == 'preprint'
    kind = 'misc' if preprint else {
        'book': 'book', 'bookSection': 'incollection',
        'conferencePaper': 'inproceedings', 'webpage': 'misc',
        'report': 'techreport',
    }.get(ref.get('type'), 'article' if ref.get('venue') else 'misc')
    authors = ref.get('bibtex_authors') or ['{' + a + '}' for a in ref.get('authors', [])]
    vals = {
        # Protect the supplied title, including scientific names and acronyms,
        # from case-changing bibliography styles.
        'title': '{' + bibtex_text(ref['title']) + '}',
        'author': bibtex_text(' and '.join(authors), preserve_braces=True),
    }
    year = str(ref.get('year') or '')
    if re.fullmatch(r'\d{4}[a-z]?', year):
        vals['year'] = year
    for name in ('volume', 'pages'):
        if ref.get(name):
            vals[name] = bibtex_text(ref[name])
    venue = ref.get('venue', '')
    if kind == 'article':
        vals['journal'] = bibtex_text(venue)
        vals['number'] = bibtex_text(ref.get('issue', ''))
    elif kind == 'book':
        vals['publisher'] = bibtex_text(ref.get('publisher') or venue)
    elif kind == 'techreport':
        vals['institution'] = bibtex_text(ref.get('institution') or venue)
        vals['number'] = bibtex_text(ref.get('report_number') or ref.get('issue') or '')
    elif kind in ('incollection', 'inproceedings'):
        vals['booktitle'] = bibtex_text(venue)
        if ref.get('publisher'):
            vals['publisher'] = bibtex_text(ref['publisher'])
        if ref.get('editors'):
            vals['editor'] = bibtex_text(' and '.join(ref['editors']), preserve_braces=True)
    else:
        vals['howpublished'] = bibtex_text((venue + ' preprint').strip() if preprint else venue or 'Web resource')
    for name in ('doi', 'url'):
        if ref.get(name):
            vals[name] = str(ref[name])
    vals['urldate'] = ref.get('accessed') or DATE
    note = ref.get('note') or ''
    if preprint:
        note = (note.rstrip('. ') + '. ' if note else '') + 'Preprint; not peer reviewed.'
    if note:
        vals['note'] = bibtex_text(note)
    fields = ',\n'.join('  ' + name + ' = {' + value + '}' for name, value in vals.items() if value)
    return '@' + kind + '{' + key + ',\n' + fields + '\n}'


def citation_cff():
    """Generate site citation metadata with the same version as the edition."""
    return f'''cff-version: "1.2.0"
message: "Please cite the online guide using preferred-citation below, and cite the original papers for their findings."
title: {json.dumps(SITE_TITLE, ensure_ascii=False)}
authors:
  - name: "yasufumi-nakata"
version: "{DATE}"
date-released: "{DATE}"
url: "{BASE}/"
repository-code: "https://github.com/yasufumi-nakata/mind-upload"
preferred-citation:
  type: website
  title: {json.dumps(SITE_TITLE, ensure_ascii=False)}
  authors:
    - name: "yasufumi-nakata"
  version: "{DATE}"
  date-released: "{DATE}"
  url: "{BASE}/"
'''


def build_not_found():
    sections = []
    for lang, labels in content.NOT_FOUND.items():
        sections.append(f'''<section lang="{lang}" aria-labelledby="missing-{lang}">
<h2 id="missing-{lang}">{H(labels['title'])}</h2>
<nav class="overview-nav" aria-labelledby="missing-{lang}">
<a href="{page_url('index', lang)}" hreflang="{lang}">{H(labels['home'])}</a>
<a href="{page_url('projects/index', lang)}" hreflang="{lang}">{H(labels['projects'])}</a>
</nav></section>''')
    # Pages serves this document at missing URLs of any depth, so all links start at the root.
    (ROOT / '404.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">{THEME_META}{THEME_INIT}<title>404 · {H(content.NOT_FOUND['en']['title'])} / {H(content.NOT_FOUND['ja']['title'])}</title>
<link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSION}">
<link rel="stylesheet" href="/assets/research.css?v={ASSET_VERSION}"></head>
<body style="min-height:100vh"><main><header class="ch-hero"><p class="lead">{H(SITE_TITLE)}</p><h1>404</h1></header>
{''.join(sections)}</main></body></html>
''', encoding='utf-8')


def build():
    (ROOT/'assets/figures').mkdir(exist_ok=True)
    for key in DIAGRAMS:
        for lang in ('en','ja'): diagram_svg(key,lang)
    paths=[]
    build_not_found()
    for lang in ('en','ja'):
        for key,p in PAGES.items(): paths.append(build_page(key,p,lang))
        prefix='/ja/' if lang=='ja' else '/'
        for old,new in [('philosophy','validation'),('scenario','future')]:
            target=prefix+new+'.html'
            msg='内容を技術研究のページへ更新しました。' if lang=='ja' else 'This content has moved to the updated technical research guide.'
            (ROOT/('ja' if lang=='ja' else '')/(old+'.html')).write_text(f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url={target}"><link rel="canonical" href="{BASE+target}"><meta name="robots" content="noindex"><title>Mind Uploading — updated page</title></head><body><p>{msg} <a href="{target}">{H(PAGES[new]["title"][lang])}</a></p></body></html>')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE+p}</loc><lastmod>{DATE}</lastmod></url>' for p in paths)+'</urlset>')
    (ROOT/'assets/references.json').write_text(json.dumps(list(REFS.values()),ensure_ascii=False,indent=2))
    bib = [bibtex_entry(key, ref) for key, ref in REFS.items()]
    (ROOT/'assets/references.bib').write_text('\n\n'.join(bib)+'\n')
    (ROOT/'CITATION.cff').write_text(citation_cff())
    research_plan = runpy.run_path(str(ROOT/'content/research_plan.py'))
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'data/progress.json').write_text(json.dumps(research_plan['export_data'](), ensure_ascii=False, indent=2) + '\n')
    (ROOT/'data/literature-index.json').write_text(json.dumps(
        LITERATURE['make_index'](REFS, PAGES, DATE), ensure_ascii=False, indent=2) + '\n')
    print(f'Built {len(paths)} pages, 4 legacy redirects, a bilingual 404 page, {len(DIAGRAMS)*2} localized diagrams, {len(REFS)} reference records.')

if __name__=='__main__': build()
