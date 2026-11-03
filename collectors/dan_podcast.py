"""F37 · Dan Besbris'in (Old Man Squad) podcast bölümlerinin altyazısı (yapay zekâ yok). GitHub Actions'ta günde bir kez (dan.yml).

Oynatma listesindeki en yeni bölümler için YouTube'un otomatik İngilizce altyazısını yt-dlp ile indirir, düz metne çevirir:
  data/nba/<sezon>/dan/<yükleme tarihi>_<video id>.txt   — geçici: Claude oyuncu notlarını çıkarınca siler (sadece notlar kalır)
  data/nba/<sezon>/dan/index.json                        — {id: {title, date, status: new|done|no_subs|error, at}}
Notlar: Claude yorum görevi `new` olanları okur → data/nba/<sezon>/expert_notes.json (docs/claude_yorum.md, "Dan'in bölümleri").
Hata olursa sessizce geçer (index'e yazar); hattı durdurmaz."""
import datetime as dt, glob, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON  # noqa: E402

PLAYLIST = "https://www.youtube.com/playlist?list=PL_STKbu-HRpx95BvVTXuMHSXhLZ8y2u1K"
DIR = os.path.join(NBA_SEASON, "dan")
INDEX = os.path.join(DIR, "index.json")
NEWEST = 6           # look at this many newest episodes each run
MAX_AGE_DAYS = 10    # older episodes are not worth reading any more


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def ytdlp(*args, timeout=90):
    return subprocess.run([sys.executable, "-m", "yt_dlp", "--quiet", "--no-warnings", "--ignore-errors", *args],
                          capture_output=True, text=True, timeout=timeout)


def vtt_text(path):
    """Auto captions repeat each line two or three times (rolling); keep each spoken line once, joined into paragraphs."""
    out, last = [], ""
    for ln in open(path, encoding="utf-8", errors="ignore"):
        ln = ln.strip()
        if not ln or ln.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or "-->" in ln or ln.isdigit():
            continue
        ln = re.sub(r"<[^>]+>", "", ln).replace("&gt;", ">").replace("&amp;", "&").strip()
        if ln and ln != last and not (out and out[-1].endswith(ln)):
            out.append(ln)
            last = ln
    words = " ".join(out)
    return re.sub(r"(.{1,400}?[.?!])\s", r"\1\n", words)   # rough sentence breaks, short lines for reading in parts


def main():
    os.makedirs(DIR, exist_ok=True)
    idx = load(INDEX, {})
    r = ytdlp("--flat-playlist", "--playlist-end", str(NEWEST * 3), "--print", "%(id)s\t%(title)s", PLAYLIST)
    vids = [l.split("\t", 1) for l in r.stdout.splitlines() if "\t" in l]
    if not vids:
        print("dan: oynatma listesi okunamadı", r.stderr[:300])
        return
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = 0
    for vid, title in vids[:NEWEST]:
        if vid in idx and idx[vid].get("status") in ("new", "done", "no_subs", "old"):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            r = ytdlp("--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en", "--sub-format", "vtt",
                      "--print", "%(upload_date)s", "--no-simulate", "-o", os.path.join(tmp, "%(id)s.%(ext)s"),
                      f"https://www.youtube.com/watch?v={vid}", timeout=120)
            up = (r.stdout.strip().splitlines() or [""])[0]
            date = f"{up[:4]}-{up[4:6]}-{up[6:8]}" if re.fullmatch(r"\d{8}", up) else ""
            if date and (dt.date.today() - dt.date.fromisoformat(date)).days > MAX_AGE_DAYS:
                idx[vid] = {"title": title, "date": date, "status": "old", "at": now}
                continue
            subs = sorted(glob.glob(os.path.join(tmp, "*.vtt")))
            if not subs:
                idx[vid] = {"title": title, "date": date, "status": "no_subs" if r.returncode == 0 else "error",
                            "err": r.stderr.strip()[-200:], "at": now}
                continue
            txt = vtt_text(subs[0])
        fn = f"{date or 'unknown'}_{vid}.txt"
        open(os.path.join(DIR, fn), "w", encoding="utf-8").write(f"# {title}\n# {date} · https://www.youtube.com/watch?v={vid}\n\n{txt}\n")
        idx[vid] = {"title": title, "date": date, "status": "new", "file": fn, "words": len(txt.split()), "at": now}
        new += 1
    json.dump(idx, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"dan: {new} yeni bölüm ·", ", ".join(f"{v['date']} {v['status']}" for v in sorted(idx.values(), key=lambda x: x.get('date', ''))[-NEWEST:]))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("dan atlandı:", e)
