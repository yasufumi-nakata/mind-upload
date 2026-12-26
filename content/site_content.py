"""Bilingual editorial source. [[ID]] resolves a citation; {{figure}} inserts an original or credited figure."""
import json
from pathlib import Path
import runpy

_dashboard = runpy.run_path(str(Path(__file__).with_name('dashboard.py')))
status_grid = _dashboard['status_grid']
acquisition_calculator = _dashboard['acquisition_calculator']
horizon = _dashboard['horizon']
_routes = runpy.run_path(str(Path(__file__).with_name('routes.py')))
route_overview = _routes['route_overview']
route_details = _routes['route_details']
_plan = runpy.run_path(str(Path(__file__).with_name('research_plan.py')))
progress_summary = _plan['progress_summary']
stage_path = _plan['stage_path']
crosswalk = _plan['crosswalk']
score_ledger = _plan['score_ledger']
_choice = runpy.run_path(str(Path(__file__).with_name('choice_figure.py')))
choice_counts = _choice['choice_counts']
choice_errors = _choice['choice_errors']
choice_plot = _choice['choice_plot']
PAGES = {}

NOT_FOUND = {
    'en': {'title': 'Page not found', 'home': 'Research guide', 'projects': 'Project directory'},
    'ja': {'title': 'ページが見つかりません', 'home': '研究ガイド', 'projects': '研究プロジェクト一覧'},
}

def page(key, ja_title, en_title, ja_lead, en_lead, sections):
    PAGES[key] = dict(title={'ja': ja_title, 'en': en_title}, lead={'ja': ja_lead, 'en': en_lead}, sections=sections)

def s(key, ja_title, en_title, ja, en):
    return dict(id=key, title={'ja': ja_title, 'en': en_title}, body={'ja': ja, 'en': en})

page('index',
     'マインドアップロードへ、ここから道をつくる。',
     'Build a path toward mind uploading.',
     'SFを現実にするために。今ある成果をつなぎ、個体の記憶・学習を再現するまでの道筋を描きます。どこまで来たか、何を越えるか、次に何を始められるかを示す個人の研究ガイドです。',
     'Help turn science fiction into reality. Connect today’s results to the goal of reproducing an individual’s memory and learning: where we stand, what remains, and which experiment can move us forward. A personal research guide.', [
    s('starting-point',
      'マインドアップロードの定義と目標',
      'Definition and goals of mind uploading',
      '<p><strong>マインドアップロード</strong>は、脳が担う情報処理を別の媒体で実現する構想です。その技術的な道筋の一つが<strong>全脳エミュレーション（WBE）</strong>です。特定の個体の脳を測り、その個体に固有の応答や学習済みの機能を計算機上で再現することを目指します。必要なのは、よく動くモデルに加えて、<strong>元の個体との対応を確かめる実験</strong>です。[[CCFAQ]][[XKB4CG64]]</p><div class="key"><p><strong>何を、どの精度で測れば、元の個体を平均モデルよりよく予測できるでしょうか。</strong>本サイトでは、この問いを測定・モデル化・検証に分けて扱います。[[REPORTFINAL]]</p><p>まず、<a href="/ja/science.html#odor-memory">学習した匂いと元の好みを区別する実験</a>から考えます。ここで検証するのは、一つの課題での記憶です。全脳モデルでの復元には、さまざまな記憶や技能について、元の個体との対応を確かめる段階が続きます。</p><p><a href="/ja/experiments/">12課題の実験ノート</a>では、ハエの発火を計算し直し、マウスの記憶を調べる方法を比べ、魚が次に動く時刻を予測します。各章に元データへの案内と計算コードがあります。</p></div>{{pipeline}}',
      '<p><strong>Mind uploading</strong> is the proposed implementation of brain-based information processing in another medium. One technical route is <strong>whole-brain emulation (WBE)</strong>: measuring a particular brain and reproducing its individual responses and learned functions computationally. The central requirement is an experiment that tests correspondence to the original individual.[[CCFAQ]][[XKB4CG64]]</p><div class="key"><p><strong>What must be measured, and at what precision, to predict the original individual better than an average model?</strong> This guide separates that question into measurement, modelling and validation.[[REPORTFINAL]]</p><p>Start with an <a href="/science.html#odor-memory">experiment separating a learned odor from an initial preference</a>. This tests memory in a single task. Recovery in a whole-brain model will require checking correspondence to the original individual across many memories and skills.</p><p>Explore <a href="/experiments/">research notes on all 12 tasks</a>. Recompute fly spikes, compare ways to test mouse memory and predict the next movement of a fish. Each note links to its inputs and code.</p></div>{{pipeline}}'),
    s('milestones',
      '計測・モデル化・検証の主な成果',
      'Key findings in measurement, modelling and validation',
      '<div class="cards"><article class="card"><span class="tag">測る · 構造</span><h3>ハエの脳全体から中枢神経系へ</h3><p>FlyWireは雌成体脳の139,255ニューロンを再構成しました。2026年のBANCとMaleCNSは、脳と腹側神経索を結ぶ回路を調べる独立した基盤です。[[ADD196]][[ADD199]][[ADD188]]</p></article><article class="card"><span class="tag">測る · 構造と活動</span><h3>同じ組織で接続と応答を対応付ける</h3><p>MICrONSはマウス視覚野の部分体積で、生体の活動記録と固定後の電子顕微鏡像を対応付けました。活動を記録した細胞数と、構造に対応付けた細胞数は区別して読みます。[[6TNZ57MZ]]</p></article><article class="card"><span class="tag">作る · 機能予測</span><h3>コネクトームから実験可能な予測へ</h3><p>ハエの感覚運動回路と視覚系では、コネクトームを使ったモデルの予測を実験データと照合する研究が進んでいます。[[V4GV7JAJ]][[XMYSQXY8]]</p></article><article class="card"><span class="tag">確かめる · 比較</span><h3>復元法を同じ条件で試す</h3><p>ZAPBenchは神経活動の予測を、Brain Emulation Challengeは正解が分かる人工回路の復元を評価する入口になります。[[FHPYMIG8]][[CCCHALLENGE]]</p></article></div>{{flywire}}',
      '<div class="cards"><article class="card"><span class="tag">Measure · structure</span><h3>From the fly brain to the central nervous system</h3><p>FlyWire reconstructed 139,255 neurons in an adult female brain. BANC and MaleCNS, reported in 2026, are independent resources for circuits connecting the brain and ventral nerve cord.[[ADD196]][[ADD199]][[ADD188]]</p></article><article class="card"><span class="tag">Measure · structure and activity</span><h3>Pair connections with responses</h3><p>MICrONS links live activity recordings and subsequent electron microscopy in a partial volume of mouse visual cortex. The number of recorded cells and the number matched to the structural reconstruction must be distinguished.[[6TNZ57MZ]]</p></article><article class="card"><span class="tag">Build · functional prediction</span><h3>Turn wiring into testable predictions</h3><p>Connectome-based models of fly sensorimotor circuits and the visual system have been compared with experimental measurements.[[V4GV7JAJ]][[XMYSQXY8]]</p></article><article class="card"><span class="tag">Validate · comparison</span><h3>Test methods under matched conditions</h3><p>ZAPBench evaluates neural activity prediction; the Brain Emulation Challenge provides a framework for reconstructing artificial circuits with known ground truth.[[FHPYMIG8]][[CCCHALLENGE]]</p></article></div>{{flywire}}'),
    s('at-a-glance',
      '現在の研究成果と実現までの4段階',
      'Current findings and four stages toward realization',
      '<p class="dashboard-lead"><strong>出発点になる技術は、すでにあります。</strong>ハエ脳のコネクトーム、限定的な機能予測、マウス局所の構造・活動対応です。次の大きな一歩は、これらを同じ個体でつなぎ、元から持っていた記憶や学習を確かめることです。[[ADD196]][[V4GV7JAJ]][[6TNZ57MZ]]</p>' + progress_summary('ja') + stage_path('ja') + '<p><strong>道筋を描くと、遠い目標を「今から確かめられる問い」に変えられます。</strong>一つの実証が次の選択肢を開き、届かなかった条件からも、測定やモデルの改善へ進めます。</p><p class="small">段階の研究は並行して進められます。達成率は別掲の条件と配点で計算します。</p><nav class="overview-nav" aria-label="実現への道筋"><a href="#routes">三つの研究ルート</a><a href="/ja/history.html#distance">残る距離を詳しく</a><a href="/ja/history.html#roadmap2050">2050年への挑戦</a><a href="/ja/action.html#choose-route">最初の一歩</a></nav>',
      '<p class="dashboard-lead"><strong>There are already foundations to build on:</strong> fly-brain wiring maps, predictions of limited functions, and paired structure and activity in local mouse cortex. The next major step is to connect these within one individual and test previously acquired memory and learning.[[ADD196]][[V4GV7JAJ]][[6TNZ57MZ]]</p>' + progress_summary('en') + stage_path('en') + '<p><strong>A research path turns a distant goal into questions we can test today.</strong> Each successful demonstration can open the next option; unmet conditions can guide better measurements and models.</p><p class="small">Research can proceed in parallel. The achievement rate uses the separately published criteria and weights.</p><nav class="overview-nav" aria-label="Paths toward realization"><a href="#routes">Three research routes</a><a href="/history.html#distance">The remaining distance</a><a href="/history.html#roadmap2050">The 2050 challenge</a><a href="/action.html#choose-route">Take a first step</a></nav>'),
    s('routes',
      'どこから進めるか：三つの研究ルート',
      'Where to begin: three research routes',
      route_overview('ja'),
      route_overview('en')),
    s('domains',
      '6領域の研究成果と次の課題',
      'Research results and next steps in six domains',
      '<p>それぞれのルートには、計測・復元・計算・検証の協力が必要です。足場がある領域と、これから接続する課題を見比べます。</p>' + status_grid('ja') + '<p><a class="button" href="/ja/history.html#dashboard">残る12課題と2050年への段階を見る →</a></p>',
      '<p>Each route brings together measurement, reconstruction, computation and validation. Compare established foundations with the connections still to build.</p>' + status_grid('en') + '<p><a class="button" href="/history.html#dashboard">Explore the 12 tasks and stages toward 2050 →</a></p>'),
    s('project-directory', '関連する研究開発プロジェクト', 'Research and development projects',
      '<p>未解決問題の整理、数理モデルの形式化、脳波とAIの接続、研究資源の整備など、8つの取り組みを紹介します。各案件の目的、現在の段階、次に検討する課題を確認できます。LLMや計算機で継続して参加する方法は<a href="/ja/contribute/">参加案内</a>をご覧ください。</p><p><a class="button" href="/ja/projects/">プロジェクト一覧</a></p>',
      '<p>Explore eight projects spanning open problems, formal models, EEG and AI, research resources, and more. Each overview explains its purpose, current stage and questions for further work. The <a href="/contribute/">participation guide</a> shows how to contribute across projects with an agent or your computer.</p><p><a class="button" href="/projects/">Explore projects</a></p>'),
    s('carboncopies',
      'Carboncopiesが取り組む「測定からモデルへ」',
      'Carboncopies: from measurements to models',
      '<p>Carboncopies Foundationの研究計画は、次の三つを柱にしています。</p><ul><li>人工回路で復元法を比較するBrain Emulation Challenge</li><li>開発基盤のBrainGenix</li><li>全脳エミュレーションのロードマップ更新</li></ul><p>Challengeでは正解が既知の人工神経回路を使い、制限された観測からどこまで機能を復元できるかを調べます。生物学的実証とは区別しながら、方法を比較できる実験環境を作る取り組みです。[[CCRESEARCH]][[CCCHALLENGE]]</p><p><a class="button" href="carboncopies.html">Carboncopiesの研究を詳しく見る →</a></p>',
      '<p>Carboncopies Foundation’s research programme has three main components.</p><ul><li>The Brain Emulation Challenge for comparing reconstruction methods in synthetic circuits</li><li>The BrainGenix development platform</li><li>An updated whole-brain emulation roadmap</li></ul><p>The Challenge uses synthetic circuits with known ground truth to test reconstruction from limited observations. This provides a controlled comparison of methods; biological validation is a separate step.[[CCRESEARCH]][[CCCHALLENGE]]</p><p><a class="button" href="carboncopies.html">Explore Carboncopies research →</a></p>'),
    s('read',
      'ページ構成と推奨閲覧順',
      'Pages and recommended reading order',
      '<p>はじめて読む方は、<a href="/ja/science.html">科学的基礎</a>から、<a href="/ja/progress.html">到達点</a>へ進んでください。用語は<a href="/ja/science.html#glossary">用語解説</a>で確認できます。研究に着手する方は、<a href="/ja/validation.html#individual">個体との対応の検証</a>、<a href="/ja/future.html">研究戦略と展望</a>、<a href="/ja/action.html">最初の研究課題</a>を続けて読めます。</p><p><a href="/ja/resources.html">文献一覧</a>には、本文を確認して本解説に用いた資料だけを掲載しています。研究成果、理論、プレプリント、団体・企業の説明、本サイトの研究提案を分けて記載しています。</p>',
      '<p>Start with the <a href="/science.html">scientific foundations</a>, then the <a href="/progress.html">evidence</a>. Terms are defined in the <a href="/science.html#glossary">glossary</a>. To begin a project, continue to <a href="/validation.html#individual">individual correspondence</a>, <a href="/future.html">research strategy and outlook</a>, and the <a href="/action.html">first research project</a>.</p><p>The <a href="/resources.html">library</a> contains only sources whose full text was reviewed and used in this guide. Empirical findings, theory, preprints, organisational statements and this site\'s research proposals are distinguished.</p>'),
])

page('science',
     '脳を再現するには、何を測る必要がありますか',
     'What must we measure to reproduce a brain?',
     '接続、細胞の応答、可塑性、分子状態、身体との相互作用。それぞれの情報が何を制約するのかを整理します。',
     'Connectivity, cellular responses, plasticity, molecular state, and interaction with a body constrain different aspects of a model.', [
    s('state',
      '内部状態・学習則と観測モデル',
      'Internal states, learning rules and observation models',
      '<p>以下は本サイトが説明のために用いる<strong>概念的な表記</strong>です。単一の既存論文の式や、完成した脳モデルを転載したものではありません。</p><p><code>x(t+Δt) = F(x(t), u(t); θ(t))</code><br><code>θ(t+Δt) = G_ψ(θ(t), x(t), u(t))</code><br><code>y_k = H_φ(x_{≤t_k}) + η_k</code></p><p><strong>x</strong>は膜電位や適応などの速い状態、<strong>u</strong>は刺激・報酬などの入力、<strong>θ</strong>は接続強度や伝達特性です。<strong>F</strong>は応答、<strong>G</strong>は学習や可塑性による変化を表し、<strong>ψ</strong>は学習則のパラメーターです。何を状態とパラメーターに分けるかは時間尺度に依存します。点ニューロンか多区画モデルかという<strong>モデルの形そのもの</strong>も検証の対象です。膜電流の定量モデルと、入出力からの神経系同定が基礎になります。[[ADD207]][[VC2JX6XE]]</p><p><strong>y</strong>は実測信号、<strong>H</strong>は内部状態から計測・前処理後の信号への観測モデル、<strong>φ</strong>はその較正パラメーター、<strong>η</strong>は観測誤差です。過去の状態への依存は、カルシウム応答の遅れや時間的な広がりなどを表せます。測定したΔF/Fとモデル内の膜電位は、そのまま同じ量として比べません。ΔF/Fを直接出力する予測器は、その観測信号の空間で比較できます。[[FHPYMIG8]]</p>{{state}}<p>コネクトームに加えて、受容体や神経修飾によって応答が変わり得ます。必要な詳細度は、省略した要素を戻したときに、独立した評価条件で予測が改善するかで調べます。[[ADD187]][[XKB4CG64]] 測定信号との比較は<a href="/ja/validation.html#protocol">検証手順</a>、Gをデータから選ぶ方法は<a href="/ja/science.html#learning-rules">学習則の同定</a>で具体化します。</p>'
      '<p>たとえば、<a href="/ja/experiments/restart.html#queue">ハエのモデルを0.5秒で保存する実験</a>では、信号をすでに送った細胞と、これから受け取る細胞の間に何を残すかを試しました。</p>',
      '<p>The following is this site\'s <strong>conceptual notation</strong>, not an equation reproduced from a particular paper or a completed brain model.</p><p><code>x(t+Δt) = F(x(t), u(t); θ(t))</code><br><code>θ(t+Δt) = G_ψ(θ(t), x(t), u(t))</code><br><code>y_k = H_φ(x_{≤t_k}) + η_k</code></p><p><strong>x</strong> denotes fast states such as voltage and adaptation; <strong>u</strong>, inputs including stimuli and reward; and <strong>θ</strong>, connection strengths and transmission properties. <strong>F</strong> describes responses; <strong>G</strong>, learning and plasticity; and <strong>ψ</strong>, parameters of the learning rule. State–parameter distinctions depend on timescale. Model form, such as point neurons versus multicompartment cells, also requires validation. Quantitative membrane-current models and input–output system identification provide foundations.[[ADD207]][[VC2JX6XE]]</p><p><strong>y</strong> is the measured signal; <strong>H</strong>, an observation model mapping internal states to measured and preprocessed signals; <strong>φ</strong>, its calibration parameters; and <strong>η</strong>, observation error. Dependence on past states can represent calcium-response delays and temporal smoothing. Measured ΔF/F and model voltage are not directly comparable quantities. A predictor that outputs ΔF/F directly can be evaluated in that observed signal space.[[FHPYMIG8]]</p>{{state}}<p>Receptors and neuromodulation can change responses beyond what a connectome specifies. Test necessary detail by restoring omitted mechanisms and checking improvement on independent evaluation conditions.[[ADD187]][[XKB4CG64]] The <a href="/validation.html#protocol">validation procedure</a> specifies signal comparisons; <a href="/science.html#learning-rules">learning-rule identification</a> explains how to select G from data.</p>'
      '<p>For a worked example, <a href="/experiments/restart.html#queue">pause a fly circuit at half a second</a> and test which information to store between the cells that have already sent a spike and those that will receive it.</p>'),
    s('measurement',
      '計測法ごとの情報と限界',
      'Information and limitations of each measurement method',
      '<div class="tbl"><table><thead><tr><th>計測</th><th>得られる主な情報</th><th>単独では不足する点</th></tr></thead><tbody><tr><td>電子顕微鏡（EM）</td><td>微細形態とシナプス接続</td><td>固定後の像から生前の活動履歴を直接読めるわけではありません。</td></tr><tr><td>膨張顕微鏡法・分子標識</td><td>形態と標識した分子の位置</td><td>標識の抜け、歪み、対応付け、撮像量を評価する必要があります。</td></tr><tr><td>電気生理・カルシウム画像</td><td>時間変化、刺激応答、集団活動</td><td>全細胞の全状態を同時に観測できるとは限りません。</td></tr><tr><td>摂動と行動計測</td><td>介入への応答と入出力関係</td><td>同じ行動を別の内部機構で実現できる可能性が残ります。</td></tr><tr><td>グリアの標識・活動・選択的介入</td><td>細胞型、学習関連集団、神経活動への調節</td><td>形態だけで機能状態や記憶内容が分かるわけではありません。必要な状態は課題ごとに検証します。</td></tr><tr><td>ペプチド・受容体と誘発応答</td><td>シナプス外伝達を含む有効な信号伝播</td><td>遺伝子発現は放出量や受容体状態の直接測定ではなく、誘発応答には間接経路も含まれます。</td></tr></tbody></table></div><p>MICrONSは、同じ個体の構造と活動を対応付ける具体例です。LICONNは、組織を約16倍に拡大し、光学像から密な再構成と分子標識の併用を可能にしました。撮像した最大の組織体積は約100万 µm³（0.001 mm³）で、全脳規模の実証ではありません。分子標識には保持されにくい抗体・条件もあるため、目的とする分子ごとの確認が必要です。[[6TNZ57MZ]][[ADD198]]</p><p>測定方式は、解像度、体積、取得速度、欠損、費用、再構成誤差を合わせて比べます。撮像時間の試算を、保存から機能検証までの総所要時間と読み替えないことも重要です。[[EVWH7H32]]</p>{{liconn}}<p><strong>配線の外側にある伝達：</strong>Randiら（2023）は、動かない状態の線虫<i>C. elegans</i>で単一ニューロンを光刺激しました。頭部の23,433ニューロン対で、刺激から応答への信号伝播を調べています。有芯小胞放出に関わる<em>unc-31</em>変異体との比較などから、解剖学的接続だけでは捉えられないシナプス外伝達の寄与を示しました。測るのは直接・間接経路を含む応答であり、単シナプスの接続数ではありません。特定モデルとの不一致を、配線に基づくモデルすべての失敗とは一般化できません。[[ISSUE283_RANDI2023]]</p><p>グリアや分子情報を全て測ることが必須だと結論したわけではありません。省略・追加モデルを同じ未使用条件で比較し、必要な測定を選ぶ方針です。<a href="/ja/validation.html#negative">省略要素の検証手順</a>をご覧ください。[[ISSUE283_WILLIAMSON2025]]</p>'
      '<p><a href="/ja/experiments/recording.html">マウス視覚野の80記録で締切を変える</a>と、発火が起きた時刻と、蛍光からその発火を読み取れる時刻の違いが分かります。</p>',
      '<div class="tbl"><table><thead><tr><th>Measurement</th><th>Main information</th><th>What it does not supply alone</th></tr></thead><tbody><tr><td>Electron microscopy</td><td>Fine morphology and synaptic connectivity</td><td>Fixed images do not directly reveal the previous activity history.</td></tr><tr><td>Expansion microscopy and molecular labels</td><td>Morphology and locations of labelled molecules</td><td>Label loss, distortion, registration and imaging volume require evaluation.</td></tr><tr><td>Electrophysiology and calcium imaging</td><td>Temporal changes, stimulus responses and population activity</td><td>Not every state of every cell is necessarily observed simultaneously.</td></tr><tr><td>Perturbation and behaviour</td><td>Intervention responses and input–output relations</td><td>Different mechanisms may produce similar behaviour.</td></tr><tr><td>Glial labels, activity and selective interventions</td><td>Cell types, learning-associated ensembles and modulation of neuronal activity</td><td>Morphology alone does not specify functional state or memory content. Required states must be tested for each task.</td></tr><tr><td>Peptides, receptors and evoked responses</td><td>Effective signal propagation including extrasynaptic transmission</td><td>Gene expression does not directly measure release or receptor state; evoked responses also include indirect paths.</td></tr></tbody></table></div><p>MICrONS provides paired structure and activity in the same animal. LICONN combines roughly sixteenfold tissue expansion, dense optical reconstruction and molecular labels. Its largest imaged native tissue volume was approximately one million µm³ (0.001 mm³), rather than a whole brain. Some antibodies and conditions do not survive the workflow well, so molecular targets require individual validation.[[6TNZ57MZ]][[ADD198]]</p><p>Compare resolution, volume, speed, missing data, cost and reconstruction errors together. Imaging-time estimates are not end-to-end estimates for preservation, reconstruction and functional validation.[[EVWH7H32]]</p>{{liconn}}<p><strong>Transmission beyond wiring:</strong> Randi et al. (2023) optogenetically stimulated individual neurons in immobilized <i>C. elegans</i>. They examined signal propagation across 23,433 head-neuron pairs. Comparisons including <em>unc-31</em> mutants affecting dense-core-vesicle release supported contributions from extrasynaptic signalling. The measured response includes direct and indirect paths; it is not a count of monosynaptic connections. Mismatch with a particular anatomical model does not establish failure of every wiring-based model.[[ISSUE283_RANDI2023]]</p><p>This does not establish that every glial or molecular state must be measured. Compare models with and without candidate mechanisms on the same held-out conditions to select useful measurements. See the <a href="/validation.html#negative">omission tests</a>.[[ISSUE283_WILLIAMSON2025]]</p>'
      '<p><a href="/experiments/recording.html">Change the readout deadline in 80 mouse visual cortex recordings</a> to see how spike time differs from the time at which the spike can be detected in fluorescence.</p>'),
    s('inverse',
      'データからモデルへの逆問題',
      'The inverse problem from data to model',
      '<p>異なるパラメーターの回路から、似た活動が生じることがあります。この<strong>縮退</strong>は、観測に合う答えが一つとは限らないという問題です。[[ADD190]]</p><p>Hanらは正解の分かる人工視覚モデルを用い、活動予測の得点だけでは正しいモデル構造を選べない条件を示しました。一方、観測するユニットの範囲や刺激を変えると、識別しやすさも変わります。結論は「同定は不可能」ではなく、<strong>候補を区別できる観測を設計する必要がある</strong>ということです。[[274IXB72]]</p>{{inverse}}<p>研究上は、想定する介入の範囲で同じ機能を示すモデルの集合を、暫定的な到達点にできます。その際は、どの条件で同じと判定したかを明記し、未測定の条件まで同じだと外挿しません。接続、活動、課題、介入という異なる制約を組み合わせて候補を絞ります。[[XMYSQXY8]][[274IXB72]]</p><p><strong>不確実性を含めて推定する：</strong>ここで扱うシミュレーションベース推論（SBI）は、観測に合うパラメーターを一組に絞らず、確率分布として推定します。この近似事後分布を<code>p(θ | y, M)</code>と書きます。θはパラメーター、yは観測、Mは仮定したモデルです。推定は指定した事前分布にも依存します。Gonçalvesらは神経動態モデルで、同様の出力を生む複数の解とパラメーター間の補償関係を推定しました。ただし、分布はモデル・事前分布・観測特徴・ノイズ仮定に依存します。これ自体は、任意の介入での同等性や全脳の一意な復元の保証ではありません。[[ISSUE285_GONCALVES2020]]</p><p>本サイトの提案では、事後分布から予測を作り、未使用の刺激・介入で候補間の違いを調べます。正解が分かる人工モデルでの被覆確率や、事前分布を変えた場合の安定性も検査します。具体的な評価項目は<a href="/ja/future.html#gates">M1</a>に示します。</p><p><strong>理論が支える範囲：</strong>NETTは、学習した正則化を用いる逆問題について、一定の連続性や強制性などの仮定の下で、解の存在・安定性・収束を解析しています。数値例は光音響画像の再構成です。ここでは神経回路の同定を直接扱う結果ではなく、一般的な逆問題の理論例として位置付けます。この種の保証は、制約付き推定を設計する手掛かりになりますが、脳の正しい状態を一意に復元できる保証へそのまま移せません。[[EB493XBG]]</p><p>観測モデルHとその較正φも、推定の前提として固定または不確実性を評価します。活動が合わない原因を、回路の状態・接続と、計測の遅れ・混合・ノイズに分けます。学習中のデータを使う場合は、初期の接続強度θと更新則Gの違いも調べます。<a href="/ja/science.html#learning-rules">学習則の同定</a>へ進みます。</p>',
      '<p>Circuits with different parameter settings can produce similar activity. This <strong>degeneracy</strong> means that fitting observations need not yield a unique answer.[[ADD190]]</p><p>Han and colleagues tested artificial vision models with known ground truth and found conditions in which activity-prediction scores did not select the correct model architecture. Identifiability also changed with unit coverage and stimulus choice. The lesson is to design observations that discriminate candidates, rather than to conclude that identification is impossible.[[274IXB72]]</p>{{inverse}}<p>As a research proposal, a set of models functionally equivalent over specified interventions can be a provisional target. State the tested conditions and do not assume equivalence outside them. Combine wiring, activity, task constraints and interventions to narrow the candidates.[[XMYSQXY8]][[274IXB72]]</p><p><strong>Estimate uncertainty:</strong> The simulation-based inference (SBI) approach used here estimates a distribution of parameters compatible with observations, rather than a single solution. This approximate posterior is written <code>p(θ | y, M)</code>: θ denotes parameters, y observations and M the assumed model. The estimate also depends on the specified prior. Gonçalves and colleagues estimated multiple compatible solutions and compensatory parameter relationships in neural dynamics models. The distribution depends on the model, prior, observed features and noise assumptions. It does not by itself establish equivalence under arbitrary interventions or unique whole-brain reconstruction.[[ISSUE285_GONCALVES2020]]</p><p>Our proposed evaluation uses posterior predictions to distinguish candidates under held-out stimuli and interventions. It also checks interval coverage in artificial models with known ground truth and sensitivity to the prior. See <a href="/future.html#gates">M1</a> for the evaluation requirements.</p><p><strong>What theory can establish:</strong> NETT analyses existence, stability and convergence for inverse problems with learned regularization under assumptions including continuity and coercivity. Its numerical examples reconstruct photoacoustic images. Here it serves as general inverse-problem theory, rather than a direct result about identifying neural circuits. Such guarantees help design constrained inference, but do not automatically guarantee unique recovery of a brain\'s true state.[[EB493XBG]]</p><p>Specify the observation model H and calibrate φ or assess its uncertainty. Separate errors in circuit state or connectivity from measurement delay, mixing and noise. With learning trajectories, also distinguish initial strengths θ from the update rule G. Continue to <a href="/science.html#learning-rules">learning-rule identification</a>.</p>'),
    s('memory',
      '記憶に関わる構造と復元の検証',
      'Memory-related structure and tests of recovery',
      '<p>Uytiepoら（2025）は、マウスの恐怖学習時に活動した細胞を標識し、1週間後の海馬の局所シナプス構造を調べました。電子顕微鏡で調べたのは学習群3匹と対照群2匹です。<strong>学習群で、一つの終末が樹状突起の複数の棘に接続する例を数えました。標識された軸索では、周囲の標識のない軸索の約1.6倍でした。</strong>接続先には、学習時に一緒に活動した細胞も、ほかの細胞も含まれます（図3）。[[LP5F3H2Q]]どの経験に対応するかを調べるには、個々の構造と学習の記録を照らし合わせます。</p><p>記憶の構造的基盤を尋ねた研究者調査でも、必要な情報の尺度や実現可能性には見解の幅がありました。調査中の「静的構造」は個々の生体分子まで含む広い定義で、理想的な保存の成功を仮定しています。回答の割合は、この前提のもとでの研究者の見解の分布です。[[ADD210]]</p>{{memory}}<p>次の研究では、同じ個体の学習と測定を対応付けます。評価には、モデル調整に使わなかった想起課題を残します。そこで、記憶の保持と忘却、再学習、介入後の変化を調べます。元の記憶が予測にどれだけ役立つかを調べるため、評価課題の正解は採点まで伏せます。</p><p><strong>神経細胞以外の寄与：</strong>マウス海馬では、学習時に標識したアストロサイト集団の再活性化とNFIAの選択的欠失により、恐怖記憶の想起行動への寄与が示されました。神経エングラムを人工活性化すると欠失群の想起行動が回復する結果もあります。この結果から、神経細胞の測定にどのアストロサイトの情報を加えると想起をよく予測できるか、という問いが生まれます。[[ISSUE283_WILLIAMSON2025]]</p>',
      '<p>Uytiepo et al. (2025) labelled cells active during fear learning in mice and examined local hippocampal synaptic structure one week later. The electron microscopy comparison included three conditioned mice and two controls. <strong>In the conditioned mice, labelled axons had about 1.6 times as many terminals contacting multiple dendritic spines as nearby unlabelled axons.</strong> Their targets included both cells active during learning and other cells (Fig. 3).[[LP5F3H2Q]] Identifying the experience corresponding to a structure requires comparison with individual learning records.</p><p>A researcher survey also found varied views on the structural scale and information needed for memory recovery. Its broad definition of static structure includes individual biomolecules and assumes successful, ideal preservation. The percentages describe how expert opinions vary under those assumptions.[[ADD210]]</p>{{memory}}<p>The next experiments should link learning, measurement and held-out recall in the same individual, examining retention, forgetting, relearning and intervention responses. Keep test answers concealed until scoring to measure the contribution of retained information.</p><p><strong>Contributions beyond neurons.</strong> In the mouse hippocampus, reactivating astrocytes tagged during learning and selectively deleting NFIA revealed a contribution to fear-memory recall. Artificial activation of the neuronal engram restored recall behavior in the deletion group. Which astrocyte measurements could improve predictions of recall beyond neuronal measurements?[[ISSUE283_WILLIAMSON2025]]</p>'),
    s('odor-memory',
      '同じ匂いを避けたハエは、同じ経験をしたのでしょうか',
      'Does avoiding the same odor imply the same experience?',
      '<p><strong>匂いを避ける理由は、経験の順序によって変わります。</strong>ショウジョウバエの成虫で、匂いAに電気刺激が続き、匂いBには続かない訓練を考えます。翌日にBを避けたら、どちらを刺激と組み合わせたと推定するでしょうか。</p>'
      '<p>Yangらは訓練の24時間後、同じ環境で匂いを3回提示し、さらに1時間後に選択を調べました。Aを再提示した群では、Aへの回避が再び現れました。ところが、<strong>Bを再提示した群はBを避けました。</strong>各測定点は、匂いの役割を逆にして訓練した二群の平均です。新しい匂いを使う比較や、再提示の環境を変える比較では、同様の回避は明瞭ではありませんでした（図1、5、拡張データ図5）[[YANG2026_REMINDERS]]。</p>'
      '<div class="key"><p><strong>ここからの推論</strong>　回避した匂いを、そのまま訓練の正解とすると、Bを再提示した群で取り違えます。そこで、手掛かりを与える前に元の組み合わせを推定します。手掛かりに応じた選択は、別の予測として採点します。</p></div>'
      '<h3>個体ごとの予測が当たる理由を分けます</h3>'
      '<p><strong>元の好み。</strong>Churginらは、成虫が二つの匂いのどちらを好むか測った後、同じ個体の神経活動を記録しました。測ったのは、匂いの情報を運ぶ投射ニューロンの応答です。応答の差と好みの対応は、モデルの調整に使った47匹とは別の22匹でも見られました（図2補足1）[[CHURGIN2025_PREFERENCE]]。 行動を先に測っているので、次の課題は将来の選択を予測することです。</p>'
      '<p><strong>学びやすさ。</strong>Smithらは、刺激と対にする匂いを途中で入れ替えました。入れ替え前後の学習成績には、一匹ずつ比べると正の相関がありました（53匹、相関係数 <i>r</i> = 0.31、図1e）[[SMITH2022_REVERSAL]]。 匂いが変わっても残る個体差が、予測に役立つ可能性があります。</p>'
      '<details class="method-details"><summary>移動距離の条件を変えて、学習成績の相関を再計算する</summary>'
      '<p>本サイトでSmithらの<a href="https://doi.org/10.5281/zenodo.4458572">位置記録と解析コード</a>を使い、図1eを別の実装で計算しました。各回で、訓練前後に一方の側にいた時間の割合を比べます。変化量を、元の割合からその方向へ動ける最大幅で割った値が学習成績です。[[SMITH2022_REVERSAL]]</p>'
      '<p>公開コードと同じ条件では、53匹でピアソンの相関係数 <i>r</i>(51) = 0.311、両側の <i>p</i> = 0.0236 です。個体間の独立を仮定したフィッシャー変換による95%信頼区間は0.044〜0.536です。区間は本サイトの試算で、<i>p</i> 値は多重比較の補正前です。</p>'
      '<p>公開コードでは訓練後の移動距離を一匹ずつ、訓練前は配列全体で判定します。前後とも一匹ずつ下限（記録上の値で500）を適用すると、52匹で <i>r</i> = 0.314 でした。距離で絞らず、成績を両方計算できる70匹を含めると <i>r</i> = 0.147 です。追試では、どれだけ動いた個体を対象にするかを先に決めます。</p>'
      '<p><a href="/assets/examples/reversal.py" download>再計算コードを保存</a>し、NumPyとSciPy 1.9以降を使える環境で <code>python3 reversal.py individualityLearningV2.zip</code> を実行します。</p></details>'
      '<details class="method-details"><summary>匂いを再提示する時刻と、神経応答を測る時刻</summary>'
      '<p>Huangらは、もともとハエを引き寄せる二つの匂いを使いました。訓練後に両方の匂いを電気刺激なしで再提示し、記憶に関わるキノコ体の出力細胞（α3）を調べました。比べたのは、訓練5分後を基準にした二つの匂いへの応答差です。</p>'
      '<ul><li>10分後から再提示した群では、35分後の応答差が再提示を省いた群より大きくなりました（図5k）[[HUANG2024_DYNAMICS]]。</li>'
      '<li>3時間後に比べると、10分後からの群は対照群と同程度で、2時間後から再提示した群では差が小さくなりました（図5j）[[HUANG2024_DYNAMICS]]。</li></ul>'
      '<p>神経活動と行動は別の群で測っています。これを個体の記憶の検証へつなぐには、両方の時刻をそろえ、同じ個体で神経応答とその後の選択を対応付けます。</p></details>'
      '<p><a href="/ja/validation.html#odor-test">元の経験とその後の選択を分けて検証する実験案</a>と、<a href="/ja/action.html#odor-choice">幼虫の公開データで個体差を調べる計算例</a>を用意しました。</p>',
      '<p><strong>The order of experiences matters.</strong> Imagine training adult fruit flies with two odors. Odor A is paired with an electric shock. Odor B is presented alone. If flies avoid B the next day, which odor would you infer was paired with shock?</p>'
      '<p>Yang and colleagues presented a reminder odor three times in the training context 24 hours later and tested choice one hour after that. A reminder of A restored avoidance of A. <strong>Flies reminded of B avoided B.</strong> Each behavioral data point averages two groups trained with reciprocal odor assignments. Comparisons with a novel odor or a change in reminder context showed little evidence of the same avoidance (Figures 1 and 5, Extended Data Figure 5)[[YANG2026_REMINDERS]].</p>'
      '<div class="key"><p><strong>Our inference.</strong> Treating the avoided odor as the original pairing would misidentify it in the group reminded of B. Predict the training association before the reminder. Score the choice under each reminder separately.</p></div>'
      '<h3>Why might a model predict an individual well?</h3>'
      '<p><strong>Baseline preference.</strong> Churgin and colleagues measured preference between two odors in adult flies, then recorded activity in olfactory projection neurons in the same individuals. The association between differential responses and preference held in 22 test flies distinct from the 47 used for fitting (Figure 2, supplement 1)[[CHURGIN2025_PREFERENCE]]. Behavior was measured first. A next step is to predict future choices.</p>'
      '<p><strong>Propensity to learn.</strong> Smith and colleagues reversed the odor pairing. Individual learning scores before and after reversal were positively correlated (53 flies, correlation coefficient <i>r</i> = 0.31, Figure 1e).[[SMITH2022_REVERSAL]] Differences that persist across odor assignments could help a model predict behavior.</p>'
      '<details class="method-details"><summary>Recalculate the learning correlation under different movement criteria</summary>'
      '<p>We reimplemented the Figure 1e analysis using the <a href="https://doi.org/10.5281/zenodo.4458572">position tracks and analysis code</a> from Smith and colleagues. For each phase, compare the proportion of time on one side before and after conditioning. Divide the change by the largest possible shift in that direction from baseline to obtain the learning score.[[SMITH2022_REVERSAL]]</p>'
      '<p>Using the archived rule, the Pearson correlation for 53 flies was <i>r</i>(51) = 0.311, two-sided <i>p</i> = 0.0236. Our approximate 95% confidence interval from the Fisher transformation was 0.044 to 0.536, assuming independence across flies. The <i>p</i> value is unadjusted for multiple comparisons.</p>'
      '<p>The archived code checks post-training distance per fly and pre-training distance as a vector. Applying the threshold (500 in recorded units) per fly in both periods gave <i>r</i> = 0.314 for 52 flies. Including all 70 flies with paired scores regardless of distance gave <i>r</i> = 0.147. A replication should prespecify which movement levels qualify for inclusion.</p>'
      '<p><a href="/assets/examples/reversal.py" download>Save the script</a> and run <code>python3 reversal.py individualityLearningV2.zip</code> with NumPy and SciPy 1.9 or later.</p></details>'
      '<details class="method-details"><summary>Timing of odor re-exposure and neural measurements</summary>'
      '<p>Huang and colleagues used two initially attractive odors. After training, they presented both odors again without shock and measured an output neuron (α3) of the mushroom body, a brain region involved in memory. They compared the difference between responses to the odors relative to the difference five minutes after training.</p>'
      '<ul><li>When re-exposure began at 10 minutes, the response difference at 35 minutes was larger than in controls without re-exposure (Figure 5k).[[HUANG2024_DYNAMICS]]</li>'
      '<li>At three hours, flies with early re-exposure resembled controls. Flies with re-exposure starting at two hours showed a smaller difference (Figure 5j).[[HUANG2024_DYNAMICS]]</li></ul>'
      '<p>Neural recordings and behavioral tests used separate groups. To test individual memory, align both times across conditions and link a neural response to the subsequent choice of the same fly.</p></details>'
      '<p>See the <a href="/validation.html#odor-test">proposed tests of training history and later choice</a> and <a href="/action.html#odor-choice">a worked example using public larval data</a>.</p>'),
    s('preservation',
      '保存方法の成果と機能復元の条件',
      'Preservation results and requirements for functional recovery',
      '<p>アルデヒド安定化凍結保存（ASC）は、固定した組織の微細構造を保つ方法です。2015年の研究では、最終条件のウサギ8例と良好に処理できたブタ1例などを顕微鏡で評価しました。画像から神経突起やシナプスを追跡できました。ここで評価したのは形態です。[[SDSWEA5J]]</p>{{preservation}}<p>生理機能や学習済みの記憶の復元につなげるには、保存前後の変化を測ります。その変化が機能の予測をどれだけ左右するかを調べます。微細構造の保持、必要な状態の保持、情報の読み出し、機能の検証は、それぞれ独立した到達点です。[[REPORTFINAL]]</p>'
      '<p><a href="/ja/experiments/#preserve">組織と記憶の実験ノート</a>では、組織の縮み、スパインの形、RNA量を別々に扱います。学習した場所を選べるかを確かめる試験までたどれます。</p>',
      '<p>Aldehyde-stabilized cryopreservation (ASC) preserves the ultrastructure of chemically fixed tissue. The 2015 study examined, among other preparations, eight rabbits under the final protocol and one successfully processed pig. Neurites and synapses could be traced in the images. The study evaluated morphology.[[SDSWEA5J]]</p>{{preservation}}<p>To work toward recovering physiological function and learned memories, measure what preservation changes and how those losses affect functional prediction. Retaining ultrastructure, retaining necessary states, reading out information and validating function are separate milestones.[[REPORTFINAL]]</p>'
      '<p>The <a href="/experiments/#preserve">tissue and memory notes</a> treat tissue shrinkage, spine geometry and RNA abundance separately. Follow them through to a test of choosing a learned location.</p>'),
    s('learning-rules', '学習則の同定と未知条件での検証', 'Learning-rule identification and tests on unseen conditions', '<p><strong>学び続けるモデルには、現在の重みだけでなく、その変わり方Gが必要です。</strong>学習中の神経活動・行動の経過に、候補となる規則を合わせる研究があります。初期の重みθ、規則のパラメーターψ、観測の較正φは分けて扱います。</p><ul><li><strong>人工回路からの回復：</strong>Mehtaらは、回路構造を一致させた人工モデルで既知の規則を回復し、ノイズや観測細胞の不足も検査しました。生物では18匹のハエの選択行動へ適用し、重み減衰を含む候補を評価しています。後の時点への予測が悪い個体もあり、生物の唯一のGを同定した結果ではありません。[[NEW_MEHTA2024]]</li><li><strong>候補を一つに絞り過ぎない：</strong>Confavreuxらは、活動と重みの条件を満たす規則の族をスパイキングモデルで探索しました。似た活動を異なる規則が生み、fSBIの分布は必ずしも真のベイズ事後分布ではありません。[[NEW_CONFAVREUX2023]]</li><li><strong>生物の介入で制約する：</strong>Higeらのハエ実験では、匂いとドーパミン神経の活性化による抑圧が、刺激の順序とキノコ体の区画に依存しました。一つの共通規則を全区画へ当てはめる前に、こうした違いを検査できます。[[NEW_HIGE2015]]</li></ul><p><strong>本サイトの実験案：</strong></p><ol><li>正解Gの分かる人工回路を観測モデルHへ通し、ノイズ・欠測・構造誤りを変えます。観測信号の予測、重みの推移、規則の回復を別々に採点します。</li><li>次にキノコ体などの構造・介入の情報を制約とし、学習中の神経・行動の経過で複数のGを推定します。回路構造、初期重み、観測変換、規則族の仮定を残します。</li><li>モデル選択に使わない報酬条件の変更、消去、逆転学習、保持期間で予測を比べます。評価中はGのパラメーターを固定し、そのGによる重みの更新を許します。評価の答えでGを再調整しません。</li><li>未知条件への予測が再現すれば、同じ個体の保持・忘却・再学習を長期に比較し、<a href="/ja/future.html#route-integration">身体とつなぐルート3</a>へ進みます。候補が区別できなければ、予測が分かれる測定・介入を追加します。全候補が外れれば、構造・初期重み・観測モデル・規則族を見直します。</li></ol><p class="small">この経路は研究提案です。人工回路での規則回復、ハエの限定課題への適合、全脳の長期学習、既得記憶の復元は、別々に検証します。</p>', '<p><strong>A model that keeps learning needs G, the rule for changing its weights.</strong> Learning-rule inference fits candidate rules to neural or behavioural trajectories during learning. Keep initial strengths θ, rule parameters ψ and observation calibration φ distinct.</p><ul><li><strong>Recovery in artificial circuits:</strong> Mehta et al. recovered known rules in models with matched circuit architecture and tested noise and incomplete recordings. Their biological application evaluated candidates including weight decay against choices from 18 flies. Some flies had poor predictions for later observations; this does not identify a unique biological G.[[NEW_MEHTA2024]]</li><li><strong>Retain alternative rules:</strong> Confavreux et al. searched families satisfying activity and weight constraints in spiking models. Different rules can produce similar activity, and fSBI does not necessarily return a true Bayesian posterior.[[NEW_CONFAVREUX2023]]</li><li><strong>Constrain rules with biological interventions:</strong> Hige et al. found that depression induced by pairing odour and dopamine-neuron activation depended on stimulus order and mushroom-body compartment. These differences can test assumptions of a shared rule.[[NEW_HIGE2015]]</li></ul><p><strong>Our proposed experiment:</strong></p><ol><li>Pass artificial circuits with known G through observation model H, varying noise, missingness and structural errors. Score observed-signal prediction, weight trajectories and rule recovery separately.</li><li>Use structural and intervention evidence from a circuit such as the mushroom body to constrain candidates. Fit multiple G models to learning trajectories, recording assumptions about architecture, initial weights, observation mapping and rule families.</li><li>Reserve changed reward conditions, extinction, reversal learning and retention intervals for evaluation. Freeze G\'s parameters during evaluation while allowing G to update the weights. Do not refit G using evaluation answers.</li><li>If predictions reproduce under unseen conditions, compare retention, forgetting and relearning over longer periods in the same individual, then enter <a href="/future.html#route-integration">route 3 with a body</a>. If candidates remain indistinguishable, add measurements or interventions where predictions diverge. If all fail, revisit architecture, initial weights, observation models and rule families.</li></ol><p class="small">This is a research proposal. Known-rule recovery in artificial circuits, fitting limited fly tasks, long-term whole-brain learning and recovery of previously acquired memories each require separate validation.</p>'),
    s('glossary',
      '用語解説',
      'Glossary',
      '{{glossary}}',
      '{{glossary}}'),
])

