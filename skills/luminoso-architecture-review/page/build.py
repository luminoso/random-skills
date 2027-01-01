"""Build the audit page: python3 build.py content.py out.html"""
import html, json, pathlib, re, sys

E = html.escape


def box(x, y, w, h, lines, cls="bx"):
    """cls: bx plain, bxn new or good, bxb bad, bxl repeated copy (dashed)."""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="{cls}"/>'
    top = y + h / 2 - (len(lines) - 1) * 8 + 4
    for i, t in enumerate(lines):
        out += f'<text x="{x + w / 2}" y="{top + i * 16:.0f}" text-anchor="middle" class="{"ts" if i else "tb"}">{E(t)}</text>'
    return out


def txt(x, y, t, cls="ts", anchor="start"):
    """cls: lane row title, tm label, ts small, tn highlighted."""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{E(t)}</text>'


def line(x1, y1, x2, y2, bad=False):
    cls, head = ("lnb", "b") if bad else ("ln", "a")
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}" marker-end="url(#{head})"/>'


def fig(fid, w, h, label, body, caption):
    """fid must be unique on the page. label says for a blind reader what the drawing shows."""
    body = re.sub(r"url\(#([ab])\)", rf"url(#{fid}-\1)", body)
    marks = "".join(
        f'<marker id="{fid}-{m}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" class="{c}"/></marker>' for m, c in (("a", "ah"), ("b", "ahb")))
    return (f'<figure><div class="scroll" tabindex="0" role="group" aria-label="Diagram, scrolls sideways on small screens">'
            f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}"><defs>{marks}</defs>{body}</svg></div>'
            f'<figcaption>{caption}</figcaption></figure>')


LIGHT = {"bg": "#F6F7F8", "panel": "#FFFFFF", "sunk": "#ECEFF1", "ink": "#17242B", "mute": "#4C5B63", "line": "#D5DBDF",
         "line2": "#9DABB3", "acc": "#1F7A8C", "acct": "#13606F", "accw": "#DDEFF2", "bad": "#A12A2A", "badw": "#FBE4E4",
         "on": "#FFFFFF", "font": "system-ui, sans-serif"}
DARK = {"bg": "#10191E", "panel": "#182429", "sunk": "#131E23", "ink": "#EDF1F3", "mute": "#A7B5BC", "line": "#2C3D45",
        "line2": "#56707B", "acc": "#5CB8C9", "acct": "#82CFDC", "accw": "#17373F", "bad": "#FF9A9A", "badw": "#43232A",
        "on": "#10191E"}

CSS = """
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 var(--font)}
main{max-width:1120px;margin:0 auto;padding:48px 24px 120px}
h1,h2,h3,h4{text-wrap:balance;margin:0}
h1{font-size:clamp(1.9rem,4.4vw,2.8rem);line-height:1.1;max-width:24ch}
h2{font-size:clamp(1.4rem,3vw,1.9rem);line-height:1.15;margin:60px 0 12px}
h3{font-size:1.25rem;line-height:1.25}
h4{font-size:.95rem;margin-bottom:6px}
p{margin:0 0 12px;max-width:72ch}
.lede{font-size:1.15rem;margin-top:18px}
.stamp{color:var(--mute);font-size:.9rem}
a{color:var(--acct);text-underline-offset:3px}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
::selection{background:var(--accw);color:var(--ink)}
code{font:.86em ui-monospace,Menlo,Consolas,monospace;background:var(--sunk);padding:1px 5px;border-radius:5px;overflow-wrap:anywhere}
ul{margin:0;padding-left:20px}
li{margin-bottom:7px;max-width:80ch}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:12px;margin:28px 0 0;padding:0;list-style:none}
.facts li{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;color:var(--mute);font-size:.92rem;margin:0}
.facts b{display:block;font-size:1.8rem;line-height:1.15;color:var(--ink)}
article{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:24px;margin-top:20px;scroll-margin-top:20px}
article header{display:grid;grid-template-columns:44px 1fr;align-items:center;margin-bottom:12px}
.pick{display:grid;place-items:center;width:44px;height:44px;margin-left:-12px;cursor:pointer}
.pick input{width:22px;height:22px;accent-color:var(--acc)}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.tags{grid-column:2;display:flex;flex-wrap:wrap;gap:4px 14px;margin:4px 0 0;color:var(--mute);font-size:.88rem;align-items:center}
.tag{border:1px solid var(--line2);border-radius:99px;padding:1px 10px;color:var(--ink)}
.hot{background:var(--accw);border-color:var(--acc)}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:8px 32px;margin-top:18px}
figure{margin:16px 0 0}
.scroll{overflow-x:auto;background:var(--sunk);border-radius:10px;padding:16px}
svg{display:block;width:100%;min-width:760px;height:auto;color:var(--ink)}
figcaption{color:var(--mute);font-size:.9rem;margin-top:8px;max-width:78ch}
.bx,.bxl{fill:var(--panel);stroke:var(--line2);stroke-width:1.3}
.bxl{stroke:var(--acc);stroke-dasharray:5 4}
.bxn{fill:var(--accw);stroke:var(--acc);stroke-width:1.7}
.bxb{fill:var(--badw);stroke:var(--bad);stroke-width:1.4}
.ln{stroke:currentColor;stroke-width:1.4}
.lnb{stroke:var(--bad);stroke-width:2}
.ah{fill:currentColor}
.ahb{fill:var(--bad)}
svg text{fill:currentColor;font-family:var(--font)}
svg .lane{font-size:15px;font-weight:700}
svg .tb{font-size:12.5px;font-weight:700}
svg .ts{font-size:11.5px;fill:var(--mute)}
svg .tm{font-size:12px;font-weight:600}
svg .tn{font-size:12px;font-weight:700;fill:var(--acct)}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-bottom:1px solid var(--line)}
th{color:var(--mute)}
td:first-child{width:30%;font-weight:600}
td:last-child{width:10%}
.bar{position:sticky;bottom:12px;margin-top:28px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:space-between;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:12px 18px}
.bar p{margin:0}
button{min-height:44px;border:0;border-radius:99px;padding:0 20px;background:var(--acc);color:var(--on);font:700 1rem var(--font);cursor:pointer}
@media(max-width:600px){main{padding:32px 16px 96px}article{padding:18px 16px}thead{display:none}tr{display:block;padding:10px 0;border-bottom:1px solid var(--line)}td{display:block;border:0;padding:2px 0}td:first-child,td:last-child{width:auto}}
"""

