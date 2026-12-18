"""Gera os SVGs animados do README de perfil (estilo terminal, tudo feito de quadradinhos).

Uso: bash generator/fetch.sh && python generator/gen.py   (a Action diária faz o mesmo)
"""
import base64, hashlib, io, json, os, random, urllib.request
from datetime import date
from PIL import Image

USER = "felipedini"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
W = 860
RED = ["#2a0a0c", "#5c0f14", "#8f141b", "#c41a22", "#ff2b36"]
BG = "#0d0d0f"
FONT = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")


def http(url, data=None, raw=False):
    h = {"User-Agent": "profile-gen"}
    if TOKEN:
        h["Authorization"] = f"bearer {TOKEN}"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
    return b if raw else json.loads(b)


def gql(q):
    return http("https://api.github.com/graphql", json.dumps({"query": q}).encode())["data"]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(h, body, extra_css=""):
    css = f"""
    text{{font-family:{FONT};fill:#e6e6e6}}
    .dim{{fill:#7a7a80}} .red{{fill:#ff2b36}} .b{{font-weight:700}}
    .in{{opacity:0;animation:in .5s ease-out forwards}}
    .sq{{opacity:0;animation:pop .35s ease-out forwards}}
    .type{{opacity:0;animation:in .01s linear forwards}}
    .blink{{animation:blink 1s steps(1) infinite}}
    @keyframes in{{to{{opacity:1}}}}
    @keyframes pop{{0%{{opacity:0;transform:scale(.2)}}100%{{opacity:1;transform:scale(1)}}}}
    @keyframes blink{{50%{{opacity:0}}}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
    {extra_css}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
            f'<style>{css}</style><rect width="100%" height="100%" rx="10" fill="{BG}"/>{body}</svg>')


def header(x, y, label, cmd, delay=0):
    return (f'<g class="in" style="animation-delay:{delay}s">'
            f'<rect x="{x}" y="{y-10}" width="10" height="10" fill="#ff2b36"/>'
            f'<text x="{x+18}" y="{y}" font-size="15" class="b">{label}</text>'
            f'<text x="{x+18+len(label)*9.5+10}" y="{y}" font-size="12" class="dim">{esc(cmd)}</text></g>')


def sq(x, y, s, color, delay, rx=1.5):
    o = f"{x + s/2}px {y + s/2}px"
    return (f'<rect class="sq" x="{x}" y="{y}" width="{s}" height="{s}" rx="{rx}" fill="{color}" '
            f'style="animation-delay:{delay:.2f}s;transform-origin:{o}"/>')


# ---------- fonte de pontos 5x7 para o nome em LED ----------
GLYPHS = {
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    " ": ["000"] * 7,
}


def hero(avatar_png):
    body, rnd = [], random.Random(7)
    # retrato pixelado
    img = Image.open(io.BytesIO(avatar_png)).convert("L").resize((34, 34), Image.LANCZOS)
    cell, ox, oy = 7, 34, 34
    for j in range(34):
        for i in range(34):
            v = img.getpixel((i, j))
            lvl = min(4, v * 5 // 256)
            if lvl == 0:
                continue
            d = 0.15 + (i + j) * 0.018 + rnd.random() * 0.25
            body.append(sq(ox + i * cell, oy + j * cell, cell - 1, RED[lvl], d, 1))
    # scanline varrendo o retrato
    body.append(f'<rect x="{ox}" y="{oy}" width="{34*cell}" height="3" fill="#ff2b36" opacity=".35" class="scan"/>')
    # nome em LED
    x0, y0, dot = 300, 60, 6
    x = x0
    k = 0
    for ch in "FELIPE DINI":
        g = GLYPHS[ch]
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == "1":
                    body.append(sq(x + c * (dot + 2), y0 + r * (dot + 2), dot, "#ff2b36", 1.2 + k * 0.08 + c * 0.02, 1))
        x += (len(g[0]) + 1) * (dot + 2)
        k += 1
    t = 2.4
    body.append(f'<text x="{x0}" y="150" font-size="15" class="in" style="animation-delay:{t}s">'
                f'Dev Python &amp; Full‑Stack · criador do <tspan class="red b">ScriptNova</tspan></text>')
    body.append(f'<text x="{x0}" y="174" font-size="13" class="dim in" style="animation-delay:{t+.3}s">'
                'Transformo tarefas repetitivas em software que roda sozinho.</text>')
    body.append(f'<g class="in" style="animation-delay:{t+.6}s"><rect x="{x0}" y="194" width="8" height="8" fill="#ff2b36"/>'
                f'<text x="{x0+16}" y="202" font-size="12" class="dim">São Paulo, Brasil · RPA · IA · Automação</text></g>')
    body.append(f'<text x="{x0}" y="250" font-size="13" class="in" style="animation-delay:{t+.9}s">'
                f'<tspan class="red">felipe@dini</tspan><tspan class="dim">:~$</tspan> whoami</text>')
    body.append(f'<rect x="{x0+170}" y="239" width="8" height="14" fill="#ff2b36" class="in blink" style="animation-delay:{t+.9}s"/>')
    css = (".scan{animation:scan 3.5s linear 1.5s infinite;opacity:0}"
           f"@keyframes scan{{0%{{transform:translateY(0);opacity:.35}}100%{{transform:translateY({34*cell}px);opacity:0}}}}")
    return svg(306, "".join(body), css)


def about(lines):
    body = [header(30, 40, "about", "git log --graph --oneline")]
    for n, (msg, head) in enumerate(lines):
        y = 80 + n * 30
        d = 0.4 + n * 0.35
        h = hashlib.sha1(msg.encode()).hexdigest()[:7]
        if n < len(lines) - 1:
            body.append(f'<rect x="38" y="{y}" width="2" height="30" fill="#5c0f14" class="in" style="animation-delay:{d}s"/>')
        body.append(sq(33, y - 7, 12, "#ff2b36" if n else BG, d, 2))
        if n == 0:
            body.append(f'<rect x="33" y="{y-7}" width="12" height="12" rx="2" fill="none" stroke="#ff2b36" stroke-width="2"/>')
        tag = '<tspan class="red b">(HEAD → main) </tspan>' if head else ""
        body.append(f'<text x="60" y="{y+4}" font-size="13" class="in" style="animation-delay:{d+.1}s">'
                    f'<tspan class="dim">{h}</tspan>  {tag}{esc(msg)}</text>')
    return svg(80 + len(lines) * 30, "".join(body))


def stack(icons):
    body = [header(30, 40, "stack", f"ls ~/stack | wc -l → {len(icons)}")]
    per_row, size, gap = 8, 52, 100
    for n, (slug, label) in enumerate(icons):
        try:
            data = http(f"https://skillicons.dev/icons?i={slug}", raw=True)
            uri = "data:image/svg+xml;base64," + base64.b64encode(data).decode()
        except Exception:
            uri = ""
        col, row = n % per_row, n // per_row
        x, y = 40 + col * gap, 64 + row * 92
        d = 0.3 + n * 0.12
        body.append(f'<g class="in" style="animation-delay:{d:.2f}s">'
                    f'<image href="{uri}" x="{x}" y="{y}" width="{size}" height="{size}"/>'
                    f'<text x="{x+size/2}" y="{y+size+18}" font-size="11" text-anchor="middle" class="dim">{label}</text></g>')
    rows = (len(icons) + per_row - 1) // per_row
    return svg(70 + rows * 92, "".join(body))


def stats(nums, langs):
    body = [header(30, 40, "stats", "gh api /users/" + USER)]
    top = max(v for _, v in nums) or 1
    base, s = 250, 9
    for n, (label, v) in enumerate(nums):
        x = 46 + n * 74
        h = max(1, round(v / top * 18))
        for k in range(h):
            col = RED[4] if k == h - 1 else RED[3 - (k % 2)]
            body.append(f'<rect class="grow" x="{x}" y="{base - (k+1)*(s+1)}" width="44" height="{s}" fill="{col}" '
                        f'style="animation-delay:{0.3 + n*0.15 + k*0.04:.2f}s"/>')
        body.append(f'<text x="{x+22}" y="{base - h*(s+1) - 10}" font-size="15" text-anchor="middle" class="b in" '
                    f'style="animation-delay:{0.4 + n*0.15 + h*0.04:.2f}s">{v:,}</text>'.replace(",", "."))
        body.append(f'<text x="{x+22}" y="{base+20}" font-size="11" text-anchor="middle" class="dim">{label}</text>')
    # grade de linguagens 10x10
    body.append(header(470, 40, "languages", "", 0.2))
    total = sum(v for _, v in langs) or 1
    shades = ["#ff2b36", "#e8e8e8", "#c41a22", "#8f141b", "#ff8a8f", "#5c0f14", "#b0b0b8", "#3a3a40"]
    cells, idx = [], 0
    for li, (name, v) in enumerate(langs):
        c = max(1, round(v / total * 100)) if li < len(langs) - 1 else max(1, 100 - len(cells))
        cells += [shades[li % len(shades)]] * max(0, c)
    cells = (cells + [shades[-1]] * 100)[:100]
    cells[-1] = shades[(len(langs) - 1) % len(shades)]  # a última linguagem sempre aparece
    for k, col in enumerate(cells):
        r, c = divmod(k, 10)
        body.append(sq(480 + c * 20, 64 + r * 20, 17, col, 0.5 + k * 0.012, 2))
    for li, (name, v) in enumerate(langs):
        y = 76 + li * 22
        body.append(f'<g class="in" style="animation-delay:{1.2 + li*0.1:.2f}s"><rect x="700" y="{y-9}" width="10" height="10" fill="{shades[li % len(shades)]}"/>'
                    f'<text x="718" y="{y}" font-size="12">{name}</text>'
                    f'<text x="830" y="{y}" font-size="12" text-anchor="end" class="dim">{v/total*100:.1f}%</text></g>')
    css = ".grow{opacity:0;animation:in .15s linear forwards}"
    return svg(280, "".join(body), css)


def streak(days):
    body = [header(30, 40, "streak", "git log --since=1.year | heatmap")]
    days = days[-53 * 7:]
    first_wd = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7  # domingo = 0
    mx = max((d["contributionCount"] for d in days), default=0) or 1
    for n, d in enumerate(days):
        k = n + first_wd
        col, row = divmod(k, 7)
        c = d["contributionCount"]
        lvl = 0 if c == 0 else min(4, 1 + c * 4 // (mx + 1))
        color = "#18181b" if lvl == 0 else RED[lvl]
        body.append(sq(30 + col * 14.6, 62 + row * 14.6, 12, color, 0.2 + col * 0.03 + row * 0.01, 2))
    # sequências
    cur = 0
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days  # hoje ainda pode chegar
    for d in reversed(tail):
        if not d["contributionCount"]:
            break
        cur += 1
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    total = sum(d["contributionCount"] for d in days)
    info = [("contribuições no ano", total), ("sequência atual", f"{cur} dia" + ("" if cur == 1 else "s")), ("maior sequência", f"{best} dia" + ("" if best == 1 else "s"))]
    for n, (lab, val) in enumerate(info):
        x = 30 + n * 280
        body.append(f'<g class="in" style="animation-delay:{2 + n*0.2:.1f}s"><text x="{x}" y="196" font-size="22" class="b red">{val}</text>'
                    f'<text x="{x}" y="216" font-size="11" class="dim">{lab}</text></g>')
    return svg(236, "".join(body))


def card(name, desc, tags, lang_color="#ff2b36"):
    w, h = 420, 150
    body = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="8" fill="none" stroke="#2a2a30"/>',
            f'<rect x="20" y="24" width="12" height="12" rx="2" fill="none" stroke="#7a7a80" stroke-width="1.5"/>',
            f'<text x="42" y="35" font-size="15" class="b red">{esc(name)}</text>',
            f'<text x="{w-20}" y="35" font-size="10" text-anchor="end" class="dim">Public</text>']
    words, line, ly = desc.split(), "", 64
    lines = []
    for wd in words:
        if len(line) + len(wd) > 50:
            lines.append(line)
            line = ""
        line += wd + " "
    lines.append(line)
    for n, l in enumerate(lines[:3]):
        body.append(f'<text x="20" y="{ly + n*18}" font-size="12" class="type" style="animation-delay:{0.3+n*0.25:.2f}s">{esc(l.strip())}</text>')
    tx = 20
    for n, t in enumerate(tags):
        body.append(f'<g class="in" style="animation-delay:{1+n*0.15:.2f}s">'
                    + (f'<circle cx="{tx+5}" cy="{h-24}" r="5" fill="{lang_color}"/>' if n == 0 else "")
                    + f'<text x="{tx + (16 if n == 0 else 0)}" y="{h-20}" font-size="11" class="{"" if n == 0 else "dim"}">{esc(t)}</text></g>')
        tx += len(t) * 7.5 + (40 if n == 0 else 24)
    # moldura dos cantos que se desenha
    for n in range(14):
        body.append(sq(w - 22 - n * 8, 8, 5, RED[2 + n % 3], 0.1 + n * 0.05, 1))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
    return svg(h, "".join(body)).replace(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">', s, 1)


def push():
    body = [f'<text x="30" y="34" font-size="15" class="b"><tspan class="red">$</tspan> git push origin main</text>',
            '<text x="30" y="58" font-size="12" class="dim in" style="animation-delay:.3s">Writing objects: 100% (2.026/2.026), done. Everything up-to-date ✓</text>']
    n = 66
    for k in range(n):
        body.append(f'<rect class="fill" x="{30 + k*12}" y="74" width="9" height="12" fill="{RED[3] if k % 2 else RED[4]}" '
                    f'style="animation-delay:{0.5 + k*0.035:.3f}s"/>')
    css = ".fill{opacity:.08;animation:on .1s linear forwards}@keyframes on{to{opacity:1}}"
    return svg(104, "".join(body), css)


def main():
    os.makedirs(OUT, exist_ok=True)
    here = os.path.dirname(__file__)
    u = json.load(open(os.path.join(here, "data", "user.json"), encoding="utf-8"))["data"]["user"]
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]

    # commits contados direto dos repositórios (públicos + privados), só os seus
    per_day, seen = {}, set()
    for line in open(os.path.join(here, "data", "commits.jsonl"), encoding="utf-8"):
        c = json.loads(line)
        if c.get("s") in seen:
            continue
        seen.add(c.get("s"))
        if c["l"] in (USER, ""):  # "" = commit seu feito com outro e-mail (não vinculado)
            per_day[c["d"][:10]] = per_day.get(c["d"][:10], 0) + 1
    commits = sum(per_day.get(d["date"], 0) for d in days)
    for d in days:
        d["contributionCount"] = max(d["contributionCount"], per_day.get(d["date"], 0))

    # tamanho do código seu por linguagem (pastas de bibliotecas e builds ficam de fora)
    skip = ("TeX", "Batchfile", "C", "C++", "Cython", "PowerShell", "Shell", "Jupyter Notebook")
    ext = {".py": "Python", ".rs": "Rust", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
           ".ts": "TypeScript", ".tsx": "TypeScript", ".html": "HTML", ".css": "CSS", ".scss": "SCSS",
           ".go": "Go", ".java": "Java", ".kt": "Kotlin", ".cs": "C#", ".qml": "QML", ".vue": "Vue",
           ".svelte": "Svelte", ".dart": "Dart", ".rb": "Ruby", ".php": "PHP", ".sql": "SQL"}
    def is_vendor(path, size):
        """Código de terceiros, builds e pastas ocultas não contam como seu."""
        parts = path.split("/")
        for d in parts[:-1]:
            dl = d.lower()
            if (d.startswith(".") or dl.startswith(("venv", "env", "virtualenv")) or dl in (
                    "node_modules", "site-packages", "lib", "target", "dist", "build", "vendor", "out",
                    "release", "__pycache__", "third_party", "external", "wa-js")):
                return True
        name = parts[-1].lower()
        return ".min." in name or (name.endswith((".js", ".css")) and (size or 0) > 200_000)

    per_repo = {}
    for r in u["repositories"]["nodes"]:
        per_repo[r["name"]] = {e["node"]["name"]: e["size"] for e in r["languages"]["edges"]}
    from_tree = {}
    trees = os.path.join(here, "data", "trees.jsonl")
    for line in (open(trees, encoding="utf-8") if os.path.exists(trees) else []):
        t = json.loads(line)
        found = {}
        for path, size in t["files"]:
            if is_vendor(path, size):
                continue
            n = ext.get(os.path.splitext(path)[1].lower())
            if n:
                found[n] = found.get(n, 0) + (size or 0)
        repo = from_tree.setdefault(t["r"], {})
        for n, v in found.items():  # cada linguagem: maior tamanho entre as branches (ex.: Rust só na branch Rust)
            repo[n] = max(repo.get(n, 0), v)
    per_repo.update(from_tree)  # quando temos os arquivos, eles valem mais que a contagem do GitHub (que inclui libs)
    lang = {}
    for sizes in per_repo.values():
        for n, v in sizes.items():
            if n not in skip and v:
                lang[n] = lang.get(n, 0) + v
    langs = sorted(lang.items(), key=lambda x: -x[1])[:8]
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    contribs = sum(d["contributionCount"] for d in days)

    files = {
        "hero.svg": hero(http(u["avatarUrl"], raw=True)),
        "about.svg": about([
            ("lançando o ScriptNova: RPA p/ Windows que grava, gera Python e agenda", True),
            ("automação web com Playwright + leitura e escrita de Excel", False),
            ("fluxos de WhatsApp com Kanban, respostas salvas e perfis de IA", False),
            ("site do ScriptNova com scroll animado e 3D, deploy na Vercel", False),
            ("análise de dados: regressão linear e expoente de Hurst", False),
            ("init: dev Python, Big Data e cálculo numérico, São Paulo", False),
        ]),
        "stack.svg": stack([("python", "Python"), ("js", "JavaScript"), ("html", "HTML"), ("css", "CSS"),
                            ("ts", "TypeScript"), ("rust", "Rust"), ("nodejs", "Node.js"), ("git", "Git"), ("github", "GitHub"), ("vercel", "Vercel"),
                            ("vscode", "VS Code"), ("windows", "Windows"), ("latex", "LaTeX")]),
        "stats.svg": stats([("commits", commits), ("contribs", contribs),
                            ("PRs", u["pullRequests"]["totalCount"]), ("issues", u["issues"]["totalCount"]),
                            ("stars", stars), ("repos", u["repositories"]["totalCount"])], langs),
        "streak.svg": streak(days),
        "push.svg": push(),
        "card-scriptnova.svg": card("ScriptNova", "App de RPA para Windows: grave uma tarefa uma vez, veja os passos e o código Python gerado, rode ou agende localmente.", ["Python", "Playwright", "IA"]),
        "card-portfolio.svg": card("Felipe-Dini---Portfolio", "Meu portfólio: site com animações, performance e deploy na Vercel.", ["JavaScript", "HTML", "CSS"], "#e8e8e8"),
        "card-whats.svg": card("whats", "Automação de WhatsApp em Python: fluxos, respostas salvas e perfis de IA.", ["Python", "Automação"]),
        "card-hurst.svg": card("HURST", "Análise de séries temporais com o expoente de Hurst em Python.", ["Python", "Dados"]),
    }
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(content)
    # troca o ?v= das imagens no README para furar o cache do GitHub
    import re, time
    readme = os.path.join(here, "..", "README.md")
    txt = open(readme, encoding="utf-8").read()
    ver = time.strftime("%Y%m%d%H%M")
    txt = re.sub(r'(src="assets/[\w-]+\.svg)(\?v=\d+)?"', lambda m: f'{m.group(1)}?v={ver}"', txt)
    open(readme, "w", encoding="utf-8", newline="\n").write(txt)
    print("ok", {k: len(v) // 1024 for k, v in files.items()}, "KB")


if __name__ == "__main__":
    main()
