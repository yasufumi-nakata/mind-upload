"""One stable link from each task on the research dashboard into a worked example."""

NOTES = {
    'R01': ('wiring', 'threshold', '接続を何件から残すか', 'Set a contact threshold'),
    'R02': ('proofreading', 'cells', '形とシナプスの一致度を比べる', 'Compare volume and synapse agreement'),
    'R03': ('recording', 'deadline', '発火を読み取る締切を変える', 'Vary the spike reporting deadline'),
    'R04': ('pairing', 'split', '同じ細胞の再測定を追跡する', 'Track repeated measurements of one cell'),
    'R05': ('replay', 'paired', '入力をそろえて1細胞の出力を止める', 'Silence one output with matched input'),
    'R06': ('choices', 'weights', '左右の好みと履歴の重みを分ける', 'Separate side bias from history weight'),
    'R07': ('preservation', 'pathways', '保存した経路ごとに機能を比べる', 'Compare preserved function by pathway'),
    'R08': ('retention', 'recall', '最初に向かう場所を回路から予測する', 'Predict the first destination from a circuit'),
    'R09': ('power', 'energy', 'シナプスへの到着1件の電力量を比べる', 'Compare energy per synaptic event'),
    'R10': ('restart', 'queue', '中断後の発火をどこまで再現できるか', 'Resume from a saved state'),
    'R11': ('repeats', 'benchmark', '個体の記録と三つの対照を比べる', 'Compare three baselines'),
    'R12': ('repeats', 'replicate', '評価する日と個体を替える', 'Change day and animal'),
}


def note_link(task, lang):
    name, anchor, ja, en = NOTES[task]
    url = ('/ja/' if lang == 'ja' else '/') + f'experiments/{name}.html#{anchor}'
    return f'<a href="{url}">{ja if lang == "ja" else en}</a>'
