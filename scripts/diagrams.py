"""Original explanatory SVGs drawn as quiet journal plates in the site palette (ink, cool paper, teal).

Geometry is explanatory only; no quantitative values are implied by box sizes,
distances or curve shapes. The figure caption prints the title, so the plate
keeps it in <title>/<desc> for assistive technology and does not repeat it.
"""
from html import escape

WIDTH, HEIGHT = 1000, 300
LEFT, RIGHT = 36, 964
INK, INK_2, ACCENT, MUTED = '#0a0f1c', '#334155', '#0f766e', '#5b6576'
SANS = ("'Inter', 'Hiragino Kaku Gothic ProN', 'Hiragino Sans', 'Noto Sans JP', "
        "'Noto Sans CJK JP', system-ui, -apple-system, sans-serif")
SERIF = "'STIX Two Text', 'Cambria Math', 'Times New Roman', 'Noto Serif CJK JP', serif"
SPECIALIZED = ('state', 'inverse', 'scopes', 'validation', 'carboncopies', 'individual')


def text_width(value, size):
    """Conservative width estimate used only to choose line breaks."""
    total = 0.0
    for char in value:
        if ord(char) >= 0x2E80:
            total += 1.0
        elif char == ' ':
            total += 0.3
        elif char.isupper() or char in 'mwMW&–—':
            total += 0.7
        elif char in 'il.,:;!|\'':
            total += 0.3
        else:
            total += 0.57
    return total * size


def wrap(value, size, max_width):
    """Return one line, or the most balanced two-line split that fits."""
    if text_width(value, size) <= max_width:
        return [value]
    if ' ' in value:
        words = value.split(' ')
        splits = [(' '.join(words[:i]), ' '.join(words[i:])) for i in range(1, len(words))]
    else:
        # Japanese: prefer breaking after middle dots, colons or particles.
        splits = [(value[:i], value[i:]) for i in range(1, len(value))
                  if value[i - 1] in '・：、のをとでへ' or value[i] in '（']
        splits = splits or [(value[:i], value[i:]) for i in range(1, len(value))]
    return list(min(splits, key=lambda pair: max(text_width(part, size) for part in pair)))


class Plate:
    def __init__(self, title, desc, lang):
        self.lang = lang
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<style>text{{font-family:{SANS}}}.math{{font-family:{SERIF};font-style:italic}}'
            f'.num{{font-variant-numeric:tabular-nums}}</style><defs>'
            + ''.join(f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
                      f'markerHeight="7" orient="auto-start-reverse"><path d="M0 1.2L9 5L0 8.8z" fill="{color}"/></marker>'
                      for name, color in (('ah', INK_2), ('ah-accent', ACCENT), ('ah-b', '#0369a1'), ('ah-c', '#b45309')))
            + f'</defs><rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="16" fill="#fbfcfe" stroke="#d6dce6" stroke-width="1"/>'
        ]
        kicker = '概念模式図' if lang == 'ja' else 'CONCEPTUAL SCHEMATIC'
        self.text(LEFT, 30, kicker, 11, MUTED, anchor='start', weight=600, extra=' letter-spacing="0.08em"')

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, value, size=16, color=INK, anchor='middle', weight=None, extra=''):
        w = f' font-weight="{weight}"' if weight else ''
        self.add(f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{color}" text-anchor="{anchor}"{w}{extra}>{escape(value)}</text>')

    def lines(self, cx, cy, rows, size=16, color=INK, weight=None, leading=1.25):
        """Vertically centred multi-line label; cy is the visual centre."""
        step = size * leading
        first = cy - step * (len(rows) - 1) / 2 + size * 0.35
        w = f' font-weight="{weight}"' if weight else ''
        spans = ''.join(f'<tspan x="{cx:g}" y="{first + i * step:g}">{escape(row)}</tspan>' for i, row in enumerate(rows))
        self.add(f'<text font-size="{size:g}" fill="{color}" text-anchor="middle"{w}>{spans}</text>')

    def label(self, cx, cy, value, max_width, size=16, color=INK, weight=None):
        self.lines(cx, cy, wrap(value, size, max_width), size, color, weight)

    def box(self, x, y, w, h, kind='primary'):
        style = {'primary': 'fill="#ffffff" stroke="#a3acb9" stroke-width="1.25"',
                 'focal': f'fill="#e3f5f1" stroke="{ACCENT}" stroke-width="1.5"',
                 'group': 'fill="#f1f4f8" stroke="#d6dce6" stroke-width="1"'}[kind]
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" {style}/>')

    def arrow(self, d, color=INK_2, marker='ah', dash='', width=1.6):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        end = f' marker-end="url(#{marker})"' if marker else ''
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash_attr}{end}/>')

    def badge(self, x, y, number):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="22" height="22" rx="5" fill="{ACCENT}"/>'
                 f'<text class="num" x="{x + 11:g}" y="{y + 15.5:g}" font-size="12" font-weight="600" '
                 f'fill="#ffffff" text-anchor="middle">{number}</text>')

    def note(self, value):
        self.add(f'<path d="M{LEFT} 252H{RIGHT}" stroke="#e5e9f0" stroke-width="1"/>')
        parts = escape(value).split('_k')
        rendered = parts[0] + ''.join(f'<tspan dy="3" font-size="10.5">k</tspan><tspan dy="-3">{part}</tspan>' for part in parts[1:])
        self.add(f'<text x="{WIDTH / 2:g}" y="278" font-size="14.5" fill="#334155" text-anchor="middle">{rendered}</text>')

    def svg(self):
        return ''.join(self.parts) + '</svg>'


