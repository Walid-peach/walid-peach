#!/usr/bin/env python3
"""Render a dependency-free dual-theme Industrial Hardware Telemetry README and Breakout simulation."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
import json
import math
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
USER = 'Walid-peach'

# Dual Industrial Hardware Palettes — Dark Graphite + Light Braun / OP-1 Matte Aluminum
THEMES = {
    'dark': {
        'chassis': '#15181e',
        'well': '#0a0d12',
        'kpi_bg': '#0a0d12',
        'kpi_border': '#343d4c',
        'kpi_coral_bg': '#171014',
        'kpi_coral_border': '#ff6b57',
        'key': '#191d25',
        'border': '#2b313c',
        'border_well': '#222833',
        'hairline': '#232934',
        'hairline_well': '#1a1f28',
        'top_shine': '#ffffff',
        'top_shine_opacity': '0.06',
        'ink': '#ffffff',
        'muted': '#a3aebc',
        'kpi_label': '#c6cfd9',
        'dim': '#778292',
        'subtle': '#5a6575',
        'coral': '#ff6b57',
        'led_off': '#1d222b',
        'brick_empty': '#1b2029',
        'brick_shades': ('#693433', '#9f4742', '#d45a4c', '#ff6b57'),
        'lang_colors': ('#ff6b57', '#eef2f6', '#a4b0be', '#5e6a7a'),
        'logo_stroke': None,
    },
    'light': {
        'chassis': '#f4f3ee',
        'well': '#eae8e1',
        'kpi_bg': '#e9e7df',
        'kpi_border': '#c6c2b6',
        'kpi_coral_bg': '#f7e9e6',
        'kpi_coral_border': '#e24c38',
        'key': '#faf9f5',
        'border': '#d5d2c8',
        'border_well': '#dcd9cf',
        'hairline': '#e2dfd7',
        'hairline_well': '#dedbd2',
        'top_shine': '#ffffff',
        'top_shine_opacity': '0.80',
        'ink': '#111318',
        'muted': '#4c5460',
        'kpi_label': '#2d343e',
        'dim': '#666e7a',
        'subtle': '#7c8591',
        'coral': '#df4834',
        'led_off': '#d8d5cc',
        'brick_empty': '#dcd9d0',
        'brick_shades': ('#efb4a8', '#ea8c7a', '#e86c57', '#df4834'),
        'lang_colors': ('#df4834', '#1e232b', '#6c7684', '#a4acb7'),
        'logo_stroke': '#dcd9cf',
    },
}

WIDTHS = {'desktop': 820, 'compact': 600, 'mobile': 380}

FONT_SANS = '-apple-system,BlinkMacSystemFont,&quot;Segoe UI&quot;,&quot;Helvetica Neue&quot;,Arial,sans-serif'
FONT_MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,&quot;Liberation Mono&quot;,monospace'

PROJECTS = [
    {
        'slug': 'monelu',
        'unit': '01',
        'title': 'MONÉLU',
        'pad_lines': ('MONÉLU',),
        'pad_sub': 'Civic AI',
        'subtitle': 'Civic data & AI',
        'tag': 'LIVE',
        'tag_accent': True,
        'url': 'https://mon-elu.vercel.app/',
        'repo': 'https://github.com/Walid-peach/MonElu',
        'logo': 'monelu',
        'alt': '01 MonÉlu — Civic data and AI (Live demo)',
        'notes': 'civic data & AI',
    },
    {
        'slug': 'vidloom',
        'unit': '02',
        'title': 'VIDLOOM',
        'pad_lines': ('VIDLOOM',),
        'pad_sub': 'Video AI',
        'subtitle': 'Video & voice studio',
        'tag': 'LIVE',
        'tag_accent': True,
        'url': 'https://github.com/Walid-peach/Vidloom',
        'repo': 'https://github.com/Walid-peach/Vidloom',
        'logo': 'vidloom',
        'alt': '02 VidLoom — Local video and voice studio (GitHub repository)',
        'notes': 'local video & voice studio',
    },
    {
        'slug': 'interview-prep',
        'unit': '03',
        'title': 'INTERVIEW PREP',
        'pad_lines': ('INTERVIEW', 'PREP'),
        'pad_sub': 'DE cards',
        'subtitle': 'DE study flashcards',
        'tag': 'LIVE',
        'tag_accent': True,
        'url': 'https://walid-peach.github.io/interview-prep/',
        'repo': 'https://github.com/Walid-peach/interview-prep',
        'logo': None,
        'alt': '03 Interview Prep — Data engineering flashcards (Live demo)',
        'notes': 'data engineering flashcards',
    },
]

CONTACTS = [
    {
        'slug': 'portfolio',
        'label': 'PORTFOLIO',
        'short': 'WEB',
        'url': 'https://walidelkhoukh.com',
        'mobile_w': 116,
        'arrow': True,
        'alt': 'Portfolio',
    },
    {
        'slug': 'linkedin',
        'label': 'LINKEDIN',
        'short': 'IN',
        'url': 'https://www.linkedin.com/in/walid-elkhoukh',
        'mobile_w': 108,
        'arrow': True,
        'alt': 'LinkedIn',
    },
    {
        'slug': 'email',
        'label': 'EMAIL',
        'short': 'MAIL',
        'url': 'mailto:contact@walidelkhoukh.com',
        'mobile_w': 74,
        'arrow': False,
        'alt': 'Email',
    },
]

# 5x7 dot-matrix vector bitmap glyphs (Nothing / TE hardware display typography)
DOT_GLYPHS = {
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': ('01110', '10001', '00001', '00110', '00001', '10001', '01110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('01110', '10000', '11110', '10001', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00010', '01100'),
    ',': ('00', '00', '00', '00', '01', '01', '10'),
    'D': ('11110', '10001', '10001', '10001', '10001', '10001', '11110'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
}


def graphql(query):
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('Set GH_TOKEN to refresh; cached rendering needs no token.')
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query}).encode(),
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'User-Agent': 'hardware-telemetry-profile',
        },
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        result = json.load(response)
    if result.get('errors'):
        raise RuntimeError(str(result['errors']))
    return result['data']


def refresh():
    cursor = None
    repos = []
    while True:
        after = ',after:' + json.dumps(cursor) if cursor else ''
        result = graphql(
            'query { user(login:"' + USER + '") { repositories('
            'first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false' + after +
            ') { pageInfo { hasNextPage endCursor } nodes { languages(first:100) '
            '{ edges { size node { name } } } } } } }'
        )['user']['repositories']
        repos.extend(result['nodes'])
        if not result['pageInfo']['hasNextPage']:
            break
        cursor = result['pageInfo']['endCursor']
    result = graphql(
        'query { user(login:"' + USER + '") { contributionsCollection '
        '{ contributionCalendar { totalContributions weeks { contributionDays '
        '{ date contributionCount weekday } } } } } search(query:"author:' + USER +
        ' is:pr is:public",type:ISSUE,first:1) { issueCount } }'
    )
    calendar = result['user']['contributionsCollection']['contributionCalendar']
    languages = Counter()
    for repo in repos:
        for edge in repo['languages']['edges']:
            languages[edge['node']['name']] += edge['size']
    data = {
        'updated': datetime.now(timezone.utc).strftime('%Y-%m-%d'),
        'contributions': calendar['totalContributions'],
        'public_repositories': len(repos),
        'public_pull_requests': result['search']['issueCount'],
        'languages': dict(languages.most_common()),
        'weeks': calendar['weeks'],
    }
    validate(data)
    path = ROOT / 'data/profile.json'
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2) + '\n')
    temp.replace(path)
    return data


def validate(data):
    for key in ('contributions', 'public_repositories', 'public_pull_requests'):
        if not isinstance(data[key], int) or data[key] < 0:
            raise ValueError('Invalid statistic: ' + key)
    if not data['weeks'] or len(data['weeks']) > 54:
        raise ValueError('Expected a rolling contribution calendar')
    for week in data['weeks']:
        for day in week['contributionDays']:
            if day['weekday'] not in range(7) or day['contributionCount'] < 0:
                raise ValueError('Invalid contribution day')


def longest_streak(data):
    """Longest consecutive run of active contribution days in the rolling calendar."""
    counts = {
        date.fromisoformat(d['date']): d['contributionCount']
        for week in data['weeks']
        for d in week['contributionDays']
    }
    best = 0
    run = 0
    prev = None
    for day in sorted(counts):
        if counts[day] > 0:
            run = run + 1 if prev is not None and day == prev + timedelta(days=1) else 1
            if run > best:
                best = run
            prev = day
        else:
            run = 0
            prev = None
    return best


def language_parts(languages):
    ranked = sorted(
        ((name, size) for name, size in languages.items() if name != 'Jupyter Notebook'),
        key=lambda pair: (-pair[1], pair[0]),
    )
    parts = ranked[:3]
    other = sum(value for _, value in ranked[3:])
    if other:
        parts.append(('Other', other))
    return parts


def svg_open(w, h, title, reduced_motion=True):
    style = (
        f'.mono{{font-family:{FONT_MONO};font-weight:400}}'
        f'.monob{{font-family:{FONT_MONO};font-weight:700}}'
        f'.sans{{font-family:{FONT_SANS};font-weight:700}}'
    )
    if reduced_motion:
        style += '.still{display:none}@media(prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
        f'<style>{style}</style>'
    )


def text_el(x, y, value, size=12, color='#eef2f6', cls='mono', extra=''):
    extra_attr = f' {extra}' if extra else ''
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'class="{cls}"{extra_attr}>{escape(str(value))}</text>'
    )


def rule(x1, y1, x2, y2, color):
    if y1 == y2:
        return f'<path d="M{x1} {y1}H{x2}" stroke="{color}" stroke-width="1"/>'
    return f'<path d="M{x1} {y1}V{y2}" stroke="{color}" stroke-width="1"/>'


def led_dot(cx, cy, r=2.6, color='#ff6b57', glow=True):
    out = ''
    if glow:
        out += f'<circle cx="{cx}" cy="{cy}" r="{r * 2.2:.1f}" fill="{color}" opacity="0.22"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
    return out


def chassis(t, w, h, rx=10):
    return (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" '
        f'fill="{t["chassis"]}" stroke="{t["border"]}" stroke-width="1"/>'
        f'<path d="M{rx} 1.5H{w - rx}" stroke="{t["top_shine"]}" stroke-opacity="{t["top_shine_opacity"]}" stroke-width="1"/>'
    )


def well(t, x, y, w, h, rx=7):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{t["well"]}" stroke="{t["border_well"]}" stroke-width="1"/>'
    )


def contact_icon_svg(slug, x, y, size, color):
    s = size / 24.0
    if slug == 'portfolio':
        body = (
            f'<circle cx="12" cy="12" r="9" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<ellipse cx="12" cy="12" rx="4.2" ry="9" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<path d="M3.5 12h17" stroke="{color}" stroke-width="1.6"/>'
        )
    elif slug == 'linkedin':
        body = (
            f'<rect x="3" y="3" width="18" height="18" rx="3.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<path d="M8 10.5v6M12 16.5v-6m0 2.5c0-3.2 4.5-3.2 4.5 0v3.5" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="8" cy="7.5" r="1" fill="{color}"/>'
        )
    else:
        body = (
            f'<rect x="2.5" y="5" width="19" height="14" rx="2.8" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<path d="m3.5 7 8.5 5.8L20.5 7" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">{body}</g>'


def project_logo_svg(logo, x, y, size=18, stroke=None):
    """Inline vector project logos extracted from the project repos."""
    s = size / 100.0
    if logo == 'vidloom':
        clip_id = f'vl-clip-{int(x)}-{int(y)}-{int(size)}'
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">'
            f'<defs><clipPath id="{clip_id}">'
            f'<path d="M 27.30 25.20 C 27.30 19.75 30.82 17.70 35.42 20.38 '
            f'L 75.77 44.27 C 81.46 47.61 81.46 52.39 75.77 55.73 '
            f'L 35.42 79.62 C 30.82 82.30 27.30 80.25 27.30 74.80 Z"/>'
            f'</clipPath></defs>'
            f'<rect x="2" y="2" width="96" height="96" rx="22" fill="#E7402E"/>'
            f'<line x1="11.5" y1="50" x2="87.2" y2="50" stroke="#FFF9EF" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path fill="#FFF9EF" d="M 27.30 25.20 C 27.30 19.75 30.82 17.70 35.42 20.38 '
            f'L 75.77 44.27 C 81.46 47.61 81.46 52.39 75.77 55.73 '
            f'L 35.42 79.62 C 30.82 82.30 27.30 80.25 27.30 74.80 Z"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<path fill="none" stroke="#E7402E" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M 25 50 C 26 50 28 50 30 48.6 C 32 47 34 52 36 55 C 38 59 40 50 43.2 35.6 '
            f'C 45 42 47 63 48.6 63.8 C 50.5 64.5 52.5 43 54.4 41.9 C 56.4 41 58.5 52.5 61 52.5 '
            f'C 63.5 52.5 64 50 67 50 L 82.5 50"/>'
            f'</g></g>'
        )
    if logo == 'monelu':
        border_attr = f' stroke="{stroke}" stroke-width="4"' if stroke else ''
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">'
            f'<rect x="2" y="2" width="96" height="96" rx="22" fill="#FAF8F3"{border_attr}/>'
            f'<polygon points="62,32 72,20 86,20 75,32" fill="#C92A2A"/>'
            f'<path fill="none" stroke="#15284C" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M 16 74 V 38 L 36 57 L 55 38 V 74 M 55 38 H 84 M 55 56 H 80 M 55 74 H 84"/>'
            f'</g>'
        )
    return ''


def dot_matrix_text(x, y, value, pitch=4.0, dot=3.2, color='#ffffff', accent_all=False, accent_color='#ff6b57'):
    """Bold chunky 5x7 dot-matrix LED numerals for high visibility."""
    out = []
    cursor_x = float(x)
    text_str = str(value)
    fill = accent_color if accent_all else color
    rx = round(dot * 0.28, 2)
    for ch in text_str:
        glyph = DOT_GLYPHS.get(ch)
        if not glyph:
            cursor_x += 2.6 * pitch
            continue
        cols = len(glyph[0])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == '1':
                    dx = cursor_x + col_i * pitch
                    dy = y + row_i * pitch
                    out.append(
                        f'<rect x="{dx:.1f}" y="{dy:.1f}" width="{dot:.1f}" '
                        f'height="{dot:.1f}" rx="{rx}" fill="{fill}"/>'
                    )
        cursor_x += (cols + 1.25) * pitch
    return ''.join(out), cursor_x - 1.25 * pitch


def simulate(bricks, width, height, seconds=30, fps=24):
    x, y = width * 0.44, height * 0.67
    vx, vy = width * 0.37, -height * 0.71
    radius, paddle_width = 3.2, width * 0.13
    paddle_y = height - 13
    alive = {i for i, b in enumerate(bricks) if b['count'] > 0}
    hits, frames = {}, []
    for frame in range(int(seconds * fps) + 1):
        frames.append((x, y, max(0, min(width - paddle_width, x - paddle_width / 2))))
        if frame == int(seconds * fps):
            break
        dt = 1 / fps
        old_y = y
        x += vx * dt
        y += vy * dt
        if x < radius or x > width - radius:
            x = min(width - radius, max(radius, x))
            vx = -vx
        if y < radius:
            y, vy = radius, abs(vy)
        if y >= paddle_y - radius and vy > 0:
            y, vy = paddle_y - radius, -abs(vy)
        for i in sorted(alive):
            b = bricks[i]
            if (
                b['x'] - radius <= x <= b['x'] + b['size'] + radius
                and b['y'] - radius <= y <= b['y'] + b['size'] + radius
            ):
                alive.remove(i)
                hits[i] = (frame + 1) / fps
                if old_y < b['y'] or old_y > b['y'] + b['size']:
                    vy = -vy
                else:
                    vx = -vx
                break
    return frames, hits, paddle_width, paddle_y


def breakout(data, x, y, width, height, animated=True, theme='dark'):
    t = THEMES[theme]
    weeks = data['weeks']
    pitch = width / len(weeks)
    size = pitch * 0.70
    counts = [d['contributionCount'] for w in weeks for d in w['contributionDays']]
    peak = max(counts, default=1) or 1
    bricks = []
    for col, week in enumerate(weeks):
        for day in week['contributionDays']:
            bricks.append({
                'x': col * pitch,
                'y': day['weekday'] * pitch,
                'size': size,
                'count': day['contributionCount'],
                'date': day['date'],
            })
    frames, hits, pw, py = simulate(bricks, width, height)
    out = [f'<g transform="translate({x} {y})">']
    shades = t['brick_shades']
    for i, b in enumerate(bricks):
        color = (
            t['brick_empty']
            if not b['count']
            else shades[min(3, int(math.log1p(b['count']) / math.log1p(peak) * 3))]
        )
        rect = (
            f'<rect class="brick" x="{b["x"]:.2f}" y="{b["y"]:.2f}" '
            f'width="{size:.2f}" height="{size:.2f}" rx="1.1" fill="{color}">'
            f'<title>{b["date"]}: {b["count"]} contributions</title>'
        )
        if animated and i in hits:
            hit_t = hits[i] / 32
            rect += (
                f'<animate attributeName="opacity" values="1;0;0" '
                f'keyTimes="0;{hit_t:.6f};1" calcMode="discrete" dur="32s" repeatCount="indefinite"/>'
            )
        rect += '</rect>'
        out.append(rect)

    def anim(attr, values):
        vals = ';'.join(f'{v:.2f}' for v in values + [values[-1]])
        times = ';'.join(f'{i / 24 / 32:.6f}' for i in range(len(values))) + ';1'
        return (
            f'<animate attributeName="{attr}" values="{vals}" keyTimes="{times}" '
            f'dur="32s" repeatCount="indefinite"/>'
            if animated
            else ''
        )

    out.append(
        f'<circle cx="{frames[0][0]:.2f}" cy="{frames[0][1]:.2f}" r="3.2" fill="{t["coral"]}">'
        + anim('cx', [f[0] for f in frames])
        + anim('cy', [f[1] for f in frames])
        + '</circle>'
    )
    out.append(
        f'<rect x="{frames[0][2]:.2f}" y="{py:.2f}" width="{pw:.2f}" height="5.5" rx="2.75" fill="{t["coral"]}">'
        + anim('x', [f[2] for f in frames])
        + '</rect></g>'
    )
    return ''.join(out)


def render_contact(contact, tier='desktop', theme='dark'):
    """Tactile hardware contact keys: inline square keycaps next to title on desktop/compact, pill row on mobile."""
    t = THEMES[theme]
    if tier == 'mobile':
        w = contact['mobile_w']
        h = 30
        suffix = ' ↗' if contact['arrow'] else ''
        out = svg_open(w, h, contact['alt'], reduced_motion=False)
        out += (
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" '
            f'fill="{t["key"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<path d="M6 1.5H{w - 6}" stroke="{t["top_shine"]}" stroke-opacity="{t["top_shine_opacity"]}" stroke-width="1"/>'
        )
        out += contact_icon_svg(contact['slug'], 8, 8, 14, t['coral'])
        out += text_el(
            26,
            19,
            f'{contact["label"]}{suffix}',
            size=10,
            color=t['ink'],
            cls='mono',
            extra='letter-spacing="0.08em"',
        )
        return out + '</svg>\n'

    # Desktop (98x94) & Compact (70x88) square TE hardware keycaps matching intro height
    w, h = (70, 88) if tier == 'compact' else (98, 94)
    out = svg_open(w, h, contact['alt'], reduced_motion=False)
    out += chassis(t, w, h, rx=9)
    # Recessed inner keycap well
    pad = 6 if tier == 'compact' else 7
    out += (
        f'<rect x="{pad}" y="{pad}" width="{w - 2 * pad}" height="{h - 2 * pad}" rx="6" '
        f'fill="{t["key"]}" stroke="{t["border_well"]}" stroke-width="1"/>'
    )
    if contact['arrow']:
        out += text_el(w - pad - 6, pad + 13, '↗', 10, t['dim'], 'mono', 'text-anchor="end"')
    icon_sz = 18 if tier == 'compact' else 20
    out += contact_icon_svg(contact['slug'], (w - icon_sz) / 2, 23 if tier == 'compact' else 25, icon_sz, t['coral'])
    lbl = contact['short'] if tier == 'compact' else contact['label']
    out += text_el(
        w / 2,
        h - 16 if tier == 'compact' else h - 18,
        lbl,
        size=9.5 if tier == 'compact' else 9.5,
        color=t['ink'],
        cls='monob',
        extra='text-anchor="middle" letter-spacing="0.1em"',
    )
    return out + '</svg>\n'


def render_intro(tier='desktop', theme='dark'):
    """Identity console without ONLINE dot/text; sized to sit inline next to the 3 contact keycaps on desktop/compact."""
    t = THEMES[theme]
    if tier == 'mobile':
        w, h = 380, 96
        px = 16
        out = svg_open(w, h, 'Walid El Khoukh — AI & Data Engineer')
        out += chassis(t, w, h, rx=10)
        out += text_el(px, 20, 'ID // WALID EL KHOUKH', 10, t['dim'], 'mono', 'letter-spacing="0.12em"')
        out += rule(1, 30, w - 1, 30, t['hairline'])
        out += text_el(px, 60, 'AI & DATA ENGINEER', 20, t['ink'], 'sans', 'letter-spacing="0.03em"')
        out += text_el(px, 82, 'Turning complex data into useful tools.', 11.5, t['muted'], 'mono')
        return out + '</svg>\n'

    w, h = (328, 88) if tier == 'compact' else (504, 94)
    px = 14 if tier == 'compact' else 18
    out = svg_open(w, h, 'Walid El Khoukh — AI & Data Engineer')
    out += chassis(t, w, h, rx=10)
    out += text_el(px, 19.5, 'ID // WALID EL KHOUKH', 9.5 if tier == 'compact' else 10, t['dim'], 'mono', 'letter-spacing="0.12em"')
    out += rule(1, 29, w - 1, 29, t['hairline'])
    if tier == 'compact':
        out += text_el(px, 56, 'AI & DATA ENGINEER', 20, t['ink'], 'sans', 'letter-spacing="0.03em"')
        out += text_el(px, 76, 'Turning complex data into useful tools.', 11, t['muted'], 'mono')
    else:
        out += text_el(px, 60, 'AI & DATA ENGINEER', 24, t['ink'], 'sans', 'letter-spacing="0.03em"')
        out += text_el(px, 81, 'Turning complex data into useful tools.', 12.5, t['muted'], 'mono')
    return out + '</svg>\n'


def render_projects_header(tier='desktop', theme='dark'):
    t = THEMES[theme]
    w = WIDTHS[tier]
    h = 22
    px = 4
    out = svg_open(w, h, 'Projects header', reduced_motion=False)
    out += text_el(px, 14.5, 'SYS.PROJECTS', 10, t['dim'], 'mono', 'letter-spacing="0.14em"')
    out += rule(112, 11, w - 92, 11, t['border_well'])
    out += text_el(w - px, 14.5, 'UNIT 01–03', 10, t['dim'], 'mono', 'text-anchor="end" letter-spacing="0.12em"')
    return out + '</svg>\n'


def render_project_card(project, tier='desktop', theme='dark'):
    t = THEMES[theme]
    has_link = bool(project['url'])
    logo = project.get('logo')
    tag_color = t['coral'] if project['tag_accent'] else t['muted']
    if tier == 'mobile':
        w, h = 122, 106
        px = 10
        out = svg_open(w, h, project['alt'])
        out += chassis(t, w, h, rx=8)
        out += text_el(px, 18, project['unit'], 9.5, t['dim'], 'mono', 'letter-spacing="0.12em"')
        out += rule(1, 25, w - 1, 25, t['hairline'])
        lines = project['pad_lines']
        if logo:
            out += project_logo_svg(logo, px, 35, size=18, stroke=t['logo_stroke'])
            out += text_el(px + 23, 49, lines[0], 12.5, t['ink'], 'sans', 'letter-spacing="0.02em"')
            out += text_el(px, 71, project['pad_sub'], 9.5, t['muted'], 'mono')
        elif len(lines) == 1:
            out += text_el(px, 53, lines[0], 13.5, t['ink'], 'sans', 'letter-spacing="0.03em"')
            out += text_el(px, 71, project['pad_sub'], 9.5, t['muted'], 'mono')
        else:
            out += text_el(px, 47, lines[0], 12, t['ink'], 'sans', 'letter-spacing="0.02em"')
            out += text_el(px, 62, lines[1], 12, t['ink'], 'sans', 'letter-spacing="0.02em"')
            out += text_el(px, 77, project['pad_sub'], 9.5, t['muted'], 'mono')
        out += text_el(px, 95, project['tag'], 9, tag_color, 'mono', 'letter-spacing="0.1em"')
        if has_link:
            out += text_el(w - px, 95, '↗', 11, t['ink'], 'mono', 'text-anchor="end"')
        return out + '</svg>\n'

    w, h = (194, 94) if tier == 'compact' else (268, 96)
    px = 12 if tier == 'compact' else 14
    out = svg_open(w, h, project['alt'])
    out += chassis(t, w, h, rx=9)
    out += text_el(px, 18, project['unit'], 9.5, t['dim'], 'mono', 'letter-spacing="0.12em"')
    out += f'<rect x="{w - 28}" y="12.5" width="14" height="3" rx="1.5" fill="{t["border"]}"/>'
    out += rule(1, 26, w - 1, 26, t['hairline'])
    title_sz = 13.5 if tier == 'compact' else 15.5
    sub_sz = 10.2 if tier == 'compact' else 11
    if logo:
        logo_sz = 18 if tier == 'compact' else 20
        out += project_logo_svg(logo, px, 35.5 if tier == 'compact' else 35, size=logo_sz, stroke=t['logo_stroke'])
        title_x = px + logo_sz + 8
    else:
        title_x = px
    out += text_el(title_x, 51, project['title'], title_sz, t['ink'], 'sans', 'letter-spacing="0.04em"')
    out += text_el(px, 68, project['subtitle'], sub_sz, t['muted'], 'mono')
    out += text_el(px, 85, project['tag'], 9.5, tag_color, 'mono', 'letter-spacing="0.12em"')
    if has_link:
        out += text_el(w - px, 85, 'OPEN ↗', 9.5, t['ink'], 'mono', 'text-anchor="end" letter-spacing="0.1em"')
    else:
        out += text_el(w - px, 85, 'LOCAL', 9, t['subtle'], 'mono', 'text-anchor="end" letter-spacing="0.1em"')
    return out + '</svg>\n'


def render_language_bars(data, x, y, w, h, theme='dark'):
    t = THEMES[theme]
    parts = language_parts(data['languages'])
    total = sum(v for _, v in parts)
    out = [well(t, x, y, w, h, rx=7)]
    out.append(text_el(x + 12, y + 18, 'SOURCE // LANGUAGES', 9.5, t['dim'], 'mono', 'letter-spacing="0.12em"'))
    if w >= 300:
        out.append(text_el(x + w - 12, y + 18, 'EXCL. NOTEBOOKS', 8.5, t['subtle'], 'mono', 'text-anchor="end" letter-spacing="0.08em"'))
    out.append(rule(x + 1, y + 26, x + w - 1, y + 26, t['hairline_well']))
    if not total:
        out.append(text_el(x + 12, y + 54, 'NO LANGUAGE DATA', 10.5, t['muted'], 'mono'))
        return ''.join(out)
    colors = t['lang_colors']
    max_share = max(v / total for _, v in parts)
    full_scale = 0.50 if max_share <= 0.50 else 1.0
    label_w = 72 if w < 300 else 78
    pct_w = 32 if w < 300 else 36
    bar_x = x + 12 + label_w
    bar_w = w - 24 - label_w - pct_w
    seg_pitch = 6.2 if w < 300 else 7.0
    seg_count = max(10, int(bar_w // seg_pitch))
    seg_w = 3.8 if w < 300 else 4.4
    seg_h = 10.5
    row_gap = (h - 38) / max(len(parts), 1)
    for i, (name, value) in enumerate(parts):
        share = value / total
        ry = y + 36 + i * row_gap
        lit = min(seg_count, max(1, round((share / full_scale) * seg_count)))
        out.append(text_el(x + 12, ry + 9.5, name, 10 if w < 300 else 10.5, t['muted'], 'mono'))
        out.append(f'<g><title>{escape(name)}: {share:.1%} of source bytes</title>')
        for s in range(seg_count):
            sx = bar_x + s * seg_pitch
            fill = colors[i] if s < lit else t['led_off']
            out.append(f'<rect x="{sx:.1f}" y="{ry:.1f}" width="{seg_w:.1f}" height="{seg_h:.1f}" rx="1" fill="{fill}"/>')
        out.append('</g>')
        out.append(text_el(x + w - 12, ry + 9.5, f'{share:.0%}', 10 if w < 300 else 10.5, t['ink'], 'monob', 'text-anchor="end"'))
    return ''.join(out)


def render_kpi_card(t, x, y, w, h, val, unit, label, pitch=4.0, dot=3.2):
    """Bold Mono LED KPI tile with chunky signal-orange dot-matrix numerals."""
    out = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" '
        f'fill="{t["kpi_bg"]}" stroke="{t["kpi_border"]}" stroke-width="1.15"/>'
    )
    pad_x = 12 if w >= 150 else 10
    pad_y = 12 if h >= 70 else 10
    dots, end_x = dot_matrix_text(
        x + pad_x,
        y + pad_y,
        val,
        pitch=pitch,
        dot=dot,
        color=t['coral'],
        accent_all=True,
        accent_color=t['coral'],
    )
    out += dots
    if unit:
        unit_y = y + pad_y + 7 * pitch - 1.5
        out += text_el(
            end_x + 5,
            unit_y,
            unit,
            size=9.5 if pitch >= 3.5 else 8.5,
            color=t['muted'],
            cls='monob',
            extra='letter-spacing="0.06em"',
        )
    lbl_y = y + h - 11
    out += text_el(
        x + pad_x,
        lbl_y,
        label,
        size=9.5 if w >= 150 else 8.5,
        color=t['kpi_label'],
        cls='monob',
        extra='letter-spacing="0.09em"',
    )
    return out


def render_telemetry(data, tier='desktop', animated=True, theme='dark'):
    t = THEMES[theme]
    w = WIDTHS[tier]
    h = {'desktop': 282, 'compact': 272, 'mobile': 486}[tier]
    px = 14
    streak = longest_streak(data)
    stats = [
        (f'{data["contributions"]:,}', '/YR', 'CONTRIBUTIONS'),
        (str(streak), 'DAYS', 'LONGEST STREAK'),
        (str(data['public_pull_requests']), '', 'PUBLIC PRS'),
        (str(data['public_repositories']), '', 'ORIGINAL REPOS'),
    ]
    out = svg_open(w, h, 'GitHub Hardware Telemetry Deck')
    out += chassis(t, w, h)
    out += text_el(px + 2, 20, 'TELEMETRY', 10, t['dim'], 'mono', 'letter-spacing="0.14em"')
    out += text_el(w - px - 2, 20, f'SYNC {data["updated"]}', 9.5, t['dim'], 'mono', 'text-anchor="end" letter-spacing="0.08em"')
    out += rule(1, 30, w - 1, 30, t['hairline'])

    if tier == 'mobile':
        gap = 8
        card_w = (w - 2 * px - gap) / 2
        card_h = 64
        for i, (val, unit, lbl) in enumerate(stats):
            cx = px + (i % 2) * (card_w + gap)
            cy = 40 + (i // 2) * (card_h + gap)
            out += render_kpi_card(t, cx, cy, card_w, card_h, val, unit, lbl, pitch=3.3, dot=2.6)
        out += render_language_bars(data, px, 186, w - 2 * px, 136, theme=theme)
        by, bh = 332, 140
        out += well(t, px, by, w - 2 * px, bh, rx=7)
        out += text_el(px + 12, by + 18, 'MATRIX // BREAKOUT', 9.5, t['dim'], 'mono', 'letter-spacing="0.12em"')
        out += text_el(w - px - 12, by + 18, '32S LOOP', 8.5, t['subtle'], 'mono', 'text-anchor="end" letter-spacing="0.08em"')
        out += rule(px + 1, by + 26, w - px - 1, by + 26, t['hairline_well'])
        bw, b_inner_h = w - 2 * px - 22, bh - 36
        if animated:
            out += '<g class="motion">' + breakout(data, px + 11, by + 33, bw, b_inner_h, True, theme=theme) + '</g>'
            out += '<g class="still">' + breakout(data, px + 11, by + 33, bw, b_inner_h, False, theme=theme) + '</g>'
        else:
            out += breakout(data, px + 11, by + 33, bw, b_inner_h, False, theme=theme)
    else:
        gap = 8
        card_w = (w - 2 * px - 3 * gap) / 4
        card_h = 70 if tier == 'compact' else 78
        pitch = 3.0 if tier == 'compact' else 4.0
        dot = 2.4 if tier == 'compact' else 3.2
        for i, (val, unit, lbl) in enumerate(stats):
            cx = px + i * (card_w + gap)
            out += render_kpi_card(t, cx, 40, card_w, card_h, val, unit, lbl, pitch=pitch, dot=dot)

        bay_y = 40 + card_h + 12
        bay_h = h - bay_y - 14
        bay_gap = 10 if tier == 'compact' else 12
        bay_w = (w - 2 * px - bay_gap) // 2
        out += render_language_bars(data, px, bay_y, bay_w, bay_h, theme=theme)

        rx = px + bay_w + bay_gap
        out += well(t, rx, bay_y, bay_w, bay_h, rx=7)
        out += text_el(rx + 12, bay_y + 18, 'MATRIX // BREAKOUT', 9.5, t['dim'], 'mono', 'letter-spacing="0.12em"')
        if bay_w >= 300:
            out += text_el(rx + bay_w - 12, bay_y + 18, '32S LOOP', 8.5, t['subtle'], 'mono', 'text-anchor="end" letter-spacing="0.08em"')
        out += rule(rx + 1, bay_y + 26, rx + bay_w - 1, bay_y + 26, t['hairline_well'])
        bw = bay_w - 20
        bh = bay_h - 36
        if animated:
            out += '<g class="motion">' + breakout(data, rx + 10, bay_y + 33, bw, bh, True, theme=theme) + '</g>'
            out += '<g class="still">' + breakout(data, rx + 10, bay_y + 33, bw, bh, False, theme=theme) + '</g>'
        else:
            out += breakout(data, rx + 10, bay_y + 33, bw, bh, False, theme=theme)

    return out + '</svg>\n'


def render(data, mobile=False, animated=True, panel='activity', tier=None, theme='dark'):
    if tier is None:
        tier = 'mobile' if mobile else 'desktop'
    if panel == 'intro':
        return render_intro(tier=tier, theme=theme)
    if panel == 'projects-header':
        return render_projects_header(tier=tier, theme=theme)
    if panel.startswith('project-'):
        slug = panel.removeprefix('project-')
        project = next(p for p in PROJECTS if p['slug'] == slug)
        return render_project_card(project, tier=tier, theme=theme)
    if panel == 'activity':
        return render_telemetry(data, tier=tier, animated=animated, theme=theme)
    raise ValueError(f'Unknown panel: {panel}')


def picture_block(base, alt, width=None, inline=False):
    w_attr = f' width="{width}"' if width else ''
    sources = [
        f'<source media="(prefers-color-scheme: light) and (max-width: 640px)" srcset="./assets/{base}-light-mobile.svg">',
        f'<source media="(prefers-color-scheme: light) and (max-width: 1012px)" srcset="./assets/{base}-light-compact.svg">',
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/{base}-light.svg">',
        f'<source media="(max-width: 640px)" srcset="./assets/{base}-mobile.svg">',
        f'<source media="(max-width: 1012px)" srcset="./assets/{base}-compact.svg">',
        f'<img src="./assets/{base}.svg"{w_attr} alt="{escape(alt)}">',
    ]
    if inline:
        return '<picture>' + ''.join(sources) + '</picture>'
    return '<picture>\n  ' + '\n  '.join(sources) + '\n</picture>'


def readme(data):
    # Top inline row: Identity console + 3 tactile hardware contact keys on the same line (stacks cleanly on mobile)
    intro_pic = picture_block(
        'intro',
        'Walid El Khoukh — AI & Data Engineer. Turning complex data into useful tools.',
        inline=True,
    )
    contact_items = '\n'.join(
        f'  <a href="{c["url"]}">{picture_block("contact-" + c["slug"], c["alt"], inline=True)}</a>'
        for c in CONTACTS
    )
    hero_row = f'<p align="center">\n  {intro_pic}\n{contact_items}\n</p>'

    cards = []
    for p in PROJECTS:
        pic = picture_block(f'project-{p["slug"]}', p['alt'], width='32.2%', inline=True)
        cards.append(f'  <a href="{p["url"]}">{pic}</a>' if p['url'] else f'  {pic}')
    projects_block = '<p align="center">\n' + '\n'.join(cards) + '\n</p>'

    note_lines = []
    for p in PROJECTS:
        name = 'VidLoom' if p['slug'] == 'vidloom' else p['title'].title()
        if p['url']:
            line = f'- [{name}]({p["url"]}) — {p["notes"]}'
            if p['repo'] and p['repo'] != p['url']:
                line += f' · [source]({p["repo"]})'
        else:
            line = f'- {name} — {p["notes"]}'
        note_lines.append(line)
    project_notes = '\n'.join(note_lines)

    header_pic = picture_block('projects-header', 'Projects: Unit 01 to 03', width='100%')
    telemetry_pic = picture_block(
        'terminal',
        'GitHub telemetry: contributions, original public repositories, pull requests, longest contribution streak, source languages excluding notebooks and animated Breakout. Exact statistics and definitions below.',
        width='100%',
    )

    return f'''{hero_row}

{header_pic}

{projects_block}

{telemetry_pic}

<details>
<summary>Text version &amp; data notes</summary>

**Walid El Khoukh · AI & Data Engineer**

Turning complex data into useful tools.

{project_notes}

**Snapshot: {data['updated']} UTC.** {data['contributions']:,} contributions in GitHub's rolling-year calendar; {data['public_repositories']} public, owned, non-fork repositories; {data['public_pull_requests']} public pull requests authored, all time; **{longest_streak(data)} day longest contribution streak**.

The longest streak counts the longest consecutive run of days with GitHub contributions in the rolling-year calendar, including commits, pull requests and other qualifying activity; it does not count pushes specifically. It is recalculated from the available rolling-year calendar at each daily refresh.

Language proportions measure source bytes across public, owned, non-fork repositories, excluding Jupyter notebooks from both the LED meter and its percentages. They are not proficiency ratings. Breakout auto-plays over the calendar; cells disappear when hit and reset each loop. It is an animation, not an interactive game. Reduced-motion preferences show a static calendar.

[Portfolio](https://walidelkhoukh.com) · [LinkedIn](https://www.linkedin.com/in/walid-elkhoukh) · [Email](mailto:contact@walidelkhoukh.com)

</details>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    data = refresh() if args.refresh else json.loads((ROOT / 'data/profile.json').read_text())
    validate(data)
    assets = ROOT / 'assets'
    panels = (
        [('intro', 'intro'), ('projects-header', 'projects-header'), ('terminal', 'activity')]
        + [(f'project-{p["slug"]}', f'project-{p["slug"]}') for p in PROJECTS]
    )
    tier_suffix = {'desktop': '', 'compact': '-compact', 'mobile': '-mobile'}
    for theme in ('dark', 'light'):
        t_suffix = '' if theme == 'dark' else '-light'
        for tier, suffix in tier_suffix.items():
            for contact in CONTACTS:
                (assets / f'contact-{contact["slug"]}{t_suffix}{suffix}.svg').write_text(
                    render_contact(contact, tier=tier, theme=theme)
                )
            for filename_base, panel in panels:
                (assets / f'{filename_base}{t_suffix}{suffix}.svg').write_text(
                    render(data, tier=tier, panel=panel, theme=theme)
                )
    (ROOT / 'README.md').write_text(readme(data))


if __name__ == '__main__':
    main()