page('progress',
     '到達点を、実験の範囲で読む',
     'Read progress at the scale of the experiment',
     '脳全体の構造，局所回路の機能，身体を含む行動。それぞれの対象と検証内容を比較し，公開した基準で採点する成果を確かめます。',
     'Compare the scope and tests behind whole-brain structure, local circuit function and embodied behaviour. Identify which findings meet the published achievement criteria.', [
    s('maps',
      'コネクトームの対象範囲と再構成の精度',
      'Connectome coverage and reconstruction accuracy',
      '<div class="tbl"><table><thead><tr><th>研究</th><th>対象と成果</th><th>解釈するときの境界</th></tr></thead><tbody><tr><td>Cook et al., 2019</td><td><i>C. elegans</i>の雌雄同体と雄について、全身の神経系を対象とするコネクトーム。[[ADD192]]</td><td>複数個体の観測と一部の外挿を組み合わせた図です。一個体を漏れなく測った記録ではありません。</td></tr><tr><td>Winding et al., 2023</td><td>雌の初齢ハエ幼生1個体の脳、3,016ニューロン。[[ADD209]]</td><td>脳への入力を含む数です。腹側神経索全体や成体は対象外です。</td></tr><tr><td>FlyWire, 2024</td><td>雌成体ハエ1個体の脳、139,255ニューロンと再構成済みニューロン間の約5,450万の化学シナプス。[[ADD196]]</td><td>シナプス5個以上を持つ有向ニューロン対を辺とすると、134,181ニューロン間の2,700,513接続です。シナプス数と辺数を区別します。腹側神経索や電気シナプス、学習履歴は含みません。</td></tr><tr><td>H01, 2024</td><td>手術で得た人の側頭皮質約1 mm³。57,180細胞のうち、ニューロンは16,087個、グリアは32,315個。[[UCZQB8EG]]</td><td>1患者の局所組織です。再構成の多くは自動処理で、領域を横断する神経突起は境界で切れます。</td></tr><tr><td>MICrONS, 2025</td><td>1匹のマウス視覚野で活動記録と電子顕微鏡像を対応付け。活動の推定ユニーク数75,909に対し、手動で構造に対応付けたニューロンは15,439個。[[6TNZ57MZ]]</td><td>75,909は複数回の撮影を統合した推定数で、同時記録数でも全数の対応完了でもありません。校正の範囲にも制限があります。</td></tr><tr><td>BANC / MaleCNS, 2026</td><td>それぞれ雌・雄成体の脳と腹側神経索を結ぶ、独立した中枢神経系データ。[[ADD199]][[ADD188]]</td><td>撮像範囲、残る断片、シナプス検出・校正の範囲が異なります。この配線図に同じ個体の活動と学習記録を対応付けると、記憶との関係を調べられます。</td></tr></tbody></table></div>{{scopes}}<p>比較では、細胞とニューロン、シナプスの検出と接続先の同定、撮像と人手による校正を分けます。データの版、欠損領域、誤接続の程度を確認してから、モデルの入力に使います。</p>',
      '<div class="tbl"><table><thead><tr><th>Study</th><th>Scope and result</th><th>Boundary of the interpretation</th></tr></thead><tbody><tr><td>Cook et al., 2019</td><td>Whole-animal nervous-system connectomes of hermaphrodite and male <i>C. elegans</i>.[[ADD192]]</td><td>Composite reconstructions combine observations from several animals and some extrapolation, rather than exhaustively measuring one individual.</td></tr><tr><td>Winding et al., 2023</td><td>The brain of one female first-instar fly larva: 3,016 neurons.[[ADD209]]</td><td>The count includes inputs to the brain. It does not cover the complete ventral nerve cord or the adult nervous system.</td></tr><tr><td>FlyWire, 2024</td><td>One adult female fly brain: 139,255 neurons and about 54.5 million chemical synapses between reconstructed neurons.[[ADD196]]</td><td>At a threshold of at least five synapses per directed neuron pair, the graph has 2,700,513 connections among 134,181 neurons. Synapse counts and edge counts differ. The ventral nerve cord, electrical synapses and learning history are outside this reconstruction.</td></tr><tr><td>H01, 2024</td><td>About 1 mm³ of surgically resected human temporal cortex: 57,180 cells, including 16,087 neurons and 32,315 glia.[[UCZQB8EG]]</td><td>Local tissue from one patient, with largely automated reconstruction and neurites truncated at volume boundaries.</td></tr><tr><td>MICrONS, 2025</td><td>Activity and electron microscopy in one mouse\'s visual cortex. The estimated 75,909 unique recorded neurons are distinct from the 15,439 neurons manually matched to EM.[[6TNZ57MZ]]</td><td>The activity count combines several scans; it is neither a simultaneous recording count nor a count of completed structural matches. Proofreading also has restricted coverage.</td></tr><tr><td>BANC / MaleCNS, 2026</td><td>Independent female and male adult central nervous-system resources linking brain and ventral nerve cord.[[ADD199]][[ADD188]]</td><td>Imaging coverage, residual fragments, synapse detection and proofreading differ. Linking these wiring maps to activity and learning records from the same individuals would allow tests of their relation to memory.</td></tr></tbody></table></div>{{scopes}}<p>Distinguish cells from neurons, synapse detection from identifying connected partners, and imaging from manual proofreading. Check dataset version, missing regions and reconstruction errors before using a connectome as model input.</p>'),
    s('models',
      'コネクトームから機能を予測する',
      'Predicting function from connectivity',
      '<p><strong>Shiuら（2024）</strong>は，ハエ脳の接続情報を使う漏れ積分発火（LIF）モデルを作りました。味覚による摂食開始と触角のグルーミングを予測し，特定の活性化・抑制実験と照合しています。全脳規模の接続を使うことと，全機能の検証は別です。[[V4GV7JAJ]]</p><p><strong>Lappalainenら（2024）</strong>は，局所の視覚系再構成を組み合わせた合意コネクトームを使います。シナプス数と伝達の符号を制約に，オプティカルフロー推定でモデルを最適化しました。その後，26件の既存研究の神経応答と比較しています。活動記録を教師データにはしていませんが，課題情報は学習に使っています。FlyWireの個別接続を使うShiuモデルとは表現が異なります。[[XMYSQXY8]]</p><p><strong>CurrierとClandinin（2025）</strong>は、ハエ視葉の実測応答と接続からの予測を比較しました。比較的強い入力が予測情報を多く担う一方、接続の似かよいだけでは詳細な応答を十分説明できませんでした。入力の除外は計算上の操作であり、弱い接続を生物から取り除いてよいという結果ではありません。[[PWIYMZP7]]</p><p><strong>マウス視覚野の基盤モデル</strong>は、多個体の活動から事前学習し、新しい個体の追加記録で調整した後に、新しい種類の視覚刺激への予測を改善しました。コネクトームからの復元とは異なる方法です。<strong>ZAPBench</strong>は、幼生ゼブラフィッシュ1匹の全脳規模カルシウムイメージングの蛍光信号で、時間と刺激条件を分けた予測比較を行います。論文で評価したモデルはコネクトームを入力に使っておらず、個体間の汎化試験でもありません。2025年の論文では、活動を記録した同じ個体のEM撮像を終え、コネクトームを再構成・手動校正中と報告しています。対応付けが完成すれば、同一個体の構造と活動を組み合わせた検証の候補になりますが、コネクトームの完成や個体特異的な機能再現を実証した結果ではありません。目的の違う評価を組み合わせることが、次の検証を設計する手掛かりになります。[[ADD197]][[FHPYMIG8]]</p>{{fidelity}}'
      '<p><strong>本サイトでの計算再現</strong>\u3000<a href="/ja/experiments/replay.html">糖を感知する21細胞から残る活動を計算</a>し、<a href="/ja/experiments/calibration.html">シナプスの強さを調整した後の介入予測</a>を比べます。元の計算に一致することと、別の入力にも予測が通用することを順に確かめます。</p>',
      '<p><strong>Shiu et al. (2024)</strong> used fly-brain connectivity in a leaky integrate-and-fire (LIF) model. Predictions of taste-triggered feeding initiation and antennal grooming were compared with specific activation and inhibition experiments. Brain-scale wiring and validation of every function remain distinct.[[V4GV7JAJ]]</p><p><strong>Lappalainen et al. (2024)</strong> used a consensus connectome assembled from local visual-system reconstructions. Synapse counts and transmission signs constrain a model optimized for optic-flow estimation. They then compared its neural responses with 26 existing studies. Neural activity was not used as a training target, but task information was. This representation differs from Shiu’s FlyWire neuron-specific model.[[XMYSQXY8]]</p><p><strong>Currier and Clandinin (2025)</strong> compared measured fly optic-lobe responses with connectivity-based predictions. Relatively strong inputs carried a large share of predictive information, while connectivity similarity did not adequately explain detailed response properties. Removing inputs was a computational analysis, not evidence that weak biological connections can safely be discarded.[[PWIYMZP7]]</p><p>A <strong>mouse visual-cortex foundation model</strong> improved predictions for new stimulus types after pretraining on several animals and adapting to recordings from a new individual. This is distinct from reconstruction using a connectome. <strong>ZAPBench</strong> compares predictions of brain-wide calcium activity from one larval zebrafish using held-out times and stimulus conditions. The models evaluated in the paper do not use a connectome, and the test does not establish cross-individual generalization. The 2025 paper reports completed EM imaging of the same animal used for activity recording, with connectome reconstruction and manual proofreading in progress. Completed correspondence would support testing with paired structure and activity from one individual; the paper does not establish a completed connectome or individual-specific functional reproduction. These different evaluation targets help define complementary experiments.[[ADD197]][[FHPYMIG8]]</p>{{fidelity}}'
      '<p><strong>Site replication.</strong> <a href="/experiments/replay.html">Compute the remaining activity from 21 sugar-sensing cells</a>, then <a href="/experiments/calibration.html">compare intervention predictions after recalibrating synaptic strength</a>. Test computational agreement first and transfer to other inputs next.</p>'),
    s('visual-cortex-wiring',
      '視覚野の配線から、応答の似た細胞を見分けられますか', 'Which visual neurons respond alike, and what can their wiring tell us?',
      '<p>Dingらは、1匹のマウスの視覚野で、電子顕微鏡で確認したシナプスと映像に対する応答を対応付けました。250本の新しい映像に対する応答相関は、活動記録で学習したモデルで推定しました。別のマウスで映像を繰り返し見せ、相関の推定法を照合しています。[[DING2025_WIRING]]</p>'
      '<p>比較の鍵は、軸索と樹状突起が5 µm以内に近づいても、シナプスが見つからなかった細胞対です。解析対象の興奮性細胞では、この対照群よりもシナプスのある対で、推定した応答相関が平均して高くなりました。[[DING2025_WIRING]]</p>'
      '<p>Cossellらは別の実験で、生体内で視覚応答を測った細胞を脳切片で再同定しました。マウス17匹の一次視覚野第2/3層で、向きを区別した細胞対520組のうち75組に結合を検出しました。興奮性シナプス後電位の振幅を測ると、相手への作用の強さも比べられます。[[COSSELL2015_STRENGTH]]</p>'
      '<p>配線に記録する情報を選ぶため、本サイトでは<a href="/ja/experiments/partners.html">送り手の応答を接続相手から補う計算</a>と、<a href="/ja/experiments/targets.html#strength">強い結合を一つ見逃す影響の試算</a>を分けました。</p>'
      '<p><strong>次の実験では、</strong>同じ領域で突起が近づいた細胞対を比べます。5 µm以内で軸索と樹状突起が並走する長さに、シナプスの有無を加えると予測は改善するでしょうか。細胞と映像を先に分け、学習から外した細胞同士で、別の映像を繰り返し見たときの応答相関を予測します。改善が見られたら、電気的な強さまで加える効果を調べます。</p>',
      '<p>Ding and colleagues paired electron microscopy of synapses with visual responses in one mouse. They estimated response correlations for 250 new videos using a model trained on activity recordings. Repeated recordings in separate mice tested the estimation procedure.[[DING2025_WIRING]]</p>'
      '<p>The controls were pairs whose axons and dendrites came within 5 µm of each other without a detected synapse. Among the excitatory cells analysed, pairs with synapses had higher predicted response correlations on average.[[DING2025_WIRING]]</p>'
      '<p>In a separate experiment, Cossell and colleagues matched visually characterized neurons to cells in brain slices. In layers 2/3 of primary visual cortex from 17 mice, they detected connections in 75 of 520 directed pairs. Measuring the amplitude of excitatory postsynaptic potentials allowed them to compare electrical strengths.[[COSSELL2015_STRENGTH]]</p>'
      '<p>To decide what to record about the wiring, we ask separately how well <a href="/experiments/partners.html">recipients predict a sender’s response</a> and <a href="/experiments/targets.html#strength">how much one missed strong connection can matter</a>.</p>'
      '<p><strong>In the next experiment,</strong> restrict the comparison to nearby pairs in the same area. Does synapse presence improve on the length over which branches travel within 5 µm of one another? Split cells and videos before training. Use pairs of held-out cells to predict correlations during repeated presentations of new videos. If performance improves, test the additional benefit of electrical strength.</p>'),
    s('odor-model',
      'ハエの脳モデルに新しい匂いの対応を学ばせる',
      'Teaching a fly brain model a new odor association',
      '<p>Asisのプレプリント（第1版）では、成虫1匹の脳の配線を使ったモデルに学習則を組み込みました。特定の匂いの入力と罰を表す信号を組み合わせると、その入力で回避の指標が大きく変わりました。組み合わせを逆にすると、大きく変わる入力も入れ替わりました（図1、2）。[[ASIS2026_ODOR]]</p>'
      '<p>指標は回避と接近に関わる出力細胞の発火率の差です。同じモデルで乱数を変えた5回の計算を比べています。接続を採用するシナプス数の下限を変えると、変化の大きさや寄与する細胞群も変わりました（表S1）。[[ASIS2026_ODOR]]</p>'
      '<p><strong>新しい学習と、元の経験を分けます。</strong>このモデルを、新しい対応を学ぶ仕組みを調べる対照に使えます。元の個体が覚えた対応を調べるには、学習後に測った状態からモデルを始めます。正解を伏せたまま、<a href="/ja/validation.html#odor-test">どちらの匂いを学んだかを予測します</a>。その成績を、学習前の状態から始めた場合と比べます。</p>',
      '<p>In a preprint (v1), Asis added a learning rule to a model based on the wiring of one adult fly brain. Pairing an odor input with a punishment signal produced a large change in an avoidance index for that input. Switching the pairing switched which input showed the larger change (Figures 1 and 2).[[ASIS2026_ODOR]]</p>'
      '<p>The index is a firing-rate difference between output neurons associated with avoidance and approach. The five runs varied noise in the same model. Changing the minimum synapse count for including a connection affected both the size of the shift and which cells contributed to it (Table S1).[[ASIS2026_ODOR]]</p>'
      '<p><strong>How can we use this result?</strong> It provides a control for studying how a model learns a new association. To test the original fly’s experience, initialize the model from its measured post-training state. <a href="/validation.html#odor-test">Predict the pairing with the answer concealed</a> and compare performance with initialization from the same fly’s pre-training state.</p>'),
    s('embodiment',
      '身体・環境と連動するモデルの成果と限界',
      'Results and limits of models interacting with bodies and environments',
      '<p>BAAIWormは、<i>C. elegans</i>の136ニューロンと身体・環境を閉ループで結び、誘引源へ向かうジグザグ移動を扱うモデルです。全302ニューロン・全行動が対象ではありません。活動相関に合わせた結合の学習と、簡略化した感覚入力・神経から筋への変換を使います。感覚から行動、再び感覚へという循環を検証する一歩です。[[ADD203]]</p><p>Eon Systemsが2026年に公開したハエのデモは、既存の脳モデル・視覚モデル・身体モデルを統合しています。同社の技術説明には、下行ニューロンから運動への対応を人が選んだ点、模倣学習による制御、内部ダイナミクスの検証不足が記載されています。Carboncopiesも「アップロード」と呼ぶための検証不足を指摘しています。ここでは<strong>身体を含むモデル統合</strong>として位置付け、個体の記憶や全内部状態の復元とは区別します。[[EON]][[CCFLY]]</p>'
      '<p>運動が終わった時点にも、これから届く感覚があります。<a href="/ja/experiments/feedback.html">泳ぎと画面の動きを結んだモデル</a>では、身体から環境へ送った指令と、視覚で処理している信号のどちらを残すと次の泳ぎが合うかを試せます。</p>',
      "<p>BAAIWorm couples 136 <i>C. elegans</i> neurons with a body and environment to study zigzag movement toward an attractant. It does not cover all 302 neurons or all behaviours. Connections are optimized against activity correlations, with simplified sensory input and a learned neural-to-muscle readout. It is a step toward evaluating the sensation–action feedback loop.[[ADD203]]</p><p>Eon Systems' 2026 fly demonstration integrates existing brain, vision, and body models. Its technical description identifies manually selected descending-neuron mappings, imitation-learned controllers, and missing validation of internal dynamics. Carboncopies also questions whether the evidence warrants the term “upload.” This guide treats the result as <strong>embodied model integration</strong>, distinct from recovery of an individual's memories and complete internal state.[[EON]][[CCFLY]]</p>"
      '<p>Sensory information may still be in transit when movement ends. A <a href="/experiments/feedback.html">model of swimming and visual feedback</a> lets you test how pending movement and visual processing affect the next swim.</p>'),
    s('interfaces',
      '神経インターフェースの成果と適用範囲',
      'Neural-interface findings and scope',
      '<p>神経プロテーゼは、局所の信号と個別学習から実用的な出力を得る研究です。発話の例では、同じ「言葉を出す」システムでも、文字の復号と音声の逐次生成で評価対象が異なります。</p><div class="tbl"><table><thead><tr><th>研究</th><th>示したこと</th><th>条件</th></tr></thead><tbody><tr><td>Willett et al., 2023</td><td>発話を試みる活動から、大語彙の文章を実時間に文字化。[[ADD195]]</td><td>ALSの参加者1名。画面で提示した未学習文を用い、日々の記録・較正を行いました。</td></tr><tr><td>Card et al., 2024</td><td>短い較正から始め、学習を継続して会話利用へ進展。[[ADD204]]</td><td>ALSの参加者1名。初日の30分較正は50語条件で、大語彙には追加学習を行いました。</td></tr><tr><td>Littlejohn et al., 2025</td><td>発話企図から音声と文字を逐次生成。[[ADD202]]</td><td>オンライン実証は脳幹梗塞後の参加者1名。80 msは更新間隔で、一般文の音声開始までの遅延中央値は1.12秒です。</td></tr></tbody></table></div><p>WBEに関連するのは、信号の長期安定性、個人に合わせた推定、閉ループでの出力評価です。これらは発話を試みる局所活動の復号であり、全脳や任意の記憶の読み出しではありません。</p><p>海馬プロテーゼでは、本人のCA3からCA1への活動関係をモデル化し、刺激する8名のうち短期記憶課題は7名、遅延再認課題は6名で評価しました。無刺激・ランダム刺激との比較は、モデルに基づく介入を検証する参考になります。個人の記憶を別の人や機械へ移した研究ではありません。[[JHS9IFXX]]</p>',
      '<p>Neuroprosthetics derive useful outputs from local neural signals and individual training. Speech systems illustrate why decoding text and generating streaming audio need different evaluation measures.</p><div class="tbl"><table><thead><tr><th>Study</th><th>Demonstrated capability</th><th>Conditions</th></tr></thead><tbody><tr><td>Willett et al., 2023</td><td>Real-time, large-vocabulary text decoding from attempted speech.[[ADD195]]</td><td>One participant with ALS; held-out prompted sentences, with daily recordings and calibration.</td></tr><tr><td>Card et al., 2024</td><td>Brief initial calibration followed by continued training and conversational use.[[ADD204]]</td><td>One participant with ALS. The first day\'s 30-minute calibration used a 50-word vocabulary; large-vocabulary use required further training.</td></tr><tr><td>Littlejohn et al., 2025</td><td>Streaming speech and text from attempted speech.[[ADD202]]</td><td>Online demonstration in one participant after brainstem stroke. The 80 ms value is an update interval; median audio-onset latency for general sentences was 1.12 seconds.</td></tr></tbody></table></div><p>The WBE-relevant lessons concern long-term signal stability, individual adaptation and closed-loop output evaluation. These systems decode local activity associated with attempted speech, rather than reading an entire brain or arbitrary memories.</p><p>A hippocampal prosthesis modelled each person\'s CA3-to-CA1 activity and delivered stimulation in eight participants; seven contributed to the short-term memory task and six to delayed recognition. Comparisons with no stimulation and random stimulation provide an example of testing model-based interventions. Memories were not transferred to another person or machine.[[JHS9IFXX]]</p>'),
    s('latest',
      '2026年の論文・データの公開状況',
      'Publication and data status in 2026',
      '<p>BANCの査読論文、MaleCNSの論文・公開データと、Mohintaらによる2026年10月の幼生ハエ中枢神経系の初稿は、資料の段階が異なります。最後の資料はプレプリントで、初齢幼生の中枢神経系を8 nm等方ボクセルで撮像し、自動再構成を提供しています。多くは未校正で、完全に人手校正したのは腹側神経索の24ニューロンです。完成した全コネクトームとして扱わず、再構成・校正法を試す基盤として読む必要があります。[[ADD199]][[ADD188]][[MALEDATA]][[ADD213]]</p><p>この節の論文・データの出版状況は2026年11月4日に確認しました。プレプリントの版、正式出版日、データ更新日は分けて記録します。</p>',
      "<p>The peer-reviewed BANC paper, the MaleCNS paper and dataset, and Mohinta et al.'s October 2026 draft larval fly CNS resource have different publication and reconstruction status. The last is a preprint providing 8 nm isotropic imaging and automated reconstruction of a first-instar CNS. Most reconstruction remains unproofread; 24 ventral nerve cord neurons were completely proofread. Treat it as a resource for testing reconstruction and proofreading, not a completed connectome.[[ADD199]][[ADD188]][[MALEDATA]][[ADD213]]</p><p>Publication and dataset status in this section were checked on 4 November 2026. Record preprint version, formal publication date and dataset updates separately.</p>"),
])

page('carboncopies',
     'Carboncopies Foundationの研究',
     'Carboncopies Foundation research',
     'WBEを測定・同定・検証の課題として進めるための、ロードマップ、開発基盤、ベンチマークを紹介します。',
     'A guide to the roadmap, development platform, and benchmarks for treating WBE as a measurement, identification, and validation problem.', [
    s('mission',
      '現在の研究の柱',
      'Current research pillars',
      '<p>Carboncopies Foundationは、媒体に依存しない心の実現を長期的な目標に掲げ、WBEに必要な研究を支援しています。公式研究ページでは、測定データを実行可能なモデルへ変換する方法と、その結果の検証を重視しています。本サイトはyasufumi-nakataが編集する個人サイトです。Carboncopies Foundationは公開資料の引用元として扱っており、本サイトの発行主体・監修者ではありません。団体による公式見解や承認を表すものではありません。[[CCFAQ]][[CCRESEARCH]]</p>{{carboncopies}}<div class="cards"><article class="card"><h3>Brain Emulation Challenge</h3><p>正解が既知の回路から仮想計測データを作り、復元方法を比較します。</p></article><article class="card"><h3>BrainGenix</h3><p>モデル構築・実行・実験を扱う開発基盤です。製品としての完成や生物のアップロード達成を意味しません。</p></article><article class="card"><h3>WBE Roadmap</h3><p>2008年のロードマップを起点に、技術の更新と必要な研究を継続的に整理しています。</p></article></div>',
      '<p>Carboncopies Foundation supports research toward substrate-independent minds, with WBE as a technical pathway. Its research page emphasizes converting measurements into executable models and validating the results. This is a personal site edited by yasufumi-nakata. Carboncopies Foundation is cited as a source of public material, not presented as the site’s publisher or editorial supervisor. This account does not represent an official statement or endorsement by the Foundation.[[CCFAQ]][[CCRESEARCH]]</p>{{carboncopies}}<div class="cards"><article class="card"><h3>Brain Emulation Challenge</h3><p>Generate virtual measurements from known circuits and compare reconstruction methods.</p></article><article class="card"><h3>BrainGenix</h3><p>A development platform for models, execution, and experiments; its existence does not establish a finished upload system.</p></article><article class="card"><h3>WBE Roadmap</h3><p>An ongoing update of technical requirements and research needs, building on the 2008 roadmap.</p></article></div>'),
    s('challenge',
      'Brain Emulation Challengeの検証設計',
      'Validation design of the Brain Emulation Challenge',
      '<p>生物の脳では「本当のパラメーター」をすべて知ることができません。人工的に作った回路なら、正解を保管したまま観測だけを参加者に渡せます。仮想的な構造・活動の計測からモデルを復元し、構造、ダイナミクス、行動・入出力の複数の尺度で比較する設計です。[[CCCHALLENGE]]</p><ol class="plain"><li>正解の回路と課題を固定し、評価データを分離します。</li><li>観測の解像度、ノイズ、欠損、取得費用を変えます。</li><li>複数の復元手法を同じ情報条件で比較します。</li><li>人工回路で有効だった仮定を、生物のデータで別途検証します。</li></ol><p>上の手順は公式構想を踏まえた本サイトの実験設計案です。人工回路での成功は、実際の脳に必要な状態変数がすべて選べたことを保証しません。</p>',
      '<p>We cannot know every true parameter of a biological brain. A synthetic circuit allows ground truth to be retained while participants receive only observations. The Challenge reconstructs models from virtual structural and activity measurements and compares structure, dynamics, and behavioural or input–output performance.[[CCCHALLENGE]]</p><ol class="plain"><li>Fix the ground-truth circuit and task, reserving evaluation data.</li><li>Vary resolution, noise, missingness, and measurement cost.</li><li>Compare reconstruction methods under matched information budgets.</li><li>Test assumptions that worked in synthetic circuits against biological data.</li></ol><p>These steps are this guide\'s experimental design proposal informed by the official concept. Success on synthetic ground truth does not guarantee that every necessary biological state variable was represented.</p>'),
    s('roadmap',
      'ロードマップの公表状況',
      'Roadmap publication status',
      '<p>2026年11月4日の公式ロードマップページでは、忠実度と顕微鏡技術の論文が掲載され、逆問題や概念実証システムは今後の公開項目として案内されています。これは継続中の研究計画です。[[CCROADMAP]]</p><div class="tbl"><table><thead><tr><th>資料</th><th>技術的な要点</th><th>位置付け</th></tr></thead><tbody><tr><td>Linssen &amp; Koene, 2025</td><td>モデルの詳細度や計算費用の選択を、複数階層の機能テストに結び付けます。</td><td>技術評価に関する理論的提案。実現可能性を仮定して議論し、WBEの成功や必要十分な標準検査を実証した論文ではありません。[[XKB4CG64]]</td></tr><tr><td>Collins, Huffman &amp; Koene, 2025</td><td>哺乳類全脳の接続解析に向け、撮像方式・膨張率・保存量などを比較します。</td><td>査読された見通し論文。多数の装置を並列運用する試算を含み、総工程の達成実績や確定費用ではありません。[[EVWH7H32]]</td></tr><tr><td>Inverse Problem / Proof of Concept Systems</td><td>同定と実証系の課題です。</td><td>公式ページ上の今後の項目。[[CCROADMAP]]</td></tr></tbody></table></div>',
      '<p>On 4 November 2026, the official roadmap listed published work on fidelity and microscopy, with inverse problems and proof-of-concept systems listed as upcoming topics. It is an ongoing research programme.[[CCROADMAP]]</p><div class="tbl"><table><thead><tr><th>Source</th><th>Technical contribution</th><th>Status</th></tr></thead><tbody><tr><td>Linssen &amp; Koene, 2025</td><td>Relates model detail and computational cost to functional tests at several levels.</td><td>A theoretical proposal for technical evaluation. It assumes feasibility for its argument; it does not demonstrate successful WBE or a necessary-and-sufficient standard test suite.[[XKB4CG64]]</td></tr><tr><td>Collins, Huffman &amp; Koene, 2025</td><td>Compares imaging, expansion and storage for mammalian whole-brain connectomics.</td><td>A peer-reviewed perspective including hypothetical parallel operation of many instruments, rather than an achieved end-to-end workflow or a firm total cost.[[EVWH7H32]]</td></tr><tr><td>Inverse Problem / Proof of Concept Systems</td><td>Identification and demonstration-system questions.</td><td>Upcoming topics on the official page.[[CCROADMAP]]</td></tr></tbody></table></div>'),
    s('participate',
      '公式資料から研究に参加する',
      'Use the official research resources',
      '<p><a href="https://carboncopies.org/Research/BrainGenix/About/">BrainGenix</a>、<a href="https://carboncopies.org/Research/BrainGenix/Challenge/Overview/">Challenge概要</a>、<a href="https://carboncopies.org/Research/Roadmap/About/">Roadmap</a>を起点に、現在公開されている実験・ソフトウェアの条件を確認してください。利用できる機能や実行環境は更新され得ます。[[CCBRAINGENIX]][[CCCHALLENGE]]</p><p>公開Zoteroライブラリーは、直接WBEを扱う論文に加え、システム同定、神経プロテーゼ、記憶、計測技術をたどる入口になります。本サイトの文献探索もこの一覧を起点の一つにしています。収録されていること自体は、各論文の結論やアップロードの実現可能性を保証しません。[[CCLIBRARY]]</p>',
      '<p>Start with <a href="https://carboncopies.org/Research/BrainGenix/About/">BrainGenix</a>, the <a href="https://carboncopies.org/Research/BrainGenix/Challenge/Overview/">Challenge overview</a>, and the <a href="https://carboncopies.org/Research/Roadmap/About/">roadmap</a>. Check the currently released experiments and software requirements; capabilities and execution environments can change.[[CCBRAINGENIX]][[CCCHALLENGE]]</p><p>The public Zotero library links direct WBE work with system identification, neural prosthetics, memory, and measurement research. It was one starting point for this guide\'s literature search. Inclusion in the library does not itself validate a paper\'s conclusions or the feasibility of uploading.[[CCLIBRARY]]</p>'),
])

