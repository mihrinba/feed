"""K233 (9 Kas, Burries): advice.json'da aynı oyuncu + aynı gün iki (ya da daha çok) review yorumu varsa yalnız en yenisi kalır.
Tek seferlik temizlik; bundan sonrasını tools/event_chunks.py merge kendisi yapar (aynı gün yeni review gelince eskisini siler).

  python3 tools/k233_ayni_gun_review.py          # kuru çalıştırma: kaç tane, kimde (dosyaya dokunmaz)
  python3 tools/k233_ayni_gun_review.py --yaz    # advice.json'dan eskileri siler

En yeni = "at" (yazılma zamanı) en büyük olan; eşitse listede önce gelen (liste en yeni üstte). Silinen yorumlar arşivde
(takes/*.jsonl) durur; yalnız sitenin okuduğu advice.json temizlenir."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from event_chunks import D, review_day  # noqa: E402

ADV = os.path.join(D, "advice.json")


def dupes(players):
    """{oyuncu: [silinecek id, …]}: her (oyuncu, gün) için en yeni review dışındakiler."""
    out = {}
    for n, L in players.items():
        groups = {}
        for i, x in enumerate(L):
            if x.get("kind") == "review" or (x.get("id") or "").startswith("review:"):
                d = review_day(x)
                if d:
                    groups.setdefault(d, []).append((x.get("at") or "", -i, x.get("id")))
        for d, g in groups.items():
            if len(g) > 1:
                keep = max(g)
                out.setdefault(n, []).extend(y[2] for y in g if y is not keep)
    return out


def main():
    write = "--yaz" in sys.argv
    adv = json.load(open(ADV, encoding="utf-8"))
    P = adv.get("players") or {}
    rm = dupes(P)
    n = sum(len(v) for v in rm.values())
    for p, ids in sorted(rm.items()):
        print(f"{p}: {', '.join(ids)}")
    print(f"{n} eski review, {len(rm)} oyuncu" + ("" if write else " (kuru çalıştırma; silmek için --yaz)"))
    if write and n:
        for p, ids in rm.items():
            P[p] = [x for x in P[p] if x.get("id") not in set(ids)]
        json.dump(adv, open(ADV, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("advice.json yazıldı")


if __name__ == "__main__":
    main()
