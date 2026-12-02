"""The formal program for theoretical mind uploading, published as open problems on Prove2Me.

Each item states, in words, exactly what the Lean statement of the same name asserts. The program
theorem MindUploadTheory.theoretical_program is the conjunction of all items, so it becomes proved on
Prove2Me once every item is proved. Keep this text and the Lean statements in step.
"""
from html import escape

PROVE2ME = 'https://prove2.me'
PROGRAM = 'MindUploadTheory.theoretical_program'
PROGRAM_ID = 'a7d6f66f-9452-5ca1-b02f-830839de7bcd'
# Prove2Me theorem pages: https://prove2.me/theorems/<id>. Registered 2026-12-02.
THEOREM_IDS = {
    'MindUploadTheory.finite_test_certifies_emulation': '106efcd0-df68-5c03-8c07-ba1ffbeb2909',
    'EmulationFiniteTests.bounded_distinguishing_word': '2ccc4ed5-c9fb-5b24-bb46-e4a5c4eccab0',
    'EmulationFiniteTests.agreement_after_plateau': '313c45d9-eb4d-527b-9c59-ec0355ef3e11',
    'MindUploadTheory.parity_observations_identify_iff': '4ee5521f-783e-5708-b850-6a202de8efeb',
    'MindUploadTheory.upload_needs_distinguishable_states': 'bb355ceb-69e4-5476-928f-b11bcea23737',
    'MindUploadTheory.preserved_record_suffices_iff': 'abc965f8-cbd5-522e-b485-a9d2e2b77d69',
    'MindUploadTheory.network_one_step_deviation': 'abe9f3f1-fee7-5cca-9596-e711366c80e9',
    'EmulationFeedback.finite_horizon_bound': '16a735b8-2041-5e66-b3ea-18f621b297fb',
    'MindUploadTheory.linear_learning_rule_identifiable_iff': '06e3cfe3-8fcc-5e49-9bbc-df3c6c2803d4',
    'EmulationAssociativeRecall.robust_local_field_iff': 'ccb0d795-74b3-534b-8200-c503c5c3b160',
    'EmulationAssociativeRecall.recall_after_covering_schedule': '2ffef7d1-94b2-5db0-bc84-c7a48b328582',
    'EmulationFeedback.invariant_budget_iff': 'ec46569e-907f-5b30-bcdc-410a5bfb7fc7',
    'EmulationTaskReadout.mixed_error_overlap': '80f38525-09a9-559e-b3ba-52ba77f9fadc',
    'EmulationTaskReadout.mixed_errors_task_decoder': '0ddaf422-3255-5274-8852-57822c2b62ef',
}

