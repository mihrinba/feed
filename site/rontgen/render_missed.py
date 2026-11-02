"""Kaçan maçlar: haftanın plan vs gerçekleşen tablosu (+ sezon) ve sezonun en çok kaçıranları.

    python3 site/rontgen/render_missed.py factsN.json cikti.png      (facts.py çıktısı: week, range, kisa_adlar)
"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brosur import *  # noqa
import box_weeks
F = json.load(open(sys.argv[1])); KS = F['kisa_adlar']; N = F['week']
M = {w['week']: box_weeks.week_missed(w) for w in box_weeks.weeks(N)}
W = M[N]
season = {t: sum(m[t]['missed'] for m in M.values()) for t in W}
splan = {t: sum(m[t]['plan'] for m in M.values()) for t in W}
# oyuncular sezon
P=collections.defaultdict(lambda:{'missed':0,'coach':0,'team':set(),'nba':''})
for w in M.values():
    for t,v in w.items():
        for p in v['players']:
            o=P[p['player']]; o['missed']+=p['missed']; o['coach']+=p['coach']; o['team'].add(t); o['nba']=p['nba']
top=sorted(P.items(),key=lambda x:-x[1]['missed'])[:6]
X="""
.box{background:#fff;border-radius:24px;padding:10px 26px}
.mr{display:grid;grid-template-columns:34px 170px minmax(0,1fr) 84px 92px;align-items:center;gap:12px;height:58px}
.mr+.mr{border-top:1px solid #e6eaf2}
.mr .k{font-family:Oswald;font-size:22px;font-weight:600;color:#9aa0ab}
.mr .t{font-size:23px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar{height:26px;display:flex;border-radius:7px;overflow:hidden;background:#eef1f6}
.bar i{display:block;height:100%}
.bar .p{background:#1b2740;color:#fff;font-family:Oswald;font-size:16px;font-weight:600;display:flex;align-items:center;padding-left:9px;box-sizing:border-box}
.bar .m{background:repeating-linear-gradient(135deg,#c8432f 0 6px,#e0705e 6px 12px)}
.mr .v{font-family:Oswald;font-size:40px;font-weight:700;color:#c8432f;text-align:right}
.mr .v.z{color:#1f8a4c}
.mr .s{text-align:right;font-family:Oswald;font-size:26px;font-weight:600;color:#4d5360}
.mr .s small{display:block;font-family:Inter;font-size:13px;font-weight:700;color:#9aa0ab;letter-spacing:.06em}
.hdr{display:grid;grid-template-columns:34px 170px minmax(0,1fr) 84px 92px;gap:12px;padding:6px 26px 8px;font-size:14px;font-weight:800;letter-spacing:.1em;color:#7a7f8a}
.hdr span:nth-child(4),.hdr span:nth-child(5){text-align:right}
.lgd{display:flex;gap:20px;margin:10px 6px 0;font-size:16px;font-weight:700;color:#4d5360}
.lgd i{display:inline-block;width:16px;height:16px;border-radius:4px;margin-right:6px;vertical-align:-2px}
.pg{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.pp{background:#fff;border-radius:22px;padding:16px 20px;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:10px}
.pp .n{font-family:Oswald;font-size:28px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.25}
.pp .o{font-size:16px;font-weight:700;color:#7a7f8a}
.pp .o em{font-style:normal;color:#fff;background:#c8432f;border-radius:999px;padding:2px 9px;margin-left:6px;font-size:13px;letter-spacing:.04em}
.pp .o em.c{background:#7a7f8a}
.pp b{font-family:Oswald;font-size:52px;font-weight:700;color:#c8432f;line-height:1}
.pp b small{display:block;font-family:Inter;font-size:13px;font-weight:800;color:#9aa0ab;text-align:right;letter-spacing:.06em}
h3{margin-top:30px}
"""
mx=max(v['plan'] for v in W.values())
rows=''
for i,(t,v) in enumerate(sorted(W.items(),key=lambda x:(-x[1]['missed'],-season[x[0]]))):
    rows+=(f'<div class="mr"><span class="k">{i+1}</span><span class="t">{E(KS.get(t,t))}</span>'
           f'<div class="bar" style="width:{v["plan"]/mx*100:.0f}%"><i class="p" style="width:{v["played"]/v["plan"]*100:.1f}%">{v["played"]}/{v["plan"]}</i><i class="m" style="width:{v["missed"]/v["plan"]*100:.1f}%"></i></div>'
           f'<span class="v {"z" if v["missed"]==0 else ""}">{"−"+str(v["missed"]) if v["missed"] else "0"}</span>'
           f'<span class="s">−{season[t]}<small>%{round(100*season[t]/splan[t])}</small></span></div>')
def why(o):
    c=o['coach']; m=o['missed']
    return '<em class="c">KOÇ KARARI</em>' if c==m else ('<em>SAKAT</em>' if c==0 else f'<em>SAKAT</em>')
nm=lambda n: n if len(n)<=17 else n[0]+'. '+last(n)
pl=''.join(f'<div class="pp"><div style="min-width:0"><div class="n">{E(nm(n))}</div><div class="o">{E(" / ".join(KS.get(t,t) for t in o["team"]))}{why(o)}</div></div><b>{o["missed"]}<small>MAÇ</small></b></div>' for n,o in top)
tw=sum(v['missed'] for v in W.values()); tp=sum(v['plan'] for v in W.values())
body=(f'<h3>HAFTA {N} · PLAN vs GERÇEKLEŞEN</h3><div class="hdr"><span></span><span>TAKIM</span><span>OYNANAN / PLAN</span><span>HAFTA</span><span>SEZON</span></div>'
      f'<div class="box">{rows}</div><div class="lgd"><span><i style="background:#1b2740"></i>oynanan</span><span><i style="background:#c8432f"></i>kaçan</span><span style="color:#7a7f8a">Lig toplamı: {tp} maçtan {tw}’si kaçtı</span></div>'
      f'<h3>SEZONUN EN ÇOK KAÇIRANLARI</h3><div class="pg">{pl}</div>'
      f'<div class="foot"><b>Plan:</b> kilitli ilk-10’daki oyuncuların NBA takımlarının o haftaki maç sayısı. <b>Kaçan:</b> plan − oynanan (sakatlık, dinlenme, koç kararı). Sezon sütunu: hafta 1–{N}, yüzde = kaçan / plan. ESPN box score.</div>')
shot(doc(X, head(f'MihriNBA · HAFTA {N} · {F["range"].replace("i", "İ").upper()}', 'KAÇAN MAÇLAR')+f'<div class="wrap">{body}</div>'), sys.argv[2])
