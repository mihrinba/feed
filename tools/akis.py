"""Görev akışı (orkestrasyon; Serhat 14 Kas 2026, öneri: Project › sezon/ORKESTRASYON_ONERI.md, akış: docs/gorevler/akis.md).

Görevler saate göre değil, verinin hazır olup olmadığına göre çalışır. Karar KODDA verilir (bu dosya, yapay zekâsız); şef görev yalnız
kararı uygular (fire_trigger). Ortak durum `data/durum.json`:

  python3 tools/akis.py hat                 hat her çalışmanın sonunda: veri saati, son box score günü, hafta, kadro özeti (hat.yml)
  python3 tools/akis.py iz <adım> [--not x] [--kalan N] bir görev işini bitirince: hangi veriyle çalıştığı (yorumlar / sabah_raporu / iyilestirme / rontgen)
  python3 tools/akis.py baslat <adım>       şef bir adımı başlatınca (aynı adımı iki kez başlatmamak için)
  python3 tools/akis.py karar [--json]      şimdi ne başlatılmalı ve neden (şef bunu okur); hiçbir şey yazmaz
  python3 tools/akis.py gerek <adım>        çıkış kodu 0 = bu adımın girdisi değişti, çalış; 3 = aynı girdiyle zaten yapıldı, çık

Ayarlar `config/akis.json`: mod ("kuru" = şef yalnız raporlar, başlatmaz; "gercek"), adımların trigger kimlikleri, bekleme süreleri."""
import argparse, datetime as dt, hashlib, json, os, re, sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import BOX, DATA, LEAGUE, NBA_SEASON  # noqa: E402

MAC_SURESI = dt.timedelta(minutes=140)   # K598: tip-off → final ~2 s 15 dk; uzatmayı bir sonraki şef çalışması yakalar

DURUM = os.path.join(DATA, "durum.json")
CFG = os.path.join(ROOT, "config", "akis.json")
WEEKS = os.path.join(LEAGUE, "sources", "manual", "weeks")
AMS = ZoneInfo("Europe/Amsterdam")
ISO = "%Y-%m-%dT%H:%M:%SZ"


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def now():
    return dt.datetime.now(dt.timezone.utc)


def ts(s):
    try:
        return dt.datetime.strptime(s, ISO).replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def kadro():
    p = os.path.join(LEAGUE, "rosters.json")
    R = load(p, {}) or {}
    key = json.dumps({"t": R.get("teams"), "il": R.get("il")}, sort_keys=True, ensure_ascii=False)
    yp = load(os.path.join(LEAGUE, "sources", "yahoo_pages.json"), {}) or {}
    return {"hash": hashlib.sha1(key.encode()).hexdigest()[:12], "son_guncelleme": R.get("processed") or R.get("updated") or "",
            "yahoo_kontrol": yp.get("checked", ""), "yahoo_ok": yp.get("ok")}


def hafta():
    """Süren hafta (dosyası olan son hafta) ve biten son hafta."""
    ws = sorted(int(f[1:-5]) for f in os.listdir(WEEKS) if f.startswith("W") and f.endswith(".json")) if os.path.isdir(WEEKS) else []
    if not ws:
        return {}
    last = load(os.path.join(WEEKS, f"W{ws[-1]}.json"), {})
    fin = [n for n in ws if (load(os.path.join(WEEKS, f"W{n}.json"), {}) or {}).get("final")]
    usd = (now() - dt.timedelta(hours=10)).date().isoformat()          # NBA günü
    return {"no": ws[-1], "baslangic": last.get("start"), "bitis": last.get("end"), "durum": "bitti" if last.get("final") else "suruyor" if usd <= (last.get("end") or "") else "bitti_sonuc_bekliyor",
            "son_biten": max(fin) if fin else None}


def box_son():
    d = ""
    if os.path.exists(BOX):
        with open(BOX, "rb") as f:
            f.seek(max(0, os.path.getsize(BOX) - 200000))
            for l in f.read().decode("utf-8", "ignore").splitlines()[1:]:
                try:
                    d = max(d, json.loads(l)["date"])
                except Exception:
                    pass
    return d


def olaylar():
    e = (load(os.path.join(NBA_SEASON, "events.json"), {}) or {}).get("events") or []
    return {"sayi": len(e), "zorunlu": sum(1 for x in e if x.get("must"))}