JS = """
const boxes=[...document.querySelectorAll('.pick input')],sum=document.getElementById('sum'),btn=document.getElementById('copy');
const on=()=>boxes.filter(b=>b.checked);
const draw=()=>{const p=on();sum.textContent=p.length?p.length+' of '+boxes.length+' selected: '+p.map(b=>b.dataset.n).join(', '):'Nothing selected'};
try{const s=JSON.parse(localStorage.getItem(KEY));if(Array.isArray(s))boxes.forEach(b=>b.checked=s.includes(b.dataset.n))}catch(e){}
boxes.forEach(b=>b.addEventListener('change',()=>{draw();try{localStorage.setItem(KEY,JSON.stringify(on().map(b=>b.dataset.n)))}catch(e){}}));
btn.addEventListener('click',async()=>{const t=TITLE+' selection:\\n'+on().map(b=>b.dataset.n+'. '+b.dataset.t).join('\\n');try{await navigator.clipboard.writeText(t);btn.textContent='Copied'}catch(e){btn.textContent='Copy failed'}setTimeout(()=>btn.textContent='Copy selection',1600)});
draw();
"""


def tokens(t):
    return "".join(f"--{k}:{v};" for k, v in t.items())


def bullets(rows):
    return "<ul>" + "".join(f"<li>{r}</li>" for r in rows) + "</ul>"


def card(i):
    n, title = i["n"], E(i["title"])
    return f'''<article id="item-{n}"><header><label class="pick"><input type="checkbox" data-n="{n}" data-t="{title}"><span class="vh">Include item {n}</span></label><h3>{n}. {title}</h3>
<p class="tags"><span class="tag{" hot" if i["rank"] == "Do first" else ""}">{i["rank"]}</span><span>Size {i["size"]}</span><span>Gain: {i["gain"]}</span></p></header>
<p>{i["why"]}</p>{i.get("figure", "")}<div class="two"><div><h4>Change</h4>{bullets(i["change"])}</div><div><h4>Proof and limits</h4><p>{i["proof"]}</p></div></div></article>'''


def page(c):
    override = c.get("TOKENS", {})
    light, dark = {**LIGHT, **override.get("light", {})}, {**DARK, **override.get("dark", {})}
    numbers = [i["n"] for i in c["ITEMS"]]
    assert len(set(numbers)) == len(numbers), "two items share a number"
    questions = ""
    if c["QUESTIONS"]:
        rows = ""
        for q, a, refs in c["QUESTIONS"]:
            assert set(refs) <= set(numbers), f"unknown item in {refs}: {q}"
            rows += f'<tr><td>{q}</td><td>{a}</td><td>{", ".join(f"""<a href="#item-{r}">{r}</a>""" for r in refs)}</td></tr>'
        questions = f"<h2>Your questions</h2><table><thead><tr><th>Question</th><th>Answer</th><th>Items</th></tr></thead><tbody>{rows}</tbody></table>"
    sections = "".join(f"<h2>{t}</h2>{bullets(c[k])}" for t, k in (
        ("Order of work", "ORDER"), ("Already good", "GOOD"), ("Checked and rejected", "REJECTED"), ("Not checked", "NOT_CHECKED")) if c[k])
    title = json.dumps(c["TITLE"]).replace("<", "\\u003c")
    out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(c["TITLE"])}</title>
<style>:root{{color-scheme:light;{tokens(light)}}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{color-scheme:dark;{tokens(dark)}}}}}
:root[data-theme="dark"]{{color-scheme:dark;{tokens(dark)}}}{CSS}</style></head><body><main>
<h1>{c["HEADLINE"]}</h1><p class="lede">{c["LEDE"]}</p><p class="stamp">{c["STAMP"]}</p>
{c.get("OVERVIEW", "")}<ul class="facts">{"".join(f"<li><b>{b}</b>{t}</li>" for b, t in c["FACTS"])}</ul>
{questions}<h2>The changes</h2>
<p>Tick the ones you want, then copy the list into the chat. Size S is a contained edit, M changes a path that matters, L spans several parts. "Your choice" items have a price, given in the text.</p>
{"".join(card(i) for i in c["ITEMS"])}
<div class="bar"><p id="sum" aria-live="polite">Nothing selected</p><button type="button" id="copy">Copy selection</button></div>
{sections}</main><script>{{const TITLE={title},KEY='audit:'+TITLE;{JS}}}</script></body></html>'''
    found = sorted({ch for ch in "\u2014\u2013\u2018\u2019\u201c\u201d\u2026" if ch in out})
    assert not found, f"replace these characters: {found}"
    return out


if __name__ == "__main__":
    source, target = map(pathlib.Path, sys.argv[1:3])
    content = {"box": box, "txt": txt, "line": line, "fig": fig}
    exec(compile(source.read_text(), str(source), "exec"), content)
    target.write_text(page(content))
    print(target.resolve())