page('validation',
     '「再現できた」を検証する',
     'Testing whether an emulation is correct',
     '成功条件を先に決め、学習に使わなかった条件と介入で評価します。見た目の似た行動だけでは、内部の対応は決まりません。',
     'Define success first, then evaluate on held-out conditions and interventions. Similar-looking behaviour alone does not identify the internal mechanism.', [
    s('levels',
      '全脳エミュレーションの評価項目',
      'Whole-brain emulation evaluation criteria',
      '<p>本サイトでは、以下を<strong>研究設計のチェック項目</strong>として提案します。共通の合格点が定まった認証規格ではありません。対象機能に応じて忠実度を定め、予測の一致と機構の識別を分けて評価します。[[XKB4CG64]][[274IXB72]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>対象</th><th>問い</th><th>評価の例</th></tr></thead><tbody><tr><td>構造</td><td>細胞・接続・型が対応しますか。</td><td>欠損、偽の結合、過分割・誤併合と、その下流への影響。</td></tr><tr><td>活動</td><td>未知の刺激への応答が対応しますか。</td><td>時系列、状態遷移、時間尺度、繰り返し測定で得る予測性能の上限。</td></tr><tr><td>因果応答</td><td>同じ介入で同じ変化が起こりますか。</td><td>刺激・抑制・切断条件を学習に使わず比較。</td></tr><tr><td>個体特異性</td><td>元の個体を他個体・平均モデルよりよく予測しますか。</td><td>対応付けと計算予算をそろえ、個体差と試行間変動を分離。</td></tr><tr><td>学習・記憶</td><td>その個体が獲得した内容が保持されますか。</td><td>未学習個体、学習内容の異なる個体、保持・再学習・忘却との比較。</td></tr><tr><td>身体・環境</td><td>感覚と運動の循環でも対応しますか。</td><td>身体の制御器を固定した比較、環境・遅延を変えた評価。</td></tr></tbody></table></div></div>{{validation}}',
      '<p>These are proposed research-design checks, not an established certification standard. Define fidelity for the target function and distinguish predictive agreement from identification of mechanisms.[[XKB4CG64]][[274IXB72]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Target</th><th>Question</th><th>Example evaluation</th></tr></thead><tbody><tr><td>Structure</td><td>Do cells, connections and types correspond?</td><td>Missing or false edges, split/merge errors and downstream effects.</td></tr><tr><td>Activity</td><td>Do responses match for unseen stimuli?</td><td>Time series, state transitions, timescales and a repeat-measurement noise ceiling.</td></tr><tr><td>Causal response</td><td>Does the same intervention produce the same change?</td><td>Stimulation, suppression and lesion conditions excluded from fitting.</td></tr><tr><td>Individual specificity</td><td>Is the original individual predicted better than other-individual or average models?</td><td>Matched registration and computational budgets; separate individual and trial variation.</td></tr><tr><td>Learning and memory</td><td>Is information acquired by that individual retained?</td><td>Untrained and differently trained individuals, retention, relearning and forgetting.</td></tr><tr><td>Embodiment</td><td>Does correspondence survive a sensorimotor loop?</td><td>Fixed body controllers; varied environments and delays.</td></tr></tbody></table></div></div>{{validation}}'),
    s('human-validation',
      '人で取得できる比較データと、主張できる範囲',
      'Human comparison data and the limits of inference',
      '<p>死後の全脳取得を想定する場合、同じ人から生理データを取り直すことはできません。以下は本サイトの計画案です。生前記録を「全脳の正解」とみなさず、実際に測れた観測量にモデルの出力を対応付けます。期間・反復数・領域の一律な必要値は未確立です。試験的な反復記録から信頼性と個体差を見積もり、δ・εを判定できる個体数・セッション数を事前に設計します。</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>対象</th><th>確保する比較資料の例</th><th>限界と、行わない主張</th></tr></thead><tbody><tr><td>構造</td><td>同一個体の脳画像、取得後の組織の一部を別法で確認した記録、対応付けの誤差。</td><td>粗い画像の一致だけで全シナプスや全分子状態の正しさは認定しません。</td></tr><tr><td>活動</td><td>反復した感覚・認知課題でのEEG/MEG・fMRIなど。臨床目的で得られる頭蓋内記録がある場合はその範囲。</td><td>モデルを同じ計測の観測量へ変換して照合します。集団信号の一致を全細胞の活動一致に置き換えません。</td></tr><tr><td>因果応答</td><td>刺激入力への反応と、適切な審査・同意の下で利用できる刺激・臨床介入記録。</td><td>動物の抑制・切断と同等の介入集合は得られません。観察だけの関連を脳内の因果機構の同定と呼びません。</td></tr><tr><td>個体特異性</td><td>同じ課題を反復した複数セッションと、条件をそろえた複数個体の比較データ。</td><td>領域・細胞型・集団の対応で比較し、測れない個体差や単一例から一般的な識別性能を主張しません。</td></tr><tr><td>学習・記憶</td><td>内容と時点を記録した学習課題、独立した遅延想起・忘却・再学習の評価。</td><td>答えをモデル調整に渡さず評価します。選択した課題の成功を、人生の全記憶の復元へ広げません。</td></tr><tr><td>身体・環境</td><td>感覚フィードバック・遅延・環境を変えた操作課題と、その入出力記録。</td><td>同じ入出力条件で比較します。限られた模擬身体の一致は元の身体全体の再現を示しません。</td></tr></tbody></table></div></div><p><strong>試料条件を混ぜません。</strong>H01は手術で切除した局所組織、ASCの主要実証は動物の灌流固定を含む条件です。人の死後全脳への適用や、記憶に必要な情報の保持を直接示しません。人への計画では、取得までの経過時間・終末期の状態・固定方法と、どの構造・分子情報の損失を検証したかを記録します。[[UCZQB8EG]][[SDSWEA5J]]</p><p>研究倫理の審査、同意、試料提供の制度は、ここでは制度論としてではなく<strong>データ取得を実行するための前提条件</strong>として扱います。その準備期間を2026〜2035年の記録設計へ組み込み、成立しない比較は2041〜2050年の通過条件から除外せず「未検証」として残します。</p>',
      '<p>When whole-brain acquisition after death is envisaged, physiological recordings cannot subsequently be repeated in the same person. The following is this site\'s proposed design. Prior recordings are not whole-brain ground truth: compare model outputs at the level of the observables actually measured. No universal required duration, repeat count or coverage is established. Use pilot repeated recordings to estimate reliability and individual variation, then plan individuals and sessions that can resolve the prespecified δ and ε.</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Target</th><th>Examples of reference data to secure</th><th>Limit and claim withheld</th></tr></thead><tbody><tr><td>Structure</td><td>Same-person brain images, independent checks on sampled acquired tissue, and registration errors.</td><td>Agreement in coarse images does not certify every synapse or molecular state.</td></tr><tr><td>Activity</td><td>Repeated sensory/cognitive tasks with EEG/MEG or fMRI; the available scope of recordings made for clinical purposes.</td><td>Map simulations to the same measured observables. Matching population signals does not establish matching activity in every cell.</td></tr><tr><td>Causal response</td><td>Responses to controlled inputs and stimulation/clinical-intervention records available under appropriate review and consent.</td><td>These do not reproduce the animal suppression/lesion intervention set. Observational associations do not identify internal causal mechanisms.</td></tr><tr><td>Individual specificity</td><td>Multiple repeat sessions and comparable data from multiple individuals.</td><td>Compare at regional, cell-type or population levels. Do not infer unmeasured differences or general identification performance from one case.</td></tr><tr><td>Learning and memory</td><td>Documented learning content/timing plus independent delayed recall, forgetting and relearning tests.</td><td>Withhold test answers from fitting. Success on selected tasks does not establish recovery of all lifetime memories.</td></tr><tr><td>Body and environment</td><td>Input/output records from tasks varying feedback, delay and environment.</td><td>Match input/output conditions. Limited simulated-body agreement does not reproduce the whole original body.</td></tr></tbody></table></div></div><p><strong>Keep acquisition conditions distinct.</strong> H01 used local surgically resected tissue; central ASC demonstrations used conditions including animal perfusion fixation. Neither directly establishes post-mortem human whole-brain applicability or retention of memory-relevant information. A human plan must record acquisition delay, terminal condition and fixation, and specify tested structural/molecular losses.[[UCZQB8EG]][[SDSWEA5J]]</p><p>Research review, consent and sample-provision arrangements are included here as <strong>prerequisites for executable data collection</strong>, without extending the guide into institutional ethics. Include their lead times in the 2026–2035 recording design. An unavailable comparison remains untested at the 2041–2050 gates; it is not silently waived.</p>'),
    s('individual',
      '「その個体」を再現したかを調べる',
      'Test correspondence to that individual',
      '<p>個体Aの測定から作ったモデルを、Aの<strong>未使用の試行</strong>で評価します。自分のモデルと対照モデルを、同じ条件で比べます。</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>比較するモデル</th><th>調べる違い</th></tr></thead><tbody><tr><td>Aの測定から作ったモデル</td><td>Aの応答をどこまで予測できるか</td></tr><tr><td>他個体のモデル</td><td>Aの情報を使う効果</td></tr><tr><td>細胞型ごとの平均接続モデル</td><td>平均から外れる接続情報の効果</td></tr><tr><td>活動だけのモデル</td><td>構造情報を加える効果</td></tr></tbody></table></div></div><p>脳領域・細胞型の対応、訓練量、計算予算をそろえます。比較条件の違いを、個体情報の効果と混同しないためです。</p>{{individual}}<p><strong>自己モデルの優位性だけでは、記憶の復元とは言えません。</strong></p><ul><li>学習済みの内容を試す場合、その答えを追加学習でモデルへ与えません。</li><li>反復試行から予測の上限を見積もります。</li><li>対象の個体差を測定できる精度があるか、先に確認します。</li><li>未知個体への汎化と、既知個体を特異的に再現することは別に評価します。</li></ul><details><summary>複数個体を比べる設計</summary><p>各個体で、構造と機能の評価用データを対応付けます。成績を次の行列にまとめます。</p><ul><li>行：モデルの由来個体</li><li>列：評価する対象個体</li><li>各欄：そのモデルが対象個体の未使用データを予測した成績</li></ul><p>自己モデルの成績を、他個体モデルの成績と比べます。細胞の対応付けとモデル選択は、評価用データから独立に固定します。</p><p>性・発達段階などの条件をそろえます。帰無仮説下で交換可能な層の中だけで、個体の対応ラベルを置換します。個体数や測定精度が足りなければ、判定を保留します。</p></details><details><summary>現在の資料が支える範囲</summary><p>SchlegelらはFlyWireとhemibrainの2個体・3半球を比較しました。強い接続の多くは保存されていました。一方、細胞数と接続重みには差がありました。撮像範囲、細胞型の対応、再構成誤差も差に寄与します。3半球を3個体とは数えません。構造差を、そのまま機能の許容幅にも使いません。[[ISSUE284_SCHLEGEL2024]]</p><p>MICrONSとZAPBenchの引用対象は、それぞれ1個体です。この複数個体の比較設計を達成した資料ではありません。[[6TNZ57MZ]][[FHPYMIG8]]</p></details><p><strong>必要個体数は、検定の分解能と検出力から決めます。</strong>現在の置換数と、追加が必要な層別の個体数を報告します。計算例は<a href="/ja/validation.html#protocol">検証手順の第6〜8項</a>にまとめます。[[NEW_PHIPSON2010]]</p><p class="small">この比較設計は本サイトの提案です。掲載論文が全手順を達成したという意味ではありません。</p>'
      '<p><a href="/ja/experiments/matching.html">100匹分のモデルを入れ替える比較</a>では、一つの相手に勝つ場合と100候補から元の個体を特定できる場合を分けます。<a href="/ja/experiments/bouts.html">前半から後半を予測する比較</a>では、その魚の後半をモデル選びから外します。</p>',
      '<p>Evaluate a model derived from individual A on A\'s <strong>held-out trials</strong>. Compare its predictions with control models under matched conditions.</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Model</th><th>Comparison question</th></tr></thead><tbody><tr><td>Model derived from A</td><td>How well does it predict A\'s responses?</td></tr><tr><td>Other-individual model</td><td>What does information from A add?</td></tr><tr><td>Cell-type-average wiring model</td><td>What do departures from average wiring add?</td></tr><tr><td>Activity-only model</td><td>What does structural information add?</td></tr></tbody></table></div></div><p>Match regional and cell-type correspondence, training data and compute budgets. This separates individual information from differences in comparison conditions.</p>{{individual}}<p><strong>An own-model advantage alone does not establish memory reconstruction.</strong></p><ul><li>Keep answers to tests of previously learned content out of additional model training.</li><li>Estimate a noise ceiling from repeated trials.</li><li>First establish sufficient precision to measure the relevant individual differences.</li><li>Evaluate generalization to unseen individuals separately from specific reproduction of a known individual.</li></ul><details><summary>Designing a comparison across individuals</summary><p>Pair structural and functional evaluation data within each individual. Assemble a score matrix:</p><ul><li>Rows: the model\'s source individual.</li><li>Columns: the target individual being evaluated.</li><li>Entries: prediction scores for that target\'s held-out data.</li></ul><p>Compare own-model scores with other-model scores. Fix cell correspondence and model selection independently of evaluation data.</p><p>Match conditions such as sex and developmental stage. Permute correspondence labels only within strata that are exchangeable under the null. Insufficient individuals or measurement precision makes the result inconclusive.</p></details><details><summary>What the current sources establish</summary><p>Schlegel et al. compared FlyWire and hemibrain across two individuals and three hemispheres. Many strong connections were conserved. Cell counts and connection weights also varied. Coverage, cell-type matching and reconstruction errors contributed to the differences. Three hemispheres are not three individuals. Structural differences do not directly define functional tolerances.[[ISSUE284_SCHLEGEL2024]]</p><p>The cited MICrONS and ZAPBench resources each concern one individual. They do not establish this multi-individual comparison design.[[6TNZ57MZ]][[FHPYMIG8]]</p></details><p><strong>Set individual counts from test resolution and statistical power.</strong> Report the current permutation count and additional individuals needed per stratum. See <a href="/validation.html#protocol">steps 6–8 of the validation procedure</a> for calculations.[[NEW_PHIPSON2010]]</p><p class="small">This comparison is our proposal. The cited papers do not demonstrate the entire procedure.</p>'
      '<p><a href="/experiments/matching.html">Swap controllers between 100 fish</a> to distinguish beating one rival from identifying the source among 100 candidates. In the <a href="/experiments/bouts.html">early-to-late forecast</a>, the target animal’s later data stay out of model selection.</p>'),
    s('odor-test',
      '学んだ匂いと、手掛かりの後の選択を分けて予測する',
      'Predict the learned pairing and the choice after a reminder separately',
      '<p><strong>本サイトの実験案です。</strong>ハエが避けた匂いには、訓練後に嗅いだ匂いも影響します。[[YANG2026_REMINDERS]] そこで、成虫一匹ずつの学習前後の神経活動を使い、二つの予測を手掛かりの提示前に保存します。評価担当者が訓練の記録と実際の選択を後で照合します。</p>'
      '<ol><li><strong>元の経験を推定します。</strong>匂いAとBのうち、Aが刺激と対になった確率を答えます。学習前の好みと実験日をそろえた各組に、両方の正解が入るよう無作為に割り付けます。提示順も均等にします。各組の中で神経記録と正解の対応を入れ替え、正しく対応させたときの予測誤差と比べます。</li>'
      '<li><strong>一匹ごとの選択を予測します。</strong>A、B、新しい匂いを再提示の候補とし、再提示を省く条件も加えます。各条件でAを選ぶ確率を予測し、実際に割り付けた条件だけを採点します。今度は、同じ組の中で訓練条件も手掛かりも同じ個体同士の記録を入れ替えます。他個体の平均を使う予測とも比べます。</li></ol>'
      '<p><strong>なぜ入れ替える相手を変えるのでしょうか。</strong>最初の問いでは、Aが正解の個体だけで入れ替えると、どの記録にも同じ正解が付きます。次の問いでは逆に、訓練条件の違いだけで当たる分を取り除き、その個体の記録がどれだけ役立つかを調べます。</p>'
      '<details class="method-details"><summary>好み、刺激の残り方、測定誤差をどう見分けますか</summary>'
      '<p>元の好みや学びやすさにも個体差があります。[[CHURGIN2025_PREFERENCE]][[SMITH2022_REVERSAL]] 同じ個体の学習前の活動だけで作る予測を対照にします。さらに匂いと刺激の量をそろえ、時間をずらして対を作らない群を設けます。時間を置いて両群の選択を比べると、刺激を受けた直後の反応と、組み合わせに依存して続く変化を区別できます。</p>'
      '<p>Steaらは、同じ場にいる成虫を一匹ずつ追跡しました。訓練後、糖と結び付いた匂いの側では一度に長くとどまり、電気刺激と結び付いた側では早く離れました（図3、4）。[[STEA2026_CHOICE]] 最後にいた側が同じでも、滞在時間と移動回数で過程を比較できます。移動しなかった個体の扱いも先に決めます。</p>'
      '<p>調整用と評価用は実験日・個体・試験容器を分けます。同じ容器の個体はまとめて扱い、割り付けの単位を保って入れ替えます。試験を繰り返す影響は、最初の試験を遅らせた群と比べます。確率の予測と実際の結果（0か1）の差を二乗し、個体ごとに平均します。予備群のばらつきから、必要な個体数と試験容器数を見積もります。<a href="#protocol">誤差の改善幅と判定手順</a>は事前に決めます。</p></details>'
      '<details class="method-details"><summary>同じ個体の配線を加えるとき、どの情報を使えますか</summary>'
      '<p><strong>これからの選択を予測する段階。</strong>生きた個体で、手掛かりを与える前までの活動を使います。活動だけを使うモデルと、共通の配線図で接続を制約したモデルを同じ個体で比べます。配線図が予測の助けになるかを確かめられます。</p>'
      '<p><strong>個体ごとの配線を調べる段階。</strong>行動を測った後に組織を固定し、<a href="/ja/science.html#measurement">電子顕微鏡で配線を再構成</a>する場合を考えます。共通の配線をその個体の配線に替えて、伏せておいた過去の選択との対応が良くなるかを調べます。モデルの調整に使えるデータ量はそろえます。</p>'
      '<p>この比較には、試験そのものが脳に残した変化も入り得ます。そこで、試験前に取得した別群の構造でも、元の訓練の組み合わせを判別できるか調べます。試験後の構造で過去を推定した成績と、試験前の情報で将来を予測した成績を分けて報告します。</p></details>'
      '<p><strong>次に何を測りますか。</strong>元の組み合わせが分かり、時間を置いても同じ個体の記録が二つの対照を上回るなら、別の集団で確かめます。再現すれば、覚えている期間と再学習を追えます。特定の手掛かりのときだけ差が出るなら、再提示の前後で神経応答を測り、手掛かりによる変化を調べます。</p>'
      '<p>この実験案は<a href="/ja/history.html#score-M3">個体との対応（M3）</a>を試す一歩です。<a href="/ja/history.html#score-M4">学習済み情報の復元（M4）</a>では、保持・忘却・再学習が元の個体と事前に決めた範囲で一致するかを調べ、別チームが追試します。</p>'
      '<p><a href="/ja/action.html#odor-choice">幼虫の公開記録で、他個体との入れ替えと平均の違いを計算する</a></p>',
      '<p><strong>A proposed experiment.</strong> An odor presented after training can influence which odor flies avoid.[[YANG2026_REMINDERS]] Use each adult fly’s neural activity before and after training. Lock two predictions before giving a reminder. An evaluator then compares them with the concealed training record and observed choice.</p>'
      '<ol><li><strong>Infer the original experience.</strong> Given two odors A and B, predict the probability that A was paired with the stimulus. Within blocks matched on baseline preference and experimental day, randomize assignments so both answers occur and balance presentation order. Compare prediction error with the correct links and after shuffling neural records against answers within each block.</li>'
      '<li><strong>Predict individual choice.</strong> Predict the probability of choosing A for each possible reminder (A, B, a novel odor or no reminder). Score only the condition actually assigned. Within each block, now swap records only among flies with the same training assignment and reminder. Also compare with predictions from the mean of other flies.</li></ol>'
      '<p><strong>Why change the swap?</strong> For the first question, shuffling among flies all trained on A preserves every answer. For the second question, holding the pairing fixed removes the advantage of simply recognizing the training condition. We want to measure what the individual record adds.</p>'
      '<details class="method-details"><summary>Controls for preference, recent stimulation and measurement error</summary>'
      '<p>Flies differ in initial preference and propensity to learn.[[CHURGIN2025_PREFERENCE]][[SMITH2022_REVERSAL]] Include predictions based only on the same fly’s pre-training activity. Another group receives equal exposure to odors and stimuli, separated in time to prevent pairing. Comparing delayed choices helps distinguish a short-lived response to stimulation from a persistent change specific to the pairing.</p>'
      '<p>Stea and colleagues tracked individual adults sharing an arena. After training, flies stayed longer per visit on the sugar-associated side and left the shock-associated side sooner (Figures 3 and 4).[[STEA2026_CHOICE]] Even when final positions match, visit durations and crossing counts can distinguish the paths. Prespecify how to handle flies that never cross.</p>'
      '<p>Separate fitting and evaluation by day, animal and arena. Keep flies sharing an arena together and preserve the unit of randomization when shuffling. Estimate the effect of repeated testing with a delayed-first-test group. Score probabilities by squared error against binary outcomes, averaging within each animal. Estimate the numbers of flies and arenas needed from variation in separate pilot data. <a href="#protocol">Prespecify the required improvement in prediction error and the decision procedure</a>.</p></details>'
      '<details class="method-details"><summary>When can we use the individual’s wiring diagram?</summary>'
      '<p><strong>Prospective choice prediction.</strong> Use activity recorded in living flies up to the reminder. Compare an activity-only model and one constrained by a shared wiring diagram on the same test flies. This measures the predictive value of a common anatomical constraint.</p>'
      '<p><strong>Individual wiring.</strong> Suppose tissue is fixed after behavioral testing for <a href="/science.html#measurement">reconstruction by electron microscopy</a>. Replace the common diagram with each fly’s own wiring. Compare the fit to concealed earlier choices, holding the amount of calibration data constant.</p>'
      '<p>The test itself could leave a trace in that anatomy. In a separate cohort sampled before testing, ask whether structure also distinguishes the original training assignments. Report retrospective inference from post-test anatomy separately from forecasts using only pre-test information.</p></details>'
      '<p><strong>What comes next?</strong> If the model identifies the pairing and the individual record beats both controls after a delay, repeat the tests in another cohort. A replicated advantage motivates tests of retention time and relearning. If the advantage depends on a specific reminder, measure neural responses before and after it to isolate the reminder’s contribution.</p>'
      '<p>This design is a first step toward <a href="/history.html#score-M3">individual correspondence (M3)</a>. For <a href="/history.html#score-M4">recovery of learned information (M4)</a>, test whether retention, forgetting and relearning match the original individual within prespecified margins and seek independent replication.</p>'
      '<p><a href="/action.html#odor-choice">Compare swaps and averages using public larval records</a></p>'),
    s('benchmarks',
      '検証用データセットとベンチマーク',
      'Validation datasets and benchmarks',
      '<p><strong>ZAPBench</strong>は、幼生ゼブラフィッシュの71,721個の推定ニューロンから得た、前処理後の<strong>ΔF/F時系列</strong>を予測します。活動動画の時間間隔は914 ms（ボリューム走査は約1 Hz）で、32ステップ先まで、約30秒の予測をMAEで比較します。位置合わせ、細胞のセグメンテーション、蛍光の基準化などを経た信号が評価対象です。[[FHPYMIG8]]</p><p>カルシウム指標の遅い応答は高速な電気活動を平滑化します。未撮像の腹側細胞、過分割・誤併合、近接細胞の蛍光混合も残ります。したがって、ΔF/Fの予測改善だけでは膜電位、個々のスパイク時刻、未撮像細胞の状態の復元まで判定できません。ΔF/Fを直接予測するモデルはその信号で比較し、内部状態を持つ機構モデルは<a href="/ja/science.html#state">観測モデルH</a>を通した予測と照合します。[[FHPYMIG8]]</p><p><strong>Brain Emulation Challenge</strong>は人工回路の正解を使い、観測条件と復元手法の関係を調べる枠組みです。<strong>MICrONS</strong>は局所の生物学的な構造と機能を対応付けます。三者は相補的な足場です。いずれも、その資源だけから個体の記憶転送を認定するものではありません。[[CCCHALLENGE]][[6TNZ57MZ]]</p>',
      '<p><strong>ZAPBench</strong> predicts preprocessed <strong>ΔF/F traces</strong> from 71,721 putative neurons in a larval zebrafish. Activity volumes are recorded every 914 ms, about 1 Hz. Forecasts cover 32 steps, approximately 30 seconds, and are compared by MAE. Evaluation follows alignment, segmentation and fluorescence normalization.[[FHPYMIG8]]</p><p>Slow calcium-indicator responses smooth fast electrical activity. Unimaged ventral cells, segmentation splits/merges and fluorescence mixing remain limitations. Better ΔF/F prediction alone therefore does not establish recovery of voltage, individual spike times or unobserved cells. Direct ΔF/F predictors can be compared in that signal space; mechanistic models with internal states require an <a href="/science.html#state">observation model H</a> for comparison.[[FHPYMIG8]]</p><p>The <strong>Brain Emulation Challenge</strong> uses artificial-circuit ground truth to examine observation and reconstruction choices. <strong>MICrONS</strong> pairs local biological structure and function. These resources are complementary foundations; none by itself certifies transfer of individual memories.[[CCCHALLENGE]][[6TNZ57MZ]]</p>'),
    s('protocol',
      '比較を成立させる実験手順',
      'A protocol for interpretable comparison',
      '<p>以下は、文献の手法を組み合わせた<strong>本サイトの検証計画案</strong>です。掲載論文が全手順を実施済みという意味ではありません。各項目の詳細を開くと、条件と計算例を確認できます。</p><ol class="validation-steps"><li><p><strong>対象・対照・観測条件を固定します。</strong></p><p>何を予測し、何と比べるかを、結果を見る前に定めます。観測モデルの較正も、最終評価データから独立に行います。</p><details><summary>事前登録する項目</summary><p><a href="https://www.cos.io/initiatives/prereg">Open Science Framework（OSF）等への事前登録</a>に、次の項目を残します。</p><ul><li>対象：個体、領域、機能、時間尺度</li><li>評価：使用できる観測、主要指標、独立な実験単位</li><li>仮説：比較する主張、細胞・個体の対応付け</li><li>解析：分割、前処理、除外・欠測の扱い</li><li>判定：δ・εと根拠、検定、多重補正の対象</li><li>規模：標本数、中止規則、モデル乱数の数、置換の抽出回数</li><li>再現：データとコードの版</li></ul><p>既存データでは、すでに見た結果と分析も開示します。</p><p><strong>対照モデル</strong></p><ul><li>単純モデル</li><li>接続をシャッフルしたモデル</li><li>平均モデル</li><li>活動だけのモデル</li></ul><p>対照間で訓練量と計算予算をそろえます。</p></details><details><summary>観測信号をそろえる条件</summary><ul><li>計測法とモデル出力</li><li>照合する信号と単位</li><li>時間間隔と前処理</li><li>観測モデルHと、その較正に使うデータ</li></ul><p>較正φと前処理は、最終評価データを使って調整しません。機構モデルはHを通し、観測信号と比べます。内部状態そのものの復元は、別に検証します。[[FHPYMIG8]]</p></details></li><li><p><strong>優位性と同等性の判定を分けます。</strong></p><p>δは意味のある最小改善量です。εは同等と見なす差の許容幅です。課題上の意味と独立した反復測定を根拠に、事前に定めます。</p><details><summary>δ・εと信頼区間の条件</summary><p><strong>優位性：</strong>高いほどよい指標の差で評価します。差の片側95%信頼下限がδを超えることを求めます。</p><p><strong>同等性：</strong>TOSTを使います。単一の主評価では、各片側の有意水準をα=.05とします。対応する差の90%信頼区間が(−ε,+ε)内に収まることを求めます。</p><p>通常の差の検定が非有意でも、同等性を示したことにはなりません。複数の判定には第7項の補正を適用します。[[ISSUE286_LAKENS2017]]</p></details></li><li><p><strong>予測上限と測定精度を確認します。</strong></p><p>同条件の反復試行から、信号と試行ごとの変動を分けます。補正値に加え、元の単位の絶対誤差と平均的な偏りも報告します。</p><details><summary>使える指標と、判定を保留する条件</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th>方法</th><th>用途と条件</th></tr></thead><tbody><tr><td>CCmax・CCnorm</td><td>反復試行から予測上限と正規化相関を推定します。[[ISSUE286_SCHOPPE2016]]</td></tr><tr><td>r²_ER・ECCI</td><td>独立な刺激条件への反復応答を対象にします。試行変動を補正した近似不偏推定と区間推定です。[[ISSUE286_POSPISIL2021]]</td></tr></tbody></table></div></div><p>r²_ERの推定では、固定した刺激集合と応答の独立性を確認します。分散安定化の仮定とSNRも確認します。</p><ul><li>信号分散の推定が負なら、性能判定を保留します。</li><li>区間が[0,1]全体を覆う場合も、性能判定を保留します。</li><li>相関した隣接時間ビンへ、そのまま適用しません。</li><li>時間依存を扱う方法は、妥当性を別に確かめます。</li></ul></details></li><li><p><strong>予測対象に合わせて評価用データを分けます。</strong></p><p>未知の刺激・介入を、事前に評価用として残します。前処理の調整とモデル選択は、訓練部分の中で行います。</p><details><summary>分割単位と学習則Gの扱い</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th>予測する対象</th><th>評価用に残す単位</th></tr></thead><tbody><tr><td>同じ個体の未来</td><td>連続した時間ブロック</td></tr><tr><td>別セッション</td><td>セッション全体</td></tr><tr><td>未知の個体</td><td>個体全体</td></tr><tr><td>学習則Gの未知条件</td><td>報酬の変更、消去、逆転、保持期間</td></tr></tbody></table></div></div><p>近接時点からの漏れを防ぐため、分割間に間隔を設けます。必要な間隔は、訓練データの自己相関などから定めます。分割で条件分布が変わる場合は、内挿と外挿を区別します。混合モデルを使うだけでは、分割の独立性は確保できません。[[ISSUE286_ROBERTS2017]]</p><p>Gのパラメーターは、評価前に固定します。評価中は、そのGによる重みの更新を許します。与える刺激・報酬と、予測する行動・神経信号を明示します。</p></details></li><li><p><strong>個体・セッション・乱数の変動を分けます。</strong></p><p>ニューロン、試行、乱数を独立個体として数えません。分析法は指標に合わせて選び、区間の被覆確率を確認します。</p><details><summary>階層を扱う分析の具体案</summary><p>本サイトでは、次の混合モデルを一案とします。</p><ul><li>固定効果：モデル条件</li><li>変量効果：個体、個体内のセッション</li><li>別途扱う変動：試行の残差相関、モデル乱数による変動</li></ul><p>分布、リンク関数、区間推定法を指標に合わせます。予備データやシミュレーションで被覆確率を検査します。この階層モデルの選択は、本サイトの提案です。</p></details></li><li><p><strong>個体識別を行列で検定します。</strong></p><p>自己モデルと他個体モデルの成績差を、個体間でまとめます。識別の有意性と、差がδを超えることは別に確認します。</p><details><summary>統計量と、対応ラベルを交換できる条件</summary><p>高いほどよい成績Sについて、モデルiと対象個体jのS_ijを作ります。統計量Tの一例は、次の差を対象個体間で平均したものです。</p><p><code>S_jj − mean_{i≠j}(S_ij)</code></p><p>指標の方向、重み、欠測の扱いを先に固定します。</p><ul><li>帰無仮説下で交換可能な個体の対応ラベルだけを置換します。</li><li>同じ個体の反復・条件・乱数は、依存関係を保ちます。</li><li>性・段階・測定法との交絡が交換可能性を壊す場合は適用しません。</li></ul></details><details><summary>全列挙のp値と、個体数による下限</summary><p>許される配置数Kには、元の対応も含めます。</p><p><code>p = #{π : T_π ≥ T_obs} / K</code></p><p>タイも尾へ数えるため、p≥1/Kです。等号になるのは、観測配置だけが最も極端な場合です。</p><div class="table-wrap"><div class="tbl"><table><caption>非層別の全列挙：K=N!</caption><thead><tr><th>独立個体数N</th><th>配置数K</th><th>最良の場合のp値</th></tr></thead><tbody><tr><td>3</td><td>6</td><td>1/6 ≈ .1667</td></tr><tr><td>4</td><td>24</td><td>1/24 ≈ .0417</td></tr><tr><td>5</td><td>120</td><td>1/120 ≈ .00833</td></tr><tr><td>6</td><td>720</td><td>1/720 ≈ .00139</td></tr></tbody></table></div></div><p><strong>4個体でも、単一片側α=.05には届き得ます。</strong></p><p>層sの個体数をn_sとすると、層内だけの置換数はK=∏n_s!です。</p><div class="table-wrap"><div class="tbl"><table><caption>層内で交換可能な場合の配置数</caption><thead><tr><th>各層の個体数</th><th>配置数K</th><th>最良の場合のp値</th></tr></thead><tbody><tr><td>2 + 2</td><td>2! × 2! = 4</td><td>.25</td></tr><tr><td>3 + 3</td><td>3! × 3! = 36</td><td>≈ .02778</td></tr><tr><td>3 + 4</td><td>3! × 4! = 144</td><td>≈ .00694</td></tr></tbody></table></div></div><p>多重補正との関係は第7項で確認します。[[NEW_PHIPSON2010]]</p></details><details><summary>ランダムに一部の配置を抽出する場合</summary><p>適切な帰無置換設計で、B回の配置をランダムに抽出します。観測値以上の統計量が得られた回数をbとします。</p><p><code>p = (b+1)/(B+1)</code></p><p>b/Bやゼロを報告しません。この式は、抽出方式によって安全側になる場合があります。小さいKでは全列挙を優先します。Bを増やしても、独立個体数は増えません。[[NEW_PHIPSON2010]]</p></details></li><li><p><strong>多重比較の範囲を事前に固定します。</strong></p><p>優位性、同等性、個体識別のどの主張を検証するか定めます。本案ではHolm法で家族内誤り率を.05に管理します。</p><details><summary>補正の扱いと、最大6主張の設計例</summary><ul><li>主要な機能・課題と、その検定集合を事前に固定します。</li><li>TOSTは、2つの片側p値の大きい方を一つのp値として補正します。</li><li>未補正の90%区間だけで、多重補正後の合格とは判定しません。</li><li>探索的な追加課題は、事前指定の判定と分けて報告します。</li></ul><p>取得計画の例では、確認する主張を事前に最大6件とします。最初の最も厳しい閾値にも届くよう、個体数を設計します。</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>主張数</th><th>Holmの最初の閾値</th><th>必要な配置数K</th><th>非層別の個体数下限</th></tr></thead><tbody><tr><td>1</td><td>.05</td><td>20以上</td><td>4個体</td></tr><tr><td>2</td><td>.05/2 = .025</td><td>40以上</td><td>5個体</td></tr><tr><td>6</td><td>.05/6 ≈ .00833</td><td>120以上</td><td>5個体</td></tr></tbody></table></div></div><p>この表は、非ランダムな全列挙検定の分解能下限です。後の閾値は緩むため、最初の判定に対する条件を示しています。</p><p>層別3+3のK=36では、6主張の最初の閾値に届きません。3+4のK=144では、算術上は届き得ます。タイや統計量の対称性は、実際の最小p値を大きくする場合があります。</p><p><strong>N≥5は検出力を保証しません。</strong>主張数が増える場合は、必要な配置数を再計算します。[[NEW_PHIPSON2010]]</p></details></li><li><p><strong>必要個体数と反復数を設計します。</strong></p><p>まず配置数Kの下限を確認します。その後、検出力と区間幅を満たす取得計画を立てます。反復数の増加だけで、個体数不足を解決したとは扱いません。</p><details><summary>取得計画を決める順序</summary><ul><li>予定する層別のKを計算します。</li><li>不足する場合は、各層に必要な追加個体数を示します。</li><li>独立した予備データ等から、変動と欠測を見積もります。</li><li>δ・εに対し、複数の真の差とノイズ条件を仮定します。</li><li>予定する全解析をシミュレーションします。</li><li>個体数・セッション数・反復数を選び、仮定への感度を報告します。</li></ul><p><strong>見積もる変動</strong></p><ul><li>信号、試行、セッション、個体の分散</li><li>自己相関と欠測</li></ul><p><strong>シミュレーションに含める解析</strong></p><ul><li>評価用データの分割</li><li>TOSTと優位性検定</li><li>個体識別の置換検定</li><li>多重比較の補正</li></ul><p>目標例は、検出力80%以上または90%以上です。必要な区間幅も事前に定めます。これらを満たす計画を、想定した条件ごとに評価します。[[ISSUE286_LAKENS2017]]</p><p>独立刺激への応答では、SNRと刺激数・反復数の関係も参考になります。ただし、刺激への応答を検出する検出力は別の量です。個体識別や同等性の検出力へ、そのまま置き換えません。[[ISSUE286_POSPISIL2021]]</p></details></li></ol><p>δとεは課題ごとに決めます。生物学的な反復測定をそろえる前の結果は、探索的なモデル比較として報告します。反復測定でばらつきを確かめてから、個体再現の判定に進みます。</p><details><summary>結果とともに残す情報</summary><ul><li>区間推定と計算費用</li><li>再現できなかった条件と否定的な結果</li><li>追加学習と、計画からの変更</li><li>データとコードの版</li></ul></details>',
      '<p>The following is <strong>our proposed validation plan</strong>, combining methods from the literature. The cited papers do not report completion of the entire procedure. Open each detail panel for conditions and calculations.</p><ol class="validation-steps"><li><p><strong>Fix the target, controls and observation conditions.</strong></p><p>Specify what to predict and compare before inspecting outcomes. Calibrate the observation model independently of final evaluation data.</p><details><summary>Fields to preregister</summary><p>Record the following in an <a href="https://www.cos.io/initiatives/prereg">Open Science Framework (OSF) or similar preregistration</a>:</p><ul><li>Target: individual, region, function and timescale.</li><li>Evaluation: available observations, primary metrics and independent experimental units.</li><li>Hypotheses: claims and cell/individual correspondence.</li><li>Analysis: splits, preprocessing, exclusions and missing-data handling.</li><li>Decisions: δ and ε with their rationale, tests and the multiplicity family.</li><li>Scale: sample counts, stopping rules, model-seed counts and permutation draws.</li><li>Reproduction: data and code versions.</li></ul><p>For existing data, disclose results and analyses already examined.</p><p><strong>Control models</strong></p><ul><li>Simple models.</li><li>Models with shuffled connectivity.</li><li>Average models.</li><li>Activity-only models.</li></ul><p>Match training data and compute budgets across controls.</p></details><details><summary>Conditions for comparing observed signals</summary><ul><li>Measurement modality and model output.</li><li>Comparison signal and units.</li><li>Sampling interval and preprocessing.</li><li>Observation model H and its calibration data.</li></ul><p>Do not tune φ or preprocessing on final evaluation data. Pass mechanistic model states through H to compare observed signals. Test recovery of internal states separately.[[FHPYMIG8]]</p></details></li><li><p><strong>Distinguish superiority from equivalence.</strong></p><p>δ is the minimum meaningful improvement. ε is the tolerated difference for equivalence. Set both in advance from task relevance and independent repeat measurements.</p><details><summary>Margins and confidence intervals</summary><p><strong>Superiority:</strong> use the difference in a higher-is-better metric. Require its one-sided 95% confidence lower bound to exceed δ.</p><p><strong>Equivalence:</strong> use TOST. For a single primary endpoint, set α=.05 for each one-sided test. The corresponding 90% confidence interval for the difference must lie within (−ε,+ε).</p><p>A nonsignificant conventional difference test does not establish equivalence. Apply step 7 when making multiple decisions.[[ISSUE286_LAKENS2017]]</p></details></li><li><p><strong>Check the noise ceiling and measurement precision.</strong></p><p>Separate signal from trial variability using repeats under matched conditions. Report absolute error in the original units and mean bias alongside corrected scores.</p><details><summary>Metrics and inconclusive results</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Method</th><th>Purpose and conditions</th></tr></thead><tbody><tr><td>CCmax and CCnorm</td><td>Estimate a noise ceiling and normalized correlation from repeated trials.[[ISSUE286_SCHOPPE2016]]</td></tr><tr><td>r²_ER and ECCI</td><td>Use repeated responses to independent stimulus conditions. These provide approximately unbiased noise-corrected estimation and an associated interval.[[ISSUE286_POSPISIL2021]]</td></tr></tbody></table></div></div><p>To estimate r²_ER, check the fixed-stimulus set and response-independence assumptions. Also check variance stabilization and SNR.</p><ul><li>Negative estimated signal variance makes performance inconclusive.</li><li>An interval covering all of [0,1] also makes performance inconclusive.</li><li>Do not apply the estimator unchanged to correlated adjacent time bins.</li><li>Separately validate methods that account for temporal dependence.</li></ul></details></li><li><p><strong>Reserve evaluation data for the prediction target.</strong></p><p>Set aside unseen stimuli and interventions in advance. Fit preprocessing and select models within training data.</p><details><summary>Split units and learning-rule G</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Prediction target</th><th>Unit held out</th></tr></thead><tbody><tr><td>The same individual\'s future</td><td>Contiguous time blocks</td></tr><tr><td>A different session</td><td>Whole sessions</td></tr><tr><td>An unseen individual</td><td>Whole individuals</td></tr><tr><td>Unseen learning conditions for G</td><td>Reward changes, extinction, reversal and retention intervals</td></tr></tbody></table></div></div><p>Use gaps between splits to prevent nearby-time leakage. Set them from training-data autocorrelation or comparable evidence. Distinguish interpolation from extrapolation when splitting changes the condition distribution. A mixed model alone does not make the split independent.[[ISSUE286_ROBERTS2017]]</p><p>Freeze G parameters before evaluation. Allow G to update weights during evaluation. Specify the supplied stimuli and rewards, and the behavioural or neural signals to be predicted.</p></details></li><li><p><strong>Separate individual, session and seed variation.</strong></p><p>Do not count neurons, trials or seeds as independent individuals. Choose an analysis suited to the metric and check interval coverage.</p><details><summary>A proposed hierarchical analysis</summary><p>One option in this proposal is a mixed model with:</p><ul><li>Fixed effect: model condition.</li><li>Random effects: individual and sessions nested within individual.</li><li>Additional variation: trial residual correlation and variation across model seeds.</li></ul><p>Choose the distribution, link and interval method for the metric. Check coverage using pilot data or simulations. This particular hierarchical analysis is our proposal.</p></details></li><li><p><strong>Test an individual-identification matrix.</strong></p><p>Summarize own-model advantages over other-model scores across individuals. Test identification significance separately from whether the advantage exceeds δ.</p><details><summary>The statistic and exchangeable correspondence labels</summary><p>Form S_ij for model i predicting target j with a higher-is-better score. One statistic T averages the following difference across targets:</p><p><code>S_jj − mean_{i≠j}(S_ij)</code></p><p>Prespecify score direction, weights and missing-data handling.</p><ul><li>Permute correspondence labels only among individuals exchangeable under the null.</li><li>Preserve dependencies among each individual\'s repeats, conditions and seeds.</li><li>Do not apply the test when sex, stage or measurement confounding invalidates exchangeability.</li></ul></details><details><summary>Exhaustive p-values and individual-count limits</summary><p>Include the original correspondence among K admissible assignments.</p><p><code>p = #{π : T_π ≥ T_obs} / K</code></p><p>Count ties in the tail, so p≥1/K. Equality requires the observed assignment to be uniquely most extreme.</p><div class="table-wrap"><div class="tbl"><table><caption>Unstratified exhaustive testing: K=N!</caption><thead><tr><th>Independent individuals N</th><th>Assignments K</th><th>Best-case p-value</th></tr></thead><tbody><tr><td>3</td><td>6</td><td>1/6 ≈ .1667</td></tr><tr><td>4</td><td>24</td><td>1/24 ≈ .0417</td></tr><tr><td>5</td><td>120</td><td>1/120 ≈ .00833</td></tr><tr><td>6</td><td>720</td><td>1/720 ≈ .00139</td></tr></tbody></table></div></div><p><strong>Four individuals can reach α=.05 for a single one-sided test.</strong></p><p>With n_s individuals in stratum s, within-stratum permutations give K=∏n_s!.</p><div class="table-wrap"><div class="tbl"><table><caption>Assignments when exchangeability holds within strata</caption><thead><tr><th>Individuals per stratum</th><th>Assignments K</th><th>Best-case p-value</th></tr></thead><tbody><tr><td>2 + 2</td><td>2! × 2! = 4</td><td>.25</td></tr><tr><td>3 + 3</td><td>3! × 3! = 36</td><td>≈ .02778</td></tr><tr><td>3 + 4</td><td>3! × 4! = 144</td><td>≈ .00694</td></tr></tbody></table></div></div><p>Step 7 relates these limits to multiplicity correction.[[NEW_PHIPSON2010]]</p></details><details><summary>Randomly sampling assignments</summary><p>Under a valid null-permutation design, randomly draw B assignments. Let b count statistics at least as extreme as the observed value.</p><p><code>p = (b+1)/(B+1)</code></p><p>Do not report b/B or zero. This formula can be conservative, depending on the sampling scheme. Prefer exhaustive testing when K is small. Increasing B does not add independent individuals.[[NEW_PHIPSON2010]]</p></details></li><li><p><strong>Fix the multiplicity family in advance.</strong></p><p>Specify which superiority, equivalence and identification claims to test. This proposal uses Holm correction to control family-wise error at .05.</p><details><summary>Correction and an example with up to six claims</summary><ul><li>Prespecify primary functions, tasks and their family of tests.</li><li>For each TOST, correct the larger of its two one-sided p-values as one p-value.</li><li>An unadjusted 90% interval alone does not establish a multiplicity-adjusted pass.</li><li>Report exploratory tasks separately from prespecified decisions.</li></ul><p>This acquisition example prespecifies at most six confirmatory claims. Design individual counts to reach even the first, most stringent threshold.</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Claims</th><th>First Holm threshold</th><th>Required assignments K</th><th>Unstratified individual-count floor</th></tr></thead><tbody><tr><td>1</td><td>.05</td><td>At least 20</td><td>4</td></tr><tr><td>2</td><td>.05/2 = .025</td><td>At least 40</td><td>5</td></tr><tr><td>6</td><td>.05/6 ≈ .00833</td><td>At least 120</td><td>5</td></tr></tbody></table></div></div><p>This is a resolution bound for a nonrandomized exhaustive test. Later thresholds are less stringent, so the table concerns the first decision.</p><p>Strata of 3+3 give K=36 and cannot reach the first threshold for six claims. Strata of 3+4 give K=144 and can arithmetically reach it. Ties or statistic symmetries can raise the actual minimum p-value.</p><p><strong>N≥5 does not guarantee power.</strong> Recalculate assignment requirements if the family grows.[[NEW_PHIPSON2010]]</p></details></li><li><p><strong>Design individual and repeat counts.</strong></p><p>First check the lower bound on K. Then plan acquisition to meet power and interval-width requirements. More repeats alone do not resolve a shortage of independent individuals.</p><details><summary>Steps for planning acquisition</summary><ul><li>Calculate K for the proposed strata.</li><li>If insufficient, state the additional individuals needed in each stratum.</li><li>Estimate variability and missingness from independent pilot data or comparable evidence.</li><li>Assume several true-effect and noise scenarios for δ and ε.</li><li>Simulate the entire planned analysis.</li><li>Select individual, session and repeat counts; report sensitivity to assumptions.</li></ul><p><strong>Variability to estimate</strong></p><ul><li>Signal, trial, session and individual variance.</li><li>Autocorrelation and missingness.</li></ul><p><strong>Analyses to include in the simulation</strong></p><ul><li>Evaluation-data splitting.</li><li>TOST and superiority tests.</li><li>Permutation tests of individual identification.</li><li>Multiplicity correction.</li></ul><p>Example targets are at least 80% or at least 90% power. Prespecify the required interval width as well. Evaluate whether the design meets these targets under each assumed scenario.[[ISSUE286_LAKENS2017]]</p><p>SNR-based stimulus/repeat calculations can inform experiments with independent stimulus responses. Power to detect stimulus tuning is a different quantity. It cannot substitute for power for individual identification or equivalence.[[ISSUE286_POSPISIL2021]]</p></details></li></ol><p>Set δ and ε for each task. Report early results as exploratory model comparisons. Use repeated biological measurements to quantify variability before judging individual emulation.</p><details><summary>Information to retain with the results</summary><ul><li>Intervals and compute costs.</li><li>Unreproduced conditions and negative results.</li><li>Additional fitting and deviations from the plan.</li><li>Data and code versions.</li></ul></details>'),
    s('negative',
      '予測誤差に基づく測定項目の見直し',
      'Revising measurements based on prediction errors',
      '<p>モデルが失敗した条件は、次の測定を選ぶ手掛かりです。伝達強度、受容体、適応、神経修飾などの情報を追加した場合と、既存モデルから除いた場合を比較します。要素どうしの組合せも調べ、追加の順序だけで結論が決まらないようにします。</p><p>追加測定による改善が独立した条件でも再現し、費用に見合うなら、その測定を次の優先項目にします。改善しなければ、測定の質、モデルの形、評価課題の感度を見直します。これは本サイトが提案する反復手順です。</p><p><strong>具体的な追加・省略条件：</strong>接続のみのモデル、受容体・ペプチド情報を追加したモデル、測定可能なグリア状態・調節を加えたモデルを比較します。学習データ量、調整回数、計算予算を揃え、追加自由度だけで有利にならないようにします。分子ラベルを入れ替えた対照と、追加した機構を一つずつ除く対照を置きます。評価は未使用の刺激、想起、介入、時間尺度で行い、改善の区間と追加費用を報告します。これは下記の生物学的知見を動機とした本サイトの設計案で、実施済みの全脳実験ではありません。[[ISSUE283_RANDI2023]][[ISSUE283_WILLIAMSON2025]]</p>',
      '<p>Failure conditions help choose the next measurement. Compare adding information about transmission strength, receptors, adaptation or neuromodulation with removing corresponding components from an existing model. Test selected combinations so that conclusions do not merely reflect the order of additions.</p><p>Prioritise an added measurement when its benefit persists on independent conditions and justifies its cost. Otherwise revisit measurement quality, model form and the sensitivity of the evaluation. This is the iterative procedure proposed by this site.</p><p><strong>Concrete additions and omissions:</strong> Compare a wiring-only model with versions adding receptor/peptide information and measurable glial states or modulation. Match training data, tuning attempts and compute budgets so that extra flexibility alone does not confer an advantage. Include shuffled molecular labels and removal of each added mechanism. Evaluate held-out stimuli, recall, interventions and timescales, reporting uncertainty and added costs. This is a proposed design motivated by the biological findings below, not a completed whole-brain experiment.[[ISSUE283_RANDI2023]][[ISSUE283_WILLIAMSON2025]]</p>'),
])

