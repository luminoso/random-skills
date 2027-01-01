"""Check the page and photograph all of it in slices: python3 check.py page.html out_dir. Needs Chrome or Chromium."""
import html, pathlib, re, shutil, subprocess, sys, tempfile

SLICE = 2400  # px, short enough to read in one look

PROBE = """<script>onload=()=>{const f=document.querySelector('iframe'),d=f.contentDocument,r=[];
if(d.documentElement.scrollWidth>375)r.push('scrolls sideways at 375 px: '+d.documentElement.scrollWidth);
d.querySelectorAll('svg').forEach(s=>{const w=s.viewBox.baseVal,boxes=[...s.querySelectorAll('rect')].map(b=>b.getBBox());
s.querySelectorAll('text').forEach(t=>{const a=t.getBBox(),x=a.x+a.width/2,y=a.y+a.height/2;
if(a.x<-1||a.x+a.width>w.width+1||a.y<-1||a.y+a.height>w.height+1)r.push('outside the drawing: '+t.textContent);
boxes.filter(q=>y>q.y&&y<q.y+q.height&&a.x<q.x+q.width&&a.x+a.width>q.x&&(a.x<q.x+4||a.x+a.width>q.x+q.width-4)).slice(0,1).forEach(()=>r.push('crosses a box edge: '+t.textContent))})});
const ids=[...d.querySelectorAll('[id]')].map(e=>e.id);ids.filter((v,i)=>ids.indexOf(v)!==i).forEach(v=>r.push('id used twice: '+v));
const p=[...d.querySelectorAll('.pick input')];p.forEach(b=>{if(!b.checked)b.click()});
if(!d.getElementById('sum').textContent.startsWith(p.length+' of '+p.length))r.push('tick boxes do not count');
const o=document.createElement('pre');o.id='result';o.dataset.h=d.documentElement.scrollHeight;o.textContent=r.join('\\n')||'ok';document.body.append(o)}</script>"""


def main(page, out):
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    chrome = next((p for n in names if (p := shutil.which(n))), None)
    if not chrome:
        sys.exit("No Chrome found. Open the page by hand at full width, at 375 px and in dark mode.")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        def run(url, *flags):
            return subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                                   *flags, url], capture_output=True, text=True, timeout=60).stdout
        # Chrome windows cannot be 375 px wide, an iframe can. Its negative margin picks the slice.
        def frame(width, height=900, top=0, extra=""):
            doc = pathlib.Path(tmp, "frame.html")
            doc.write_text(f'<!DOCTYPE html><meta charset="utf-8"><body style="margin:0;overflow:hidden"><iframe style="border:0;display:block;'
                           f'width:{width}px;height:{height}px;margin-top:-{top}px" srcdoc="{html.escape(page.read_text())}"></iframe>{extra}')
            return doc.as_uri()

        def probe(width):
            dom = run(frame(width, extra=PROBE.replace("375", str(width))), "--dump-dom", "--virtual-time-budget=3000")
            found = re.search(r'<pre id="result" data-h="(\d+)">(.*?)</pre>', dom, re.S)
            return (int(found[1]), html.unescape(found[2])) if found else sys.exit("the check did not run")

        phone, desktop = probe(375), probe(1280)
        shots = []
        for name, width, height, flags in (("desktop", 1280, desktop[0], ()), ("dark", 1280, desktop[0], ("--force-dark-mode",)), ("phone", 375, phone[0], ())):
            for n, top in enumerate(range(0, height, SLICE), 1):
                shots.append(out / f"{name}-{n}.png")
                run(frame(width, height, top), f"--window-size={max(width, 500)},{min(SLICE, height - top)}", f"--screenshot={shots[-1]}", *flags)
    result = "\n".join(dict.fromkeys((phone[1] + "\n" + desktop[1]).splitlines()))
    if result != "ok":
        result = "\n".join(x for x in result.splitlines() if x != "ok")
    print(result, *shots, sep="\n")
    sys.exit(result != "ok")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve())
