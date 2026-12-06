"""K842 (Serhat 6 Ara 19:11, "bu işi bir türlü düzeltemedik"): GP sayılarının tutarlılığı, gerçek veriyle kurulmuş sitede (site/out).
İki haftalık eşleşmede her takım için: 1st wk + 2nd wk = Total = eşleşme kartı (GP ve "+N out"), Projected açık / kapalı.
Kullanım: python3 site/build.py && python3 tools/gp_tutarlilik.py   (ekran testi örnek veriyle koşar, yarı sekmeli hafta yok; bu araç gerçek veriyle)"""
import os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from playwright.sync_api import sync_playwright
import re, json
teams=list(json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/league/2026-27/sources/manual/weeks/W7.json'))['lineups'])
def tot(pg):
    rows=pg.evaluate("()=>[...document.querySelectorAll('tr.tot')].filter(r=>r.offsetParent).map(r=>r.innerText.replace(/\\s+/g,' '))")
    m=re.search(r'([\d.]+) ?/ ?(\d+)', rows[0]) if rows else None
    o=re.search(r'\+(\d+) out', rows[0]) if rows else None
    return (m.group(2) if m else '?'), (o.group(1) if o else '0')
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; bad=[]
    for t in teams:
        pg=b.new_page(viewport={'width':412,'height':915}); pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        pg.goto('file://' + os.path.abspath('site/out/index.html') + '')
        pg.evaluate("(t)=>{localStorage.clear();localStorage.setItem('v2','1');localStorage.setItem('me',t);localStorage.setItem('tab','mu')}", t)
        pg.reload(); pg.wait_for_timeout(1200)
        card=pg.evaluate("()=>[...document.querySelectorAll('.mu-gp')].filter(e=>e.offsetParent).slice(0,1).map(e=>e.textContent).join('')")
        pg.evaluate("() => { const b = document.querySelector('#out .mi.open [data-mus]'); if (b) b.click(); }"); pg.wait_for_timeout(700)
        out={}
        for pj in ['off','on']:
            for tab in ['1st','2nd','Total']:
                pg.evaluate("(t)=>{const x=[...document.querySelectorAll('button')].find(e=>e.offsetParent&&e.textContent.trim().startsWith(t)); if(x) x.click();}", tab); pg.wait_for_timeout(400)
                out[pj+tab],out['o'+pj+tab]=tot(pg)
            pg.evaluate("()=>{const x=[...document.querySelectorAll('.pjsw')].find(e=>e.offsetParent); if(x) x.click();}"); pg.wait_for_timeout(500)
        ok=lambda k: out[k+'1st'].isdigit() and int(out[k+'1st'])+int(out[k+'2nd'])==int(out[k+'Total'])
        print(f"out {out['ooff1st']}+{out['ooff2nd']}={out['ooffTotal']} | ", end=''); print(f"{t[:14]:14} card {card:14} off {out['off1st']}+{out['off2nd']}={out['offTotal']} {'OK' if ok('off') else 'XX'} | on {out['on1st']}+{out['on2nd']}={out['onTotal']} {'OK' if ok('on') else 'XX'}")
        cn=re.match(r'\s*[\d.]+\s*/\s*(\d+)', card or '')
        if not (ok('off') and ok('on')) or (cn and cn.group(1) != out['offTotal']) or int(out['ooff1st'])+int(out['ooff2nd']) != int(out['ooffTotal']): bad.append(t)
        pg.close()
    print('errors', errs[:3]); b.close()
print('TUTARSIZ: ' + ', '.join(bad) if bad else 'hepsi tutarlı'); sys.exit(1 if bad or errs else 0)