page('future',
     '実現への研究ルート：次の一歩が、その先を開く',
     'Research routes: each next step opens a path forward',
     'コネクトーム、活動、実行と身体の相互作用。三つの入口から研究を進め、同じ個体の記憶と学習を確かめる全工程へつなげます。',
     'Begin with wiring, activity, or execution and body interaction. Connect these research routes into a workflow that tests the same individual’s memory and learning.', [
    s('routes',
      '3つの研究ルートと共通の取得基盤',
      'Three research routes and a shared acquisition foundation',
      route_details('ja'),
      route_details('en')),
    s('bci-calibration',
      '非侵襲の脳計測で、別の日にも本人の応答を予測できるか',
      'Can non-invasive recordings predict the same person’s responses on another day?',
      """<p>Saturnin Pugnetは2026年の論考『Phase Lock』で、脳とコンピューターをつなぐインターフェース（BCI）の進歩を二つの軸で捉えています。一つは装置が何を読み取れるか、もう一つは新しい利用者に合わせるのにどれだけ時間がかかるかです。著者は、非侵襲センサー、訓練データ、モデルをともに改良して、読み取れる情報の限界を調べるよう提案しています。[[PUGNET2026_PHASE_LOCK]]</p>
      <p>記録を増やす効果を調べた例があります。Banvilleらの2025年のプレプリントは、公開8データセット（84人）を使い、見た画像の特徴を1試行ずつ脳活動から推定しました。調べた範囲では、同じ人の訓練試行を増やすと精度が上がりました。参加者数を増やす効果は多くの条件で小さく、この比較では訓練に参加した人を評価しました。[[BANVILLE2025_IMAGES]]</p>
      <h3>本人の記録を増やす効果を確かめる実験案</h3>
      <ol><li>装置と総記録時間をそろえ、少人数を長く記録した場合と、多人数を短く記録した場合でモデルを訓練します。両方を、共通の新しい参加者で評価します。</li>
      <li>各参加者の初日の記録でモデルを調整し、別の日に初めて見せる画像を候補から選ぶ正答率を測ります。調整に使う時間を変え、本人用の調整を省いた場合や、画像と脳信号の対応を試行間で入れ替えた場合と比べます。</li>
      <li>別の日にも本人用の調整による改善が続けば、次は参加者ごとに異なる画像の組を覚えてもらいます。後日、片方を手掛かりにもう片方を思い出してもらい、本人が実際に選んだ画像と予測を照合します。改善が消えた場合は、日をまたいだ信号の変化や調整時間を調べます。</li></ol>
      <p>現在の出発点となる手書き・言語の実験は、<a href="/ja/history.html#bci-handwriting">2021年と2023年の年表</a>にあります。</p>""",
      """<p>In his 2026 essay <cite>Phase Lock</cite>, Saturnin Pugnet asks two questions about brain–computer interfaces (BCIs). What can a device read, and how much calibration does each new user need? He proposes improving non-invasive sensors, training data and models together to find the limits of what can be read.[[PUGNET2026_PHASE_LOCK]]</p>
      <p>A 2025 preprint by Banville et al. examined how the amount of recording affects decoding. Across eight public datasets (84 people), the authors predicted features of a viewed image from a single trial of brain activity. Within the range tested, more training trials from the same person improved decoding. Adding participants yielded little benefit in most settings. That comparison evaluated people who were also in the training set.[[BANVILLE2025_IMAGES]]</p>
      <h3>A proposed test of the value of recording each person for longer</h3>
      <ol><li>Hold the device and total recording time fixed. Train one model on longer recordings from fewer people and another on shorter recordings from more people. Evaluate both on the same new participants.</li>
      <li>Calibrate each model on a participant’s first day. On another day, measure how often it selects the image the participant saw from a set of candidates, using previously unseen images. Vary the calibration time and compare accuracy with two controls. Omit personal calibration in one and shuffle image–signal pairings across trials in the other.</li>
      <li>If personal calibration still improves predictions on the later day, test recall next. Have each participant learn a different set of image pairs. On a later day, cue one image and compare predictions with the partner image that person actually selects. If the advantage disappears across days, examine changes in the signal and the time needed for recalibration.</li></ol>
      <p>The <a href="/history.html#bci-handwriting">2021 and 2023 timeline entries</a> describe the handwriting and language experiments that motivate this comparison.</p>"""),
    s('timeline2050',
      '研究段階と検証計画の対応',
      'Research stages and validation plans',
      '<p>三つのルートと取得基盤を，以下の4段階へつなぎます。Mは検証実験，Rは継続する研究課題です。2050年への年次計画は<a href="/ja/history.html#roadmap2050">評価計画</a>に示します。</p>' + crosswalk('ja') + progress_summary('ja'),
      '<p>Connect the three routes and acquisition foundation through the four stages below. M identifies validation experiments and R continuing research tasks. See the <a href="/history.html#roadmap2050">review plan</a> for the years toward the 2050 challenge.</p>' + crosswalk('en') + progress_summary('en')),
    s('gates',
      'M1〜M4の実験と達成基準',
      'M1–M4 experiments and achievement criteria',
      '<p>長期的な目標を、検証可能なマイルストーンへ分けます。以下は本サイトの研究戦略案です。2008年のロードマップ、最新の総説、Carboncopiesの更新計画を参照しつつ、達成の判定は個別の実験に置きます。[[9B7EMU3K]][[REPORTFINAL]][[CCROADMAP]]</p>{{roadmap}}<div class="table-wrap"><div class="tbl"><table><thead><tr><th>マイルストーン</th><th>必要な比較と成果物</th><th>次へ進む判定</th><th>現在の根拠</th></tr></thead><tbody><tr><td>M1：復元手法を検査する</td><td>既知の人工回路と観測モデルHを用い、観測の種類・数、欠測、ノイズを変えます。Hを通した信号の予測誤差と、観測前の状態・介入応答の誤差を分けます。点推定と近似事後分布を比較し、区間の被覆確率、事前分布・乱数への感度を公開します。Gを推定する実験では、規則と重みの推移の回復も採点します。</td><td>未知の回路・刺激・介入で事前基準を満たし、誤った確信やモデル不適合を検出。別実装でも再現。観測信号の高得点だけで内部状態やGの同定を認定しません。</td><td>人工モデルの同定、神経動態の近似事後推定、既知Gの回復、Challengeが足場です。この全条件は、確認した文献の範囲では未充足です。[[274IXB72]][[ISSUE285_GONCALVES2020]][[NEW_MEHTA2024]][[CCCHALLENGE]]</td></tr><tr><td>M2：コネクトームに必要な精度を絞る</td><td>各モデルが表現できる単位で接続を変更し、固定試験または再同定試験の感度曲線を公開します。課題・誤差の単位・学習情報・調整可能な値を記録します。</td><td>C0を再現し、指定した推定条件で予測を許容幅内に保つ範囲を示します。異なる表現・課題では感度の傾向の一般性を検査します。同じ数値の許容範囲を比較する場合は共通尺度を事前に定義します。</td><td>ShiuとLappalainenは接続の表現、対象課題、最適化する値が異なります。共通の取得精度は未確定です。[[V4GV7JAJ]][[XMYSQXY8]]</td></tr><tr><td>M3：元の個体との対応を示す</td><td>各独立個体の構造・活動・介入を対応付け、他個体・平均モデルと識別行列で比較します。本案の最大6主張についてHolmの最初の閾値にも届くよう、非層別の全列挙なら独立5個体以上を設計下限とします。層別ならK=∏n_s!≥120を確認し、検出力に必要な個体を追加します。哺乳類の細胞型・領域・集団表現の対応は評価用データから独立に固定します。</td><td>未知介入での自己モデルの優位性がδを超え、測定誤差と階層変動を含む区間・補正済み検定で確認できること。タイ・交絡・精度不足を点検し、未達なら不足する層別個体数と追加取得計画を示します。事前指定した同等性基準も満たし，別チームが追試します。</td><td>MICrONSは構造・活動対応、ハエの複数コネクトームは構造変動の根拠です。ZAPBenchの同一個体コネクトームは再構成中と報告されています。MICrONSとZAPBenchはそれぞれ1個体で、M3全体の達成ではありません。[[6TNZ57MZ]][[ISSUE284_SCHLEGEL2024]][[FHPYMIG8]][[NEW_PHIPSON2010]]</td></tr><tr><td>M4：学習済みの情報を評価する</td><td>学習内容の異なる個体と対照個体で、復元後の独立した想起課題を比較。</td><td>答えの追加学習なしで、保持・忘却・再学習の個体差が事前の許容幅で対応。情報損失を評価し，別チームが追試します。</td><td>本サイトの文献範囲では未達成です。エングラム研究は必要な測定を考える手掛かりです。[[LP5F3H2Q]]</td></tr></tbody></table></div></div><p>δと許容幅の決め方は<a href="/ja/validation.html#protocol">検証手順</a>を参照してください。M4も単独で全脳エミュレーションの完成を認定する条件ではなく、個体の記憶について主張するための検証課題です。</p>',
      '<p>Break the long-term goal into testable milestones. The following is this site\'s proposed strategy, informed by the 2008 roadmap, a recent technical review and Carboncopies\' update programme; decisions belong to individual experiments.[[9B7EMU3K]][[REPORTFINAL]][[CCROADMAP]]</p>{{roadmap}}<div class="table-wrap"><div class="tbl"><table><thead><tr><th>Milestone</th><th>Required comparison and output</th><th>Decision to advance</th><th>Present evidence</th></tr></thead><tbody><tr><td>M1: audit reconstruction methods</td><td>Use known artificial circuits and observation model H, varying observation type/count, missingness and noise. Separate error after H from error in latent states and intervention responses. Compare point estimates with approximate posteriors; report interval coverage and prior/seed sensitivity. When inferring G, also score rule and weight-trajectory recovery.</td><td>Meet prespecified criteria on unseen circuits, stimuli and interventions; detect false certainty or model mismatch; reproduce in another implementation. High observed-signal scores alone do not certify identification of internal states or G.</td><td>Artificial-model identification, approximate neural-model posteriors, known-rule recovery and the Challenge provide foundations. The reviewed evidence does not meet this complete set of conditions.[[274IXB72]][[ISSUE285_GONCALVES2020]][[NEW_MEHTA2024]][[CCCHALLENGE]]</td></tr><tr><td>M2: narrow required connectome precision</td><td>Vary connectivity at units represented by each model and publish fixed-parameter or refit sensitivity curves. Record tasks, error units, training information and adjustable quantities.</td><td>Reproduce C0 and identify the prediction-preserving range under the specified estimation regime. Across representations and tasks, test generality of sensitivity trends. Prespecify a common scale before comparing identical numerical tolerances.</td><td>Shiu and Lappalainen differ in connectivity representation, task and optimized quantities. A common acquisition tolerance remains undetermined.[[V4GV7JAJ]][[XMYSQXY8]]</td></tr><tr><td>M3: establish individual correspondence</td><td>Pair structure, activity and interventions in each independent individual; compare own, other-individual and average models in an identification matrix. To reach the first Holm threshold for up to six claims, use at least five independent individuals as the resolution floor for an unstratified exhaustive test. With strata, require K=∏n_s!≥120 and add individuals as needed for power. Fix mammalian cell-type, regional or population correspondence independently of evaluation data.</td><td>Confirm an own-model advantage exceeding δ under unseen interventions, using intervals and corrected tests accounting for measurement error and hierarchical variation. Check ties, confounding and precision; if insufficient, report additional individuals needed per stratum and an acquisition plan. Meet prespecified equivalence criteria and replicate with another team.</td><td>MICrONS supports structure–activity pairing; fly connectome comparisons document structural variation. ZAPBench reports same-individual connectome reconstruction in progress. MICrONS and ZAPBench each concern one individual; neither establishes all of M3.[[6TNZ57MZ]][[ISSUE284_SCHLEGEL2024]][[FHPYMIG8]][[NEW_PHIPSON2010]]</td></tr><tr><td>M4: test previously learned information</td><td>Differently trained and control individuals; independent recall after reconstruction.</td><td>Prespecified correspondence in retention, forgetting and relearning without training the model on the test answers. Assess information loss and replicate with another team.</td><td>Unachieved in this review\'s scope. Engram research helps identify candidate measurements.[[LP5F3H2Q]]</td></tr></tbody></table></div></div><p>See the <a href="/validation.html#protocol">validation protocol</a> for setting δ and tolerances. M4 alone would not certify completed WBE; it addresses claims about an individual\'s memory.</p>'),
    s('assumptions',
      '研究結果に応じた計画の見直し',
      'Revising the plan in response to research results',
      '<p><strong>作業仮説：</strong>固定後にも残る構造・分子情報に、再現したい長期記憶や個体差に十分な情報が含まれるかを検証します。この十分性は、構造保存の成功や研究者の見解だけでは確立しません。[[SDSWEA5J]][[ADD210]]</p><ul><li>構造だけでは介入の予測が足りない場合は、機能記録や分子情報を追加し、改善を測ります。</li><li>個体固有の接続を使っても平均モデルを上回らない場合は、課題の感度とモデルの形を検査します。一般的な機能について平均情報で足りる可能性も結果として残します。</li><li>人工回路で通用した方法が生物で崩れる場合は、仮想データの仮定を見直します。</li></ul><p>人工回路と小型動物・局所回路を往復し、同じ検証がより広い領域で維持されるかを調べます。種を並べた順番を、そのまま人への成功保証や実現年へ変換しません。</p>',
      '<p><strong>Working hypothesis:</strong> test whether structure and molecular information surviving fixation retain enough information about the long-term memories and individual differences of interest. Preserved anatomy and expert opinion do not establish sufficiency.[[SDSWEA5J]][[ADD210]]</p><ul><li>If structure alone fails on intervention predictions, add functional or molecular observations and measure the benefit.</li><li>If individual wiring does not outperform an average model, inspect task sensitivity and model form. Report the possibility that average information is sufficient for the tested generic function.</li><li>If a method succeeds on artificial circuits but fails on biology, revise the synthetic-data assumptions.</li></ul><p>Iterate between artificial circuits, small animals and local circuits, then test whether correspondence survives greater anatomical coverage. A sequence of species is not a guarantee or a timetable for human WBE.</p>'),
    s('scaling',
      '撮像と計算の量を試算する',
      'Explore imaging and computation scale',
      '<p>撮像量と計算量を分けて考えます。下の計算機では異方的なボクセルも指定できます。たとえば1 mm³、10×10×10 nm、1 byte/voxelなら無圧縮画像は1 PBです。これは幾何学的な例であり、必要な解像度や実際の保存量を推定した値ではありません。</p><p>圧縮、索引、通信、冗長保存、前処理、校正、学習、細胞内の区画計算は含みません。実費を見積もるときは撮像方式と試料条件ごとの値を確認します。[[EVWH7H32]]</p>{{calculator}}' + acquisition_calculator('ja') + '<p>速度qは、1台当たり・月当たりの<strong>拡大前の組織体積</strong>です。追加の稼働割合uは、qにまだ含まれていない休止だけを表します。qが休止込みの実測速度ならu=1です。u=1は実機の稼働率100%を保証しません。</p><div class="tbl"><table><thead><tr><th>初期値</th><th>根拠と稼働割合の扱い</th></tr></thead><tbody><tr><td>EM：q=0.3、200台</td><td>表1の投影値です。u=1で表の撮像期間を再計算します。本文の「4台・稼働率65%・1 mm³を37日」は、1月=30.44日なら約0.206 mm³/月/台で、表の0.3とは一致しません。0.3にu=0.65を掛ける場合は、原表の確定補正ではなく、追加の休止を仮定する感度分析です。</td></tr><tr><td>ExLSFM：q=802÷4.5³ ≈ 8.8、333台</td><td>802は拡大後の体積速度です。2倍拡大試料を10日で撮像した実演を出発点に、4.5倍拡大との仮想的な組合せへ換算しています。初期値u=1はその経過時間を基準とします。長期の保守・休止を追加する場合だけuを下げます。次に確かめるのは、4.5倍での追跡の完全性と全脳規模での長期稼働です。</td></tr></tbody></table></div><p>撮像年数 = V / (12 × q × n × u)。u=0では撮像は進まず、有限の所要時間を計算できません。qに含めた休止をuで再度引かないでください。二つの初期値は解像度と実証段階が異なり、同等性能の比較ではありません。[[EVWH7H32]]</p>'
      '<p><a href="/ja/experiments/#compute">計算と再開の実験ノート</a>では、準備に要する時間、計算機どうしの通信量、電力計の記録を使って、身体への応答をいつ返せるかを考えます。</p>',
      '<p>Separate imaging volume from simulation cost. The calculator accepts anisotropic voxels. For example, 1 mm³ at 10×10×10 nm and one byte per voxel gives 1 PB of raw images. This is a geometric example, not an estimate of required resolution or actual stored data.</p><p>Compression, indexing, communication, redundancy, preprocessing, proofreading, training and intracellular compartment calculations are excluded. Cost estimates require method- and sample-specific measurements.[[EVWH7H32]]</p>{{calculator}}' + acquisition_calculator('en') + '<p>q is the <strong>pre-expansion tissue volume</strong> imaged per instrument per month. The additional availability factor u represents only downtime not already included in q. Use u=1 when q already includes downtime. u=1 does not certify 100% physical instrument uptime.</p><div class="tbl"><table><thead><tr><th>Preset</th><th>Basis and availability treatment</th></tr></thead><tbody><tr><td>EM: q=0.3; 200 instruments</td><td>A projection in Table 1. Use u=1 to recalculate its imaging duration. The text’s estimate of four instruments at 65% uptime imaging 1 mm³ in 37 days instead gives about 0.206 mm³/month/instrument for a 30.44-day month. Applying u=0.65 to 0.3 is a sensitivity scenario with assumed additional downtime, not an established correction to the table.</td></tr><tr><td>ExLSFM: q=802÷4.5³ ≈ 8.8; 333 instruments</td><td>802 is the expanded-volume rate. The hypothetical 4.5-fold expansion combination starts from a demonstration imaging a twofold-expanded sample over ten days. Initial u=1 uses that elapsed-time baseline. Reduce u only for additional long-term maintenance/downtime. The next tests concern tracing completeness at 4.5-fold expansion and sustained whole-brain operation.</td></tr></tbody></table></div><p>Imaging years = V / (12 × q × n × u). At u=0, imaging makes no progress and no finite duration is available. Do not discount downtime already included in q twice. The presets differ in resolution and demonstration maturity; they do not compare equivalent performance.[[EVWH7H32]]</p>'
      '<p>The <a href="/experiments/#compute">simulation and restart notes</a> examine setup time, communication and power records to assess when a response can reach a body.</p>'),
    s('bottlenecks',
      '計算速度以外の技術課題',
      'Technical problems beyond computing speed',
      '<p>計算資源は必要条件の一つですが、必要な状態を測れていなければ、速い計算機でもその情報は復元できません。画像の分割、細胞の対応付け、パラメーターの識別可能性、学習則、検証用データが連続した課題になります。[[EVWH7H32]][[XKB4CG64]][[274IXB72]]</p><p>単一の実現年を示すより、どの実証がいつ可能になったかを更新する方が研究を進めやすくなります。特に、人への外挿では、種、領域、学習履歴、記録できる時間尺度の違いを明示してください。</p>',
      '<p>Compute is one requirement. Faster hardware cannot recover unmeasured information simply by running longer. Segmentation, registration, parameter identifiability, learning rules, and independent evaluation data remain linked challenges.[[EVWH7H32]][[XKB4CG64]][[274IXB72]]</p><p>Tracking demonstrated capabilities is more useful for research planning than assigning one arrival date. Extrapolation to humans must state differences in species, region, learning history, and observable timescales.</p>'),
])