# (id, pillar key, Lean name, Japanese statement, English statement)
ITEMS = [
    ('T1', 'identification', 'MindUploadTheory.finite_test_certifies_emulation',
     '状態がn個以下とm個以下の2つの決定論的な系が、長さn+m−2以下のすべての入力列で同じ出力を返すなら、すべての入力列で同じ出力を返します。',
     'If two deterministic systems with at most n and at most m states give the same output for every input sequence of length at most n+m−2, they give the same output for every input sequence.'),
    ('T2', 'identification', 'EmulationFiniteTests.bounded_distinguishing_word',
     'n個の状態をもつ系の2つの状態は、何らかの入力列で区別できるとき、長さn−2以下の入力列でも区別できます。',
     'Two states of an n-state system that some input sequence distinguishes are distinguished by an input sequence of length at most n−2.'),
    ('T3', 'identification', 'EmulationFiniteTests.agreement_after_plateau',
     '長さk以下で一致する2つの状態が常に長さk+1以下でも一致するなら、長さk以下で一致する2つの状態はすべての入力列で一致します。',
     'If agreement on all inputs of length at most k always implies agreement up to length k+1, then any two states that agree up to length k agree on every input sequence.'),
    ('T4', 'measurement', 'MindUploadTheory.parity_observations_identify_iff',
     'kビットの状態を、r個のマスクとの共通ビットの偶奇で観測します。観測から状態が一つに決まるのは、マスクが2元体上で状態の空間全体を張るときに限ります。',
     'Observe a k-bit state through the parities of its overlaps with r masks. The observations determine the state exactly when the masks span the whole state space over the two-element field.'),
    ('T5', 'information', 'MindUploadTheory.upload_needs_distinguishable_states',
     '元の系のすべての出力を再現する有限の系は、続く入力で互いに区別できる入力列の数以上の状態をもちます。',
     'A finite system that reproduces every output of the original has at least as many states as there are input sequences that later inputs pairwise distinguish.'),
    ('T6', 'information', 'MindUploadTheory.preserved_record_suffices_iff',
     '出力の集合が空でないとき、保存した記録から以後のすべての出力を復元できるのは、同じ記録になる2つの状態がすべての入力列で同じ出力を返すときに限ります。',
     'When outputs exist, every later output can be restored from a preserved record exactly when any two states with the same record give the same output for every input sequence.'),
    ('T7', 'structure', 'MindUploadTheory.network_one_step_deviation',
     '活性化関数が1-リプシッツで、重みの誤差がε以下、状態の誤差がd以下、元の状態の大きさがB以下、誤差を含む重みの各行の絶対値の和がL以下とします。このとき、1ステップ後の各ユニットの誤差はL·d+n·ε·B以下です。',
     'Let the activation be 1-Lipschitz, each weight error at most ε, each state error at most d, each original state at most B in magnitude, and each row of absolute perturbed weights sum to at most L. Then every unit’s error after one step is at most L·d + n·ε·B.'),
    ('T8', 'structure', 'EmulationFeedback.finite_horizon_bound',
     '非負の誤差xと入力の誤差uが、u≤c·x+ηとx(t+1)≤a·x(t)+b·u(t)+δを満たすとします。このとき、x(t)≤(a+bc)^t·x(0)+(δ+bη)·Σ_{k<t}(a+bc)^kです。',
     'If nonnegative errors satisfy x(t+1) ≤ a·x(t) + b·u(t) + δ with input errors u ≤ c·x + η, then x(t) ≤ (a+bc)^t·x(0) + (δ+bη)·Σ_{k<t}(a+bc)^k.'),
    ('T9', 'learning', 'MindUploadTheory.linear_learning_rule_identifiable_iff',
     'パラメーターについて線形な学習則では、観測した更新量からパラメーターが一つに決まるのは、回帰行列の列が線形独立なときに限ります。',
     'For a learning rule linear in its parameters, observed updates determine the parameters exactly when the columns of the regressor matrix are linearly independent.'),
    ('T10', 'memory', 'EmulationAssociativeRecall.robust_local_field_iff',
     '重みに誤差があり、手がかりのr個以下が反転していても局所場が常に正になるための、必要十分な余裕の条件です。',
     'A necessary and sufficient margin for a local field to stay positive under weight uncertainty and up to r flipped cue entries.'),
    ('T11', 'memory', 'EmulationAssociativeRecall.recall_after_covering_schedule',
     '各ユニットにこの余裕があれば、全ユニットを含む順序で非同期に更新した後、r個以下の誤りを含む手がかりは完全に修復されます。',
     'With that margin at every unit, an asynchronous update order that visits every unit repairs any cue with at most r errors.'),
    ('T12', 'body', 'EmulationFeedback.invariant_budget_iff',
     '閉ループの誤差が上限Rを超えないことがすべての軌道で保証されるのは、(a+bc)·R+(δ+bη)≤Rのときに限ります。',
     'Closed-loop errors stay within a budget R on every admissible trajectory exactly when (a+bc)·R + (δ+bη) ≤ R.'),
    ('T13', 'readout', 'EmulationTaskReadout.mixed_error_overlap',
     '2つの2値記録が、s個以下の消失と各e個以下のビット誤りで同じ受信語に一致し得るのは、ハミング距離が2e+s以下のときに限ります。',
     'Two binary records can both match one received word with at most s erasures and at most e bit errors each exactly when their Hamming distance is at most 2e+s.'),
    ('T14', 'readout', 'EmulationTaskReadout.mixed_errors_task_decoder',
     'e個以下のビット誤りとs個以下の消失があっても課題ラベルを正しく読み出せるのは、ラベルの異なる記録の間のハミング距離がすべて2e+sより大きいときに限ります。',
     'Task labels can be read out exactly despite at most e bit errors and s erasures if and only if records with different labels are more than 2e+s apart in Hamming distance.'),
]

PILLARS = {
    'identification': (('同定と検証', 'M1・R11・R12'), ('Identification and verification', 'M1, R11, R12')),
    'measurement': (('測定の十分性', 'R03'), ('Sufficient measurement', 'R03')),
    'information': (('情報と計算資源', 'R07〜R09'), ('Information and resources', 'R07–R09')),
    'structure': (('構造誤差と機能', 'M2・R01・R05'), ('Structural error and function', 'M2, R01, R05')),
    'learning': (('学習則の同定', 'R06'), ('Learning-rule identification', 'R06')),
    'memory': (('記憶の想起', 'M4・R08'), ('Memory recall', 'M4, R08')),
    'body': (('身体との閉ループ', 'R10'), ('Closed loop with a body', 'R10')),
    'readout': (('個体の検証と読み出し', 'M3・R11'), ('Individual validation and readout', 'M3, R11')),
}