def math(segments, size):
    """Equation tspans: (text, level) with level 0 baseline, 1 subscript, 2 sub-subscript."""
    offsets = {0: 0, 1: round(size * 0.28), 2: round(size * 0.45)}
    sizes = {0: size, 1: round(size * 0.64), 2: round(size * 0.52)}
    out, current = [], 0
    for value, level in segments:
        dy = offsets[level] - offsets[current]
        dy_attr = f' dy="{dy}"' if dy else ''
        font = f' font-size="{sizes[level]}"' if level else ''
        out.append(f'<tspan{dy_attr}{font}>{escape(value)}</tspan>')
        current = level
    if current:
        out.append(f'<tspan dy="{-offsets[current]}"></tspan>')
    return ''.join(out)


def pipeline(p, labels, key):
    """Numbered left-to-right process; the final test stage is the focal box."""
    n = len(labels)
    gap = 36
    w = (RIGHT - LEFT - gap * (n - 1)) / n
    loop = key in ('pipeline', 'roadmap')
    # Without the feedback loop the row is centred in the drawing band (y 48-244).
    y, h = (62 if loop else 82), 128
    size = 16 if n > 4 else 17
    for i, value in enumerate(labels):
        x = LEFT + i * (w + gap)
        p.box(x, y, w, h, 'focal' if i == n - 1 else 'primary')
        p.badge(x + 12, y + 12, i + 1)
        p.label(x + w / 2, y + h / 2 + 10, value, w - 26, size, weight=500)
        if i < n - 1:
            p.arrow(f'M{x + w + 5:g} {y + h / 2:g}H{x + w + gap - 5:g}')
    if loop:
        first, last = LEFT + w / 2, LEFT + (n - 1) * (w + gap) + w / 2
        p.arrow(f'M{last:g} {y + h + 2:g}V{y + h + 26:g}H{first:g}V{y + h + 6:g}', ACCENT, 'ah-accent', '6 4', 1.4)
        p.text((first + last) / 2, y + h + 21, '結果から次の計測へ' if p.lang == 'ja' else 'results choose the next measurement',
               12, ACCENT, extra=' paint-order="stroke" stroke="#fbfcfe" stroke-width="6"')