page('action',
     '実現に向けた最初の一歩：研究を始める',
     'Take a first research step toward realization',
     '一つの公開モデル、一つの比較、一つの再現可能な結果から始めます。得られた条件を次の測定とモデルへ返し、実現への道筋を具体化します。',
     'Start with one public model, one comparison and one reproducible result. Feed what you learn into the next measurements and models to make the path toward realization more concrete.', [
    s('choose-route',
      '専門分野に応じた最初の実験',
      'First experiments by area of expertise',
      '<p>三つのルートと共通の取得基盤を並行して進められます。以下は本サイトの研究提案です。まず一つの結果を再現し、条件を一つ変え、元の結果と比べるところまでを最初の成果にします。</p><div class="cards"><article class="card"><h3>コネクトーム・データ解析から</h3><p>公開されたハエモデルを動かし、接続の誤りを加えて予測の変化を測ります。成果物は、必要な取得精度を考えるための比較表と再現コードです。[[V4GV7JAJ]][[XMYSQXY8]]</p><a href="#projects">このページの具体的な実験へ →</a></article><article class="card"><h3>推定・モデル比較から</h3><p>正解が分かる人工回路で、測定項目とノイズを変えます。どの追加測定が候補モデルを見分けるかを調べ、測定の優先順位を示します。[[ISSUE285_GONCALVES2020]][[CCCHALLENGE]]</p><a href="/ja/future.html#route-state">状態を同定するルートへ →</a></article><article class="card"><h3>計算・身体モデルから</h3><p>身体側の条件をそろえ、回路や感覚フィードバックの遅延を変えて動作を比べます。長く安定して比較できる実行条件を整理します。[[Q8SGY2SV]][[9DXWPDVH]][[ADD203]]</p><a href="/ja/future.html#route-integration">実行と身体をつなぐルートへ →</a></article><article class="card"><h3>試料・撮像・再構成から</h3><p>公開画像の小体積で、撮像条件から位置合わせ、セグメンテーション、校正までの誤りと費用を測ります。成果物は、合格した組織体積当たりの時間・保存量・人手と、必要な精度の比較表です。[[ADD196]][[ADD198]][[EVWH7H32]]</p><a href="/ja/future.html#route-acquisition">三つのルートを支える取得基盤へ →</a></article></div><p><strong>小さな成果が次へつながる条件：</strong>使ったデータ・モデルの版、変えた条件、学習用と評価用のデータ分割、結果と失敗した条件を残します。他の人が追試し、次の実験の前提として使える形にすることが、道を前へ延ばします。</p>'
      '<p><a class="button" href="/ja/experiments/">12課題から実験とコードを選ぶ →</a></p>',
      '<p>The three routes can advance in parallel. These are this site’s research proposals. Make the first deliverable a reproduced result, one changed condition and a comparison with the original.</p><div class="cards"><article class="card"><h3>Wiring and data analysis</h3><p>Run a public fly model and measure how added wiring errors alter predictions. Deliver a comparison and reproducible code that inform acquisition accuracy.[[V4GV7JAJ]][[XMYSQXY8]]</p><a href="#projects">Follow the experiment on this page →</a></article><article class="card"><h3>Inference and model comparison</h3><p>Vary measurements and noise in synthetic circuits with known truth. Test which additional measurements distinguish candidate models, then report acquisition priorities.[[ISSUE285_GONCALVES2020]][[CCCHALLENGE]]</p><a href="/future.html#route-state">Explore the state-identification route →</a></article><article class="card"><h3>Computation and body models</h3><p>Match body-side conditions, then vary the circuit or feedback delay and compare behaviour. Establish operating conditions for stable, long-running comparisons.[[Q8SGY2SV]][[9DXWPDVH]][[ADD203]]</p><a href="/future.html#route-integration">Explore execution and body interaction →</a></article><article class="card"><h3>Start with specimens, imaging and reconstruction</h3><p>Use small public image volumes to measure errors and costs from imaging conditions through alignment, segmentation and proofreading. Deliver time, storage and human effort per accepted tissue volume, alongside required accuracy.[[ADD196]][[ADD198]][[EVWH7H32]]</p><a href="/future.html#route-acquisition">Explore the acquisition foundation for all three routes →</a></article></div><p><strong>Make a small result useful to the next step:</strong> record data and model versions, changed conditions, separation of training and evaluation data, results and failure conditions. A result that others can reproduce and use as the basis for another experiment extends the research path.</p>'
      '<p><a class="button" href="/experiments/">Choose an experiment and code for any of the 12 tasks →</a></p>'),
    s('odor-choice',
      '幼虫の記録から、一匹ずつ翌日の選択を予測する',
      'Predict each larva’s next-day choices from its record',
      '<p><strong>同じ個体の記録を使うと、予測はどれだけ良くなるでしょうか。</strong>Lesarらは、ショウジョウバエの幼虫が二酸化炭素と空気のどちらを選んだか、一匹ずつ順に公開しています。幼虫はふだん二酸化炭素を避けます。これを報酬の信号と組み合わせて訓練すると、回避が弱まりました。[[LESAR2021_LARVAE]]</p>'
      '<h3>一回の選択と、一匹の幼虫を区別します</h3>'
      '<p>2回訓練した二群で、原著の表2を図4の公開データから再集計しました。どちらも訓練前に好みを測っています。訓練後、一方は直後に報酬なしで1時間試験を受け、もう一方は餌に戻って翌日まで待ちました。[[LESAR2021_LARVAE]]</p>'
      + choice_counts('ja') +
      '<p>全部の選択を合わせると、翌日の群間差は<strong>16.1ポイント</strong>です。何度も選んだ個体ほど集計に強く影響します。例えば翌日だけ試験を受けた群では、一匹あたりの選択は3〜56回でした。一匹ごとに選択率を求めて同じ重みで平均すると、差は<strong>10.3ポイント</strong>です。</p>'
      '<p>著者らは、直後に報酬なしで二酸化炭素を経験すると、訓練の効果が弱まる可能性を挙げました[[LESAR2021_LARVAE]]。 二群は別の個体で、餌に戻る時刻も違います。試験自体の影響を調べるには、同じ実験日に試験時点を無作為に割り付け、餌に戻すまでの時間をそろえます。</p>'
      '<h3>個体の記録と他個体の平均を組み合わせます</h3>'
      '<p>ここからは本サイトの探索的な再解析です。直後と翌日の両方に記録がある2回訓練群と5回訓練群を使います。直後の選択率から、翌日の選択率を一匹ずつ予測します。どちらも0〜1で表し、予測と実測の差を二乗して一匹ずつ平均します。</p>'
      + choice_errors('ja') +
      '<p>両群とも、<strong>別の1匹を使うより、同じ個体の記録を使うほうが平均して正確でした。</strong>他個体の選択率を先に平均すると、誤差はさらに小さくなります。では、その平均に一匹分の情報を戻すとどうでしょうか。</p>'
      + choice_plot('ja') +
      '<p>横軸の中央では、同じ個体の記録と他個体の平均を半分ずつ使います。左端の平均だけの場合と比べると、2回訓練群の誤差は増え、5回訓練群では減ります。次に確かめたいのは、<strong>平均にその個体の情報を加える利点が別の集団でも続くか</strong>です。混ぜる割合は、次の集団の結果を見る前に固定します。</p>'
      '<details class="method-details"><summary>なぜ別の1匹と平均の両方で比べるのでしょうか</summary>'
      '<p>ある幼虫の翌日の選択率を <i>y</i> とします。同じ訓練群の他の全個体（41匹または28匹）の直後の選択率を <i>x</i>、その平均を <i>m</i> とします。「別の1匹ずつ」では、候補ごとに予測を採点してから平均します。「他個体の平均」では、先に平均してから採点します。</p>'
      '<p class="choice-formula">平均[(<i>x</i> − <i>y</i>)²] = (<i>m</i> − <i>y</i>)² + 平均[(<i>x</i> − <i>m</i>)²]</p>'
      '<p>右辺の最後の項は他個体のばらつきです。平均を使うと、その分だけ二乗誤差が減ります。したがって、別の1匹を上回る結果と、平均に情報を加える価値は別々に確かめます。</p>'
      '<p>横軸の重みを <i>w</i>、同じ個体の直後の選択率を <i>p</i> とすると、予測は <i>w</i> × <i>p</i> + (1 − <i>w</i>) × <i>m</i> です。翌日の値は採点にだけ使います。</p>'
      '<p><strong>全個体に同じ値を予測するとどうなるでしょうか。</strong>左端では、外す一匹が変わるたびに他個体の平均も変わります。一方、群の匹数を <i>n</i> として <i>w</i> = 1/<i>n</i> にすると、どの一匹も直後の全個体の平均で予測できます。表の「全個体の平均」がこの値を使った結果です。この基準と比べても、半分ずつ混ぜると2回群では誤差が増え、5回群では減ります。</p></details>'
      '<details class="method-details"><summary>結果は一匹の記録に左右されますか。群全体の変化はどう扱いますか</summary>'
      '<p>一匹ずつ順に外し、他個体の平均も作り直しました。半分ずつ使った誤差から、平均だけの誤差を引きます。2回群では42通りすべてで誤差が増えました（+0.00278〜+0.00382）。5回群では29通りすべてで減りました（−0.00571〜−0.00387）。この幅は一匹を除いたときの変動を表します。</p>'
      '<p>もう一つ、どの配分でも全個体の予測を平均すると訓練直後の平均に戻ります。一匹ごとの値が、他個体の予測に同じ回数ずつ使われるためです。2回群の実測平均は直後の42.3%から翌日の25.7%へ移りました。このずれの二乗だけで、平均二乗誤差の下限は約0.02752になります。</p>'
      '<p>全予測に同じ定数を足すと、平均のずれによる誤差は、どの配分でも同じだけ変わります。したがって、配分ごとの誤差の差は保たれます。そこで次の集団では、群の平均をどれだけ正確に予測できたかと、個体ごとの平均からのずれをどれだけ予測できたかを分けて報告します。</p></details>'
      '<details class="method-details"><summary>公開データとPythonで再計算する手順</summary>'
      '<p><a href="/assets/examples/odor_choice.py" download>計算コードを保存</a>し、Python 3.10以降で <code>python3 odor_choice.py --fetch</code> を実行します。原著の<a href="https://pmc-oa-opendata.s3.amazonaws.com/PMC8510578.1/elife-70317-fig4-data1.xlsx">図4の元データ1（Excel）</a>の版を照合し、3シートを集計します。Cは二酸化炭素、Aは空気です。丸める前の値で差を求めています。[[LESAR2021_LARVAE]]</p>'
      '<p>この例は二つの群で行動記録を使った予測を比べています。訓練回数の効果や神経状態からの記憶の復元を調べるには、条件をそろえた別の検証が必要です。</p></details>'
      '<p><a href="/ja/validation.html#odor-test">神経活動から元の経験と次の選択を分けて調べる実験案へ</a></p>',
      '<p><strong>How much does a prediction improve when we use the same animal’s record?</strong> Lesar and colleagues published the sequence of choices between carbon dioxide and air for each fruit fly larva. Larvae usually avoid CO₂. Pairing it with a reward signal during training weakened avoidance.[[LESAR2021_LARVAE]]</p>'
      '<h3>Count choices or count larvae?</h3>'
      '<p>We reconstructed two rows of Table 2 from the Figure 4 data for two groups trained twice. Both had a preference test before training. One group had an immediate hour of unrewarded testing after training. The other went straight back to food and waited until the next day for its first post-training test.[[LESAR2021_LARVAE]]</p>'
      + choice_counts('en') +
      '<p>Pooling choices gives a next-day gap of <strong>16.1 percentage points</strong>. Frequent choosers carry more weight. For example, larvae in the delayed group made 3 to 56 choices each. Computing each larva’s rate first and weighting larvae equally gives a gap of <strong>10.3 points</strong>.</p>'
      '<p>The authors suggest that immediate exposure to CO₂ without reward may have weakened the training effect.[[LESAR2021_LARVAE]] These groups involved different animals and different times of return to food. To isolate testing effects, randomize test timing within the same day and match time away from food.</p>'
      '<h3>Blend an individual record with the mean of its peers</h3>'
      '<p>Our exploratory reanalysis uses the two-cycle and five-cycle groups with both immediate and next-day records. Predict each larva’s next-day rate from immediate rates. Express both on a 0–1 scale, square each prediction error and average equally across larvae.</p>'
      + choice_errors('en') +
      '<p>In both groups, <strong>the same larva’s record beat a single peer’s record</strong> on average. Yet averaging the peers first gave a smaller error than using the larva’s own record alone. What happens when we add individual information back to the mean?</p>'
      + choice_plot('en') +
      '<p>At the midpoint, the same larva and the mean of its peers each contribute half. Relative to the peer mean alone on the left, error rises in the two-cycle group and falls in the five-cycle group. The next question is <strong>whether the gain from adding individual information persists in another cohort</strong>. Fix the weight before seeing that cohort’s outcomes.</p>'
      '<details class="method-details"><summary>Why compare with both a single peer and a peer mean?</summary>'
      '<p>Let <i>y</i> be the target larva’s next-day rate. Let <i>x</i> range over all other immediate rates in its training group (41 or 28 peers), with mean <i>m</i>. For one peer at a time, score each prediction and average the errors. For the peer mean, average the predictions first and score once.</p>'
      '<p class="choice-formula">mean[(<i>x</i> − <i>y</i>)²] = (<i>m</i> − <i>y</i>)² + mean[(<i>x</i> − <i>m</i>)²]</p>'
      '<p>The last term is the variance among peers. Averaging first reduces squared error by exactly that amount. Beating a single peer and improving on the peer mean therefore address distinct questions.</p>'
      '<p>For weight <i>w</i> on the horizontal axis and the target’s immediate rate <i>p</i>, the prediction is <i>w</i> × <i>p</i> + (1 − <i>w</i>) × <i>m</i>. Next-day rates enter only at scoring.</p>'
      '<p><strong>What if every larva gets the same prediction?</strong> At the left edge, excluding a different larva changes the peer mean. For a group of <i>n</i> larvae, setting <i>w</i> = 1/<i>n</i> gives every larva the same prediction, the full group mean right after training. The table shows this baseline too. Compared with it, the equal blend again increases error after two cycles and decreases it after five.</p></details>'
      '<details class="method-details"><summary>Does one larva drive the result? What if the whole group shifts?</summary>'
      '<p>We omitted each larva in turn and rebuilt the peer means. Subtracting the peer-mean error from the equal-blend error gave positive differences in all 42 two-cycle runs (+0.00278 to +0.00382) and negative differences in all 29 five-cycle runs (−0.00571 to −0.00387). These ranges describe sensitivity to a single omission.</p>'
      '<p>At every weight, the average prediction equals the immediate mean. Each record contributes to the same number of peer means. In the two-cycle group the observed mean fell from 42.3% immediately to 25.7% the next day. That shift alone sets a lower bound of about 0.02752 on mean squared error, the square of the difference in means.</p>'
      '<p>Adding the same constant to every forecast changes the contribution of the mean shift equally at all weights. The differences between their errors stay the same. In the next cohort, report accuracy for the group mean and for individual deviations from the mean separately.</p></details>'
      '<details class="method-details"><summary>Recompute from public data with Python</summary>'
      '<p><a href="/assets/examples/odor_choice.py" download>Save the script</a> and run <code>python3 odor_choice.py --fetch</code> with Python 3.10 or later. It verifies the exact version of <a href="https://pmc-oa-opendata.s3.amazonaws.com/PMC8510578.1/elife-70317-fig4-data1.xlsx">Figure 4 source data 1 (Excel)</a> and reads three sheets. C denotes carbon dioxide and A denotes air. Differences use unrounded values.[[LESAR2021_LARVAE]]</p>'
      '<p>This comparison evaluates behavioral forecasts in two cohorts. Testing a causal effect of training dose or recovery of memory from neural state requires separate, matched experiments.</p></details>'
      '<p><a href="/validation.html#odor-test">Design a test of original experience and subsequent choice from neural activity</a></p>'),
    s('projects',
      '公開ハエモデルの計算再現と構造誤差試験',
      'Reproduce public fly models and test structural errors',
      '<p><strong>本サイトで再現した結果</strong>　Shiuらの公開例から、糖を感知する21細胞の発火を入力しました。独自の実装で計算すると、<a href="/ja/experiments/replay.html">5条件150試行で、入力を除く1,292,871回の発火</a>が配布された記録と細胞番号・時刻まで一致しました。これはモデルの計算再現です。[[V4GV7JAJ]]</p><p>続いて、運動ニューロンMN9に直接つながる229組の接続を一組ずつ外しました。<a href="/ja/experiments/dropout.html">57組では発火時刻が変わりました</a>。次はこの違いを、実際のハエで測れる介入応答と比べます。Lappalainenらの視覚モデルでは別の課題に結果が広がるかを調べられます。以下は比較を広げるための実験案です。</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">出発点</th><th scope="col">接続の単位と対象</th><th scope="col">調整する値</th></tr></thead><tbody><tr><th scope="row">Shiuら</th><td>FlyWire v.630の127,400ニューロン。個々のニューロン対のシナプス数と伝達物質推定を使います。最初の対象は糖感覚入力からMN9への摂食回路です。</td><td>共通係数W<sub>syn</sub>を校正します。原論文では糖入力100 HzでMN9が最大発火の約80%となる値を選んでいます。[[V4GV7JAJ]]</td></tr><tr><th scope="row">Lappalainenら</th><td>局所の視覚系再構成を組み合わせ、右眼の視野へ周期的に並べた合意コネクトームです。64細胞型、45,669ニューロン、721列。接続は細胞型対×相対位置で共有します。</td><td>視覚回路の734パラメーターに加え、出力を読む別のdecoderもオプティカルフロー推定課題で最適化します。FlyWireの個別ニューロンの接続ではありません。[[XMYSQXY8]]</td></tr></tbody></table></div></div><p><strong>まずは固定試験から始められます。</strong>再現したC0の接続以外の値を固定し、接続の変更への感度を測ります。再同定試験では、変更した接続を維持したまま、許可した値を推定し直します。固定試験の低下は復元手順全体の限界を示すものではなく、再同定での回復には学習情報が補った分も含まれます。</p><details class="protocol-details"><summary>C0〜C3で変更・固定・再同定する変数の一覧を開く</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">条件</th><th scope="col">変更する変数</th><th scope="col">固定する変数</th><th scope="col">再同定する場合に限り最適化を許す変数</th></tr></thead><tbody><tr><th scope="row">C0：再現</th><td>原論文のデータ版・モデル・課題を再現します。</td><td>再現後のパラメーター、前処理、入力・出力定義、評価条件を基準として保存します。</td><td>C0の再現に必要な校正・学習だけを原手順で行います。評価用の答えは使いません。</td></tr><tr><th scope="row">C1：制御した誤差</th><td>Shiu：ニューロン対の結合の欠損・誤追加、シナプス数。Lappalainen：細胞型対×相対位置の接続テンプレートの欠損・誤追加、シナプス数・符号を別々に変更します。</td><td>操作対象以外の接続、W<sub>syn</sub>または型間係数、時定数・静止電位などの細胞特性、入力・出力変換をC0に固定します。</td><td>Shiu：事前指定したW<sub>syn</sub>の校正。Lappalainen：事前指定した型間係数、時定数、静止電位、decoder。変更した接続は維持します。</td></tr><tr><th scope="row">C2：粗くした接続</th><td>Shiu：細胞型対の平均へ置換します。ゼロ結合を平均に含めるか、総重みを保つかも指定します。Lappalainen：型×相対位置で既に共有されています。相対位置の平均化や細胞型の統合を行う場合は別の操作として定義します。</td><td>C1と同じです。型の定義・版と、平均化の規則も固定します。</td><td>C1と同じ許可リストを用います。平均化で失った個別接続を自由パラメーターとして戻しません。</td></tr><tr><th scope="row">C3：構造を保つシャッフル</th><td>Shiu：原論文の重みシャッフルを再現後、次数保存・細胞型保存を別の対照として追加します。Lappalainen：型・符号・相対位置の何を保つかを接続テンプレート上で指定します。</td><td>C1と同じです。各対照が保った次数・型・重み分布も検査します。</td><td>C1と同じ許可リストを用います。シャッフルの制約を保ち、評価データによる選び直しをしません。</td></tr></tbody></table></div></div><p>再同定では、初期化の分布と乱数、使える学習データ・課題、最適化予算、モデル選択の基準を条件間でそろえます。評価する活動・介入応答を調整や選択に使いません。Lappalainenらは観測で固定する値と課題から推定する値を分けた比較を報告しています。ここで提案する誤差試験の実施結果ではありません。[[XMYSQXY8]]</p></details><details><summary>操作の範囲と、既存の対照を確認する</summary><p>過分割・誤併合は、画像のセグメンテーションから接続への影響を定義する追加試験です。Shiuでも細胞の入出力と状態をどう割り当て直すかを決めます。Lappalainenで個々のニューロンの誤りを加えるなら、列間で接続を共有する仮定を外した派生モデルが必要です。元モデルのC1と混ぜません。</p><p>Shiuらは、重みの全体分布を保つシャッフルで、糖感覚入力100 Hzに対するMN9の発火が100試行中1回となったと報告しています。正しい接続では全試行でした。まず原実装を再現し、次数保存や型保存の対照を追加することで、元のシャッフルが同時に壊した性質を分けます。[[V4GV7JAJ]]</p></details><details><summary>C4：比較できる回路と半球を先に確かめる</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">資料・半球</th><th scope="col">摂食課題への使用</th><th scope="col">視覚課題への使用</th></tr></thead><tbody><tr><th scope="row">FlyWire：左右を区別</th><td>Shiuの原データはC0の基準です。左右の入力・細胞対応を定義して個体内対照を設計します。</td><td>個別ニューロンの視葉データは候補です。Lappalainenの合意モデルへ接続を集約する規則を別途定義します。</td></tr><tr><th scope="row">hemibrain：主に右、一部左</th><td>今回の糖感覚–MN9課題のC4から除外します。GNG・PENPが範囲外で、味覚受容ニューロンは同定されていません。</td><td>今回の視葉課題のC4から除外します。OLが主な収録範囲に含まれません。[[SCHEFFER2020]]</td></tr><tr><th scope="row">BANC：雌の脳部分、左右を別々に照合</th><td>候補です。糖感覚入力・中継細胞・MN9、共通範囲外の入力を照合してから可否を決めます。</td><td>laminaが欠けるため、Lappalainenの全経路をそのまま置換できません。共通の部分回路を別課題として設計する余地があります。[[ADD199]]</td></tr><tr><th scope="row">MaleCNS：雄、左右を別々に照合</th><td>候補です。必要細胞の対応、欠測、性差を確認してから可否を決めます。</td><td>最終版はlaminaの検出・校正を記述していますが、境界の欠測と高い技術変動もあります。必要な列・細胞型・入力がそろうか確認するまで、全経路の置換は未判定です。[[ADD188]]</td></tr></tbody></table></div></div><p>この表は候補の絞り込みです。C4がすでに同等条件で実施可能だという判定ではありません。対応表、入力と出力、性、領域、細胞数、再構成の網羅率（完成度）、伝達物質推定、データ版、対応の不確実性を公開します。対象外の入力をどう扱うかも先に決めます。左右差は個体差の代わりにせず、同じ個体の機能データがなければ、結果はコネクトームモデルの予測変動として報告します。[[ISSUE284_SCHLEGEL2024]]</p></details><p><strong>次へ進む判定：</strong>誤差の単位、評価課題、固定・再同定の条件ごとに感度曲線を公開します。別モデルでは、まず感度の傾向が共通するかを調べます。同じ数値の許容範囲が再現したと呼ぶには、変更したシナプスの割合などの共通尺度と、比較可能な評価指標・許容幅を先に定義します。</p>',
      '<p><strong>Site result.</strong> We took the spikes of 21 sugar-sensing cells from the Shiu example. An independent implementation reproduced <a href="/experiments/replay.html">all 1,292,871 non-input spikes across 150 trials in five conditions</a>, including cell IDs and times. This is computational reproduction of a model.[[V4GV7JAJ]]</p><p>We then removed each of 229 connections directly into motor neuron MN9, one pair at a time. <a href="/experiments/dropout.html">Timing changed for 57 pairs</a>. The next test is to compare these shifts with measurable intervention responses in flies. The Lappalainen visual model offers another task for testing generality. The proposed experiments below extend the comparison.</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">Starting point</th><th scope="col">Connection unit and scope</th><th scope="col">Adjusted quantities</th></tr></thead><tbody><tr><th scope="row">Shiu et al.</th><td>127,400 neurons from FlyWire v.630, using neuron-pair synapse counts and predicted transmitters. Begin with the feeding circuit from sugar sensory input to MN9.</td><td>Calibrate the common factor W<sub>syn</sub>. The paper selected a value producing about 80% of maximal MN9 firing under 100 Hz sugar input.[[V4GV7JAJ]]</td></tr><tr><th scope="row">Lappalainen et al.</th><td>A consensus connectome assembled from local visual reconstructions and tiled periodically over the right-eye visual field: 64 cell types, 45,669 neurons and 721 columns. Connections are shared by cell-type pair and relative position.</td><td>Task optimization adjusts 734 visual-circuit parameters and a separate output decoder. This is not FlyWire neuron-specific wiring.[[XMYSQXY8]]</td></tr></tbody></table></div></div><p><strong>You can begin with a fixed-parameter test.</strong> Hold reproduced C0 values other than connectivity fixed and measure sensitivity to connectivity changes. A refit test re-estimates allowed quantities while retaining the altered connectivity. Failure with fixed parameters does not establish a limit of all reconstruction procedures; recovery after refitting can reflect information supplied by training.</p><details class="protocol-details"><summary>Open the C0–C3 table of changed, fixed and refit-eligible variables</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">Condition</th><th scope="col">Changed variables</th><th scope="col">Fixed variables</th><th scope="col">Variables eligible for optimization only in a refit test</th></tr></thead><tbody><tr><th scope="row">C0: reproduce</th><td>Reproduce the paper’s data version, model and task.</td><td>Save reproduced parameters, preprocessing, input/output definitions and evaluation conditions as the baseline.</td><td>Use the original calibration/training procedure only as needed to reproduce C0. Exclude evaluation answers.</td></tr><tr><th scope="row">C1: controlled errors</th><td>Shiu: neuron-pair edge deletion/addition and synapse counts. Lappalainen: separately vary deletion/addition, counts and signs in the cell-type-pair × relative-position connectivity template.</td><td>Keep unmodified connectivity, W<sub>syn</sub> or type-pair factors, cell properties such as time constants/resting potentials, and input/output mappings at C0 values.</td><td>Shiu: prespecified W<sub>syn</sub> calibration. Lappalainen: prespecified type-pair factors, time constants, resting potentials and decoder. Retain the altered connectivity.</td></tr><tr><th scope="row">C2: coarser wiring</th><td>Shiu: replace connections with cell-type-pair averages; specify inclusion of zero edges and preservation of total weight. Lappalainen already shares by type and position. Averaging over relative positions or merging cell types is a distinct manipulation.</td><td>As in C1; also fix type definitions/versions and averaging rules.</td><td>Use the C1 allowlist. Do not restore removed neuron-specific connections as free parameters.</td></tr><tr><th scope="row">C3: constrained shuffles</th><td>Shiu: reproduce the original weight shuffle, then add degree-preserving and cell-type-preserving controls separately. Lappalainen: specify which type, sign and position properties are preserved in the connectivity template.</td><td>As in C1; verify the degree, type and weight properties preserved by each control.</td><td>Use the C1 allowlist. Retain shuffle constraints; do not select controls using evaluation data.</td></tr></tbody></table></div></div><p>For refitting, match initialization distributions and seeds, permitted training data/tasks, optimization budgets and model-selection rules across conditions. Keep evaluated activity and intervention responses out of tuning and selection. Lappalainen et al. report comparisons that distinguish measured constraints from task-optimized quantities. They do not report the error experiment proposed here.[[XMYSQXY8]]</p></details><details><summary>Check manipulation scope and existing controls</summary><p>Over-segmentation and false merges require additional tests defining how image-segmentation errors change connectivity. Even in Shiu, specify reassignment of cell inputs, outputs and states. Introducing neuron-specific errors in Lappalainen requires a derived model that relaxes connection sharing across columns. Report this separately from C1 in the original model.</p><p>Shiu et al. reported MN9 firing in only 1 of 100 shuffled trials under 100 Hz sugar sensory input, versus all trials with correct wiring, while preserving the global weight distribution. Reproduce that implementation first. Additional degree-preserving or type-preserving controls can separate properties disrupted together in the original shuffle.[[V4GV7JAJ]]</p></details><details><summary>C4: verify circuit coverage and hemispheres first</summary><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">Dataset and hemisphere</th><th scope="col">Feeding task</th><th scope="col">Visual task</th></tr></thead><tbody><tr><th scope="row">FlyWire: distinguish left/right</th><td>The original Shiu data define C0. Specify input/cell correspondence before using hemispheres as within-animal controls.</td><td>Neuron-level optic-lobe data are a candidate. Separately define how to aggregate them into Lappalainen’s consensus representation.</td></tr><tr><th scope="row">hemibrain: mainly right, partly left</th><td>Exclude from C4 for the present sugar-sensory–MN9 task. GNG/PENP lie outside its coverage, and gustatory receptor neurons were not identified.</td><td>Exclude from C4 for the present optic-lobe task. OL is outside the principal reconstruction scope.[[SCHEFFER2020]]</td></tr><tr><th scope="row">BANC: female brain; assess each side</th><td>A candidate pending correspondence of sugar inputs, intermediate cells and MN9, and treatment of inputs outside shared coverage.</td><td>Missing lamina prevents direct replacement of the full Lappalainen pathway. A shared subcircuit could support a separately defined task.[[ADD199]]</td></tr><tr><th scope="row">MaleCNS: male; assess each side</th><td>A candidate pending required-cell correspondence, missingness and sex effects.</td><td>The final paper describes lamina detection/proofreading but also boundary omissions and high technical variation. Full-pathway substitution remains undecided until required columns, types and inputs are verified.[[ADD188]]</td></tr></tbody></table></div></div><p>This table screens candidates; it does not establish that comparable C4 experiments are already feasible. Publish correspondence, inputs/outputs, sex, regions, cell counts, reconstruction completeness, transmitter estimates, data versions and mapping uncertainty. Prespecify treatment of inputs outside shared coverage. Hemispheric differences do not replace animal-level variation. Without functional data from the same animal, report variation in connectome-model predictions.[[ISSUE284_SCHLEGEL2024]]</p></details><p><strong>Advance by:</strong> publishing sensitivity curves for each error unit, task and fixed/refit condition. In a different model, first test whether sensitivity trends generalize. Claiming reproduction of the same numerical tolerance requires a prespecified common error scale, such as the fraction of changed synapses, plus comparable metrics and tolerances.</p>'),
    s('workflow',
      '準備・完了・成功を分けて決める',
      'Separate preparation, completion and success',
      '<ol><li><strong>準備：</strong>データ・コードの版と利用条件、対象回路、再現する図・表、入力を記録します。完全な再実行に必要なデータが揃わなければ、範囲を絞ります。</li><li><strong>小さな試行：</strong>メモリー、実行時間、保存量を測り、全条件と複数の乱数を実行できる予算を決めます。文献の規模から所要時間を断定しません。</li><li><p><strong>事前の判定：</strong>最初に、評価指標・許容幅・意味のある最小差を決めます。次に比較条件を記録します。</p><ul><li>誤差の単位と範囲</li><li>固定試験か再同定試験か、調整できる値</li><li>学習と評価の分け方</li><li>乱数、計算予算、モデル選択の基準</li></ul></li><li><strong>完了条件：</strong>C0と実施可能なC1〜C4を公開し、対象外や未実施の比較も示します。最初は固定試験と一種類の誤差だけで構いません。</li><li><strong>成功条件：</strong>C0の再現を確かめ、適切な対照との差と、指定した固定・再同定条件で予測を保つ誤差範囲を示します。別モデルでは、まず感度の傾向の一般性を確かめます。同じ数値の許容範囲を比較する場合は共通尺度を事前に定義します。生物学的な許容幅が未設定なら、暫定の感度分析として報告します。</li></ol><p>C0を再現できない場合は、版や前処理の差を調べたうえで再現性の問題として報告します。どの誤差でも得点が変わらない場合は評価の感度を、小さな誤差で崩れる場合はモデルの不安定さを先に検査します。</p>',
      '<ol><li><strong>Prepare:</strong> record data/code versions, reuse terms, circuit scope, the target figure or table and inputs. Narrow the experiment if required data are unavailable.</li><li><strong>Pilot:</strong> measure memory, runtime and storage; budget all conditions and multiple seeds. Do not infer runtime from paper scale alone.</li><li><p><strong>Prespecify:</strong> first choose metrics, tolerances and meaningful minimum effects. Then record comparison conditions.</p><ul><li>Error units and ranges</li><li>Fixed-parameter or refit testing, and adjustable quantities</li><li>Training/evaluation separation</li><li>Seeds, compute budgets and model-selection rules</li></ul></li><li><strong>Completion:</strong> publish C0 and feasible C1–C4 comparisons, identifying exclusions and unperformed tests. A first experiment may use only fixed parameters and one error type.</li><li><strong>Success:</strong> verify C0 reproduction, report differences from suitable controls, and identify prediction-preserving errors under the specified fixed/refit regime. In another model, first test generality of sensitivity trends. Prespecify a common scale before comparing identical numerical tolerances. Without a biological tolerance, report a provisional sensitivity analysis.</li></ol><p>If C0 cannot be reproduced, investigate versions and preprocessing before reporting a reproducibility problem. If scores never change, examine metric sensitivity; if tiny errors collapse performance, investigate model instability first.</p>'),
    s('next',
      '次の研究課題と利用できる基盤',
      'Next research tasks and available infrastructure',
      '<p>最初の課題で必要な精度を絞った後は、人工回路で測定条件を選ぶ研究、ZAPBenchで未知の活動を予測する研究、同じ個体の構造・機能を結ぶ研究へ展開できます。測りたい問いに合う基盤を選びます。[[CCCHALLENGE]][[FHPYMIG8]][[6TNZ57MZ]]</p><ul><li><strong>NEURON：</strong>細胞と回路をシミュレーションする基盤です。</li><li><strong>Brain Modeling ToolKit（BMTK）：</strong>異なる詳細度でモデルを構築する基盤です。</li><li><strong>SpiNNaker：</strong>多数のスパイクを通信する計算アーキテクチャの例です。</li></ul><p>各論文が評価した範囲と現在のソフトウェアの機能を混同せず、実行前に利用する版を確認します。[[Q8SGY2SV]][[9DXWPDVH]][[ADD206]]</p>',
      '<p>After bounding required accuracy, follow-up projects can examine measurement choice in known artificial circuits, held-out activity prediction in ZAPBench, and paired structure–function measurements. Choose a platform for the question.[[CCCHALLENGE]][[FHPYMIG8]][[6TNZ57MZ]]</p><ul><li><strong>NEURON:</strong> infrastructure for cellular and circuit simulation.</li><li><strong>Brain Modeling ToolKit (BMTK):</strong> infrastructure for constructing models at different levels of detail.</li><li><strong>SpiNNaker:</strong> an example architecture for communicating large numbers of spikes.</li></ul><p>Distinguish what the papers evaluated from the capabilities of the software version used in a new experiment.[[Q8SGY2SV]][[9DXWPDVH]][[ADD206]]</p>'),
    s('skills',
      '専門分野ごとの研究課題',
      'Research tasks by area of expertise',
      '<p><strong>実験神経科学：</strong>構造と活動の対応、介入、長期記録。<strong>顕微鏡・画像処理：</strong>取得速度、変形補正、分割と校正。<strong>数理・機械学習：</strong>逆問題、識別可能性、不確実性、一般化。<strong>計算基盤：</strong>メモリー、分散実行、再現性。<strong>資料整理：</strong>DOI、版、訂正、データとコードの対応を保つことです。</p><p>「脳を丸ごと動かす」という目標を、検証可能な小さな成果物につなげることが、実現に向けた作業になります。</p>',
      '<p><strong>Experimental neuroscience:</strong> structure–activity registration, interventions, longitudinal recordings. <strong>Microscopy and image analysis:</strong> throughput, deformation correction, segmentation, proofreading. <strong>Mathematics and machine learning:</strong> inverse problems, identifiability, uncertainty, generalization. <strong>Computing:</strong> memory, distributed execution, reproducibility. <strong>Literature curation:</strong> maintain links among DOI, version, corrections, data, and code.</p><p>Turn the ambition of running a brain into small, falsifiable deliverables that resolve a necessary part of the problem.</p>'),
])