def formal_section(lang):
    ja = lang == 'ja'
    rows = []
    for item_id, pillar, name, text_ja, text_en in ITEMS:
        label, plan = PILLARS[pillar][0 if ja else 1]
        search = f'{PROVE2ME}/theorems/{THEOREM_IDS[name]}'
        rows.append(f'<tr id="formal-{item_id.lower()}"><th scope="row">{item_id}</th><td>{escape(label)}（{plan}）</td>'
                    f'<td>{escape(text_ja if ja else text_en)}</td><td><a href="{search}"><code>{escape(name)}</code></a></td></tr>'
                    if ja else
                    f'<tr id="formal-{item_id.lower()}"><th scope="row">{item_id}</th><td>{escape(label)} ({plan})</td>'
                    f'<td>{escape(text_en)}</td><td><a href="{search}"><code>{escape(name)}</code></a></td></tr>')
    head = ('<tr><th scope="col">番号</th><th scope="col">柱と研究課題</th><th scope="col">命題</th><th scope="col">Prove2Me</th></tr>' if ja else
            '<tr><th scope="col">ID</th><th scope="col">Pillar and tasks</th><th scope="col">Statement</th><th scope="col">Prove2Me</th></tr>')
    table = f'<div class="table-wrap"><div class="tbl"><table><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div></div>'
    if ja:
        return (
            '<p>本サイトは、理論的なマインドアップロード研究のうち数学として証明できる部分を、14件の命題に分けました。'
            f'命題は、形式証明の共同研究サイト<a href="{PROVE2ME}">Prove2Me</a>で、未解決の問題として公開しています。</p>'
            '<p>モデルでは、脳を、内部状態・入力・出力をもつ決定論的な離散時間の系として表します。'
            '有限状態の機械と、重み付きのネットワークを扱います。'
            '各命題は、研究計画の課題（R番号・M番号）に対応する理論上の問いを、証明できる形にしたものです。</p>'
            f'<p><strong>完了の基準：</strong>14件をまとめた<a href="{PROVE2ME}/theorems/{PROGRAM_ID}">主定理 <code>{PROGRAM}</code></a> は、各命題の連言です。'
            'Prove2Meでは主定理を14件に分解済みで、14件がすべて証明されると、主定理も自動で証明済みになります。'
            'そのとき、本サイトが定める理論的なマインドアップロード研究（下の8つの柱）は完了したと言えます。</p>'
            '<p><strong>範囲：</strong>確率的な系、連続時間の系、実際の脳の計測データ、生物学的な妥当性は含みません。'
            'これらは実験と測定の課題として、研究計画で扱います。'
            '命題が証明されても、実際の脳を再現できたことにはなりません。</p>' + table +
            '<p>命題の言葉による説明は、Prove2Meに登録したLeanの命題と同じ内容です。'
            'T2・T3・T8・T10〜T14は先に登録された問題で、ほかは本サイトが追加しました。'
            '証明はProve2Meで、どなたでも提出できます。</p>'
        )
    return (
        '<p>This site splits the provable part of theoretical mind-uploading research into 14 statements. '
        f'They are published as open problems on <a href="{PROVE2ME}">Prove2Me</a>, a collaborative site for formal proofs.</p>'
        '<p>The model treats a brain as a deterministic discrete-time system with internal states, inputs and outputs. '
        'It covers finite-state machines and weighted networks. '
        'Each statement makes a theoretical question behind a research task (R or M number) provable.</p>'
        f'<p><strong>Completion criterion:</strong> the <a href="{PROVE2ME}/theorems/{PROGRAM_ID}">program theorem <code>{PROGRAM}</code></a> is the conjunction of all statements. '
        'On Prove2Me the program theorem is already reduced to the 14 statements, so it becomes proved automatically once all 14 are proved. '
        'At that point, the theoretical mind-uploading research defined by this site (the eight pillars below) is complete.</p>'
        '<p><strong>Scope:</strong> stochastic systems, continuous time, measurements of real brains and biological validity are excluded. '
        'The research plan treats them as experimental and measurement tasks. '
        'Proving these statements does not mean that a real brain has been reproduced.</p>' + table +
        '<p>Each verbal statement says the same as the Lean statement registered on Prove2Me. '
        'T2, T3, T8 and T10–T14 were registered earlier; this site added the others. '
        'Anyone can submit proofs on Prove2Me.</p>'
    )