def durum():
    return load(DURUM, {}) or {}


def yaz(D):
    json.dump(D, open(DURUM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cmd_hat():
    D = durum()
    t = now().strftime(ISO)
    D["hat"] = {"son_bitis": t, "veri_saati": t, "box_son_tarih": box_son(), "olaylar": olaylar()}
    D["kadro"], D["hafta"] = kadro(), hafta()
    D.setdefault("adimlar", {})
    yaz(D)
    print("durum:", json.dumps({k: D[k] for k in ("hat", "hafta")}, ensure_ascii=False)[:300])


def cmd_iz(adim, note=None, ok=True, kalan=None):
    D = durum()
    a = D.setdefault("adimlar", {}).setdefault(adim, {})
    a.update({"son_bitis": now().strftime(ISO), "girdi_veri_saati": (D.get("hat") or {}).get("veri_saati", ""), "kadro_hash": kadro()["hash"],
              "hafta": (hafta() or {}).get("son_biten"), "durum": "ok" if ok else "hata"})
    if note:
        a["not"] = note[:200]
    if kalan is not None:      # KR-61: parti sistemi — yazılmayan olay sayısı; >0 ise aynı veriyle yorumlar devam eder
        a["kalan"] = int(kalan)
    yaz(D)
    print(f"iz: {adim} → {a['son_bitis']} (veri {a['girdi_veri_saati']})")


def cmd_baslat(adim):
    D = durum()
    D.setdefault("adimlar", {}).setdefault(adim, {})["son_baslatma"] = now().strftime(ISO)
    yaz(D)


def olay_ozeti():
    """Serhat 16 Kas 12:54: "bu 5 olayı bilmek istiyorum; çok olay varsa maçı olan şu kadar, takaslanan, sakatlık… bir detay gelsin".
    events.json → türlerine göre sayı; az olayda (≤ 8) isimler de."""
    E = (load(os.path.join(ROOT, "data", "nba", "2026-27", "events.json"), {}) or {}).get("events") or []
    if not E:
        return ""
    def tur(e):
        w = " ".join(map(str, e.get("why") or [])).lower()
        if e.get("kind") == "game":
            return "maç notu"
        if e.get("kind") in ("injury", "news"):
            return "sakatlık / haber"
        if "trade" in w or "takas" in w:
            return "takas"
        if "outlook" in w or "started on" in w or "minutes on" in w:
            return "outlook bayat"
        if w.startswith("kr32"):
            return "kademe hesapla tutmuyor"
        if "rules v" in w:
            return "yeni kurala göre yeniden"
        return e.get("kind") or "diğer"
    G = {}
    for e in E:
        G.setdefault(tur(e), []).append(e.get("player", "?"))
    kisa = lambda n: n if len(n) <= 18 else n.split()[-1]
    if len(E) <= 8:
        return "; ".join(f"{', '.join(kisa(n) for n in ns)} ({t})" for t, ns in G.items())
    return ", ".join(f"{len(ns)} {t}" for t, ns in sorted(G.items(), key=lambda x: -len(x[1])))


def yahoo_yeni():
    """Serhat 16 Kas 12:54: "waiver movelarını almış mı belli değil; Yahoo'dan çektiğimiz bilgi varsa şefte görmek istiyorum".
    Şefin son bildirdiğinden (durum.json → yahoo_bildirilen) sonra Yahoo'dan gelen hareketler, takım takım."""
    T = load(os.path.join(ROOT, "data", "league", "2026-27", "transactions.json"), {}) or {}
    xs = T if isinstance(T, list) else (T.get("moves") or T.get("transactions") or [])
    son = (durum().get("yahoo_bildirilen") or "")
    yeni = [x for x in xs if f"{x.get('date', '')} {x.get('time', '')}" > son and "Yahoo" in (x.get("note") or "")]
    if not yeni:
        return "", son
    by = {}
    for x in yeni:
        sn = re.sub(r"\s+(Jr\.?|Sr\.?|II|III|IV)$", "", x.get("player", "?")).split()[-1]
        by.setdefault(x.get("team", "?"), []).append(("+" if x.get("type") == "add" else "−" if x.get("type") == "drop" else "↔") + sn)
    en_son = max(f"{x.get('date', '')} {x.get('time', '')}" for x in yeni)
    return f"{len(yeni)} hareket: " + "; ".join(f"{t} {' '.join(v)}" for t, v in by.items()), en_son


def rontgen_yapildi(hafta):
    """docs/rontgen_konular.md yayın kaydında "| H<hafta> |" satırı var mı (röntgen sohbette üretilir, skill kaydı yazar)."""
    try:
        return re.search(rf"^\| H{int(hafta)} \|", open(os.path.join(ROOT, "docs", "rontgen_konular.md"), encoding="utf-8").read(), re.M) is not None
    except OSError:
        return False


def cmd_goruldu():
    """Şef mesajı gönderdikten sonra: Yahoo hareketleri ve röntgen haberi bildirildi (ikisi de bir kez söylenir)."""
    _, en_son = yahoo_yeni()
    D = durum()
    rt = [x for x in karar() if x.get("adim") == "rontgen"]
    if rt:
        D["rontgen_bildirilen"] = (hafta().get("son_biten") or 0)
    if en_son:
        D["yahoo_bildirilen"] = en_son
    if en_son or rt:
        yaz(D)
    print("yahoo_bildirilen:", D.get("yahoo_bildirilen", ""))


def gece_maclari(n):
    """K598 (Serhat 23 Kas: "daha erken update nasıl alırız maç bitiş saatlerine baksana"): son 18 saatte başlamış maçlar
    (ESPN takvim önbelleği, `at` = tip-off UTC; `done` son hat çalışmasındaki durum). → {"son", "bitis", "bitmemis", "sayi"} ya da None."""
    C = load(os.path.join(NBA_SEASON, "raw", "espn_schedule_cache.json"), {}) or {}
    xs = []
    for v in C.values():
        for e in v if isinstance(v, list) else []:
            try:
                t = dt.datetime.strptime(e.get("at") or "", "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
            except (ValueError, TypeError, AttributeError):
                continue
            if n - dt.timedelta(hours=18) <= t <= n and not e.get("tbd"):
                xs.append((t, bool(e.get("done"))))
    if not xs:
        return None
    son = max(t for t, _ in xs)
    return {"son": son, "bitis": son + MAC_SURESI, "bitmemis": sum(1 for _, d in xs if not d), "sayi": len(xs)}


def karar():
    """→ [{"adim", "ne": "baslat" | "haber" | "hat_iste", "neden", "trigger"}] — yalnız okur."""
    C, D = load(CFG, {}) or {}, durum()
    A, H, K, W = D.get("adimlar") or {}, D.get("hat") or {}, kadro(), hafta()
    n = now()
    ams = n.astimezone(AMS)
    out = []
    hat_t = ts(H.get("son_bitis", ""))
    bekle = dt.timedelta(minutes=C.get("calisiyor_say_dk", 45))

    def calisiyor(a):          # şef yakın zamanda başlattı ve iz henüz gelmedi
        s, b = ts((A.get(a) or {}).get("son_baslatma", "")), ts((A.get(a) or {}).get("son_bitis", ""))
        return bool(s and (not b or b < s) and n - s < bekle)

    def ekle(a, ne, neden):
        out.append({"adim": a, "ne": ne, "neden": neden, "trigger": (C.get("adimlar") or {}).get(a, {}).get("trigger", "")})

    if not hat_t:
        return [{"adim": "hat", "ne": "bekle", "neden": "durum.json'da hat kaydı yok (hat henüz bu sürümle çalışmadı)", "trigger": ""}]
    # K598: gece maçları — şef 05:40 / 06:40 / 07:40'ta bakar; son maç bitmişse (tip-off + 2 s 20 dk) ve hat ondan önce çalıştıysa veri istenir,
    # yorumlar da aynı anda başlatılır (yorum görevi :47'de hattı bekler); maç sürerken sabah hattı istenmez
    G = gece_maclari(n)
    gece_suruyor = bool(G and n < G["bitis"] and ams.hour < 10)
    if gece_suruyor:
        ekle("hat", "bekle", f"gece maçları sürüyor: son maç {G['son'].astimezone(AMS):%H:%M}'de başladı, ~{G['bitis'].astimezone(AMS):%H:%M}'te biter")
    elif G and G["bitis"] <= n and hat_t < G["bitis"]:
        ekle("hat", "hat_iste", f"gece maçları bitti ({G['sayi']} maç, sonuncusu {G['son'].astimezone(AMS):%H:%M}'de başladı)")
    elif G and G["bitmemis"] and n - hat_t > dt.timedelta(minutes=30) and n < G["bitis"] + dt.timedelta(hours=4):
        ekle("hat", "hat_iste", f"son hatta {G['bitmemis']} maç bitmemişti (uzatma?)")
    gece_hat = any(x["adim"] == "hat" and x["ne"] == "hat_iste" for x in out)
    # hat bayat mı (gündüz saatlerinde)
    if not gece_suruyor and not gece_hat and n - hat_t > dt.timedelta(hours=C.get("hat_bayat_saat", 7)) and 6 <= ams.hour <= 23:
        ekle("hat", "hat_iste", f"son hat {H['son_bitis']} ({(n - hat_t).total_seconds() / 3600:.1f} saat önce)")
    # Yahoo (Serhat 16 Kas 13:19: "tek yerden organize"): waivers are processed at 10:17 Amsterdam; if Yahoo was not read after that (GitHub's
    # scheduled read can be skipped) or the last read is older than 5 h in the daytime → ask for a run (the hat reads Yahoo first)
    Y = load(os.path.join(ROOT, "data", "league", "2026-27", "sources", "yahoo_pages.json"), {}) or {}
    try:
        yt = dt.datetime.strptime(Y.get("last_ok") or "2000-01-01 00:00", "%Y-%m-%d %H:%M").replace(tzinfo=AMS)
    except ValueError:
        yt = dt.datetime(2000, 1, 1, tzinfo=AMS)
    wv = ams.replace(hour=10, minute=17, second=0, microsecond=0)
    if not any(x["adim"] == "hat" for x in out) and not gece_suruyor and 6 <= ams.hour <= 23 and ((ams >= wv and yt < wv) or (ams - yt) > dt.timedelta(hours=5)):
        ekle("hat", "hat_iste", f"Yahoo en son {yt:%d %b %H:%M} okundu" + (" (bugünkü waiver'lardan önce)" if ams >= wv and yt < wv else ""))
    # yorumlar: bekleyen olay var ve bu veriyle henüz yazılmadı
    ev, y = H.get("olaylar") or {}, A.get("yorumlar") or {}
    if ev.get("sayi") and H.get("veri_saati", "") > y.get("girdi_veri_saati", "") and not calisiyor("yorumlar"):
        ekle("yorumlar", "baslat", f"{ev['sayi']} olay: {olay_ozeti() or '?'}")
    elif y.get("kalan", 0) > 0 and y.get("durum") == "ok" and y.get("girdi_veri_saati") == H.get("veri_saati") and not calisiyor("yorumlar"):
        ekle("yorumlar", "baslat", f"devam: {y['kalan']} olay kaldı (KR-61 parti)")
    elif gece_hat and G["bitis"] <= n and hat_t < G["bitis"] and not calisiyor("yorumlar"):   # K598: notlar sabah hattıyla aynı saatte (yorum görevi hattı bekler)
        ekle("yorumlar", "baslat", "gece maçları bitti; hat bitince maç notları")
    # sabah raporu: günde bir kez, sabah hattından sonra; waiver'dan (09:00) önce kadro değiştiyse bir kez daha
    s = A.get("sabah_raporu") or {}
    sb = ts(s.get("son_bitis", ""))
    bugun = ams.date()
    # KR-89 (Serhat 20 Ara 09:02: "sabah raporlarını ve zinciri iptal et tamamen"): trigger boşsa şef raporu hiç başlatmaz
    if (((C.get("adimlar") or {}).get("sabah_raporu") or {}).get("trigger")) and not calisiyor("sabah_raporu") and 7 <= ams.hour < 12 and hat_t.astimezone(AMS).date() == bugun:
        if not sb or sb.astimezone(AMS).date() < bugun:
            ekle("sabah_raporu", "baslat", "bugünün raporu yok; sabah hattı bitti")
        elif s.get("kadro_hash") and s["kadro_hash"] != K["hash"] and ams.hour < 9:
            ekle("sabah_raporu", "baslat", "rapordan sonra kadro değişti (waiver'dan önce)")
    # hafta bitti: iyileştirme turu (başlat) ve röntgen (haber)
    fin = W.get("son_biten")
    if fin:
        if (A.get("iyilestirme") or {}).get("hafta", 0) != fin and ams.weekday() in (0, 1, 2) and not calisiyor("iyilestirme") and ams.hour >= 12 \
                and ((C.get("adimlar") or {}).get("iyilestirme") or {}).get("trigger"):   # Serhat 16 Kas: tur durdu (trigger boş) → önerilmez
            ekle("iyilestirme", "baslat", f"Hafta {fin} bitti, sonuçlar tamam; bu hafta için tur yapılmadı")
        # röntgen (Serhat 16 Kas 11:11: "röntgen de şeften gelmeli, hazır mıyız o biliyor"): yalnız son haftası bitmiş ve final olmuşsa (16 Kas sabahı
        # W4 henüz final değilken W3'ü yeniden hatırlatıyordu), yapılmadıysa; Yahoo skor kontrolünün durumuyla
        # Serhat 18 Kas 18:49 ("pazartesi hazırladık zaten, sadece pazartesi söyle"): durum.json'da hafta işlenmemiş olsa da yayın kaydında H<fin>
        # satırı varsa röntgen yapılmıştır; ve bir hafta için bir kez söylenir (rontgen_bildirilen, `akis.py goruldu` yazar)
        if fin >= (W.get("no") or 0) - 1 and W.get("durum") != "bitti_sonuc_bekliyor" and (A.get("rontgen") or {}).get("hafta", 0) != fin and ams.weekday() in (0, 1, 2) \
                and not rontgen_yapildi(fin) and D.get("rontgen_bildirilen", 0) != fin:
            ck = load(os.path.join(ROOT, "data", "league", "2026-27", "checks.json"), {}) or {}
            fark = [x for x in ck.get("items") or [] if x.get("status") == "open" and str(x.get("id", "")).startswith((f"S{fin}-", f"W{fin}-"))]
            yt = os.path.join(ROOT, "data", "league", "2026-27", "sources", "yahoo_totals")
            ytk = any(f.endswith(".json") for f in os.listdir(yt)) if os.path.isdir(yt) else False
            durum_ = (f"Yahoo ile {len(fark)} fark var (Data status)" if fark else
                      "skorlar Yahoo ile tutuyor" if ytk and ams.weekday() > 0 else "Yahoo kontrolü bu gece (sonuç yarın sabah)")
            ekle("rontgen", "haber", f"Hafta {fin} röntgeni hazırlanabilir; {durum_}")
    yy, _ = yahoo_yeni()
    if yy:
        ekle("kadro", "haber", f"Yahoo: {yy}")
    # Yahoo sayfaları okunamıyorsa
    if K.get("yahoo_ok") is False:
        ekle("kadro", "haber", "Yahoo sayfa toplayıcısı son çalışmada okuyamadı (data/league/<sezon>/sources/yahoo_pages.json)")
    return out


def cmd_gerek(adim):
    D = durum()
    a, H = (D.get("adimlar") or {}).get(adim) or {}, D.get("hat") or {}
    if adim == "yorumlar" and a.get("girdi_veri_saati") and a["girdi_veri_saati"] >= H.get("veri_saati", "") and a.get("durum") == "ok" and not a.get("kalan"):
        print(f"{adim}: aynı veriyle ({a['girdi_veri_saati']}) zaten yapıldı")
        return 3
    if adim == "sabah_raporu":   # 15 Kas (şef gerçek moda): şef bugün raporu başlattıysa saatli çalışma ikinci kez yazmaz
        sb, K = ts(a.get("son_bitis", "")), kadro()
        if sb and sb.astimezone(AMS).date() == dt.datetime.now(AMS).date() and (not a.get("kadro_hash") or a.get("kadro_hash") == K.get("hash")):
            print(f"{adim}: bugünün raporu bu kadroyla zaten yazıldı ({a['son_bitis']})")
            return 3
    if adim == "iyilestirme":
        fin = (hafta() or {}).get("son_biten")
        if fin and a.get("hafta") == fin:
            print(f"{adim}: Hafta {fin} için tur zaten yapıldı")
            return 3
    print(f"{adim}: girdi yeni, çalış")
    return 0


SEF_AMS = [(5, 40), (6, 40), (7, 40), (8, 40), (10, 40), (18, 40)]   # şefin saatleri (zamanlanmış görev; K598); veri şef isteyince gelir
# (K598, 23 Kas: GitHub'ın hat.yml zamanlamaları ~8 saat gecikiyordu, sabah zamanlamaları kaldırıldı)


def plan():
    """Şef'in kendi planı (Serhat 15 Kas 19:25, K331: "şef haftanın planını mı yazsa… en son ne yapmıştık unutuyorum" → "şefin kendi planı"):
    bugün ne çalıştı, sıradaki ne ve ne zaman. Sade Türkçe, en çok 3 satır; Şef mesajının "Plan" kısmı."""
    D = durum(); A, H = D.get("adimlar") or {}, D.get("hat") or {}
    n = now(); ams = n.astimezone(AMS); bugun = ams.date()
    hm = lambda t: t.astimezone(AMS).strftime("%H:%M") if t else "–"
    bug = lambda t: t and t.astimezone(AMS).date() == bugun
    ht, yt, st = ts(H.get("son_bitis", "")), ts((A.get("yorumlar") or {}).get("son_bitis", "")), ts((A.get("sabah_raporu") or {}).get("son_bitis", ""))
    yap = []
    rapor_var = bool((((load(CFG, {}) or {}).get("adimlar") or {}).get("sabah_raporu") or {}).get("trigger"))   # KR-89
    if bug(st) and rapor_var: yap.append(f"sabah raporu {hm(st)}")
    if bug(yt): yap.append(f"yorumlar {hm(yt)}" + (f" ({(A.get('yorumlar') or {}).get('not')})" if (A.get("yorumlar") or {}).get("not") else ""))
    if bug(ht): yap.append(f"veri {hm(ht)}")
    nx = None
    for d in range(0, 2):
        for h, m in SEF_AMS:
            c = dt.datetime.combine((ams + dt.timedelta(days=d)).date(), dt.time(h, m), AMS)
            if c > n and (nx is None or c < nx): nx = c
    W = hafta(); fin = W.get("son_biten")
    sira = [f"veri {'yarın ' if nx and nx.astimezone(AMS).date() != bugun else ''}{hm(nx)}",
            "yorumlar yeni maç / haber gelince"] + (["sabah raporu " + ("yarın 08:10 civarı" if bug(st) or ams.hour >= 12 else "bu sabah, veri gelince")] if rapor_var else [])
    if ams.weekday() in (0, 1, 2) and fin and (A.get("iyilestirme") or {}).get("hafta", 0) != fin:
        sira.append(f"Hafta {fin} değerlendirmesi bugün öğleden sonra" if ams.hour < 12 else f"Hafta {fin} değerlendirmesi")
    elif W.get("no"):
        sira.append(f"Hafta {W['no']} bitince değerlendirme (Pazartesi öğleden sonra)")
    return ["Bugün: " + (", ".join(yap) if yap else "henüz bir şey çalışmadı"), "Sıradaki: " + "; ".join(sira)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["hat", "iz", "baslat", "karar", "gerek", "plan", "goruldu"]); ap.add_argument("adim", nargs="?")
    ap.add_argument("--not", dest="note"); ap.add_argument("--kalan", type=int); ap.add_argument("--hata", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "hat":
        cmd_hat()
    elif a.cmd == "iz":
        cmd_iz(a.adim, a.note, not a.hata, a.kalan)
    elif a.cmd == "baslat":
        cmd_baslat(a.adim)
    elif a.cmd == "gerek":
        sys.exit(cmd_gerek(a.adim))
    elif a.cmd == "goruldu":
        cmd_goruldu()
    elif a.cmd == "plan":
        print("\n".join(plan()))
    else:
        k = karar()
        if a.json:
            print(json.dumps({"mod": (load(CFG, {}) or {}).get("mod", "kuru"), "kararlar": k}, ensure_ascii=False, indent=1))
        else:
            print("mod:", (load(CFG, {}) or {}).get("mod", "kuru"))
            for x in k:
                print(f"- {x['ne']} {x['adim']}: {x['neden']}" + (f" [{x['trigger']}]" if x["trigger"] else ""))
            if not k:
                print("- yapılacak bir şey yok")