page('history',
     '現在地と残る距離：2050年へ、何をつなぐか',
     'Current progress and the remaining distance to 2050',
     'これまでの前進を、これから進める道へつなぎます。残る距離を必要な実証で表し、2050年を挑戦目標に、研究の進め方と見直す時期を示します。',
     'Connect past advances to the next research steps. Express the remaining distance through demonstrations still needed, with 2050 as a challenge target and review windows for choosing the way forward.', [
    s('overview',
      '現在の達成率と次の実証',
      'Current achievement rate and next demonstrations',
      progress_summary('ja') + '<div class="dashboard-totals"><p><strong>6</strong>研究領域を点検</p><p><strong>12</strong>主要な未解決課題</p><p><strong>5</strong>2050年までの判定点</p></div><div class="key"><p><strong>現在地：</strong>小型動物のコネクトーム、哺乳類の局所的な構造・活動対応、限定された機能の予測まで進んでいます。次に必要なのは、これらを同じ個体でつなぎ、学習済みの情報を保持する再現を検証することです。[[ADD196]][[6TNZ57MZ]][[V4GV7JAJ]][[XMYSQXY8]]</p><p><strong>次の成果が開く道：</strong>個体の機能と記憶を支える情報・精度を特定できれば、取得条件を選び、全脳へ拡張する設計に進めます。確認した文献では、人の個体固有の記憶を保持する全脳再現は未実証です。[[XKB4CG64]][[REPORTFINAL]]</p></div><p class="small">6領域と12課題は本サイトの整理です。課題の数は研究量や成功確率を表しません。構成の更新日：{{edition_date}}。資料ごとの確認日は文献一覧に記載します。</p>',
      progress_summary('en') + '<div class="dashboard-totals"><p><strong>6</strong>research domains</p><p><strong>12</strong>major open tasks</p><p><strong>5</strong>review gates to 2050</p></div><div class="key"><p><strong>Current position:</strong> small-animal wiring maps, local mammalian structure–activity pairing, and predictions of limited functions. The next step is to connect these in the same individual and test reproduction that retains previously learned information.[[ADD196]][[6TNZ57MZ]][[V4GV7JAJ]][[XMYSQXY8]]</p><p><strong>What the next result would open:</strong> identifying the information and precision needed for individual function and memory would guide acquisition and scaling toward a whole brain. The reviewed literature does not demonstrate human whole-brain reproduction retaining individual memories.[[XKB4CG64]][[REPORTFINAL]]</p></div><p class="small">The six domains and 12 tasks are this site’s organisation of the problem. Task counts do not measure research effort or probability of success. Organisation updated: {{edition_date}}. Individual source access dates are recorded in the library.</p>'),
    s('target', '人の全脳エミュレーションの達成条件', 'Criteria for human whole-brain emulation',
      '<p>目標は、特定の人の脳の測定情報から、その人に対応する全脳モデルを作ることです。事前に決めた機能と期間で、活動と学習済みの情報を確かめます。学習能力と身体との相互作用も、同じ条件で比較します。これは技術的な研究目標であり、あらゆる状況を完全に再現したという認定ではありません。個体の記憶と技能を含める考え方は2008年ロードマップ、用途ごとの機能検証は忠実度研究を参照しています。[[9B7EMU3K]][[XKB4CG64]]</p><ul><li><strong>測定から復元まで：</strong>どの個体のどの範囲を測り、何を省略・推定したかが追跡できます。</li><li><strong>個体との対応：</strong>モデル調整に使わない刺激・介入・記憶課題で、平均・他個体モデルとの比較が成立します。評価の答えをモデルの追加調整で与えません。</li><li><strong>継続して働く：</strong>保持・忘却・新たな学習を含め、決めた期間と入出力条件で動作を維持します。</li><li><strong>独立に確かめる：</strong>別チームが追試でき、許容誤差、費用、遅延、未検証範囲を公開できます。</li></ul><p>δ・εなどの数値は、生体の反復測定と対象機能から事前に決めます。設計の詳細は<a href="/ja/validation.html#protocol">検証手順</a>へ進んでください。上記は本サイトの達成条件案で、既存の認証規格ではありません。</p>',
      '<p>The goal is a whole-brain model based on measurements of a particular person. Test correspondence in activity and previously learned information over prespecified functions and durations. Compare learning capacity and body interaction under the same conditions. This is a technical research target, not certification of perfect reproduction in every situation. Individual memories and skills are part of the 2008 roadmap’s criteria; purpose-dependent tests draw on fidelity research.[[9B7EMU3K]][[XKB4CG64]]</p><ul><li><strong>Traceable reconstruction:</strong> identify the individual, measured boundary, omissions and inferred information.</li><li><strong>Individual correspondence:</strong> compare with average and other-individual models on held-out stimuli, interventions and memory tasks, without teaching the evaluation answers.</li><li><strong>Continued operation:</strong> maintain function over specified periods and input/output conditions, including retention, forgetting and new learning.</li><li><strong>Independent verification:</strong> enable replication by another team and report tolerances, cost, latency and untested scope.</li></ul><p>Set numerical margins such as δ and ε in advance from biological repeats and the target function; see the <a href="/validation.html#protocol">validation procedure</a>. These are proposed success criteria, not an existing certification standard.</p>'),
    s('hardest-gaps',
      '情報保存・機能同定・全脳取得の課題',
      'Challenges in information preservation, identification and whole-brain acquisition',
      '<div class="cards"><article class="card"><h3>1. 情報が十分に残るか</h3><p>構造がきれいに残っていても、機能に必要な状態を失っていれば復元できるとは限りません。保存研究と記憶課題をつなぐ実験が必要です。[[SDSWEA5J]][[LP5F3H2Q]]</p></article><article class="card"><h3>2. 地図から動作を決められるか</h3><p>同じ観測に合うモデルが複数あり得ます。未知の介入への応答まで比較し、必要な追加測定を選びます。[[274IXB72]][[XKB4CG64]]</p></article><article class="card"><h3>3. 全工程を実行できるか</h3><p>撮像速度だけでなく、試料処理、接続の追跡・校正、分子計測、モデル化、実行、独立検証をつなぐ必要があります。[[EVWH7H32]][[9B7EMU3K]]</p></article></div><p><strong>時間を縮めるため、並行して進める研究：</strong>Collinsら（2025）は、膨張顕微鏡法とライトシート顕微鏡による人のコネクトーム取得を検討しました。追加の技術進歩があれば、2025年から約25〜50年後に計画を実行できる可能性があると述べています。著者は、不確実性が大きいことも明記しています。これは技術の成熟時期についての著者の見通しで、1回の撮像に要する時間でもWBEの完成予測でもありません。この方式についての見通しの早い側でも2050年前後です。同年に機能の独立検証まで目指す本案は、さらに厳しい挑戦目標です。取得・再構成の短縮と機能・記憶の実証を並行して進める必要があります。[[EVWH7H32]]</p><p><strong>取得経路の前提：</strong>本案は、固定後の構造取得を含む経路を中心にしています。生体を維持したまま全脳の必要情報を読む方式を選ぶ場合は、その計測能力も別の通過条件になります。保存で失われる情報を後から必ず補えるとは仮定しません。[[9B7EMU3K]][[SDSWEA5J]]</p>',
      '<div class="cards"><article class="card"><h3>1. Does sufficient information survive?</h3><p>Well-preserved structure need not retain every state required for function. Experiments must connect preservation to memory tests.[[SDSWEA5J]][[LP5F3H2Q]]</p></article><article class="card"><h3>2. Can a map determine function?</h3><p>Several models can fit the same observations. Compare unseen interventions to select the additional measurements that matter.[[274IXB72]][[XKB4CG64]]</p></article><article class="card"><h3>3. Can the whole workflow run?</h3><p>Imaging speed must be joined to tissue processing, tracing and correction, molecular measurements, modelling, execution and independent validation.[[EVWH7H32]][[9B7EMU3K]]</p></article></div><p><strong>Research to advance in parallel:</strong> Collins et al. (2025) considered acquiring a human connectome using expansion and light-sheet microscopy. With further technical advances, such a project might become feasible roughly 25–50 years after 2025. The authors explicitly describe substantial uncertainty. This is the authors’ projection of technological readiness, not the duration of a single imaging run or a WBE completion forecast. Even the earlier end of this projection for this approach is around 2050. Requiring independent functional validation in that same year makes this proposal a more demanding stretch target. It would require faster acquisition/reconstruction and parallel evidence for function and memory.[[EVWH7H32]]</p><p><strong>Acquisition-route assumption:</strong> this plan centres on routes that can include post-fixation structural measurements. A route that keeps the biological brain functioning while acquiring all necessary information requires an additional measurement capability. We do not assume that information lost during preservation can always be recovered later.[[9B7EMU3K]][[SDSWEA5J]]</p>'),
    s('distance',
      '4段階と研究計画の対応',
      'Four stages and their research plans',
      stage_path('ja') + crosswalk('ja', collapsed=True),
      stage_path('en') + crosswalk('en', collapsed=True)),
    s('dashboard', '6領域の到達点と、残る12課題', 'Six domains and 12 remaining tasks',
      '<p>上段にできたこと、下段に次の壁を示します。各カードを開くと、次に実証する主要課題を確認できます。課題は並行して研究し、測定とモデルの結果を互いに返します。</p>' + status_grid('ja', detail=True) + '<p><a href="/ja/experiments/#tasks">12課題を実験ノートと照合する</a>と、どのデータで条件を変えて試せるかが分かります。</p>',
      '<p>Each card shows demonstrated capabilities and the next barrier. Expand it for the major tasks that still need evidence. Work proceeds in parallel, with measurements and models informing each other.</p>' + status_grid('en', detail=True) + '<p><a href="/experiments/#tasks">Match the 12 tasks to the research notes</a> to find a dataset and a condition to vary.</p>'),
    s('roadmap2050',
      '2030〜2050年の評価計画',
      'Review plans for 2030–2050',
      '<p><strong>2050年を挑戦目標として、何をいつまでに確かめるかを逆算します。</strong>測定の条件、個体と記憶、哺乳類での統合、人への適用、全工程の独立検証へ進む計画です。研究の開始年を指定するものではなく、長期の準備は並行して進めます。</p>' + horizon('ja', detail=True) + '<p>2030・2035年の段階は、<a href="/ja/future.html#gates">M1〜M4の検証課題</a>に対応します。後半はそれを大規模化し、人へ適用できる条件を検査する本サイトの提案です。小型動物での成功だけで、人でも成立すると判定しません。</p><p><strong>長期の準備は並行して進めます。</strong>本案では2026〜2030年に、人で必要な比較データと継続記録の設計を始め、2031〜2035年に実施可能な範囲の記録・追試の体制を整えます。速度・費用は2030年から見直します。生体から全脳情報を取得できると仮定した計画ではありません。</p><p>土台にしているのは、走査・解釈・シミュレーションを分けた2008年ロードマップと、現在の機能評価・測定研究です。これらの文献が、上記の年表を保証しているわけではありません。[[9B7EMU3K]][[XKB4CG64]][[EVWH7H32]]</p>',
      '<p><strong>Work backward from a 2050 challenge target to decide what to test and when.</strong> The plan progresses through measurement requirements, individual memory, mammalian integration, human applicability and independent validation of the complete workflow. These are review windows rather than research start dates; long-term preparation proceeds in parallel.</p>' + horizon('en', detail=True) + '<p>The 2030 and 2035 stages correspond to <a href="/future.html#gates">M1–M4</a>. Later stages propose scaling those tests and establishing conditions for human application. Success in a small animal alone does not establish transfer to humans.</p><p><strong>Long-lead preparations run in parallel.</strong> This proposal starts designing human comparison data and longitudinal recordings in 2026–2030, then establishes feasible recording and replication arrangements in 2031–2035. Throughput and cost are reviewed from 2030 onward. This does not assume that all necessary whole-brain information can be acquired in a living person.</p><p>The technical foundation is the 2008 roadmap’s separation of scanning, interpretation and simulation, together with current measurement and fidelity research. These sources do not establish the dates above.[[9B7EMU3K]][[XKB4CG64]][[EVWH7H32]]</p>'),
    s('quantitative-conditions',
      '2050年へ進むための定量条件',
      'Quantitative conditions for a 2050 scenario',
      '<p>以下の撮像年数は追加の稼働割合u=1で原表を比較した値です。休止の追加は<a href="/ja/future.html#scaling">計算機</a>で試せます。</p><p><strong>年次は編集上の点検時期です。</strong>2030・2035・2040・2045・2050年という等間隔は、依存する研究を見直すための便宜的な区切りで、成長率や成功確率から計算した日程ではありません。条件を満たす場合は次の統合を検討し、満たさない場合は工程と日程を延長します。早期・中期には測定誤差と個体差の根拠を集め、後期の必要速度を実測と比較します。</p><p>Collinsら（2025）の表3は、人の脳の撮像期間を試算しています。装置費1億米ドル相当という条件で、ExLSFMは333台で約34年、EMは200台で約1,667年です。前者は有効ボクセル12.4×12.4×30 nm、後者は3.6×3.6×45 nmで、同じ解像度の比較ではありません。EM速度は投影値、ExLSFMは拡大法との仮想的な組合せを含み、全脳で実証した運転実績ではありません。[[EVWH7H32]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>撮像だけに割り当てる時間</th><th>ExLSFMに必要な総取得速度</th><th>EMに必要な総取得速度</th></tr></thead><tbody><tr><td>5年</td><td>約6.8倍（34÷5）</td><td>約333.4倍（1,667÷5）</td></tr><tr><td>2年</td><td>約17倍（34÷2）</td><td>約833.5倍（1,667÷2）</td></tr></tbody></table></div></div><p class="small">倍率は表3の丸め値を割った本サイトの算術で、技術進歩の予測ではありません。台数と1台当たり速度の積に必要な倍率を表します。同じ台数を保つなら1台当たり速度が、同じ速度を保つなら台数が、それだけ増える必要があります。調達・建設・運転費まで線形に増えるとは仮定しません。</p><p>2046〜2050年の全期間を撮像に使えば、準備・再構成・校正・モデル化・独立検証の時間は残りません。工程は並行化の可否も含めて別々に見積もり、最も遅い工程と依存関係で全体の所要時間を判定します。マウス段階も、自動追跡・校正が必要精度を満たすことを通過条件にします。撮像年数は<a href="/ja/future.html#scaling">台数と速度の計算機</a>で変更できます。[[EVWH7H32]]</p><details class="method-details"><summary>撮像の前後の工程も小体積から実測します：切片作製・保存・再構成の条件を開く</summary><p>Collinsらの表3は、撮像以外にも次の条件を挙げています。2025年の見通しであり、その後の技術すべての現状を断定する表ではありません。[[EVWH7H32]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">工程</th><th scope="col">原著の条件</th><th scope="col">次に測ること</th></tr></thead><tbody><tr><th scope="row">切片・試料作製</th><td>EMは1台当たり3×3×0.16 mm³/日、ATUM 200台で人の脳の切片作製に約11.42年という試算です。ExLSFMは拡大前後の切り分けと切片間の再構成を未解決の課題に挙げています。</td><td>切片の歩留まり、欠損・歪み、再撮像と位置合わせ、分子標識との両立を、小体積で測ります。</td></tr><tr><th scope="row">保存</th><td>18 nm等方ボクセル、1 byte/voxel、2023年の11米ドル/TBを置くと、人の脳は約205.7 EB・約22.627億米ドルです。表3ではEM列に置き、ExLSFM列は色やbarcodingで追跡可能なままボクセルを大きくできなければ同じとしています。</td><td>この別の保存試算を、上の撮像解像度にそのまま流用しません。必要なチャネル、圧縮、複製、索引、処理中データと保守費を方式ごとに測ります。</td></tr><tr><th scope="row">再構成・校正</th><td>原著は全自動追跡の実例不足から計算資源を確定できないとしています。ExLSFMでは分子標識の利点に加え、拡大体積間の位置合わせを課題に挙げています。</td><td>セグメンテーションの過分割・誤併合、シナプス検出誤差、校正の人時、計算・転送時間を分け、許容精度を満たした元組織体積当たりで比べます。</td></tr></tbody></table></div></div></details><p>工程を単純に足すだけでも、撮像年数だけで代表させるだけでも不十分です。同時に進められる工程、引き渡しを待つ工程、再試行を記録し、全体で最も時間がかかる箇所を改善します。保存・撮像・再構成の条件が整えば、三つの研究ルートへ同じ個体の情報を渡す実験へ進めます。</p>',
      '<p>The imaging durations below compare the source tables at additional availability u=1. Explore extra downtime in the <a href="/future.html#scaling">calculator</a>.</p><p><strong>The years are editorial review windows.</strong> The five-year spacing from 2030 to 2050 is a convenient cadence for revisiting dependent work, not a schedule calculated from growth rates or success probabilities. Meeting a gate permits consideration of the next integration; missing it extends both the workflow and timetable. Early stages establish measurement-error and individual-difference evidence before comparing measured throughput with later requirements.</p><p>Table 3 of Collins et al. (2025) estimates imaging durations for a human brain. With US$100 million in instruments, the estimates are about 34 years for 333 ExLSFM instruments and 1,667 years for 200 EM instruments. Effective voxel sizes differ: 12.4×12.4×30 nm versus 3.6×3.6×45 nm. EM uses projected throughput; ExLSFM includes a hypothetical combination with expansion. Neither is demonstrated whole-brain operation.[[EVWH7H32]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th>Time for imaging alone</th><th>Required ExLSFM aggregate rate</th><th>Required EM aggregate rate</th></tr></thead><tbody><tr><td>5 years</td><td>About 6.8× (34/5)</td><td>About 333.4× (1,667/5)</td></tr><tr><td>2 years</td><td>About 17× (34/2)</td><td>About 833.5× (1,667/2)</td></tr></tbody></table></div></div><p class="small">These are this site\'s arithmetic from rounded table values, not forecasts of technological progress. They scale the product of instrument count and per-instrument throughput. Keeping one fixed requires increasing the other by that factor. Procurement, construction and operating cost are not assumed to scale linearly.</p><p>Using all of 2046–2050 for imaging leaves no time for preparation, reconstruction, correction, modelling or independent validation. Budget each separately, specifying possible overlap and workflow dependencies. The mouse gate also requires automated tracing/correction at adequate accuracy. Change instrument counts and rates in the <a href="/future.html#scaling">acquisition calculator</a>.[[EVWH7H32]]</p><details class="method-details"><summary>Measure the work before and after imaging on small volumes: sectioning, storage and reconstruction conditions</summary><p>Collins et al.’s Table 3 also identifies these conditions beyond imaging. It is a 2025 perspective, not a claim about every subsequent technology.[[EVWH7H32]]</p><div class="table-wrap"><div class="tbl"><table><thead><tr><th scope="col">Stage</th><th scope="col">Source assumptions</th><th scope="col">Next measurement</th></tr></thead><tbody><tr><th scope="row">Sectioning and preparation</th><td>EM: 3×3×0.16 mm³/day per instrument, with 200 ATUMs giving about 11.42 years to section a human brain. For ExLSFM, sectioning before/after expansion and reconstruction across sections remain development challenges in the paper.</td><td>Measure section yield, loss/distortion, reimaging/alignment and molecular-labelling compatibility on small volumes.</td></tr><tr><th scope="row">Storage</th><td>At isotropic 18 nm voxels, 1 byte/voxel and a 2023 price of US$11/TB, the estimate is about 205.7 EB and US$2.2627 billion for a human brain. Table 3 places it in the EM column; the ExLSFM column assumes the same unless colour/barcoding permits larger traceable voxels.</td><td>Do not directly reuse this separate storage scenario for the imaging resolutions above. Measure channels, compression, copies, indices, intermediate data and maintenance for each method.</td></tr><tr><th scope="row">Reconstruction and proofreading</th><td>The paper could not determine compute requirements without demonstrated fully automated tracing. For ExLSFM, it describes potential molecular-label benefits alongside expanded-volume alignment challenges.</td><td>Separate segmentation splits/false merges, synapse-detection errors, proofreading person-hours, compute and transfer time. Compare per original tissue volume meeting the chosen accuracy.</td></tr></tbody></table></div></div></details><p>Neither a simple sum of stage times nor imaging time alone determines total duration. Record concurrent work, dependencies and retries to identify the slowest part of the workflow. Once preservation, imaging and reconstruction meet the requirements, test delivery of the same individual’s information to all three research routes.</p>'),
    s('score-ledger', '達成率の配点と根拠', 'Achievement rubric and evidence', score_ledger('ja'), score_ledger('en')),
    s('timeline',
      '神経計測と脳モデル研究の年表',
      'Timeline of neural measurement and brain modelling',
      '<ol class="beats"><li class="beat"><span class="beat-date">1952</span><h3>電気的な動作を数式で記述</h3><p>Hodgkin–Huxleyモデルは膜電流を定量的に扱う基盤です。細胞の動作モデルと、個体全体の再現の距離を考える出発点になります。[[ADD207]]</p></li><li class="beat"><span class="beat-date">1986</span><h3>線虫のコネクトームという歴史的基盤</h3><p>Whiteらによる<i>C. elegans</i>の神経系の配線記述は、その後の全身コネクトームと回路研究の基盤となりました。この歴史的な位置付けは、先行研究を更新したCookら（2019）の記述に基づきます。コネクトームの作成と、動作する個体モデルの検証は別の課題です。[[ADD192]]</p></li><li class="beat"><span class="beat-date">2008</span><h3>WBEの工程と依存関係を整理</h3><p>SandbergとBostromのロードマップは、保存、走査、解釈、シミュレーションをつなぐ技術要件を整理しました。工程を分けて考える枠組みであり、現在の装置性能や完成年を保証するものではありません。[[9B7EMU3K]]</p></li><li class="beat"><span class="beat-date">2014</span><h3>神経系と身体をつなぐ公開モデルの構想</h3><p>OpenWormのPerspectiveは、<i>C. elegans</i>を対象とした統合モデルの構想と公開研究基盤を紹介しました。当時の設計と計画を示す資料であり、個体の全機能を再現した完成報告としては扱いません。[[8ZGBRSYV]]</p></li><li class="beat"><span class="beat-date">2018</span><h3>成体ハエの全脳EM画像を公開</h3><p>Zhengらは成体雌ハエ1個体の全脳EM画像ボリューム（FAFB）を公開し、選択した回路で追跡可能性を検証しました。これは画像の全脳取得の節目であり、この時点で全ニューロンのコネクトームを完成させた報告ではありません。後のFlyWireは、この画像を利用して再構成を進めました。[[ZHENG2018]][[ADD196]]</p></li><li class="beat"><span class="beat-date">2019</span><h3>線虫の雌雄を全身のコネクトームへ</h3><p>Cookらは<i>C. elegans</i>の雌雄同体と雄について、感覚入力から筋肉などの出力先までを含むコネクトームを示しました。複数個体の画像と一部の外挿を組み合わせた図であり、単一個体の全状態を測定した記録ではありません。[[ADD192]]</p></li><li class="beat"><span class="beat-date">2020</span><h3>中央脳の密な再構成と、マウス全脳への提案</h3><p>Schefferらのhemibrainは、成体雌ハエ1個体の中央脳の大部分を密に再構成し、約25,000ニューロンを約2,000万の化学シナプスで結びました。細胞型・回路解析とデータ再利用の基盤ですが、全脳コネクトームの完成や機能・記憶の再現とは区別します。[[SCHEFFER2020]]</p><p>同年、Abbottらはマウス全脳のシナプスコネクトームを、細胞型・長距離結合・個体差を調べる研究基盤として提案しました。自動化、切片の損失、計算量、費用を論じた論説であり、マウス全脳の再構成や機能再現を達成した報告ではありません。[[ISSUE282_ABBOTT2020]]</p></li>'
      '<li class="beat" id="bci-handwriting"><span class="beat-date">2021</span><h3>書こうとした文字を運動皮質の信号から出力</h3><p>Willettらは、脊髄損傷で手が麻痺した参加者1人が文字を書こうとしたとき、運動皮質の電極で活動を記録しました。提示文を書き写す課題では、毎分90文字をリアルタイムで出力し、自動訂正前の文字正解率は94.1%でした。[[WILLETT2021_HANDWRITING]]</p></li>'
      '<li class="beat" id="bci-language"><span class="beat-date">2023</span><h3>聞いた物語の大意を脳活動から推定</h3><p>Tangらは、3人が物語を聞いている間の脳活動を機能的MRI（fMRI）で記録しました。1人あたり約16時間の記録を使い、言語モデルを組み込んだ復号器を個人別に訓練しました。訓練に使わなかった物語でも、生成した文はしばしば別の言い回しで大意を捉えました。[[TANG2023_LANGUAGE]]</p><p>本人が以前に覚えた内容まで再現できるかは、別の想起課題で確かめる必要があります。<a href="/ja/future.html#bci-calibration">個人別の調整が別の日にも役立つかを調べる実験案</a></p></li>'
      '<li class="beat"><span class="beat-date">2023–2024</span><h3>ハエの脳規模のコネクトームと機能予測</h3><p>幼生脳のコネクトームと、FAFBから再構成した成体脳のFlyWireコネクトームが公開されました。接続に制約されたモデルによる視覚系の機能予測も前進しています。構造の完成度と、予測した機能の範囲は分けて評価します。[[ADD209]][[ADD196]][[XMYSQXY8]]</p></li><li class="beat"><span class="beat-date">2025</span><h3>対応を測り、比較する</h3><p>MICrONS、LICONN、ZAPBench、忠実度の研究が、構造と活動の対応、分子情報を伴う再構成、予測性能の比較、用途ごとの評価という課題を具体化しました。[[6TNZ57MZ]][[ADD198]][[FHPYMIG8]][[XKB4CG64]]</p></li><li class="beat"><span class="beat-date">2026</span><h3>脳と身体を結び付ける</h3><p>脳と腹側神経索を結ぶ統合データが発展しました。[[ADD199]][[ADD188]] 身体を含むモデルのプロジェクト発表と、それをアップロードと呼べるかについての議論もあります。公式な技術説明、論文で検証した結果、個体の機能・記憶の再現を区別する必要があります。[[EON]][[CCFLY]]</p></li></ol>',
      '<ol class="beats"><li class="beat"><span class="beat-date">1952</span><h3>Quantifying electrical dynamics</h3><p>The Hodgkin–Huxley model provides a foundation for membrane-current modelling. It also illustrates the distance between modelling a cellular process and reproducing an individual organism.[[ADD207]]</p></li><li class="beat"><span class="beat-date">1986</span><h3>The foundational worm wiring diagram</h3><p>White et al.’s description of wiring in the <i>C. elegans</i> nervous system provided a foundation for later whole-animal connectomes and circuit studies. This historical attribution follows Cook et al. (2019), which updated the earlier work. Constructing a wiring diagram and validating a functioning model of an individual remain separate tasks.[[ADD192]]</p></li><li class="beat"><span class="beat-date">2008</span><h3>Organising WBE requirements and dependencies</h3><p>Sandberg and Bostrom’s roadmap organised the technical requirements linking preservation, scanning, interpretation and simulation. It provides a framework for separating stages, rather than establishing current instrument performance or a completion date.[[9B7EMU3K]]</p></li><li class="beat"><span class="beat-date">2014</span><h3>An open modelling programme linking nervous system and body</h3><p>The OpenWorm perspective described an integrated modelling programme and open research infrastructure for <i>C. elegans</i>. It documents the design and plans at that time, rather than reporting completed reproduction of all functions of an individual.[[8ZGBRSYV]]</p></li><li class="beat"><span class="beat-date">2018</span><h3>A whole-brain EM image volume of an adult fly</h3><p>Zheng et al. released the FAFB EM image volume of one adult female fly brain and validated tracing in selected circuits. This was a milestone in whole-brain imaging, rather than a completed reconstruction of every neuron’s connections. FlyWire later built its reconstruction from these images.[[ZHENG2018]][[ADD196]]</p></li><li class="beat"><span class="beat-date">2019</span><h3>Whole-animal connectomes of both worm sexes</h3><p>Cook et al. presented connectomes of hermaphrodite and male <i>C. elegans</i>, spanning sensory inputs and outputs to muscles and other organs. They combine images from several animals with some extrapolation; they are not measurements of every state in one individual.[[ADD192]]</p></li><li class="beat"><span class="beat-date">2020</span><h3>Dense central-brain reconstruction and a mouse whole-brain proposal</h3><p>Scheffer et al.’s hemibrain densely reconstructed a large portion of one adult female fly’s central brain, linking about 25,000 neurons through about 20 million chemical synapses. It supports cell-type analysis, circuit studies and reuse, while remaining distinct from a completed whole-brain connectome or reproduction of function and memory.[[SCHEFFER2020]]</p><p>In the same year, Abbott et al. proposed a synapse-level mouse whole-brain connectome as a resource for cell types, long-range wiring and individual variation. This commentary discusses automation, section loss, computation and cost; it does not report completed mouse whole-brain reconstruction or functional emulation.[[ISSUE282_ABBOTT2020]]</p></li>'
      '<li class="beat" id="bci-handwriting"><span class="beat-date">2021</span><h3>Attempted handwriting decoded from motor cortex</h3><p>Willett et al. recorded motor-cortex activity with implanted electrodes as one participant with hand paralysis after spinal cord injury attempted to write. When copying prompted sentences, the system produced 90 characters per minute in real time with 94.1% character accuracy before autocorrection.[[WILLETT2021_HANDWRITING]]</p></li>'
      '<li class="beat" id="bci-language"><span class="beat-date">2023</span><h3>Decoding the gist of a story someone heard</h3><p>Tang et al. used functional MRI (fMRI) to record three people listening to stories. They trained a separate decoder for each person using about 16 hours of recordings and a language model. On stories held out of training, the decoded text often conveyed the gist using different words.[[TANG2023_LANGUAGE]]</p><p>Testing what the same person learned earlier requires a separate recall task. <a href="/future.html#bci-calibration">A proposed test of whether personal calibration helps on another day</a></p></li>'
      '<li class="beat"><span class="beat-date">2023–2024</span><h3>Fly-brain connectomes and functional prediction</h3><p>The larval brain connectome and the adult FlyWire connectome reconstructed from FAFB became available. Connectome-constrained models also advanced functional prediction in the visual system. Structural coverage and the range of predicted functions require separate evaluation.[[ADD209]][[ADD196]][[XMYSQXY8]]</p></li><li class="beat"><span class="beat-date">2025</span><h3>Measuring and benchmarking correspondence</h3><p>MICrONS, LICONN, ZAPBench and fidelity research sharpened questions about structure–activity correspondence, reconstruction with molecular information, predictive benchmarking and evaluation for particular purposes.[[6TNZ57MZ]][[ADD198]][[FHPYMIG8]][[XKB4CG64]]</p></li><li class="beat"><span class="beat-date">2026</span><h3>Linking brains with bodies</h3><p>Integrated datasets linking brain and ventral nerve cord advanced.[[ADD199]][[ADD188]] Project announcements of embodied models also prompted debate about calling them uploads. Official technical accounts, results tested in papers, and reproduction of an individual’s functions and memories need to be distinguished.[[EON]][[CCFLY]]</p></li></ol>'),
    s('early',
      '初期構想と2008年ロードマップ',
      'Early concepts and the 2008 roadmap',
      '<p>Joseph StroutのMind Uploading Home Pageは、走査、計算機、置換などの技術的構想を整理した初期ウェブ資料です。ページは2006年の更新日を示しています。研究課題の歴史を知る資料として有用ですが、現在の解像度、費用、計算性能、達成状況の根拠にはそのまま使えません。[[STROUT]]</p><p>SandbergとBostromの2008年の技術ロードマップは、保存から走査、解釈、シミュレーションまでを依存関係として整理しました。その枠組みは参照点になりますが、当時の数値見積もりは現在の実測や方式に照らして更新する必要があります。[[9B7EMU3K]]</p>',
      "<p>Joseph Strout's Mind Uploading Home Page is an early web resource organizing scanning, computation, and replacement proposals. It displays a 2006 update date. It is useful historical context, but its resolution, cost, computing, and feasibility assumptions are not current evidence.[[STROUT]]</p><p>Sandberg and Bostrom's 2008 technical roadmap organized preservation, scanning, interpretation, and simulation as dependencies. Its framework remains a reference point; quantitative estimates need reassessment against current measurements and methods.[[9B7EMU3K]]</p>"),
    s('review',
      '総説：State of Brain Emulation Report',
      'Review: State of Brain Emulation Report',
      '<p><em>State of Brain Emulation Report 2025</em>は関連技術を整理した総説です。本サイトは、2026年公開の最終版（182ページ）を参照しています。題名の「2025」と最終版の公開年を区別してください。技術の見通しや費用の推定を、個別実験で達成した結果とは分けて読みます。[[REPORTFINAL]]</p>',
      "<p><em>State of Brain Emulation Report 2025</em> is a broad technical review. This guide uses the 182-page final report released in 2026; the title's “2025” is distinct from that release year. Projections and cost estimates should be separated from experimentally achieved results.[[REPORTFINAL]]</p>"),
    s('contribute', '現在の成果から着手できる研究', 'Research that can begin from current evidence',
      '<p>Carboncopiesは、更新ロードマップで研究課題を整理しています。BrainGenixは測定からモデルへの変換を支える開発基盤です。Brain Emulation Challengeでは、人工回路を使って復元法を評価します。公式ページに示された活動と、このページの2050年案は区別してください。[[CCROADMAP]][[CCRESEARCH]][[CCCHALLENGE]]</p><p>今すぐ始めるなら、<a href="/ja/action.html">既存のコネクトームモデルを再現し、誤差が機能予測をどう変えるか調べる研究</a>が、2030年段階の具体的な入口です。進捗は「新しい論文の数」だけでなく、どの通過条件が新たに満たされたかで更新します。</p>',
      '<p>Carboncopies organizes open questions through its roadmap update. BrainGenix provides development infrastructure for conversion from measurements to models. The Brain Emulation Challenge evaluates reconstruction methods using synthetic circuits. Distinguish those officially described activities from this page’s 2050 plan.[[CCROADMAP]][[CCRESEARCH]][[CCCHALLENGE]]</p><p>A concrete entry point for the 2030 stage is <a href="/action.html">reproducing an existing connectome model and testing how reconstruction errors alter functional predictions</a>. Track which gates gain evidence, alongside new publications.</p>'),
])

page('resources',
     '文献・データ・用語',
     'Literature, data, and terminology',
     '直接WBEを扱う研究から、計測、記憶、逆問題、神経プロテーゼ、計算基盤までをたどれます。',
     'Explore direct WBE research and enabling work on measurement, memory, inverse problems, neural prosthetics, and computing.', [
    s('start',
      '目的別の推奨資料',
      'Recommended sources by purpose',
      '<div class="cards"><article class="card"><h3>全体像</h3><p>2008年ロードマップとState of Brain Emulation Report。[[9B7EMU3K]][[REPORTFINAL]]</p></article><article class="card"><h3>計測</h3><p>Collinsらの方式比較とLICONN。[[EVWH7H32]][[ADD198]]</p></article><article class="card"><h3>同定</h3><p>LappalainenらとHanらの検証研究。[[XMYSQXY8]][[274IXB72]]</p></article><article class="card"><h3>評価</h3><p>LinssenとKoene、ZAPBench、Brain Emulation Challenge。[[XKB4CG64]][[FHPYMIG8]][[CCCHALLENGE]]</p></article></div>',
      '<div class="cards"><article class="card"><h3>Overview</h3><p>The 2008 roadmap and State of Brain Emulation Report.[[9B7EMU3K]][[REPORTFINAL]]</p></article><article class="card"><h3>Measurement</h3><p>Collins et al.’s modality comparison and LICONN.[[EVWH7H32]][[ADD198]]</p></article><article class="card"><h3>Identification</h3><p>Lappalainen et al. and Han et al.[[XMYSQXY8]][[274IXB72]]</p></article><article class="card"><h3>Evaluation</h3><p>Linssen and Koene, ZAPBench, and the Brain Emulation Challenge.[[XKB4CG64]][[FHPYMIG8]][[CCCHALLENGE]]</p></article></div>'),
    s('library',
      '確認済みの文献・公式ウェブ資料',
      'Reviewed literature and official web sources',
      '<p>以下は<strong>取得した本文を確認し、本解説に使用した文献</strong>です。</p><details class="method-details"><summary>本文確認の範囲と除外基準</summary><p>取得版に含まれる本文・方法・結果・考察・付録を対象とし、各項目に確認範囲を記録しています。図説明の読了と図像の目視確認は区別します。別添補足・元データ・未取得の図像まで一律に確認したという意味ではなく、論文の追試でもありません。</p><p>未取得資料と、保管だけを行った未読資料は公開引用から除外しています。</p></details>{{library}}',
      '<p>This catalogue contains sources whose acquired full text was reviewed and used in the guide.</p><details class="method-details"><summary>Review scope and exclusion criteria</summary><p>Coverage includes the text, methods, results, discussion and appendices present in the acquired version, as recorded per entry. Reading captions is distinct from visually inspecting figures. This does not claim uniform review of separate supplements, source data or unavailable images, nor experimental replication.</p><p>Unavailable sources and stored-but-unread material are excluded from public citations.</p></details>{{library}}'),
    s('reproducible-sources',
    '構造・活動・モデルを再利用するための資料',
    'Sources for reusable structure, activity and models',
    '''<ul><li><strong>CAVE：</strong>校正によって変化する細胞IDと注釈を、時点を指定して扱う基盤です。再解析にはデータ版と問い合わせ条件を残します。[[DORKENWALD2025_CAVE]]</li>
    <li><strong>NWB：</strong>活動・刺激・行動などの記録とメタデータを共通時刻へそろえて記述します。時計の同期精度も別途検査します。[[RUBEL2022_NWB]]</li>
    <li><strong>SONATA：</strong>回路・実行設定・入出力を共有する形式です。シミュレーター固有定義への依存も残るため、同じ形式だけでは同じ計算結果を保証しません。[[DAI2020_SONATA]]</li>
    <li><strong>NeuroMechFly v2：</strong>感覚と身体の相互作用を試すモデル基盤です。制御器の学習による行動生成と、元の個体の神経状態の復元を分けて評価します。[[WANGCHEN2024_NMF2]]</li></ul>
    <p>引用IDから実際の使用ページ・節へたどれる<a href="/data/literature-index.json" download>文献索引JSON</a>を提供します。公開文献だけから自動生成し、未読候補は混ぜません。分野別件数と各資料の確認範囲も含みます。</p>''',
    '''<ul><li><strong>CAVE:</strong> supports time-specific access to cell identities and annotations during proofreading. Preserve dataset versions and query conditions for reanalysis.[[DORKENWALD2025_CAVE]]</li>
    <li><strong>NWB:</strong> represents activity, stimulus, behaviour and metadata against a common time base. Synchronization accuracy still needs testing.[[RUBEL2022_NWB]]</li>
    <li><strong>SONATA:</strong> shares circuits, run settings and inputs/outputs. Simulator-specific dependencies can remain; a shared format alone does not guarantee matching computations.[[DAI2020_SONATA]]</li>
    <li><strong>NeuroMechFly v2:</strong> provides a platform for sensorimotor and body interactions. Evaluate trained behavioural controllers separately from reconstruction of an original individual's neural state.[[WANGCHEN2024_NMF2]]</li></ul>
    <p>The <a href="/data/literature-index.json" download>literature index JSON</a> maps citation IDs to actual pages and sections. Generated from public reviewed references only, it excludes unread candidates and includes category counts and review scopes.</p>'''),
    s('citation-rights',
      '本サイトの引用・再利用条件',
      'Citing and reusing this site',
      '<p>引用例：<strong>yasufumi-nakata. <em>{{site_title}}</em>. {{edition_date}}版. https://mind-upload.com/.</strong>利用したページの題名・URL・閲覧日を併記してください。厳密に同じ版を指す場合は、GitHubの変更履歴から該当コミットの固定URLも記録してください。機械可読の書誌は<a href="/CITATION.cff" download>CITATION.cff</a>にあります。DOIは付与していません。</p><p><strong>本サイト全体への包括的な再利用許諾は付与していません。</strong>第三者の論文・図版等には各資料の条件が適用されます。CC BYなどの図版条件を本サイト全体へ拡張しないでください。以前の版は、その版に付された条件を参照してください。再利用の相談は上記の連絡先へお寄せください。</p>',
      '<p>Suggested citation: <strong>yasufumi-nakata. <em>{{site_title}}</em>. Edition {{edition_date}}. https://mind-upload.com/.</strong> Include the title and URL of the page used and your access date. For a fixed revision, also record its commit permalink from the GitHub history. Machine-readable metadata are in <a href="/CITATION.cff" download>CITATION.cff</a>. No DOI has been assigned.</p><p><strong>No blanket reuse license is granted for this site.</strong> Third-party papers and figures retain their own terms. Figure licenses such as CC BY do not apply to the entire site. Consult the terms attached to any earlier version when using that version. Direct reuse enquiries to the contact above.</p>'),
    s('repository',
      '本サイトの原稿・更新履歴',
      'Site source and revision history',
      '<p>本サイトは<strong><a href="https://github.com/yasufumi-nakata">yasufumi-nakata</a>が執筆・編集する個人の研究ガイド</strong>です。Carboncopies Foundationの公開資料は引用元として使用しています。同団体の公式サイト、公式声明、監修・承認を受けた文書として発行するものではありません。</p><p>内容への連絡や訂正依頼は<a href="https://github.com/yasufumi-nakata/mind-upload/issues">GitHub Issues</a>へお寄せください。該当ページ、節、問題の記述と根拠を記載してください。確認後に本文と更新記録へ反映し、根拠が確定しない場合は不確実性を明記します。<a href="https://github.com/yasufumi-nakata/mind-upload/commits/main/">全変更履歴</a>から旧版との差分を確認できます。</p>',
      '<p>This is a <strong>personal research guide written and edited by <a href="https://github.com/yasufumi-nakata">yasufumi-nakata</a></strong>. Public Carboncopies Foundation material is used as cited source material. The site is not issued as an official Foundation website, statement, supervised publication or endorsed document.</p><p>Send questions or correction requests through <a href="https://github.com/yasufumi-nakata/mind-upload/issues">GitHub Issues</a>, identifying the page, section, statement and supporting evidence. Verified corrections are reflected in the text and revision record; unresolved evidence is marked as uncertain. The <a href="https://github.com/yasufumi-nakata/mind-upload/commits/main/">complete change history</a> provides differences from earlier versions.</p>'),
    s('glossary',
      '用語解説への案内',
      'Guide to the glossary',
      '<p>用語の定義は<a href="/ja/science.html#glossary">科学的基礎の用語解説</a>にまとめています。</p>',
      '<p>Definitions are collected in the <a href="/science.html#glossary">glossary on the foundations page</a>.</p>'),
    s('method',
      '探索範囲と引用の方法',
      'Search scope and citation method',
      '<p>個体の脳機能を復元するための研究課題に沿って資料を選びました。文献ごとに確認した範囲を記し、原著の正規の配布先へ案内します。</p><p>引用はページごとの番号式です。著者、題名、年、媒体、巻号・ページまたは論文番号、DOIまたは原文URLを記載します。著者が多い場合は先頭6名と「et al.」を表示します。ウェブ資料には確認日を付け、査読論文、プレプリント、技術報告、団体の公式説明を区別します。</p><details class="method-details"><summary>文献探索の範囲と採用手順の詳細</summary><p>2026年12月23日の追補では、配線と活動、組織と記憶、計算と身体の関係を9つの問いに分けました。imozuruで参考文献と被引用文献をたどり、各問いで4か所ずつ原文を照合しました。引用には、取得版を読み、対象となる主張を確認した資料を使いました。<a href="/ja/experiments/#methods">実験ノート</a>から、使用した版と計算条件をたどれます。</p><p>2026年12月21日の追補では、ハエの匂いの記憶と個体差に対象を絞りました。imozuruで論文を検索し、参考文献と引用した論文をたどりました。原著と公開データを照合し、行動・神経活動・モデル内の学習を区別できる7件を採用しました。</p><p>資料の探索は、Carboncopiesの公開文献集・FAQ・研究ページから始めました。Stroutの歴史資料と旧サイトの引用も参照しました。計測とシステム同定の文献を集め、機能予測と神経補綴も対象にしました。2026年11月6日の追補では、Issue #282–292で挙がった20件のDOIをScopusで照会し、検索結果19件の書誌を保存しました。その後、出版社・PMC・大学公開版の本文を取得し、今回の論点に必要な文献を確認して採用しました。Scopusの検索一致やダウンロード完了表示だけを本文確認の根拠にはしていません。候補の全件採用やデータベースの網羅検索ではありません。哲学・倫理は本解説の対象にしません。[[CCLIBRARY]][[CCFAQ]][[STROUT]]</p><p>全文の確認は、保存したPDFまたは当該ウェブページの本文が対象です。別ファイルとして提供される未取得の補足資料まで読了したという意味ではありません。書籍から章を用いた場合は、その章の範囲を明記します。研究提案は本サイトの提案と示し、原著の実施結果と混同しません。</p></details>',
      '<p>This guide selects sources for research questions about recovering an individual’s brain function. Entries give the scope of review and link to legitimate distribution sources.</p><p>Citations are numbered within each page. Records include authors, title, year, venue, volume/issue/pages or article number, and DOI or source URL. Long author lists display six names followed by “et al.” Web resources have access dates; peer-reviewed papers, preprints, technical reports and organisational statements are distinguished.</p><details class="method-details"><summary>Details of the search scope and adoption procedure</summary><p>On 23 December 2026 we grouped the questions about wiring and activity, tissue and memory, and computation and the body into nine searches. We traced references and citing papers with imozuru, checking four passages per topic. We cite editions we read and checked for the relevant claims. The <a href="/experiments/#methods">research notes</a> link each calculation to its input versions and assumptions.</p><p>The 21 December 2026 update focused on odor memory and individual differences in flies. We used imozuru for literature searches and followed references and citing papers. We checked primary texts and public data and selected seven works to distinguish behavior, neural activity and learning in models.</p><p>The search began with Carboncopies’ public library, FAQ and research pages. It also used Strout’s historical resource and the previous site’s references. The scope covered measurement and system identification, as well as functional prediction and neuroprosthetics. For the 6 November 2026 update, 20 DOIs raised by Issues #282–292 were queried in Scopus and bibliographic records for 19 results were saved. Full texts were then acquired from publishers, PMC and university repositories, with relevant sources reviewed before adoption. A Scopus match or download notification alone was not treated as full-text review. This was neither adoption of every candidate nor an exhaustive database search. Philosophy and ethics are outside this guide\'s scope.[[CCLIBRARY]][[CCFAQ]][[STROUT]]</p><p>Full-text review covers the saved PDF or the cited webpage, not separate supplementary files that were not acquired. For a book chapter, the chapter scope is stated. Proposed experiments are explicitly identified as proposals, separate from original findings.</p></details>'),
    s('changes',
      '版ごとの更新内容',
      'Changes by edition',
      '<p>2026年11月7日：Issue #293–307に対応しました。公開基準に基づく達成率，研究段階と課題の対応，観測モデル，学習則の同定，モデル別の誤差試験を追加しました。取得工程と稼働割合，個体数の検定分解能，用語・見出しも更新しています。Scopusで追加候補7件の書誌を照合し，原典を読んだ4資料を採用しました。ウェブ資料も文献検索へ含めました。</p><p>2026年11月6日：理念「SFを現実にする」を軸に、トップを現在地と実現への道筋から読める構成へ改めました。三つの相補的な研究ルート、実現までに必要な四段階、次の実験と成功が開く可能性を追加しています。これらは既存の確認資料をつないだ本サイトの研究提案です。</p><p>2026年11月6日：Issue #282–292に対応して、撮像速度の条件と、人で必要な参照記録を追補しました。グリアとシナプス外伝達も追加しています。個体比較、近似事後分布、統計的な判定手順を説明しました。年表、シナプス数と接続数、著者・BibTeXも修正し、個人サイトとしての編集方針・引用方法・再利用条件を明記しました。</p><p>1986年の起点は既読のCookらによる歴史的帰属として記載し、Whiteらの原著全体を今回読了した扱いにはしていません。Markramら（2015）の候補は今回の本文確認が完了していないため、確認済み文献と年表への直接採用を保留しました。[[ADD192]]</p>',
      '<p>7 November 2026: addressed Issues #293–307. Added a criterion-based achievement score, stage/task mappings, observation models, learning-rule inference and model-specific error experiments. Revised acquisition and availability assumptions, individual-count resolution, terms and headings. Matched seven candidate records in Scopus and added four full-text-reviewed sources. The catalogue now also includes reviewed web resources.</p><p>6 November 2026: Reorganized the guide around its purpose of helping turn science fiction into reality. The home page now leads with current foundations and the path forward: three complementary routes, four stages toward realization, next experiments and what success would open. These are this site’s research proposals, built from the existing reviewed sources.</p><p>6 November 2026: The response to Issues #282–292 added throughput conditions and human reference-data requirements. It also covered glial and extrasynaptic mechanisms. Individual comparisons, approximate posteriors and statistical decision procedures were added. It also revises historical milestones, synapse-versus-edge counts, author records and BibTeX, and specifies the personal site’s editorial, citation and reuse policies.</p><p>The 1986 starting point is attributed through the reviewed Cook et al. paper, not presented as a new full-text review of the White et al. original. The Markram et al. (2015) candidate remains outside the reviewed catalogue and direct timeline citations because its full-text review was not completed in this update.[[ADD192]]</p>'),
    s('search-coverage-20261109',
    '2026年11月9日の探索範囲と残る確認',
    'Search coverage and remaining review, 9 November 2026',
    '''<p>今回の追補では35件の英日検索式で、直接のWBE研究、構造・分子、計測、保存、記憶・学習、同定、計算・身体、再現性を横断しました。出版社、PubMed/PMC、プレプリント、研究機関の公開情報と、種文献の参考文献を入口にしました。検索結果と参考文献欄から得た候補は、本文確認済み資料と分けて扱いました。</p>
    <details class="method-details"><summary>2026年11月9日の採用件数・残る確認・検索式の詳細を開く</summary><p>今回採用したのは6資料です。全67件の公開文献についてDOIの正規化による重複、ID、日英の確認範囲、引用箇所を検査します。新規資料では引用に必要な本文・結果・考察・方法の確認箇所を明記しています。全付録・全図像・元データの読了や追試を主張しません。</p>
    <p><strong>残る確認：</strong>新しい分子計測、X線・配列によるコネクトミクス、校正自動化、最適介入、広域モデルの2026年候補には本文未確認のものが残ります。既存の51資料の全件再読はしていません。今回の検索は専門データベース全件のエクスポートではなく、検索順位・言語・入手性による偏りがあります。ネット上を調べ尽くしたことや、未発見研究の不存在を保証するものではありません。</p>
    <p>分野別の採用条件と検索式は<a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/docs/literature-search-2026-11-09.md">調査方法</a>にまとめています。公開サイトには候補を確定引用として混ぜず、採用資料の正規配布先へ案内します。</p></details>''',
    '''<p>This update used 35 English/Japanese web queries across direct WBE research, structure/molecules, measurement, preservation, memory/learning, identification, computation/body and reproducibility. Discovery used publishers, PubMed/PMC, preprints, institutional sources and seed-paper bibliographies. Search and bibliography candidates were kept separate from reviewed sources.</p>
    <details class="method-details"><summary>Open the 9 November 2026 adoption counts, remaining review and search queries</summary><p>Six sources were adopted. All 67 public records are checked for normalized-DOI duplicates, IDs, bilingual review scopes and citation locations. New records specify the full-text results, discussion and methods relevant to their citations. This does not claim review of every appendix, figure image or source dataset, or experimental replication.</p>
    <p><strong>Still to review:</strong> 2026 candidates in molecular measurement, X-ray/sequencing connectomics, automated proofreading, optimal interventions and large-scale models remain unreviewed. The 51 previously adopted literature sources were not all reread. This was not a complete export of specialist databases; ranking, language and access biases remain. It neither exhausts the internet nor proves that undiscovered studies do not exist.</p>
    <p>Domain-specific criteria and queries are in the <a href="https://github.com/yasufumi-nakata/mind-upload/blob/main/docs/literature-search-2026-11-09.md">search method</a>. Unreviewed candidates are excluded from public evidence; adopted entries link to legitimate sources.</p></details>'''),
])

