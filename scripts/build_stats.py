#!/usr/bin/env python3
"""生成个人主页用的静态素材：属性条 + 战绩面板（不需要任何第三方服务）。"""
import json, os, pathlib, subprocess, sys, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

# ---------------- 属性条 ----------------
BARS = [
    ('hp',  100, '#FF4D6D', '#B3342B'),
    ('mp',   72, '#A78BFA', '#6D28D9'),
    ('atk',  92, '#FF7A9C', '#C2185B'),
    ('def',  84, '#60A5FA', '#1D4ED8'),
    ('agi',  76, '#FBBF24', '#D97706'),
    ('luk',  33, '#34D399', '#047857'),
]

BAR_TMPL = '''<svg xmlns="http://www.w3.org/2000/svg" width="260" height="16" viewBox="0 0 260 16" role="img" aria-label="__LABEL__ __PCT__%">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="__C1__"/><stop offset="1" stop-color="__C2__"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="258" height="14" rx="7" fill="#8B7A96" opacity=".18"/>
  <rect x="1" y="1" width="__W__" height="14" rx="7" fill="url(#g)"/>
  <circle cx="__DOT__" cy="8" r="3" fill="#ffffff" opacity=".85"/>
</svg>
'''


def build_bars():
    for name, pct, c1, c2 in BARS:
        w = max(16, round(258 * pct / 100))
        svg = (BAR_TMPL.replace('__LABEL__', name.upper()).replace('__PCT__', str(pct))
               .replace('__C1__', c1).replace('__C2__', c2)
               .replace('__W__', str(w)).replace('__DOT__', str(1 + w - 8)))
        (ASSETS / f'bar-{name}.svg').write_text(svg, encoding='utf-8')


# ---------------- 战绩面板 ----------------
LANGS = {
    'Java': '#ED8B00', 'Kotlin': '#7F52FF', 'Python': '#3776AB', 'JavaScript': '#F1E05A',
    'TypeScript': '#3178C6', 'Shell': '#89E051', 'Smali': '#B07CFF', 'HTML': '#E34F26',
    'CSS': '#563D7C', 'Vue': '#41B883', 'C': '#555555', 'C++': '#F34B7D',
    'Batchfile': '#C1F12E', 'PowerShell': '#012456', 'Dockerfile': '#384D54', 'Other': '#9CA3AF', '其他': '#8A7A96',
}


def gh(path):
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:
        hosts = pathlib.Path.home() / '.config/gh/hosts.yml'
        if hosts.exists():
            import re
            m = re.search(r'oauth_token:\s*(\S+)', hosts.read_text())
            token = m.group(1) if m else ''
    if not token:
        raise SystemExit('no github token')
    req = urllib.request.Request('https://api.github.com' + path, headers={
        'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
        'User-Agent': 'profile-stats'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_stats():
    user = gh('/users/zxcv10336')
    repos = gh('/users/zxcv10336/repos?per_page=100&sort=pushed')
    stars = sum(r['stargazers_count'] for r in repos)
    forks = sum(r['forks_count'] for r in repos)
    langs = {}
    for r in repos[:10]:
        try:
            for k, v in gh(f"/repos/zxcv10336/{r['name']}/languages").items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    if not langs:
        for r in repos:
            if r.get('language'):
                langs[r['language']] = langs.get(r['language'], 0) + 1
    total = sum(langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda x: -x[1])
    top, rest = [], 0.0
    for name, v in ranked:
        pct = v / total
        if len(top) < 4 and pct >= 0.05:
            top.append((name, pct))
        else:
            rest += pct
    if rest > 0.005:
        top.append(('其他', rest))
    since = (datetime.now(timezone.utc) - timedelta(days=365)).strftime('%Y-%m-%d')
    try:
        commits = gh(f'/search/commits?q=author:zxcv10336+author-date:>{since}&per_page=1')['total_count']
    except Exception:
        commits = None
    return dict(repos=len(repos), stars=stars, forks=forks, followers=user['followers'],
                following=user['following'], commits=commits, langs=top,
                updated=datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8))).strftime('%Y.%m.%d'))


