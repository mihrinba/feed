"""Kategori tablosu: 14 takım × 9 kategori, hafta ve sezon yan yana, sütun içi ısı haritası. Yatay (1600 px).

    python3 site/rontgen/render_category_table.py factsN.json total|pg cikti.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brosur import *  # noqa
import box_weeks
F = json.load(open(sys.argv[1])); KS = F['kisa_adlar']; N = F['week']
mode = sys.argv[2]  # total | pg
T = {w['week']: box_weeks.week_stats(w) for w in box_weeks.weeks(N)}
order=[r['team'] for r in F['puan_tablosu']]
K=["pts","reb","ast","stl","blk","tpm","fgm","fga","ftm","fta","tov","gp"]
def season(t): return {k: sum(T[w][t][k] for w in T) for k in K}
CATS=[('fg','FG%',1),('ft','FT%',1),('tpm','3PT',1),('pts','PTS',1),('reb','REB',1),('ast','AST',1),('stl','ST',1),('blk','BLK',1),('tov','TO',-1)]
def val(o,c):
    if c=='fg': return o['fgm']/o['fga']
    if c=='ft': return o['ftm']/o['fta']
    return o[c]/o['gp'] if mode=='pg' else o[c]
def fmt(v,c):
    if c in('fg','ft'): return f"{v:.3f}"[1:]
    return f1(v) if mode=='pg' else f"{int(v):,}".replace(',','.')
data={'H':{t:T[N][t] for t in order},'S':{t:season(t) for t in order}}
COL=['#1f8a4c','#4fa86f','#8cc79f','#c7e3cf','#eef1f6','#f3d2cb','#e8a596','#d9735f','#c8432f']
def color(rank,n=14):
    q=rank/(n-1); i=min(8,int(q*9)); return COL[i]
def ranks(src,c,sign):
    vs={t:round(val(o,c),4) for t,o in src.items()}
    s=sorted(vs.values(),reverse=(sign>0))
    return {t:s.index(v) for t,v in vs.items()},vs
R={(p,c):ranks(data[p],c,sg) for p in 'HS' for c,_,sg in CATS}
X="""
body{width:1600px}
.hd .ttl{font-size:80px;margin-top:12px}
.tb{background:#fff;border-radius:24px;padding:14px 18px;margin-top:4px}
table{border-collapse:separate;border-spacing:3px 3px;width:100%;table-layout:fixed}
th{font-family:Oswald;font-weight:700;font-size:24px;color:#1b2740;padding:6px 0 0}
th.sub{font-family:Inter;font-size:13px;font-weight:800;letter-spacing:.08em;color:#9aa0ab;padding:0 0 4px}
td{height:52px;text-align:center;font-family:Oswald;font-size:22px;font-weight:600;border-radius:7px;color:#15171d}
td.dk{color:#fff}
td.s{font-size:20px;opacity:.92}
td.tm{text-align:left;font-family:Inter;font-size:21px;font-weight:800;padding-left:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
td.rk{font-size:20px;color:#9aa0ab;width:30px}
td.gp{background:#f4f6fa;color:#4d5360}
th.g,td.g{border-left:10px solid #fff}
.lg2{display:flex;align-items:center;gap:10px;margin:14px 6px 0;font-size:16px;font-weight:700;color:#4d5360}
.lg2 i{display:inline-block;width:34px;height:18px;border-radius:4px}
"""
head_=('<tr><th style="width:34px"></th><th style="width:150px"></th><th colspan="2">MAÇ</th>'+''.join(f'<th colspan="2" class="g">{n}</th>' for _,n,_ in CATS)+'</tr>'
       '<tr><th></th><th></th><th class="sub">HAFTA</th><th class="sub">SEZON</th>'+''.join('<th class="sub g">HAFTA</th><th class="sub">SEZON</th>' for _ in CATS)+'</tr>')
rows=''
for i,t in enumerate(order):
    tds=f'<td class="rk">{i+1}</td><td class="tm">{E(KS.get(t,t))}</td><td class="gp">{data["H"][t]["gp"]}</td><td class="gp s">{data["S"][t]["gp"]}</td>'
    for c,_,_ in CATS:
        for j,p in enumerate('HS'):
            rk,vs=R[(p,c)]; col=color(rk[t]); dk=rk[t] in (0,1,12,13)
            tds+=f'<td class="{"g " if j==0 else "s "}{"dk" if dk else ""}" style="background:{col}">{fmt(vs[t],c)}</td>'
    rows+=f'<tr>{tds}</tr>'
ttl='KATEGORİ TABLOSU · '+('MAÇ BAŞI' if mode=='pg' else 'TOPLAM')
lg=('<div class="lg2">'+''.join(f'<i style="background:{c}"></i>' for c in COL)+'<span>&nbsp;yeşil = ligin en iyisi, kırmızı = en kötüsü (TO’da az olan iyi). Her sütun kendi içinde renklendi.</span></div>')
foot=f'<b>Hafta</b> = hafta {N} ({F["range"]}), <b>Sezon</b> = hafta 1–{N}. Sıra: puan tablosu. {"Sayılar oynanan maç başına." if mode=="pg" else "Sayılar toplam; maç sayısı farkı büyük, maç başı tabloya da bak."} Kilitli ilk-10, ESPN box score.'
shot(doc(X, head('MihriNBA · 14 TAKIM × 9 KATEGORİ', ttl)+f'<div class="wrap"><div class="tb"><table>{head_}{rows}</table></div>{lg}<div class="foot">{foot}</div></div>'), sys.argv[3], w=1600)