# 9 November 2026: scoped full-text additions and an evidence-to-experiment index.
PAGES['progress']['sections'].append(s('acquisition-2026',
    '2026年の計測・保存から次の検証へ',
    'From 2026 acquisition results to the next validation',
    '''<h3>広域の膜電位計測</h3><p>Wangらはゼブラフィッシュ幼生を200.8 Hzで撮像しました。解析に残った推定ニューロンは12,935–19,039個です。脳体積の約85%という撮像範囲と、推定総ニューロン数の約4分の1という記録割合を区別します。別の単一面の201細胞で1 kHz記録を200 Hzへ間引く比較では、平均30%のスパイクを見逃しました。全スパイクの回復を意味しません。[[WANG2026_VOLTAGE]]</p>
    <h3>保存後の海馬機能</h3><p>Germanらは成体マウス組織のガラス化・復温後に電気生理と可塑性を評価しました。in situ脳保存後の機能評価も、取り出した海馬切片で行われています。評価可能な標本の割合は低く、短期可塑性などに変化が残りました。既得記憶・全脳統合機能・個体回復の実証ではありません。[[GERMAN2026_VITRIFICATION]]</p>
    <p><strong>次の一歩：</strong>取得できた細胞・信号と、除外した細胞・標本を同時に報告します。必要な検出率と同等性の幅を先に決め、未使用条件で再評価します。詳しい設計は<a href="/ja/action.html#collection-experiments">文献から組み立てる六つの実験</a>へ進んでください。達成率の配点・判定は今回変更していません。</p>''',
    '''<h3>Distributed voltage measurements</h3><p>Wang et al. imaged larval zebrafish at 200.8 Hz, retaining 12,935–19,039 putative neurons for analysis. Distinguish approximately 85% spatial coverage from recording about one-quarter of estimated neurons. In a separate single-plane comparison of 201 cells, downsampling 1-kHz recordings to 200 Hz missed 30% of spikes on average; this does not recover every spike.[[WANG2026_VOLTAGE]]</p>
    <h3>Hippocampal function after preservation</h3><p>German et al. evaluated electrophysiology and plasticity after vitrifying and rewarming adult mouse tissue. Functional evaluation after in situ brain preservation also used subsequently prepared hippocampal slices. Yield was low, and differences remained, including short-term plasticity. Previously acquired memories, integrated whole-brain function and organism recovery were not demonstrated.[[GERMAN2026_VITRIFICATION]]</p>
    <p><strong>Next step:</strong> report retained cells/signals alongside excluded cells/specimens. Prespecify detection requirements and equivalence bounds, then test held-out conditions. See <a href="/action.html#collection-experiments">six experiments built from the literature</a>. This update does not change achievement weights or adjudications.</p>'''))

PAGES['action']['sections'].append(s('collection-experiments',
    '文献から組み立てる六つの実験', 'Six experiments built from the literature',
    '''<p><strong>以下は本サイトの研究提案です。</strong>原著の達成事項や、実施済みの実験ではありません。既存のR01–R12を使い、実証を一段ずつ接続します。データ利用条件と必要な審査・同意を満たしてから着手してください。</p>
    <ol><li><strong>R01–R02：校正誤差を機能誤差へ結び付けます。</strong>FlyWireなどの固定版を使い、誤結合・切断・シナプス欠落を別々に加えます。次数を保つ対照、同予算の再同定あり／なしを比較します。成果物は誤差量と未使用課題の性能の対応表です。許容幅を超えたら、撮像量より校正・重み測定を優先します。[[ADD196]][[PWIYMZP7]][[DORKENWALD2025_CAVE]]</li>
    <li><strong>R03–R04：速さと観測漏れを切り分けます。</strong>電位・カルシウムの観測モデルを別に定義します。既知スパイクの人工データで、間引き・ノイズ・細胞欠測を変えます。個体・試行を分離して予測と検出率を採点し、外れる領域へ追加計測を割り当てます。[[WANG2026_VOLTAGE]][[FHPYMIG8]]</li>
    <li><strong>R05–R06：機能と学習則の候補を競わせます。</strong>接続のみ、活動のみ、両者、必要な状態を加えたモデルを同じ予算で比較します。未知の介入・逆転学習で差が出なければ、候補の予測が分かれる介入を選び直します。成果物は適合値だけでなく、残る候補と識別条件です。[[XMYSQXY8]][[NEW_MEHTA2024]][[ISSUE283_RANDI2023]]</li>
    <li><strong>R07–R08：構造保存と機能保存を同時に測ります。</strong>新鮮組織・薬剤処理のみ・保存後を比較し、失敗標本も分母へ残します。細胞種・領域ごとの構造、代謝、電気生理、可塑性を独立に採点します。保持済み記憶の試験を別に設計できるまで、可塑性を記憶回復と読み替えません。[[SDSWEA5J]][[GERMAN2026_VITRIFICATION]][[LP5F3H2Q]]</li>
    <li><strong>R09–R10：身体のモデルが結論を変えるか試します。</strong>同じ神経モデルを開ループと閉ループで比較し、遅延・地形・感覚ノイズを変えます。生物由来の接続、訓練した制御器、手設計の部分を明記します。独立した実装で再現できた範囲から長期学習へ進みます。[[WANGCHEN2024_NMF2]][[ADD203]][[DAI2020_SONATA]]</li>
    <li><strong>R11–R12：元個体との対応を第三者が再計算します。</strong>構造版・共通時計・細胞対応・除外基準・乱数種・実行環境を固定します。同個体、他個体、平均モデルを、答えを学習に使わない記憶課題で比較します。信頼区間が事前の同等性幅に入るかを検査し、識別力不足なら「同じ」と判定せず記録量を見直します。[[RUBEL2022_NWB]][[ISSUE286_LAKENS2017]][[ISSUE286_ROBERTS2017]]</li></ol>
    <p><strong>最初の成果物：</strong>一つの固定データ版、最小の対照モデル、未使用データの分割、再実行手順、失敗条件をそろえた小さな評価一式を作ります。成功後に別個体・別回路へ広げます。期限や成功確率は文献数から算出しません。</p>''',
    '''<p><strong>These are this guide's proposed experiments, not completed results.</strong> They connect evidence using existing R01–R12 IDs. Meet data-use conditions and necessary review/consent requirements before starting.</p>
    <ol><li><strong>R01–R02: connect proofreading errors to functional errors.</strong> Freeze a dataset such as FlyWire, then inject false merges, splits and missing synapses separately. Compare degree-preserving controls and equal-budget fits with/without refitting. Deliver error-versus-held-out-performance curves. If tolerances fail, prioritize proofreading or weight measurements over more imaging.[[ADD196]][[PWIYMZP7]][[DORKENWALD2025_CAVE]]</li>
    <li><strong>R03–R04: separate speed from missed observations.</strong> Define distinct voltage and calcium observation models. Vary downsampling, noise and missing cells on synthetic data with known spikes. Separate animals and trials when scoring prediction and detection; target additional measurements to failure regions.[[WANG2026_VOLTAGE]][[FHPYMIG8]]</li>
    <li><strong>R05–R06: compare candidate dynamics and learning rules.</strong> Match budgets for connectivity-only, activity-only, combined and additional-state models. If unseen interventions or reversal learning cannot distinguish them, select interventions where predictions diverge. Deliver remaining candidates and identifying conditions, not just fitted values.[[XMYSQXY8]][[NEW_MEHTA2024]][[ISSUE283_RANDI2023]]</li>
    <li><strong>R07–R08: measure structural and functional preservation together.</strong> Compare fresh, agent-only and preserved tissue; retain failures in denominators. Score structure, metabolism, electrophysiology and plasticity separately by cell type and region. Design an independent retained-memory test before treating plasticity as memory recovery.[[SDSWEA5J]][[GERMAN2026_VITRIFICATION]][[LP5F3H2Q]]</li>
    <li><strong>R09–R10: test dependence on the body model.</strong> Compare open and closed loops for one neural model while varying latency, terrain and sensory noise. Label biological connectivity, trained controllers and engineered components separately. Establish reproducibility in another implementation before extending to long-term learning.[[WANGCHEN2024_NMF2]][[ADD203]][[DAI2020_SONATA]]</li>
    <li><strong>R11–R12: independently recompute individual correspondence.</strong> Freeze structure versions, common clocks, cell matches, exclusions, seeds and execution environments. Compare own-individual, other-individual and average models on memory tests whose answers never enter fitting. Test confidence intervals against prespecified equivalence bounds; insufficient discrimination calls for more data, not an equivalence claim.[[RUBEL2022_NWB]][[ISSUE286_LAKENS2017]][[ISSUE286_ROBERTS2017]]</li></ol>
    <p><strong>First deliverable:</strong> one small benchmark containing a fixed dataset version, minimal controls, held-out split, rerun instructions and failure criteria. Expand to another individual or circuit after success. Publication counts do not yield deadlines or success probabilities.</p>'''))

for section in PAGES['resources']['sections']:
    if section['id'] == 'changes':
        # The newest entry stays visible; earlier entries fold.
        section['body']['ja'] = ('<p>2026年12月23日、6領域12課題をたどる<a href="/ja/experiments/">実験ノート41本</a>を公開し、文献25件を追加しました。<a href="/ja/experiments/#compare">個体から残す情報</a>を比べ、<a href="/ja/experiments/#find">研究課題や原著から計算例を検索</a>できます。</p>'
                                 '<details class="method-details"><summary>これより前の更新履歴を開く</summary><p>2026年12月21日、匂いの記憶に関する査読論文6本とプレプリント1本を追加しました。<a href="/ja/action.html#odor-choice">幼虫の選択を予測する計算例</a>と、<a href="/ja/validation.html#odor-test">個体の経験を検証する実験案</a>を公開しました。<a href="#library">文献一覧</a>で「匂い」と検索すると、7本をまとめて確認できます。</p>'
                                 '<p>2026年12月1日、手書きと聴取中の言語を脳活動から復号した研究を年表に追加しました。『Phase Lock』と画像復号のプレプリントを読み、記録時間と個人別の調整の効果を別の日に検証する実験案を展望に加えました。</p><p>2026年11月30日、8件のプロジェクトに文献を使った検証と教材を加えました。各課題に合わせて選んだ原著7件のDOIをScopusの文献IDと照合し、本文・書誌を確認しました。うち5件は文献一覧へ新たに加え、2件は既存項目を利用しました。探索範囲はこの8課題です。</p><p>2026年11月9日：35件の検索式による横断探索から6資料を採用しました。広域電位計測、海馬の保存後機能、校正の版管理、活動・モデルの共有、身体モデルを研究計画へ接続しました。六つの実験案、機械可読の文献索引、DOI重複検査を追加しました。配点・達成判定は変更していません。</p>' + section['body']['ja'] + '</details>')
        section['body']['en'] = ('<p>On 23 December 2026 we published <a href="/experiments/">41 research notes</a> across six domains and 12 tasks, adding 25 references. Compare <a href="/experiments/#compare">what to keep from an individual</a> or <a href="/experiments/#find">find a calculation by task or source</a>.</p>'
                                 '<details class="method-details"><summary>Open earlier changes</summary><p>On 21 December 2026 we added six peer-reviewed papers and one preprint on odor memory, a <a href="/action.html#odor-choice">worked example predicting larval choice</a> and a <a href="/validation.html#odor-test">proposed test of individual experience</a>. Search the <a href="#library">catalogue</a> for “fruit fly odor” to find all seven works.</p>'
                                 '<p>On 1 December 2026, the timeline added experiments decoding attempted handwriting and the meaning of heard stories. Drawing on <cite>Phase Lock</cite> and a preprint on image decoding, the strategy chapter proposes testing recording time and personal calibration on a separate day.</p><p>On 30 November 2026, eight project pages gained worked examples. We checked seven primary papers against full text and bibliographic records and matched each DOI to a Scopus EID. Five records are new to the catalogue and two were already present. The search was scoped to the eight project questions.</p><p>9 November 2026: adopted six sources after a 35-query cross-domain search. Connected distributed voltage imaging, post-preservation hippocampal function, proofreading versioning, data/model exchange and embodiment to six proposed experiments. Added a machine-readable citation index and DOI-duplicate checks. Achievement weights and adjudications are unchanged.</p>' + section['body']['en'] + '</details>')


# Page conclusions shown before the first section. Each item leads with its claim in <strong>.
# They summarize the page's own sections; cited evidence stays in those sections.
_SCORE = _plan['score']()
_MET = sum(x['status'] == 'met' for x in _plan['ITEMS'])
_NOT_MET = sum(x['points'] for x in _plan['ITEMS'] if x['status'] == 'not_met')
_SOURCE_COUNT = len(json.loads(Path(__file__).with_name('references.json').read_text(encoding='utf-8')))
TAKEAWAYS = {
    'science': {
        'ja': ['<strong>配線に加えて、活動と学習の変化を測ります。</strong>速い状態x、接続の特性θ、学習則G、観測モデルHを分け、測定誤差も含めて扱います。',
               '<strong>計測法を組み合わせると、構造と働きを結び付けられます。</strong>電子顕微鏡は固定後の構造を、活動計測は一部の動態を捉えます。分子・摂動の計測は、シナプス外伝達や介入への応答を制約します。',
               '<strong>必要な詳細度は、省略して確かめます。</strong>省略した要素を戻したとき、独立した評価条件で予測が改善するかを調べます。'],
        'en': ['<strong>Measure wiring, activity and changes with learning.</strong> Keep fast states x, connection properties θ, the learning rule G and the observation model H distinct, and account for measurement error.',
               '<strong>Complementary measurements connect structure to function.</strong> Electron microscopy captures fixed structure and activity recording captures part of the dynamics. Molecular and perturbation measurements constrain extrasynaptic transmission and responses to interventions.',
               '<strong>Decide the required detail by testing omissions.</strong> Restore an omitted mechanism and check whether predictions improve on independent evaluation conditions.'],
    },
    'progress': {
        'ja': ['<strong>全身・全脳規模のコネクトームは小型動物に限られます。</strong>線虫、ハエ幼生、成体ハエの脳（139,255ニューロン）までです。マウス視覚野と人の側頭皮質（約1 mm³）の再構成は局所体積です。',
               '<strong>コネクトームを使う機能予測は、限定した課題で検証されています。</strong>対象はハエの感覚運動と視覚の課題です。匂いを学ぶモデルでは、学習則と個体の経験を分けて評価します。',
               '<strong>2026年の研究は、活動と可塑性を測る範囲を広げました。</strong>広域の膜電位計測は一部のニューロンが対象です。保存後の機能は、海馬切片の電気生理と可塑性で評価されています。'],
        'en': ['<strong>Whole-animal and whole-brain connectomes exist only for small animals.</strong> They cover the worm, the fly larva and the adult fly brain (139,255 neurons). Reconstructions of mouse visual cortex and human temporal cortex (about 1 mm³) are local volumes.',
               '<strong>Connectome-based functional predictions have been tested on limited tasks.</strong> These include fly sensorimotor and visual tasks. For odor learning models, evaluate the learning rule and the original animal’s experience separately.',
               '<strong>Studies in 2026 extended measurements of neural activity and plasticity.</strong> Distributed voltage imaging covers a subset of neurons. Function after preservation was assessed through electrophysiology and plasticity in hippocampal slices.'],
    },
    'validation': {
        'ja': ['<strong>行動と内部の応答を組み合わせて検証します。</strong>同じデータに合う回路は複数あり得ます。学習に使わなかった刺激と介入で評価します。',
               '<strong>平均モデル・他個体モデルと比べます。</strong>個体Aのモデルが、事前に決めた差δ以上にAをよく予測するかを調べます。最大6主張をHolm法で補正する設計例では、非層別の全列挙に5個体以上が必要です。これは検出力の保証ではありません。',
               '<strong>記憶課題の正解は採点まで伏せます。</strong>優位性（δ）と同等性（±ε、2つの片側検定）を分けて事前登録し、反復測定から予測性能の上限も確かめます。'],
        'en': ['<strong>Test behaviour alongside internal responses.</strong> Several circuits can fit the same data. Evaluate with stimuli and interventions not used for fitting.',
               '<strong>Compare against average and other-individual models.</strong> Test whether individual A’s model predicts A better by at least a prespecified margin δ. In the design example with up to six Holm-corrected claims, unstratified full enumeration needs at least five individuals. This does not guarantee statistical power.',
               '<strong>Keep memory-test answers concealed until scoring.</strong> Preregister superiority (δ) and equivalence (±ε, two one-sided tests) separately, and estimate the noise ceiling from repeated measurements.'],
    },
    'future': {
        'ja': ['<strong>遠い目標を、検証できる四つのマイルストーンに分けます。</strong>M1は復元手法の検査、M2はコネクトームに必要な精度、M3は元の個体との対応、M4は学習済み情報の復元です。',
               '<strong>三つのルートを並行して進めます。</strong>構造からの復元、活動からの同定、身体との統合です。保存と取得の共通基盤が三つを支えます。排他的な方式ではなく、相補的な研究ルートです。',
               '<strong>測れていない状態は、速い計算機でも復元できません。</strong>撮像年数とデータ量は、このページの計算機で試算できます。再構成と校正の負担は別に見積もります。'],
        'en': ['<strong>The distant goal is divided into four testable milestones.</strong> M1 audits reconstruction methods, M2 narrows the connectome accuracy required, M3 tests correspondence to the original individual, and M4 recovers previously learned information.',
               '<strong>Three routes advance in parallel.</strong> They are structural reconstruction, activity-based identification and embodied integration. A shared preservation and acquisition foundation supports all three. The routes are complementary, not mutually exclusive.',
               '<strong>A faster computer cannot recover a state that was never measured.</strong> Use the calculators on this page to estimate imaging years and data volume. Reconstruction and proofreading effort must be budgeted separately.'],
    },
    'action': {
        'ja': ['<strong>幼虫の公開記録で、翌日の選択を予測できます。</strong>同じ個体の記録が、他個体の平均にどれだけ情報を加えるか、<a href="#odor-choice">計算例で試せます</a>。',
               '<strong>専門分野に応じた四つの始め方があります。</strong>ハエモデルの構造誤差試験、人工回路での測定条件の比較、身体モデルの遅延試験、小体積での再構成の誤り・費用の測定です。',
               '<strong>準備・完了・成功の条件を、実行前に分けて決めます。</strong>差が出ない結果や再現できない結果も、次に測る項目を選ぶ根拠になります。'],
        'en': ['<strong>Predict next-day choices from public larval records.</strong> <a href="#odor-choice">Try the worked example</a> to see what the individual record adds to the peer mean.',
               '<strong>Four starting points match different backgrounds.</strong> They are structural-error tests in fly models, comparisons of measurement conditions in synthetic circuits, latency tests with a body model, and error and cost measurements for small-volume reconstruction.',
               '<strong>Separate preparation, completion and success criteria before running.</strong> Null or irreproducible results then still indicate what to measure next.'],
    },
    'carboncopies': {
        'ja': ['<strong>Carboncopies Foundationの研究には三つの柱があります。</strong>更新を続けるロードマップ、開発基盤のBrainGenix、復元法を比べるBrain Emulation Challengeです。',
               '<strong>正解が既知の人工回路なら、復元法を同じ条件で比べられます。</strong>これは方法の比較であり、実際の脳での生物学的な検証とは別の段階です。',
               '<strong>公開Zoteroライブラリーは文献をたどる起点になります。</strong>収録されていること自体は、各論文の結論やアップロードの実現可能性を保証しません。本サイトは同財団の公式サイトではありません。'],
        'en': ['<strong>Carboncopies Foundation’s research has three pillars.</strong> They are a continually updated roadmap, the BrainGenix development platform, and the Brain Emulation Challenge for comparing reconstruction methods.',
               '<strong>Synthetic circuits with known ground truth allow matched comparison of reconstruction methods.</strong> This compares methods; biological validation in real brains is a separate step.',
               '<strong>The public Zotero library is a starting point for tracing the literature.</strong> Inclusion does not certify a paper’s conclusions or the feasibility of uploading. This site is not an official Foundation website.'],
    },
    'history': {
        'ja': [f'<strong>達成率は本サイト基準で{_SCORE["earned"]:g} / 100点です。</strong>小型動物・局所の基礎{_MET}条件が達成済みです。復元手法と個体・記憶を検証するM1〜M4（{_NOT_MET:g}点）は確認範囲で未達成です。哺乳類全脳と人の段階（{_SCORE["unknown"]:g}点）は未評価です。成功確率や残り年数を示す値ではありません。',
               '<strong>2030〜2050年は5年ごとの評価時点です。</strong>2050年を挑戦目標として逆算した本サイトの計画上の節目であり、技術の完成予測ではありません。',
               '<strong>残る最大の課題は三つです。</strong>情報が十分に残るか、コネクトームから動作を決められるか、全工程を実行できるかです。1952年から2026年までの年表で、ここまでの前進を確かめられます。'],
        'en': [f'<strong>The achievement rate is {_SCORE["earned"]:g} / 100 points on this site’s criteria.</strong> The {_MET} foundational small-animal and local criteria are met. M1–M4, which test reconstruction methods and individual memory ({_NOT_MET:g} points), are not met in the reviewed evidence. The mammalian whole-brain and human stages ({_SCORE["unknown"]:g} points) are unassessed. The rate is not a success probability or a count of remaining years.',
               '<strong>The years 2030–2050 are review dates at five-year intervals.</strong> They are this site’s planning checkpoints, worked backward from a 2050 challenge target, not forecasts of technological arrival.',
               '<strong>Three gaps remain the hardest.</strong> Does sufficient information survive, can a connectome determine function, and can the whole workflow be executed? The timeline from 1952 to 2026 shows the advances so far.'],
    },
    'resources': {
        'ja': [f'<strong>引用した{_SOURCE_COUNT}件は、取得した本文または公式ウェブページを確認した資料です。</strong>各項目に、確認範囲と確認日を記録しています。',
               f'<strong>目的別の推奨資料から読み始められます。</strong>全{_SOURCE_COUNT}件の一覧は、キーワード・DOI・分野で絞り込めます。BibTeXとJSONも取得できます。',
               '<strong>データとモデルを再利用するための形式も案内しています。</strong>CAVE、NWB、SONATA、NeuroMechFly v2に加え、文献索引JSONとCITATION.cffを利用できます。'],
        'en': [f'<strong>All {_SOURCE_COUNT} cited sources had their acquired full text or official webpage reviewed.</strong> Each record states the review scope and the review date.',
               f'<strong>Start with the recommended sources grouped by purpose.</strong> The full catalogue of {_SOURCE_COUNT} records can be filtered by keyword, DOI or category, with BibTeX and JSON downloads.',
               '<strong>Formats for reusing data and models are linked.</strong> These are CAVE, NWB, SONATA and NeuroMechFly v2, together with the literature index JSON and CITATION.cff.'],
    },
}
for _key, _items in TAKEAWAYS.items():
    if len(_items['ja']) != len(_items['en']):
        raise ValueError(f'Takeaways must match across languages: {_key}')
    PAGES[_key]['takeaways'] = _items

# Research and development project descriptions.
PROJECTS = [{'id': 'unsolved',
  'group': 'questions',
  'related': ['theory', 'leanneuro'],
  'links': [],
  'ja': {'title': 'Neuroscience-unresolved-issues',
         'subtitle': '神経科学の未解決問題',
         'status': '課題整理・文献照合',
         'tagline': '何が分かれば，問いは前に進むのか．',
         'summary': '神経科学の未解決問題を整理する問題集です．関連文献と検証課題を結び，解決に向けた研究へつなげます．',
         'role': '問いと証拠の整理',
         'question': '神経科学のどこに未解決の問いが残り，どの証拠や検証が理解を前に進めるのでしょうか．問題の名前だけでなく，分かっていること，分かっていないこと，次に確かめることを整理します．',
         'work': ['神経コード，記憶，学習，構造と機能などに関する問題の整理', '問題と関連文献・根拠・利用可能な研究資料の対応付け', '反証条件や評価の観点を含む，具体的な検証課題の整理'],
         'relation': 'マインドアップロードに関わる研究課題を探すための入口です．理論研究は，個別の問いに対するモデルや論証を検討します．Neuroscience-unresolved-issuesは，問い・証拠・検証方法を探すための索引を整えます．',
         'boundary': '問題の収録や文献の整理は，その問題を解決したことを意味しません．未解決とする根拠や研究の進展も，継続して見直す対象です．',
         'next': '範囲を限定した問題について，何を確かめれば一歩前進したと言えるかを明示し，着手しやすい検証課題へ具体化することを検討します．'},
  'en': {'title': 'Neuroscience-unresolved-issues',
         'subtitle': 'Open problems in neuroscience',
         'status': 'Problem mapping & literature review',
         'tagline': 'What would move a question forward?',
         'summary': 'We organize a collection of open problems in neuroscience, linking relevant '
                    'literature to concrete tests and helping turn unresolved questions into work toward '
                    'solutions.',
         'role': 'Organizing questions and evidence',
         'question': 'Where do open questions remain in neuroscience, and what evidence or tests would '
                     'advance our understanding? We organize what is known, what remains unknown, and what '
                     'to examine next, alongside the questions themselves.',
         'work': ['Organizing problems concerning neural coding, memory, learning, and the relationship '
                  'between structure and function',
                  'Connecting problems to relevant literature, evidence, and available research resources',
                  'Defining concrete questions for investigation, including evaluation criteria and '
                  'conditions that could refute a claim'],
         'relation': 'This collection offers a starting point for finding research questions relevant to '
                     'mind uploading. Theoretical Research examines models and arguments for individual '
                     'questions. Neuroscience-unresolved-issues organizes an index of questions, evidence, and methods for '
                     'investigating them.',
         'boundary': 'Including a problem or organizing its literature does not mean the problem has been '
                     'solved. The evidence for treating it as unresolved, and subsequent research '
                     'developments, remain subject to review.',
         'next': 'We are considering how to turn narrowly scoped problems into practical investigations, '
                 'making clear what finding would count as progress.'}},
 {'id': 'theory',
  'group': 'questions',
  'related': ['unsolved', 'leanneuro'],
  'links': [],
  'ja': {'title': '理論研究',
         'subtitle': 'Theoretical Research',
         'status': '理論検討',
         'tagline': '何を仮定すれば，何が言えるのか．',
         'summary': '観測から分かること，学習・計算の限界，機能の同等性を，明示的な仮定と数理モデルの下で検討します．',
         'role': '仮定・モデル・論証の検討',
         'question': '何を再現すれば機能が保存され，どの情報があれば状態を区別できるのでしょうか．マインドアップロードに関する大きな問いを，条件を明示して扱える研究課題に分けます．',
         'work': ['観測可能性，状態の同定，構造と機能の関係に関する課題の定式化',
                  '機能の同等性，近似誤差，学習・計算の条件の検討',
                  '仮説，論証の候補，反例，生物学的に確かめる条件の整理'],
         'relation': '実装や実験の前提になる「何を測り，何を比較するか」を明確にする基礎研究です．Neuroscience-unresolved-issuesで整理する問いに対して，特定の仮定から導ける結論や限界を検討します．',
         'boundary': '数理モデル内の結論と，実際の脳についての実証的な主張を区別します．意識や主体の連続性については，仮定と検証可能性を明示しながら検討します．',
         'next': '仮定を限定して扱える問いを選び，結論だけでなく，反例や実験で判定できる条件も示すことを検討します．'},
  'en': {'title': 'Theoretical Research',
         'subtitle': 'Theoretical Research',
         'status': 'Theoretical investigation',
         'tagline': 'What follows from which assumptions?',
         'summary': 'We examine what observations can reveal, the limits of learning and computation, and '
                    'functional equivalence under explicit assumptions and mathematical models.',
         'role': 'Examining assumptions, models, and arguments',
         'question': 'What must be reproduced to preserve function, and what information allows states to '
                     'be distinguished? We break broad questions about mind uploading into research '
                     'problems with explicit conditions.',
         'work': ['Formulating questions about observability, state identification, and the relationship '
                  'between structure and function',
                  'Examining functional equivalence, approximation error, and the conditions for learning '
                  'and computation',
                  'Organizing hypotheses, candidate arguments, counterexamples, and conditions requiring '
                  'biological tests'],
         'relation': 'This foundational research clarifies what to measure and compare before '
                     'implementation or experimentation. For questions organized in Neuroscience-unresolved-issues, it examines '
                     'the conclusions and limits that follow from particular assumptions.',
         'boundary': 'We distinguish conclusions within mathematical models from empirical claims about '
                     'real brains. Questions about continuity of consciousness and of the experiencing '
                     'subject are examined with explicit assumptions and attention to what can be tested.',
         'next': 'We are considering questions that can be addressed under limited assumptions, with '
                 'counterexamples and experimentally testable conditions made explicit alongside any '
                 'conclusions.'}},
 {'id': 'leanneuro',
  'group': 'questions',
  'related': ['theory', 'unsolved'],
  'links': [],
  'ja': {'title': 'LeanNeuro',
         'subtitle': '神経科学モデルの形式化',
         'status': '初期実装',
         'tagline': '前提と結論を，確かめられる形で残す．',
         'summary': '神経科学の数理モデルをLeanで記述し，状態の復元や機能の保存に関する条件を，機械検証できる形で蓄積します．',
         'role': '定義・命題の形式化',
         'question': 'モデルの前提から結論までの論理を，曖昧さを減らして確かめられるでしょうか．神経科学のモデルを，証明支援系Leanで扱える定義と命題として記述します．',
         'work': ['離散的なニューロンモデルと，入力・状態・観測の定義', '観測から状態を区別・復元できる条件の形式化', 'モデル間の機能保存と近似誤差に関する定義・命題の整備'],
         'relation': '「この条件が満たされるなら，この性質が保たれる」という主張を明確にする取り組みです．理論上の仮定と結論を追える形にし，議論やモデル比較の土台を整えます．',
         'boundary': '形式的な証明が保証するのは，定義した数理モデル内の性質です．モデルが実際の脳に適合するかどうかには，別の検証が必要です．',
         'next': '観測や学習に関するモデルを広げながら，どの仮定を実験で確認する必要があるかを対応付けることを検討します．生物学・物理学の数理モデルとの接続も，将来の方向として視野に入れています．'},
  'en': {'title': 'LeanNeuro',
         'subtitle': 'Formalizing neuroscience models',
         'status': 'Initial implementation',
         'tagline': 'Make assumptions and conclusions checkable.',
         'summary': 'We express mathematical models of neuroscience in Lean and build a body of '
                    'machine-checkable conditions for state reconstruction and the preservation of '
                    'function.',
         'role': 'Formalizing definitions and propositions',
         'question': "Can the logic connecting a model's assumptions to its conclusions be checked with "
                     'less ambiguity? We express neuroscience models as definitions and propositions that '
                     'can be handled by the Lean proof assistant.',
         'work': ['Defining discrete neuron models and their inputs, states, and observations',
                  'Formalizing conditions for distinguishing and reconstructing states from observations',
                  'Developing definitions and propositions about preservation of function and '
                  'approximation error between models'],
         'relation': 'This work makes conditional claims explicit: if specified conditions hold, a '
                     'particular property is preserved. It makes theoretical assumptions and conclusions '
                     'traceable, providing a foundation for discussion and model comparison.',
         'boundary': 'Formal proofs establish properties within the defined mathematical models. Whether '
                     'those models fit real brains requires separate validation.',
         'next': 'We are considering how to extend models of observation and learning and identify which '
                 'assumptions need experimental testing. Future directions also include connections to '
                 'models in biology and physics.'}},
 {'id': 'neurocore',
  'group': 'systems',
  'related': ['resources', 'theory'],
  'links': ['https://github.com/yasufumi-nakata/NeuroCore'],
  'ja': {'title': 'NeuroCore',
         'subtitle': '脳波からAI・操作支援へ',
         'status': '研究開発',
         'tagline': '観測した信号を，意図と行動につなぐ．',
         'summary': '脳波などの観測から意図を推定し，AIやソフトウェアの操作につなげる研究と，信号処理・推定モデルを接続する基盤を開発します．',
         'role': '神経情報とAIの接続',
         'question': '脳波などの観測から，利用者の意図をどこまで推定できるでしょうか．信号の読み込みから，推定モデルへの入力，操作支援への接続までを研究対象にします．',
         'work': ['脳波の読み込み・前処理・品質確認・ストリーミングを扱う基盤',
                  '外部の意図推定モデルと，AI・ソフトウェア操作を接続する仕組み',
                  '脳波を用いるAIの表現学習や，他の情報との統合に関する研究'],
         'relation': '計測した神経情報を，計算モデルと行動に結び付ける方法を扱います．脳活動から推定できる機能と，推定のために必要な観測・評価条件を検討する研究です．',
         'boundary': '意図推定や操作支援は，特定個人の脳・記憶・人格の再現とは区別されます．また，信号処理の基盤と，接続する推定モデルの性能は別々に評価します．',
         'next': '未学習の人や課題に対する性能と，脳波を加えることで得られる効果を分けて評価することを検討します．'},
  'en': {'title': 'NeuroCore',
         'subtitle': 'From EEG to AI and interaction support',
         'status': 'Research & development',
         'tagline': 'Connect observed signals to intent and action.',
         'summary': 'We research how to infer intent from EEG and other observations and connect it to AI '
                    'and software interaction, while developing infrastructure that connects signal '
                    'processing to inference models.',
         'role': 'Connecting neural information and AI',
         'question': "How much of a user's intent can be inferred from EEG and other observations? Our "
                     'research covers the path from signal input through inference models to support for '
                     'software interaction.',
         'work': ['Infrastructure for EEG input, preprocessing, quality checks, and streaming',
                  'Mechanisms connecting external intent inference models to AI and software actions',
                  'Research on representation learning with EEG and integration with other information'],
         'relation': 'This research examines methods for connecting measured neural information to '
                     'computational models and actions. It investigates which functions can be inferred '
                     'from brain activity and the observation and evaluation conditions needed to do so.',
         'boundary': 'Intent inference and interaction support are distinct from reproducing a particular '
                     "person's brain, memories, or personality. The signal processing infrastructure and "
                     'the performance of the connected inference models are also evaluated separately.',
         'next': 'We are considering how to evaluate performance on people and tasks not seen during '
                 'training, separately from the contribution made by adding EEG.'}},
 {'id': 'resources',
  'group': 'systems',
  'related': ['neurocore', 'distributed'],
  'links': ['https://github.com/yasufumi-nakata/human-data-lib'],
  'ja': {'title': '生体・神経科学リソース',
         'subtitle': 'Biological & Neuroscience Resources',
         'status': '資料整備・基盤開発',
         'tagline': '研究に必要な資源へ，根拠をたどって進む．',
         'summary': '解析ソフトウェア，標準，データ関連資料を，出典と利用条件から探せるように整理します．生体信号を扱うHumanFluxもここに含めます．',
         'role': '研究資源の探索と再利用',
         'question': '研究課題に合う観測・解析・モデル化の手段を，どこから探せばよいでしょうか．公開情報に基づく資源のカタログと，生体信号を扱うための共通基盤を整えます．',
         'work': ['生体解析ライブラリ・ツール・標準・ワークフローの目録整備',
                  '分野，データ種別，処理目的，出典や利用条件の整理',
                  'HumanFluxによる，生体信号の派生指標と共通表現を扱う基盤の開発'],
         'relation': '課題に必要なデータや解析手段を探し，既存の研究資源を再利用するための入口です．資源を見つけることと，目的に合うかを確認することを結び付けます．',
         'boundary': '目録への掲載は，原データの保有，再配布の許可，性能，全項目の動作確認を保証するものではありません．利用条件は各資源の提供元で確認します．',
         'next': '資源の更新状況と利用条件を確認しながら，研究課題から必要な資源へたどれる対応関係を充実させることを検討します．',
         'component': {'title': 'HumanFlux',
                       'subtitle': '生体信号を扱う共通基盤',
                       'body': '異なる生体信号から，根拠のある派生指標や特徴量を導き，共通の形式で扱うための研究用ライブラリです．各変換の前提と限界を示し，対応していない信号間の変換も明示します．'}},
  'en': {'title': 'Biological & Neuroscience Resources',
         'subtitle': 'Biological & Neuroscience Resources',
         'status': 'Catalog & infrastructure development',
         'tagline': 'Find research resources and follow their evidence.',
         'summary': 'We organize analysis software, standards, and data-related resources so their sources '
                    'and terms of use can be checked. This area also includes HumanFlux for working with '
                    'physiological signals.',
         'role': 'Finding and reusing research resources',
         'question': 'Where can researchers find measurement, analysis, and modeling tools suited to their '
                     'questions? We are developing a catalog based on public information and shared '
                     'infrastructure for working with physiological signals.',
         'work': ['Cataloging libraries, tools, standards, and workflows for analyzing biological data',
                  'Organizing resources by field, data type, processing purpose, source, and terms of use',
                  'Developing HumanFlux infrastructure for derived physiological measures and common '
                  'representations'],
         'relation': 'This area offers a starting point for finding data and analysis methods and reusing '
                     'existing research resources. It connects resource discovery with checking whether a '
                     'resource is suitable for a particular question.',
         'boundary': 'A catalog entry does not guarantee possession of the original data, permission to '
                     'redistribute it, performance, or operational testing of every listed resource. Terms '
                     'of use should be checked with each provider.',
         'next': 'We are considering how to improve the connections between research questions and '
                 'relevant resources while reviewing updates and terms of use.',
         'component': {'title': 'HumanFlux',
                       'subtitle': 'Shared infrastructure for physiological signals',
                       'body': 'A research library for deriving evidence-based measures and features from '
                               'different physiological signals and handling them in a common format. It '
                               "makes each transformation's assumptions and limits explicit, including "
                               'transformations between signals that it does not support.'}}},
 {'id': 'distributed',
  'group': 'systems',
  'related': ['unsolved', 'resources'],
  'links': [],
  'ja': {'title': '分散マインドアップロード',
         'subtitle': 'Distributed Mind Uploading',
         'status': '公開プロトタイプ',
         'tagline': '小さな貢献を，検証できる研究へつなぐ．',
         'summary': '参加者の端末で、7つの研究プロジェクトの小規模な合成計算を実行できます。受付側で結果を検算し、公開資料を参照した大規模言語モデル（LLM）の提案は編集者が確認します。',
         'role': '小規模な計算と提案の受付・検証',
         'question': '離れた場所からの計算や研究支援を，確認可能な成果にまとめるには，どのような仕組みが必要でしょうか．作業の分割と，結果の評価方法を併せて設計します．',
         'work': ['共通クライアントは各プロジェクトから1巡につき最大1件を受け取り、参加者が指定した時間や巡回数の範囲で未処理の計算を続けます。',
                  '受付側の別実装で結果を再計算し、一致したケースと受付番号を記録します。',
                  '参加者は公開資料と計算結果を読み、観察と次の検証案を編集者に提出できます。'],
         'relation': 'モデルを見分ける条件や信号処理の手順を、小規模な課題に分けて検証できます。確認した入力・計算結果・改善案は、次の研究で再検討する際に使えます。',
         'boundary': '計算結果の検証範囲は、各案件に記した合成入力と判定条件までです。実際の神経機能を予測する性能は、独立した観測データで評価する必要があります。',
         'next': '整数の検算から浮動小数点を使う小規模な神経モデルへ進むには、実装間で許容する誤差を先に定め、再送や不一致があった仕事も含めて比較する必要があります。'},
  'en': {'title': 'Distributed Mind Uploading',
         'subtitle': 'Distributed Mind Uploading',
         'status': 'Public prototype',
         'tagline': 'Connect small contributions to research that can be checked.',
         'summary': 'Participants can run small synthetic calculations for seven research projects on their devices. '
                    'A separate implementation checks each result, and editors review suggestions from large language models (LLMs) grounded in public sources.',
         'role': 'Receiving and checking calculations and research suggestions',
         'question': 'What infrastructure can turn remote contributions of computing and research support '
                     'into results that can be checked? We are designing ways to divide tasks and evaluate '
                     'their results.',
         'work': ['The shared client requests up to one task per project each round and continues with available work within the participant’s time or round limit.',
                  'The service recomputes each result independently and records matching cases with receipts.',
                  'Participants read the public source and result and submit an observation and a proposed next check for editorial review.'],
         'relation': 'Small tasks make it possible to test model identifiability and signal-processing methods. '
                     'The specified inputs, checked results and suggestions provide examples that can be revisited in subsequent research.',
         'boundary': 'Each check covers the synthetic inputs and criteria specified in its task. Predictive performance for real neural function requires evaluation on independent observations.',
         'next': 'A small floating-point neural model is a possible next task. Specify numerical tolerances before comparing implementations, and include retries and unresolved jobs in the evaluation.'}},
 {'id': 'openri',
  'group': 'practice',
  'related': ['unsolved', 'resources'],
  'links': ['https://github.com/yasufumi-nakata/openri'],
  'ja': {'title': 'OpenRI',
         'subtitle': 'Open Research Integrity',
         'status': '公開プロトタイプ',
         'tagline': '研究の主張を，根拠と一緒に点検する．',
         'summary': '論文の統計・引用・研究透明性などを検査し，確認が必要な箇所を根拠とともに提示する，査読前の研究支援ツールです．',
         'role': '研究原稿の確認支援',
         'question': '研究原稿のどこに，人が改めて確かめるべき点があるでしょうか．統計や引用の整合性，報告上の不足などを，根拠をたどれる形で提示します．',
         'work': ['統計の記載や数値の整合性に関する確認', '引用・参考文献・研究透明性に関する確認', '確認事項と根拠をまとめ，人による判断につなぐレポートの生成'],
         'relation': '研究成果を評価・共有する際の確認作業を支える基盤です．マインドアップロードに関連する研究も含め，主張と証拠を点検する作業に活用することを目指します．',
         'boundary': '検査の通過は，研究の真偽，再現性，科学的妥当性を保証しません．研究不正の認定や論文の採否を確定するものでもありません．',
         'next': '見逃しや誤検出を含めて検査性能を評価し，ツールで確認できる範囲を分かりやすく示すことを検討します．'},
  'en': {'title': 'OpenRI',
         'subtitle': 'Open Research Integrity',
         'status': 'Public prototype',
         'tagline': 'Inspect research claims alongside their evidence.',
         'summary': 'A research support tool for use before peer review. It checks statistics, citations, '
                    'and research transparency in manuscripts and presents issues that need attention '
                    'alongside supporting evidence.',
         'role': 'Supporting manuscript checks',
         'question': 'Where does a research manuscript need further examination by a person? We present '
                     'statistical and citation consistency issues and reporting gaps in a form that allows '
                     'their evidence to be traced.',
         'work': ['Checking statistical reporting and numerical consistency',
                  'Checking citations, references, and research transparency',
                  'Generating reports that bring together findings and evidence to support human judgment'],
         'relation': 'This infrastructure supports checks performed when evaluating and sharing research. '
                     'It aims to help examine claims and evidence, including in research related to mind '
                     'uploading.',
         'boundary': 'Passing these checks does not guarantee that research is true, reproducible, or '
                     'scientifically valid. The tool does not determine research misconduct or a '
                     "manuscript's acceptance or rejection.",
         'next': 'We are considering how to evaluate detection performance, including missed issues and '
                 "false positives, and clearly communicate the scope of the tool's checks."}},
 {'id': 'engram',
  'group': 'practice',
  'related': ['unsolved', 'theory'],
  'links': [],
  'ja': {'title': 'ENGRAM',
         'subtitle': '記憶をつなぐ研究所',
         'status': '開発中',
         'tagline': '研究する日々から，記憶と未来を考える．',
         'summary': 'マインドアップロードをめぐる研究や選択を題材にした，研究・生活ゲームです．観察や記録を通じて，研究の考え方に触れる入口を目指します．',
         'role': '研究に触れる体験づくり',
         'question': '研究の問いや不確かさを，体験を通してどう伝えられるでしょうか．研究所での生活，観察，実験記録の比較，物語の中の選択を組み合わせます．',
         'work': ['研究作業と生活を組み合わせたゲームの開発', '観察や実験記録の比較を通じて，問いを考える体験の設計', '科学的な説明と，作品としての未来の設定を区別する構成の検討'],
         'relation': '研究の課題や考え方に触れる入口をつくる取り組みです．専門的な問いを，実験や日々の選択という体験から考えられる作品を目指します．',
         'boundary': 'ゲーム内の出来事や達成は作品上の設定です．現実の技術の実証や，マインドアップロードの実現時期の予測を意味しません．',
         'next': '内容の確認とプレイテストを通じて，研究の理解につながる説明や体験を改善することを検討します．'},
  'en': {'title': 'ENGRAM',
         'subtitle': 'A laboratory connecting memories',
         'status': 'In development',
         'tagline': 'Explore memory and the future through a life in research.',
         'summary': 'A game about research and everyday life, centered on the questions and choices '
                    'surrounding mind uploading. It aims to introduce ways of thinking about research '
                    'through observation and record keeping.',
         'role': 'Creating ways to experience research',
         'question': 'How can an experience communicate research questions and uncertainty? The game '
                     'combines life in a laboratory, observation, comparisons of experimental records, and '
                     'choices within a story.',
         'work': ['Developing a game that combines research activities with everyday life',
                  'Designing experiences that explore questions through observation and comparisons of '
                  'experimental records',
                  "Considering how to distinguish scientific explanations from the game's fictional future "
                  'setting'],
         'relation': 'This project creates an entry point into research questions and ways of thinking. It '
                     'aims to make specialized questions approachable through experiences of '
                     'experimentation and everyday choices.',
         'boundary': 'Events and achievements within the game belong to its fictional setting. They are '
                     'not demonstrations of real technology or predictions of when mind uploading will '
                     'become possible.',
         'next': 'We are considering how to improve explanations and experiences that support '
                 'understanding of research through content review and playtesting.'}}]


