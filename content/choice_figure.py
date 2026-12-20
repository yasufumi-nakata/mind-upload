"""Accessible tables and a progressively enhanced plot of the Lesar reanalysis."""
import json
from pathlib import Path

GROUPS = json.loads(Path(__file__).with_name('odor_choice.json').read_text(encoding='utf-8'))
TWICE = GROUPS['Paired x2']
DELAYED = GROUPS['Paired x2, only test next day']
FIVE = GROUPS['Paired x5']


def table(caption, labels, rows):
    head = ''.join(f'<th scope="col">{label}</th>' for label in labels)
    body = ''.join(f'<tr><th scope="row">{name}</th><td>{a}</td><td>{b}</td></tr>'
                   for name, a, b in rows)
    return (f'<div class="tbl" data-no-terms="true"><table class="choice-table">'
            f'<caption>{caption}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def choice_counts(lang):
    ja = lang == 'ja'
    rows = []
    for group, label in ((TWICE, '直後と翌日' if ja else 'Immediate and next day'),
                         (DELAYED, '翌日のみ' if ja else 'Next day only')):
        n = group['larvae']
        rates = group['next_day']
        rows.append((label + (f'<span class="num">（{n}匹）</span>' if ja else f' <span class="num">({n} larvae)</span>'),
                     f'<strong>{rates["pooled"]:.1%}</strong> <span>({rates["co2"]}/{rates["choices"]})</span>',
                     f'{rates["per_larva"]:.1%}'))
    return table('2回訓練した幼虫が翌日に二酸化炭素側を選んだ割合' if ja else
                 'Next-day CO₂ choice after two training cycles',
                 ('訓練後の試験', '全選択を集計', '個体別の平均') if ja else
                 ('Tests after training', 'Pooled choices', 'Mean per larva'), rows)


def common_error(group):
    """At w = 1/n all larvae get the same prediction, the full group mean."""
    weight = 1 / group['larvae']
    left, mid, right = (group['mse'][k] for k in ('peer_mean', 'half', 'own'))
    return ((1 - weight) * left + weight * right
            - 2 * weight * (1 - weight) * (left + right - 2 * mid))


def choice_errors(lang):
    ja = lang == 'ja'
    labels = [('other', '別の1匹ずつ', 'One peer at a time'),
              ('peer_mean', '他個体の平均', 'Mean of peers'),
              ('half', '同じ個体と他個体の平均を半分ずつ', 'Equal blend'),
              ('own', '同じ個体', 'Same larva')]
    rows = [(jp if ja else en, f'{TWICE["mse"][key]:.5f}', f'{FIVE["mse"][key]:.5f}')
            for key, jp, en in labels]
    rows.insert(2, ('全個体の平均' if ja else 'Full group mean',
                    f'{common_error(TWICE):.5f}', f'{common_error(FIVE):.5f}'))
    sizes = [f'{k}回・{g["larvae"]}匹' if ja else f'{k} cycles, {g["larvae"]} larvae'
             for k, g in ((2, TWICE), (5, FIVE))]
    return table('翌日の選択率の平均二乗誤差（小さいほど正確です）' if ja else
                 'Mean squared error for next-day choice rates (lower is better)',
                 ['直後の記録' if ja else 'Immediate record', *sizes], rows)


def choice_plot(lang):
    """MSE is quadratic in the blend weight. Draw it exactly as a Bézier curve."""
    ja = lang == 'ja'
    title = '同じ個体の記録に置く重みと平均二乗誤差' if ja else 'Mean squared error by weight on the same larva'
    legend, paths = [], []
    for cycles, group, symbol in ((2, TWICE, '●'), (5, FIVE, '■')):
        stats = group['mse']
        left, mid, right = (stats[k] for k in ('peer_mean', 'half', 'own'))
        control = 2 * mid - (left + right) / 2
        # x = 48–432 for 0–100% and y = 202–22 for 0–0.06.
        start, bend, end = (202 - 3000 * value for value in (left, control, right))
        label = f'{cycles}回訓練' if ja else f'{cycles} cycles'
        legend.append(f'<span class="choice-{cycles}" data-mean="{left}" data-half="{mid}" data-own="{right}">'
                      f'<span aria-hidden="true">{symbol}</span> {label} <strong>{mid:.5f}</strong></span>')
        marker = '<circle r="5"/>' if cycles == 2 else '<rect x="-5" y="-5" width="10" height="10"/>'
        paths.append(f'<g class="choice-{cycles}"><path d="M48 {start:.4f} Q240 {bend:.4f} 432 {end:.4f}"/>'
                     f'<g class="choice-point" transform="translate(240 {202 - 3000 * mid:.4f})">{marker}</g></g>')
    grid = ''.join(f'<path d="M48 {202 - 60 * i}h384"/><text x="38" y="{207 - 60 * i}">{i * .02:.2f}</text>'
                   for i in range(4))
    ticks = ''.join(f'<text x="{48 + 96 * i}" y="225">{25 * i}%</text>' for i in range(5))
    return (
        '<figure id="choice-plot" data-no-terms="true">'
        f'<figcaption>{title}</figcaption>'
        '<div class="choice-readout" aria-live="polite" aria-atomic="true">'
        f'<span class="choice-weight">{"同じ個体" if ja else "Same larva"} <strong>50%</strong></span>'
        f'{"".join(legend)}</div>'
        '<svg viewBox="0 0 460 238" aria-hidden="true" focusable="false">'
        f'<g class="choice-grid" text-anchor="end">{grid}</g><g text-anchor="middle">{ticks}</g>'
        f'<path class="choice-cursor" d="M240 22V202"/>{"".join(paths)}</svg>'
        '<div id="choice-controls" hidden>'
        f'<label for="choice-slider">{"同じ個体の記録を使う割合" if ja else "Weight on the same larva’s record"}</label>'
        '<input type="range" id="choice-slider" min="0" max="100" step="5" value="50">'
        f'<div class="choice-ends"><span>{"他個体の平均のみ" if ja else "Peer mean only"}</span>'
        f'<span>{"同じ個体のみ" if ja else "Same larva only"}</span></div></div></figure>')
