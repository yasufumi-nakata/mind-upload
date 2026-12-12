#!/usr/bin/env python3
"""Render the decorative neural field behind the page title bands (assets/hero-field.svg).

The drawing is ornament only: node positions are random, carry no data and do not depict
any reconstructed circuit. A fixed seed keeps the output identical between runs, so the
file only changes when this script changes. Standard library only.
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 960, 640
SEED = 20261213
TEAL, PALE = '#5eead4', '#a5f3fc'


def nodes(rng):
    """Poisson-like sampling, denser toward the right where no text sits."""
    points = []
    tries = 0
    while len(points) < 96 and tries < 20000:
        tries += 1
        x, y = rng.random() * WIDTH, rng.random() * HEIGHT
        if rng.random() > 0.18 + 0.82 * (x / WIDTH) ** 1.3:
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > 46 ** 2 for a, b in points):
            points.append((x, y))
    return points


def edges(points):
    """Each node joins its two or three nearest neighbours; duplicates are dropped."""
    pairs = set()
    for i, (x, y) in enumerate(points):
        near = sorted((math.dist((x, y), q), j) for j, q in enumerate(points) if j != i)
        for distance, j in near[:3 if i % 3 == 0 else 2]:
            if distance < 150:
                pairs.add((min(i, j), max(i, j)))
    return sorted(pairs)


def trace(points, pairs, start):
    """A short path through connected nodes, drawn brighter as a 'traced' pathway."""
    links = {}
    for a, b in pairs:
        links.setdefault(a, []).append(b)
        links.setdefault(b, []).append(a)
    path, current = [start], start
    for _ in range(7):
        options = [n for n in links.get(current, []) if n not in path and points[n][0] < points[current][0] + 40]
        if not options:
            break
        current = min(options, key=lambda n: points[n][0])
        path.append(current)
    return path


def render():
    rng = random.Random(SEED)
    points = nodes(rng)
    pairs = edges(points)
    rightmost = max(range(len(points)), key=lambda i: points[i][0] - abs(points[i][1] - HEIGHT * 0.42))
    path = trace(points, pairs, rightmost)
    active = set(path[1::2]) | {rightmost}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" fill="none" aria-hidden="true">']
    out.append(f'<g stroke="{TEAL}" stroke-width="1" stroke-linecap="round">')
    for a, b in pairs:
        (x1, y1), (x2, y2) = points[a], points[b]
        opacity = 0.08 + 0.16 * rng.random() * ((x1 + x2) / (2 * WIDTH))
        out.append(f'<path d="M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}" stroke-opacity="{opacity:.2f}"/>')
    out.append('</g>')
    trail = 'M' + 'L'.join(f'{points[i][0]:.0f} {points[i][1]:.0f}' for i in path)
    out.append(f'<path d="{trail}" stroke="{TEAL}" stroke-opacity=".55" stroke-width="1.4" stroke-linejoin="round"/>')
    out.append(f'<g fill="{PALE}">')
    for i, (x, y) in enumerate(points):
        if i in active:
            continue
        radius = 1.2 + 1.4 * rng.random()
        opacity = 0.25 + 0.5 * (x / WIDTH)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius:.1f}" fill-opacity="{opacity:.2f}"/>')
    out.append('</g>')
    for i in sorted(active):
        x, y = points[i]
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{TEAL}" fill-opacity=".06"/>'
                   f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" stroke="{TEAL}" stroke-opacity=".35"/>'
                   f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.2" fill="{TEAL}"/>')
    out.append('</svg>\n')
    return ''.join(out)


if __name__ == '__main__':
    target = ROOT / 'assets/hero-field.svg'
    target.write_text(render())
    print(f'Wrote {target.relative_to(ROOT)} ({target.stat().st_size} bytes)')