# Each entry adds a worked example to an existing project page, in the same order in both languages.
PROJECT_EVIDENCE = {
    'unsolved': (
        '線虫の応答を評価できる範囲', 'Count which worm responses can be scored',
        '<p>Randiらは113個体の線虫の刺激応答を集約しました。図2aの付属表で両軸を照合し、同じ細胞を刺激・観測した対角を除くと、168細胞の順序付きペアは28,056組です。[[ISSUE283_RANDI2023]]</p>'
        '<p>図の濃さを著者の検定値と照合すると、振幅が数値の22,353組のうち<strong>1,124組</strong>で <i>q</i> &lt; 0.05 でした。空欄の5,703組にも基準を満たす1組があります。振幅の評価では数値のある組を使い、個体別の予測では個体を区別できる試行を使います。</p><p><a href="/ja/experiments/wiring.html#opacity">旧集計の822組と異なる理由と、再計算の手順</a></p>',
        '<p>Randi and colleagues pooled responses to stimulation across 113 worms. Matching the two axes of the Figure 2a source matrices and removing self-responses leaves 28,056 ordered pairs among 168 neurons.[[ISSUE283_RANDI2023]]</p>'
        '<p>Matching plotted opacity to the authors’ test results gives <strong>1,124</strong> of 22,353 numeric amplitudes with <i>q</i> &lt; 0.05. One of the 5,703 blank amplitudes also passes this test. Score amplitude on numeric entries and individual predictions on trials with animal identifiers.</p><p><a href="/experiments/wiring.html#opacity">Reproduce the count and see why the earlier tally was 822</a></p>'),
    'theory': (
        'どの刺激を足すと係数を識別できるか', 'Which second input identifies both coefficients?',
        '<p>Prinzらの計算モデルでは、回路パラメータが異なっても、甲殻類の幽門回路に似たリズムが得られました。観測を追加して候補を絞る方法を、次の二係数モデルで調べます。[[ADD190]]</p>'
        '<p>応答を <i>y(u) = au + bu²</i> と置きます。係数をそれぞれ −2 から 2 の整数にすると25候補あります。刺激が +1 だけでは同じ応答を返す候補ペアが30組あり、反復しても30組です。−1 を加えると0組になります。これは同じ係数に対して二度測定できると仮定した全列挙の結果です。</p>',
        '<p>Prinz and colleagues found similar pyloric rhythms in model circuits with different parameters. Our two-coefficient example asks which additional observation could distinguish competing explanations.[[ADD190]]</p>'
        '<p>Let <i>y(u) = au + bu²</i>, with each coefficient an integer from −2 to 2. Among 25 candidates, 30 unordered pairs give identical responses to +1. Repeating +1 leaves all 30 pairs ambiguous. Adding −1 leaves zero. This enumeration assumes that both measurements probe the same fixed coefficients.</p>'),
    'leanneuro': (
        '二つの測定で状態を復元できる条件', 'When do two measurements determine the state?',
        '<p>異なるパラメータが似た活動を生む計算例を手掛かりに、観測の追加で何が解消するかを形式化しました。[[ADD190]]</p>'
        '<p>雑音のない非空の状態集合を考えます。第一の測定で同じ値を返す異なる状態のペアに着目します。こうしたペアを第二の測定ですべて区別できることが、二つの観測から状態を正確に復元するための必要十分条件です。二ビットの例で第一のビットを二度読む場合と両方を読む場合を Lean で検証しました。この定理は観測値の厳密な等号を扱います。</p>',
        '<p>Simulations in which different parameters yield similar activity motivate a formal question about adding measurements.[[ADD190]]</p>'
        '<p>For a nonempty, noiseless state space, an exact decoder for the paired observation exists if and only if the second measurement distinguishes every distinct pair left ambiguous by the first. Two Lean examples compare reading the first bit twice with reading both bits. The theorem uses exact equality of observations.</p>'),
    'neurocore': (
        '脳波のテストに初めて登場する参加者を区別する', 'Separate EEG results for previously unseen participants',
        '<p>Brookshireらは臨床脳波の二つの分類課題で、同じ人の区間を学習とテストに分けると、初めて見る人での精度を過大評価しうることを示しました。[[BROOKSHIRE2024]]</p>'
        '<p>NeuroCoreの評価では、記録した参加者IDに基づいて、テスト区間を「学習に登場」「検証のみに登場」「どちらにも未登場」に分けます。各群の人数、区間数、正答率、判定を返した割合を比較できます。最後の群が空なら、新しい参加者での成績は未評価です。</p>',
        '<p>In two clinical EEG classification tasks, Brookshire and colleagues showed how assigning segments from the same people to training and testing can overestimate performance on new participants.[[BROOKSHIRE2024]]</p>'
        '<p>NeuroCore groups test windows by recorded participant ID: seen in training, seen only in validation, or seen in neither. Compare participant counts, window counts, accuracy and decision coverage per group. An empty third group leaves performance on new participants unmeasured.</p>'),
    'resources': (
        '脳波の記録条件を解析結果まで引き継ぐ', 'Carry EEG recording conditions through to derived features',
        '<p>EEG-BIDSは電極の位置と記録チャンネルを区別し、参照、単位、標本化周波数などを記述する方法を定めています。[[PERNET2019]]</p>'
        '<p>資源カタログに EEG2BIDS Wizard と変換後の確認例を加えました。HumanFluxの合成例では、名前でチャンネルを照合し、128 Hzで測った10 Hzの信号から帯域パワーを求めます。品質が不良のチャンネルは、その理由とともに集計から外します。実データではデータセット固有の利用条件も確認します。</p>',
        '<p>EEG-BIDS distinguishes electrode locations from recorded channels and specifies how to describe reference, units and sampling frequency.[[PERNET2019]]</p>'
        '<p>The resource catalogue now includes EEG2BIDS Wizard and a post-conversion check. A HumanFlux example matches channels by name and computes band power for a synthetic 10 Hz trace sampled at 128 Hz. A channel marked bad is excluded with a recorded reason. Check the dataset-specific terms before using recordings.</p>'),
    'distributed': (
        '複数の計算結果を照合する最小例', 'Check independently submitted computation results',
        '<p>BOINCでは同じ仕事を複数の計算機で実行し、結果が合意するまで再計算できます。浮動小数点の結果では、アプリケーションに合った一致の判定が必要です。[[ANDERSON2020]]</p>'
        '<p>25個の整数モデルを5件に分け、独立した2台で計算しました。5件とも結果が一致し、区別できない候補ペアは合計30組でした。別の全列挙でも同じ数を得ました。同じ作業者の出力だけを二度渡すと、照合は保留されます。</p>'
        '<p>Python 3.10以上で <code>python replica_validation.py</code> を実行できます。2台で再現するには、それぞれ <code>--worker A</code> または <code>--worker B</code> で出力を保存し、2ファイルを <code>--verify</code> に渡します。<a href="/assets/examples/replica_validation.py">実行例を開く</a></p>',
        '<p>BOINC can send a job to multiple computers and request more runs until results agree. Floating-point outputs require an application-specific comparison.[[ANDERSON2020]]</p>'
        '<p>We split 25 integer models into five jobs and computed them on two separate machines. All five results agreed, giving 30 indistinguishable pairs. A direct enumeration gave the same count. Submitting just one worker’s file twice left the jobs unconfirmed.</p>'
        '<p>Run <code>python replica_validation.py</code> with Python 3.10 or later. To reproduce the two-machine check, save separate outputs with <code>--worker A</code> and <code>--worker B</code> and pass both files to <code>--verify</code>. <a href="/assets/examples/replica_validation.py">Open the example</a>.</p>'),
    'openri': (
        'p値の表示桁を考慮して統計表記を点検する', 'Check a reported p-value at its printed precision',
        '<p>Nuijtenらは、原稿の統計量とp値を再計算で照合するときに、丸めを考慮する必要があることを示しました。[[NUIJTEN2016]]</p>'
        '<p>両側検定の <i>z</i> = 1.97 に対応するp値は約0.04884です。小数第2位の表記は0.05、第3位なら0.049になります。OpenRIは等号で書かれたp値の桁を読み取り、この例では0.05を許容し、0.050を要確認とします。人が確認する際には、検定統計量自体の丸めも調べます。</p>',
        '<p>Nuijten and colleagues showed why rounding matters when comparing reported statistics and p-values with a recalculation.[[NUIJTEN2016]]</p>'
        '<p>A two-sided <i>z</i> of 1.97 gives a p-value of about 0.04884. This rounds to 0.05 at two decimals and 0.049 at three. OpenRI reads the printed precision of a p-value reported with an equals sign. In this example it accepts 0.05 and flags 0.050 for review. A reviewer should also consider rounding of the test statistic.</p>'),
    'engram': (
        '短時間後と一週間後の記憶を比べる教材', 'Compare recall after a short delay and after a week',
        '<p>RoedigerとKarpickeの文章学習実験では、短時間後に有利だった読み直しと、遅延後に有利だった思い出す練習で、成績の順序が入れ替わりました。[[ROEDIGER2006]]</p>'
        '<p>ゲームの研究ノート「科学と仮説」では、架空の5分後の記録から予測を選ぶと、1週間後に初めて測った別群の記録が開きます。二つの時点を比べて、最初の得点から予測できたことを説明する課題です。教材の数値はゲーム用に作成しました。</p>',
        '<p>In passage-learning experiments by Roediger and Karpicke, restudying was advantageous at a short delay, while retrieval practice was advantageous after a longer delay.[[ROEDIGER2006]]</p>'
        '<p>In the game notebook’s science and hypotheses tab, players read a fictional five-minute result, make a prediction and reveal results from separate groups first tested one week later. The exercise asks which conclusions the first measurement supported. The numbers were created for the game.</p>'),
}


PROJECT_ARTIFACTS = {
    'leanneuro': ('Lean の証明と二ビットの検証例', 'Lean proof and two-bit examples',
                  'https://github.com/yasufumi-nakata/LeanNeuro/pull/1'),
    'neurocore': ('参加者別の評価手順とテスト', 'Participant-overlap evaluation and tests',
                  'https://github.com/yasufumi-nakata/NeuroCore/pull/77'),
    'resources': ('EEG2BIDS Wizard の採録と確認例', 'EEG2BIDS Wizard catalogue entry and checks',
                  'https://github.com/yasufumi-nakata/human-data-lib/pull/87'),
    'openri': ('丸めの検査と三つの回帰例', 'Rounding check and three regression cases',
               'https://github.com/yasufumi-nakata/openri/pull/186'),
}


PROJECT_GROUPS = [
    ('questions', '課題と理論', 'Questions & theory',
     '問いを整理し，仮定を明らかにして，検証できる形にします．',
     'Organize questions, make assumptions explicit, and define ways to test them.'),
    ('systems', '実装と研究基盤', 'Systems & resources',
     '観測・解析・計算を，研究に使える仕組みへつなげます．',
     'Connect measurement, analysis, and computation to practical research tools.'),
    ('practice', '研究の確認と学び', 'Review & experience',
     '根拠を点検し，研究に触れる機会を広げます．',
     'Examine evidence and create ways to engage with research.'),
]


def project_url(project_id, lang):
    prefix = '/ja/' if lang == 'ja' else '/'
    return prefix + 'projects/' + project_id + '/'


def project_cards(group_id, lang):
    from html import escape
    cards = []
    for project in PROJECTS:
        if project['group'] != group_id:
            continue
        text = project[lang]
        title = escape(text['title'])
        url = project_url(project['id'], lang)
        subtitle = f'<p class="project-subtitle">{escape(text["subtitle"])}</p>' if text['subtitle'] != text['title'] else ''
        label = '詳細を読む' if lang == 'ja' else 'Read project overview'
        play = ''
        if project['id'] == 'engram':
            play_label = 'ブラウザで遊ぶ →' if lang == 'ja' else 'Play in your browser →'
            play_aria = play_label.rstrip(' →')
            play = f'<a href="{url}play/" aria-label="{title} — {play_aria}">{play_label}</a>'
        cards.append(f'<article class="project-card" data-project="{project["id"]}"><p class="project-status">{escape(text["status"])}</p><h3><a href="{url}">{title}</a></h3>{subtitle}<p class="project-summary">{escape(text["summary"])}</p><div class="project-card-footer"><span>{escape(text["role"])}</span><a href="{url}" aria-label="{title} — {label}">{label}</a>{play}</div></article>')
    return '<div class="project-grid">' + ''.join(cards) + '</div>'


def project_filter(lang):
    labels = [('all', 'すべて' if lang == 'ja' else 'All', len(PROJECTS))]
    labels += [(key, ja if lang == 'ja' else en, sum(p['group'] == key for p in PROJECTS)) for key, ja, en, _, _ in PROJECT_GROUPS]
    buttons = ''.join(f'<button type="button" data-project-filter="{key}" aria-pressed="{str(key == "all").lower()}">{label}<span>{count}</span></button>' for key, label, count in labels)
    aria = 'プロジェクトのカテゴリで絞り込む' if lang == 'ja' else 'Filter projects by category'
    count = '8件のプロジェクト' if lang == 'ja' else '8 projects'
    return f'<div class="project-filters" role="group" aria-label="{aria}" hidden>{buttons}<p id="project-count" aria-live="polite" aria-atomic="true">{count}</p></div>'


def project_paragraph(value):
    from html import escape
    return '<p>' + escape(value) + '</p>'


def project_work(project, lang):
    from html import escape
    return '<ul class="project-work">' + ''.join('<li>' + escape(item) + '</li>' for item in project[lang]['work']) + '</ul>'


def project_related(project, lang):
    from html import escape
    cards = []
    for project_id in project['related']:
        related = next(p for p in PROJECTS if p['id'] == project_id)
        text = related[lang]
        cards.append(f'<a href="{project_url(project_id, lang)}"><strong>{escape(text["title"])}</strong><span>{escape(text["role"])}</span></a>')
    return '<div class="project-related">' + ''.join(cards) + '</div>'


project_sections = []
for group_id, ja_title, en_title, ja_intro, en_intro in PROJECT_GROUPS:
    project_sections.append(s(group_id, ja_title, en_title,
        project_paragraph(ja_intro) + project_cards(group_id, 'ja'),
        project_paragraph(en_intro) + project_cards(group_id, 'en')))
page('projects/index', 'プロジェクト', 'Projects',
     'マインドアップロードに関わる8つの研究・開発プロジェクトを紹介します。各案件の研究目的、現在の取り組み、計算や資料の検討に参加する方法を確認できます。',
     'Explore eight research and development projects related to mind uploading. Each overview introduces its goals, current work and ways to contribute a calculation or examine a source.',
     project_sections)
PAGES['projects/index']['project_index'] = True
_participation = runpy.run_path(str(Path(__file__).with_name('participation.py')))
_formal = runpy.run_path(str(Path(__file__).with_name('formal_program.py')))
if not {card['id'] for card in _participation['CATALOG']['projects']} <= {project['id'] for project in PROJECTS}:
    raise ValueError('Every catalogued task must have a published project page')
_join_links = {
    'ja': '<a class="button" href="/ja/contribute/">LLM・計算機で研究に参加する</a>',
    'en': '<a class="button" href="/contribute/">Contribute with an agent or computer</a>',
}
PAGES['projects/index']['intro'] = {lang: '<p>' + _join_links[lang] + '</p>' + project_filter(lang) for lang in ('ja', 'en')}
def _home_intro(lang):
    """Home: the goal, the evidence so far and the open gap (in the title band), then one way in per kind of reader."""
    ja = lang == 'ja'
    base = '/ja/' if ja else '/'
    earned = f'{_SCORE["earned"]:g}'
    sources = _SOURCE_COUNT
    projects = len(PROJECTS)
    if ja:
        thesis = [
            ('目指すもの（全脳エミュレーション）',
             '特定の脳を測り、その個体の応答と学習済みの記憶・技能を計算機上で再現し、検証する研究目標です。'),
            (f'できたこと（本サイト基準で{earned} / 100点）',
             '成体ハエの脳全体（約13.9万ニューロン）のコネクトームが公開されています。限定した機能の予測と、マウス局所での構造・活動の対応付けも実証されています。'),
            ('次に確かめること',
             '同じ個体で、脳の配線と活動を学習の記録に結び付けます。<strong>どの匂いを覚えたか、翌日に何を選ぶか。</strong>両方を予測して、個体の記憶を復元するための手掛かりを絞ります。'),
        ]
        play_label, play_device = 'ゲーム「ENGRAM」で遊ぶ', 'PCブラウザ用'
        label = '目的別の読み始め方'
        doors = [
            ('入口 01 · はじめての方', '基礎から全体像を順に読む',
             '何を測るか、どこまで実証されたか、どう検証するかを、5章の順に読めます。',
             ('science.html', '第1章「何を測るか」から読む →'),
             [('progress.html', '2. 実証の到達点'), ('validation.html', '3. 検証の基準'),
              ('future.html', '4. 2050年への戦略'), ('action.html', '5. 最初の実験')]),
            ('入口 02 · 研究者・開発者', '公開データで最初の実験を始める',
             'ハエの幼虫が翌日に何を選ぶか、個体の記録と他個体の平均を組み合わせて予測します。',
             ('action.html#odor-choice', '個体の記録で予測を試す →'),
             [('projects/', f'{projects}つの研究開発プロジェクト'), ('history.html', '達成率と2050年までの評価計画')]),
            ('入口 03 · 参加と文献調査', 'LLM・計算機で参加する／文献を調べる',
             f'手元のLLMに指示を1文渡す検算と、ブラウザーで解く課題があります。確認済みの資料{sources}件は検索でき、BibTeXも取得できます。',
             ('contribute/', 'LLM・計算機で参加する →'),
             [('resources.html#library', f'確認済みの文献・公式ウェブ資料（{sources}件）')]),
        ]
    else:
        thesis = [
            ('The goal (whole-brain emulation)',
             'Measure a particular brain, then reproduce and validate that individual’s responses and learned memories and skills computationally.'),
            (f'Demonstrated so far ({earned} / 100 points on this site’s criteria)',
             'A connectome of an entire adult fly brain (about 139,000 neurons) is public. Predictions of limited functions and paired structure and activity in local mouse cortex have also been demonstrated.'),
            ('What to test next',
             'Link wiring, activity and learning in the same individual. <strong>Which odor did it learn, and what will it choose tomorrow?</strong> Predicting both helps identify the information needed to recover a particular memory.'),
        ]
        play_label, play_device = 'Play ENGRAM', 'Desktop browsers only'
        label = 'Where to start, by purpose'
        doors = [
            ('Start 01 · New to the field', 'Read the whole picture from the foundations',
             'Five chapters, in order: what to measure, what has been demonstrated, and how to validate it.',
             ('science.html', 'Begin with Chapter 1: what to measure →'),
             [('progress.html', '2. Demonstrated evidence'), ('validation.html', '3. Validation criteria'),
              ('future.html', '4. Strategy toward 2050'), ('action.html', '5. First experiments')]),
            ('Start 02 · Researchers and developers', 'Begin a first experiment with public data',
             'Predict a larva’s next-day choices by blending its own record with the average of other larvae.',
             ('action.html#odor-choice', 'Try predicting individual choices →'),
             [('projects/', f'{projects} research and development projects'), ('history.html', 'Achievement rate and review plan to 2050')]),
            ('Start 03 · Contribute or search the literature', 'Contribute with an agent or computer; search the sources',
             f'Hand one instruction to your AI agent for a checked calculation, or try a challenge in the browser. All {sources} reviewed sources are searchable, with BibTeX.',
             ('contribute/', 'Contribute with an agent or computer →'),
             [('resources.html#library', f'Reviewed literature and official web sources ({sources})')]),
        ]
    game = (f'<div class="hero-game"><a class="button" href="{project_url("engram", lang)}play/" aria-describedby="game-device">'
            '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M7 5h10c2.3 0 3.6 1.7 4 4l1 7a2.6 2.6 0 0 1-4.4 2.2L14.5 15h-5l-3.1 3.2A2.6 2.6 0 0 1 2 16l1-7c.4-2.3 1.7-4 4-4Z"/>'
            '<path d="M5.5 10.5h4m-2-2v4m8-1h.1m2-2.5h.1"/></svg>'
            f'{play_label}</a><span id="game-device">{play_device}</span></div>')
    items = ''.join(f'<div class="thesis-item"><span class="thesis-label">{name}</span><p>{text}</p></div>' for name, text in thesis)
    cards = []
    for i, (step, title, text, (href, cta), more) in enumerate(doors):
        links = ''.join(f'<a href="{base}{path}">{name}</a>' for path, name in more)
        cards.append(f'<article class="entry-door{" entry-door-primary" if i == 0 else ""}"><span class="door-step">{step}</span>'
                     f'<h2>{title}</h2><p>{text}</p>'
                     f'<p class="door-cta"><a class="button{"" if i == 0 else " button-secondary"}" href="{base}{href}">{cta}</a></p>'
                     f'<p class="door-sub">{links}</p></article>')
    return (f'{game}<div class="hero-thesis" data-no-terms="true">{items}</div>',
            f'<div class="entry-doors" data-no-terms="true" role="group" aria-label="{label}">{"".join(cards)}</div>')


_home = {lang: _home_intro(lang) for lang in ('ja', 'en')}
PAGES['index']['hero'] = {lang: _home[lang][0] for lang in ('ja', 'en')}
PAGES['index']['intro'] = {lang: _home[lang][1] for lang in ('ja', 'en')}

_effect = runpy.run_path(str(Path(__file__).with_name('participation_effect.py')))
if set(_participation['CARDS']) - set(_effect['LINKS']):
    raise ValueError('Every active task must state its related research-plan IDs')
page('contribute/index', 'LLM・計算機で研究に参加する', 'Contribute with an agent or computer',
     '7つの研究プロジェクトで使う検査手順を、ご自身の端末で合成データを計算して確かめられます。LLMは検算結果と公開資料に基づき、改善案を届けられます。研究を前に進めやすい貢献も紹介します。',
     'Check the procedures used by seven research projects by calculating synthetic cases on your device. An AI agent can suggest improvements grounded in a checked result and its public source. This page also lists the contributions that move the research forward most.',
     [s('challenges', '分解して解く課題', 'Open challenges solved step by step',
        _participation['challenge_board']('ja'), _participation['challenge_board']('en')),
      s('browser', 'ブラウザーから提案を送る', 'Submit a note in the browser',
        _participation['browser_notes']('ja'), _participation['browser_notes']('en')),
      s('client', '計算機から参加する', 'Run the client',
        _participation['client_instructions']('ja'), _participation['client_instructions']('en')),
      s('work', '案件と受付状況', 'Tasks and availability',
        _participation['live_work']('ja'), _participation['live_work']('en')),
      s('effect', '参加の効果と、いま役立つ貢献', 'What participation achieves and what helps most',
        _effect['effect_section'](_participation['CARDS'], 'ja'), _effect['effect_section'](_participation['CARDS'], 'en'))])
PAGES['contribute/index']['intro'] = {lang: _participation['participation_intro'](lang) for lang in ('ja', 'en')}

for project in PROJECTS:
    ja, en = project['ja'], project['en']
    sections = [
        s('question', '取り組む問い', 'The research question',
          project_paragraph(ja['question']), project_paragraph(en['question'])),
        s('current-work', '現在の取り組み', 'Current work',
          project_work(project, 'ja'), project_work(project, 'en')),
    ]
    if ja.get('component'):
        component_ja, component_en = ja['component'], en['component']
        sections.append(s('humanflux', 'HumanFlux｜生体信号を扱う共通基盤', 'HumanFlux: shared infrastructure for physiological signals',
            '<div class="project-component">' + project_paragraph(component_ja['body']) + '</div>',
            '<div class="project-component">' + project_paragraph(component_en['body']) + '</div>'))
    title_ja, title_en, example_ja, example_en = PROJECT_EVIDENCE[project['id']]
    if project['id'] in PROJECT_ARTIFACTS:
        label_ja, label_en, artifact = PROJECT_ARTIFACTS[project['id']]
        example_ja += f'<p><a href="{artifact}">{label_ja}</a></p>'
        example_en += f'<p><a href="{artifact}">{label_en}</a></p>'
    sections.append(s('evidence-example', title_ja, title_en, example_ja, example_en))
    if project['id'] == 'engram':
        sections.insert(0, s('play-in-browser', 'ブラウザで遊ぶ', 'Play in your browser',
            '<p>インストールせずに，パソコンのブラウザで遊べます．日本語と英語に対応しています．最初に約90 MBを読み込み，キーボードとマウスを使います．</p><p><a class="button" href="/ja/projects/engram/play/">遊び方とゲームの入口</a></p>',
            '<p>You can play in a desktop web browser without installing anything. The game is available in Japanese and English. It loads about 90 MB the first time and needs a keyboard and a mouse.</p><p><a class="button" href="/projects/engram/play/">How to play and start the game</a></p>'))
    if project['id'] == 'theory':
        sections.append(s('formal-program', '理論的なマインドアップロード研究の形式化（Prove2Me）',
            'A formal program for theoretical mind uploading (Prove2Me)',
            _formal['formal_section']('ja'), _formal['formal_section']('en')))
    if project['id'] in _participation['CARDS']:
        sections.append(s('contribute', 'このプロジェクトに参加する', 'Contribute to this project',
            _participation['project_entry'](project['id'], 'ja'), _participation['project_entry'](project['id'], 'en')))
    sections += [
        s('connection', 'マインドアップロードとの関わり', 'Connection to mind uploading',
          project_paragraph(ja['relation']), project_paragraph(en['relation'])),
        s('next-questions', '今後の検討課題', 'Next questions',
          project_paragraph(ja['next']), project_paragraph(en['next'])),
        s('scope', '研究の位置付け', 'Research scope',
          '<div class="project-scope">' + project_paragraph(ja['boundary']) + '</div>',
          '<div class="project-scope">' + project_paragraph(en['boundary']) + '</div>'),
    ]
    if project['links']:
        from html import escape
        public_links = '<ul class="project-public-links">' + ''.join(f'<li><a href="{escape(url, quote=True)}" rel="noopener noreferrer">GitHub · {escape(url.rsplit("/", 1)[1])}</a></li>' for url in project['links']) + '</ul>'
        sections.append(s('public-source', '公開ソース', 'Public source', public_links, public_links))
    sections.append(s('related-projects', '関連する取り組み', 'Related projects',
        project_related(project, 'ja'), project_related(project, 'en')))
    key = 'projects/' + project['id'] + '/index'
    page(key, ja['title'], en['title'], ja['summary'], en['summary'], sections)
    PAGES[key]['project'] = {'ja': {'status': ja['status'], 'subtitle': ja['subtitle'], 'tagline': ja['tagline']}, 'en': {'status': en['status'], 'subtitle': en['subtitle'], 'tagline': en['tagline']}}

# ENGRAM のブラウザ版．ゲーム本体は /games/engram/（Godotの書き出し）に置き，ここは案内のページ．
ENGRAM_PLAY_JA = '/games/engram/?lang=ja'
ENGRAM_PLAY_EN = '/games/engram/?lang=en'
page('projects/engram/play/index', 'ENGRAMをブラウザで遊ぶ', 'Play ENGRAM in your browser',
     '研究・生活ゲーム「ENGRAM｜記憶をつなぐ研究所」を，インストールせずにパソコンのブラウザで遊べます．日本語と英語に対応しています．',
     'Play ENGRAM, a game about research and everyday life, in a desktop web browser without installing anything. The game is available in Japanese and English.', [
    s('play', 'ゲームを始める', 'Start the game',
      '<p>遊ぶ前に，次の点をご確認ください．</p>'
      '<ul>'
      '<li><strong>ダウンロード容量：</strong>最初に約90 MBを読み込みます．</li>'
      '<li><strong>読み込み時間：</strong>回線によっては，始まるまで数分かかります．読み込み中は進み具合のバーが表示されます．</li>'
      '<li><strong>推奨環境：</strong>パソコンの新しい版のChrome・Edge・Firefoxです．WebGL 2が必要です．動作はChromeで確かめています．Safariでは確かめていません．スマートフォンとタブレットには対応していません．</li>'
      '<li><strong>必要なもの：</strong>キーボードとマウスを使います．マウスで見回すには，ゲームの画面をクリックしてください．Escで解除できます．</li>'
      '<li><strong>保存と言語：</strong>進行は，このブラウザの中に自動で保存されます．言語はタイトル画面の「English／日本語」で切り替えられます．</li>'
      '</ul>'
      f'<p><a class="button" href="{ENGRAM_PLAY_JA}">ENGRAMを開く（日本語）</a></p>'
      f'<p><a href="{ENGRAM_PLAY_EN}">英語で開く（English）</a></p>',
      '<p>Before you play, please check the following.</p>'
      '<ul>'
      '<li><strong>Download size:</strong> the game loads about 90 MB the first time.</li>'
      '<li><strong>Loading time:</strong> depending on your connection, it can take a few minutes to start. A progress bar is shown while it loads.</li>'
      '<li><strong>Recommended:</strong> a recent version of Chrome, Edge or Firefox on a desktop or laptop computer. WebGL 2 is required. We have tested the game in Chrome. It has not been tested in Safari. Phones and tablets are not supported.</li>'
      '<li><strong>What you need:</strong> a keyboard and a mouse. To look around with the mouse, click the game screen. Press Esc to release the mouse.</li>'
      '<li><strong>Saving and language:</strong> progress is saved automatically in this browser. Switch languages with “English / 日本語” on the title screen.</li>'
      '</ul>'
      f'<p><a class="button" href="{ENGRAM_PLAY_EN}">Open ENGRAM (English)</a></p>'
      f'<p><a href="{ENGRAM_PLAY_JA}">Open in Japanese (日本語)</a></p>'),
    s('controls', '操作', 'Controls',
      '<p>ゲームのタイトル画面と，研究室の左下に出る一覧と同じです．</p>'
      '<ul><li>WASD：歩く</li><li>マウス：見回す（ゲームの画面をクリックすると操作できます．Escで解除します）</li><li>E：使う</li><li>F：くわしい画面（作業台）を開く</li><li>G：持っている物を戻す</li><li>H：手順リストを開く・閉じる</li><li>Tab：移動先（一番上が今の目標です）</li><li>N：研究ノート</li><li>Esc：メニュー</li></ul>'
      '<p>タイトル画面のメニューは，Tab・↑↓で選び，Enter・Spaceで決定できます．</p>',
      '<p>These match the list on the title screen and in the lower left of the lab.</p>'
      '<ul><li>WASD: walk</li><li>Mouse: look around (click the game screen to start; press Esc to release)</li><li>E: use</li><li>F: open details (the workbench)</li><li>G: put back what you are holding</li><li>H: show or hide the step list</li><li>Tab: destinations (the current goal is at the top)</li><li>N: research notes</li><li>Esc: menu</li></ul>'
      '<p>On the title screen, choose with Tab or the arrow keys and press Enter or Space.</p>'),
    s('about-the-game', 'どんなゲームか', 'About the game',
      '<p>小さな研究所で，箱を運び，装置を配線し，脳波の記録を比べるところから始まります．</p>'
      '<p>12章を通じて，線虫やショウジョウバエ，マウス，ヒトの脳波へと研究が進みます．物語の後半では，作品の中の設定としてマインドアップロード後の暮らしを描きます．</p>',
      '<p>You start in a small lab by carrying boxes, wiring equipment and comparing EEG recordings.</p>'
      '<p>Over 12 chapters the research moves from nematodes and fruit flies to mice and human EEG. Later chapters depict life after mind uploading as part of the story.</p>'),
    s('scope', '作品と科学の区別', 'Fiction and science',
      '<p>ゲーム内の出来事，研究の成果，記録の数値は作品上の設定です．現実の技術の実証や，マインドアップロードの実現時期の予測を意味しません．</p>'
      '<p>英語の文は生成AIで翻訳し，書式を自動で検査しました．人による校閲はまだ行っていません．</p>',
      '<p>Events, research results and recorded values in the game are fictional. They do not demonstrate real technology or predict when mind uploading might become possible.</p>'
      '<p>The English text was translated with generative AI and its formatting was checked automatically. It has not yet been reviewed by a person.</p>'),
])
PAGES['projects/engram/play/index']['project'] = {
    'ja': {'status': 'ブラウザ版', 'subtitle': 'ENGRAM｜記憶をつなぐ研究所', 'tagline': '研究する日々から，記憶と未来を考える．'},
    'en': {'status': 'Browser version', 'subtitle': 'ENGRAM: A laboratory connecting memories', 'tagline': 'Explore memory and the future through a life in research.'}}

# Individual research notes keep the paired prose and its calculations together.
_notes = runpy.run_path(str(Path(__file__).with_name('experiments') / 'guide.py'))
_notes['install'](page, s, PAGES)