PANEL = '''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img" aria-label="战绩面板">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1A1220"/><stop offset="1" stop-color="#241430"/>
    </linearGradient>
    <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FF4D6D" stop-opacity="0"/><stop offset=".5" stop-color="#FF4D6D" stop-opacity=".65"/><stop offset="1" stop-color="#7C5CFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="num" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FF8FB1"/><stop offset="1" stop-color="#FFD166"/>
    </linearGradient>
    <clipPath id="rt"><rect width="900" height="300" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#rt)">
    <rect width="900" height="300" fill="url(#bg)"/>
    <circle cx="820" cy="20" r="220" fill="#FF4D6D" opacity=".12"/>
    <circle cx="60" cy="300" r="180" fill="#7C5CFF" opacity=".12"/>
    <rect x="0" y="0" width="900" height="3" fill="url(#line)"/>
    <g font-family="'PingFang SC','Noto Sans SC','Microsoft YaHei',sans-serif">
      <text x="40" y="52" font-size="15" letter-spacing="4" fill="#FF8FB1" font-weight="700">▍战绩 / BATTLE RECORD</text>
      <text x="860" y="52" text-anchor="end" font-size="13" fill="#8A7A96">SYNCED __UPDATED__</text>
__CARDS__
      <text x="40" y="200" font-size="13" letter-spacing="3" fill="#B9A6C4" font-weight="700">▍语言分布（按代码量）</text>
__BARS__
      __LEGEND__
      <text x="40" y="286" font-size="11" fill="#7E6E8A">数据每晚由 GitHub Actions 自动刷新 · 不依赖任何第三方卡片服务</text>
    </g>
  </g>
</svg>
'''


def build_panel(st):
    top_lang = st['langs'][0][0] if st['langs'] else '—'
    cards = [('公开仓库', st['repos'], '#FF8FB1')]
    if st['commits'] is not None:
        cards.append(('近一年提交', st['commits'], '#FFD166'))
    cards.append(('主力语言', top_lang, '#A78BFA'))
    if st['followers'] > 0:
        cards.append(('关注者', st['followers'], '#7DD3FC'))
    else:
        cards.append(('语言种类', len(st['langs']), '#7DD3FC'))
    cw, gap = 186, 16
    x0 = 40
    out = []
    y = 78
    for i, (label, value, color) in enumerate(cards):
        x = x0 + i * (cw + gap)
        vstr = str(value)
        vsize = 34 if len(vstr) <= 4 else 26
        out.append(f'''<g>
        <rect x="{x}" y="{y}" width="{cw}" height="104" rx="14" fill="#ffffff" opacity=".055"/>
        <rect x="{x}" y="{y}" width="{cw}" height="104" rx="14" fill="none" stroke="{color}" stroke-opacity=".28"/>
        <text x="{x+20}" y="{y+42}" font-size="{vsize}" font-weight="800" fill="{color}">{value}</text>
        <text x="{x+20}" y="{y+76}" font-size="13" fill="#C6B6D2">{label}</text>
        <circle cx="{x+cw-22}" cy="{y+22}" r="4" fill="{color}" opacity=".7"/>
      </g>''')

    colors = ['#FF8FB1', '#FFD166', '#A78BFA', '#7DD3FC', '#34D399', '#8A7A96']
    bx, by, bw, bh = 40, 210, 820, 18
    bars, legend = [], []
    cursor = bx
    lx = bx
    for i, (name, pct) in enumerate(st['langs']):
        w = max(4, bw * pct)
        c = LANGS.get(name, colors[i % len(colors)])
        bars.append(f'<rect x="{cursor:.1f}" y="{by}" width="{w-2:.1f}" height="{bh}" rx="5" fill="{c}" opacity=".92"/>')
        legend.append(f'<circle cx="{lx+5}" cy="246" r="5" fill="{c}"/>'
                      f'<text x="{lx+16}" y="250" font-size="12.5" fill="#C6B6D2">{name} {pct*100:.0f}%</text>')
        lx += 34 + len(name) * 9 + len(f'{pct*100:.0f}') * 8
        cursor += w

    svg = PANEL.replace('__UPDATED__', st['updated']).replace('__CARDS__', ''.join(out)) \
               .replace('__BARS__', ''.join(bars)).replace('__LEGEND__', ''.join(legend))
    (ASSETS / 'stats-panel-v2.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    build_bars()
    try:
        st = fetch_stats()
        build_panel(st)
        print('panel:', {k: v for k, v in st.items() if k != 'langs'}, st['langs'])
    except Exception as e:
        print('panel skipped:', e, file=sys.stderr)
    print('bars ok')