def state(p, ja):
    panels = ((LEFT, 'primary', '脳の状態と更新' if ja else 'Brain states and updates'),
              (524, 'focal', '測定と前処理' if ja else 'Measurement and processing'))
    for x, kind, heading in panels:
        p.box(x, 56, 440, 180, kind)
        p.text(x + 220, 84, heading, 15, INK, weight=600)
    eq = lambda cx, y, segments, size=21: p.add(
        f'<text class="math" x="{cx}" y="{y}" font-size="{size}" fill="{ACCENT}" text-anchor="middle">{math(segments, size)}</text>')
    eq(256, 128, [('x', 0), ('t+1', 1), (' = F(x', 0), ('t', 1), (', u', 0), ('t', 1), ('; θ', 0), ('t', 1), (')', 0)])
    eq(256, 168, [('θ', 0), ('t+1', 1), (' = G', 0), ('ψ', 1), ('(θ', 0), ('t', 1), (', x', 0), ('t', 1), (', u', 0), ('t', 1), (')', 0)])
    p.text(256, 212, 'x: 状態 / θ: 特性 / u: 入力' if ja else 'x: state / θ: properties / u: input', 14, INK_2)
    p.arrow('M478 146H520', ACCENT, 'ah-accent')
    eq(744, 136, [('y', 0), ('k', 1), (' = H', 0), ('φ', 1), ('(x', 0), ('≤t', 1), ('k', 2), (') + η', 0), ('k', 1)], 23)
    p.text(744, 184, 'φ: 較正 / η: 観測誤差' if ja else 'φ: calibration / η: observation error', 14, INK_2)
    p.text(744, 212, 'y: 実際に観測する信号' if ja else 'y: the signal actually observed', 14, INK_2)


def inverse(p, labels, ja):
    p.box(LEFT, 110, 160, 72)
    p.label(LEFT + 80, 146, labels[0], 130, 16, weight=500)
    models = (84, 146, 208)
    for i, y in enumerate(models):
        p.arrow(f'M{LEFT + 162} 146C236 146 236 {y} 266 {y}')
        p.box(270, y - 22, 140, 44)
        p.text(340, y + 5.5, ('候補 ' if ja else 'Model ') + 'ABC'[i], 16)
        p.arrow(f'M412 {y}C446 {y} 446 146 480 146')
    p.box(484, 96, 196, 100, 'focal')
    p.label(582, 132, '未使用の介入' if ja else 'Held-out intervention', 160, 16, weight=600)
    p.text(582, 178, '応答を予測' if ja else 'Predict responses', 14, INK_2)
    p.arrow('M682 146H718')
    # Response panel: all models agree on observed data, diverge after the intervention.
    p.box(722, 56, 242, 180, 'group')
    p.text(736, 76, '予測される応答' if ja else 'Predicted responses', 12, INK_2, anchor='start', weight=600)
    p.add('<path d="M740 214H948M740 214V88" stroke="#a3acb9" stroke-width="1"/>')
    p.arrow('M834 92V212', MUTED, None, '3 3', 1)
    p.text(838, 205, '介入' if ja else 'intervention', 11, MUTED, anchor='start')
    curves = (('A', '#0f766e', '', 'M744 168C780 164 810 158 834 158C870 158 890 110 920 104'),
              ('B', '#0369a1', '6 3', 'M744 168C780 164 810 158 834 158C868 158 892 150 920 150'),
              ('C', '#b45309', '2 3', 'M744 168C780 164 810 158 834 158C866 160 892 186 920 192'))
    for name, color, dash, d in curves:
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        p.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2"{dash_attr}/>')
        y = {'A': 108, 'B': 154, 'C': 196}[name]
        p.text(934, y, name, 14, color, weight=700)


def scopes(p, labels):
    gap = 20
    w = (RIGHT - LEFT - gap * 3) / 4
    for i, value in enumerate(labels):
        x = LEFT + i * (w + gap)
        cx = x + w / 2
        p.box(x, 56, w, 180)
        hi = 'fill="#c6ece4" stroke="#0f766e" stroke-width="1.8"'
        plain = 'fill="#f1f4f8" stroke="#a3acb9" stroke-width="1.25"'
        p.add(f'<ellipse cx="{cx:g}" cy="108" rx="56" ry="34" {hi if i >= 1 else plain}/>')
        if i == 0:
            p.add(f'<rect x="{cx - 2:g}" y="96" width="22" height="18" rx="2" {hi}/>')
        if i >= 2:
            p.add(f'<path d="M{cx:g} 142V168M{cx:g} 152L{cx - 22:g} 164M{cx:g} 152L{cx + 22:g} 164" fill="none" stroke="{ACCENT}" stroke-width="2.2" stroke-linecap="round"/>')
        if i == 3:
            p.arrow(f'M{cx + 40:g} 160C{cx + 92:g} 150 {cx + 90:g} 76 {cx + 52:g} 72', ACCENT, 'ah-accent', '5 4', 1.4)
            p.arrow(f'M{cx - 40:g} 160C{cx - 92:g} 150 {cx - 90:g} 76 {cx - 52:g} 72', ACCENT, 'ah-accent', '5 4', 1.4)
        p.label(cx, 206, value, w - 30, 15, weight=500)


def validation(p, labels, ja):
    n = len(labels)
    gap = 24
    w = (RIGHT - LEFT - gap * (n - 1)) / n
    hub_x, hub_y = 500, 172
    for i, value in enumerate(labels):
        x = LEFT + i * (w + gap)
        cx = x + w / 2
        p.box(x, 54, w, 56)
        p.label(cx, 82, value, w - 30, 15, weight=500)
        tx = hub_x + (i - (n - 1) / 2) * 44
        p.arrow(f'M{cx:g} 112C{cx:g} 140 {tx:g} 140 {tx:g} {hub_y - 4}')
    p.box(370, hub_y, 260, 62, 'focal')
    p.text(500, hub_y + 26, '同じ個体' if ja else 'Same individual', 16, ACCENT, weight=600)
    p.text(500, hub_y + 48, '独立したテストで照合' if ja else 'checked on independent tests', 13, INK_2)


def carboncopies(p, labels, ja):
    gap = 48
    w = (RIGHT - LEFT - gap * 2) / 3
    details = (('課題と依存関係', '研究計画', 'Questions & dependencies', 'Research programme'),
               ('モデル・仮想計測', '開発基盤', 'Models & virtual measures', 'Development platform'),
               ('復元と比較', '評価の枠組み', 'Reconstruction & tests', 'Evaluation framework'))
    for i, (value, detail) in enumerate(zip(labels, details)):
        x = LEFT + i * (w + gap)
        cx = x + w / 2
        p.box(x, 64, w, 160)
        p.text(cx, 110, value.split(':')[0].split('：')[0], 20, ACCENT, weight=600)
        p.text(cx, 154, detail[0] if ja else detail[2], 15, INK)
        p.text(cx, 186, detail[1] if ja else detail[3], 13, INK_2)
        if i < 2:
            p.arrow(f'M{x + w + 6:g} 144H{x + w + gap - 6:g}')


def individual(p, labels, ja):
    for y, value, kind in ((92, labels[0], 'focal'), (200, labels[1], 'primary')):
        p.box(LEFT, y - 30, 220, 60, kind)
        p.label(LEFT + 110, y, value, 190, 15, weight=500)
        p.arrow(f'M{LEFT + 222} {y}C290 {y} 290 146 330 146')
    p.box(334, 100, 230, 92)
    p.label(449, 132, '同じ課題への予測' if ja else 'Predictions on the same tasks', 200, 15, weight=500)
    p.text(449, 176, '各モデルを別々に評価' if ja else 'each model scored separately', 13, INK_2)
    p.arrow('M566 146H628')
    p.box(632, 56, 332, 44, 'group')
    p.text(798, 84, '個体Aの未使用データ' if ja else 'Held-out data from A', 15, INK, weight=500)
    p.arrow('M798 102V122')
    p.box(632, 126, 332, 110, 'focal')
    p.label(798, 162, '予測誤差・介入応答を比較' if ja else 'Compare prediction error and intervention responses', 300, 15, weight=600)
    p.text(798, 214, '元の個体との対応を判定' if ja else 'Judge correspondence to the original', 13, INK_2)


def render(key, lang, definition):
    ja = lang == 'ja'
    title, labels, note = (definition[0], definition[2], definition[4]) if ja else (definition[1], definition[3], definition[5])
    joiner = '; ' if key in SPECIALIZED else ' → '
    p = Plate(title, joiner.join(labels) + '. ' + note, lang)
    if key == 'state':
        state(p, ja)
    elif key == 'inverse':
        inverse(p, labels, ja)
    elif key == 'scopes':
        scopes(p, labels)
    elif key == 'validation':
        validation(p, labels, ja)
    elif key == 'carboncopies':
        carboncopies(p, labels, ja)
    elif key == 'individual':
        individual(p, labels, ja)
    else:
        pipeline(p, labels, key)
    p.note(note)
    return p.svg()
