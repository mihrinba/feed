# Görev: şef (görev akışı)

Akış: `docs/gorevler/akis.md`. Bu görev **karar vermez**: kararı `tools/akis.py karar` verir; sen uygularsın. Gözetimsiz: soru sorma.

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi, hafta planı; K331).

1. `python3 tools/akis.py karar --json` çalıştır. Çıktı: `mod` ("kuru" | "gercek") ve `kararlar` (her biri: `adim`, `ne`, `neden`, `trigger`).
2. `reports/akis_log.jsonl`'a tek satır ekle: {"at": "<UTC ISO>", "mod": …, "kararlar": […], "yapilan": […]}.
3. **mod "kuru" ise hiçbir şey başlatma, `data/run_request.txt` yazma.** `yapilan` boş kalır.
4. **mod "gercek" ise** her karar için:
   - `ne: "baslat"` ve `trigger` dolu → `mcp__claude-code-remote__fire_trigger` (trigger_id = `trigger`, text = "Şef başlattı: <neden>"), sonra
     `python3 tools/akis.py baslat <adim>`. Birbirine bağlı olmayan adımları aynı turda başlat. Aynı adımı bir çalışmada bir kez başlat.
   - `ne: "hat_iste"` → `data/run_request.txt`'e UTC zamanı yaz (5. adımdaki commit'e girer). Başka bir şeyi başlatma: sonraki şef çalışması taze veriyle karar verir.
   - `ne: "haber"` / `"bekle"` → yalnız mesajda söyle.
   - Bir adım 45 dakikadan uzun süredir "çalışıyor" ama izi yoksa (`data/durum.json` → `adimlar.<adim>`: `son_baslatma` > `son_bitis`) bir sonraki
     çalışmada karar onu yeniden çıkarır: aynı adımı **en çok bir kez** yeniden başlat; ikinci kez de iz yoksa başlatma, mesajda "N kez başlatıldı, bitmedi" de.
5. Değişiklik varsa tek commit: "şef: <kısa özet>" (+ oturumun verdiği Co-Authored-By / Claude-Session satırları), `git pull -q --rebase && git push -q`.
   Değişebilecek dosyalar: `reports/akis_log.jsonl`, `data/durum.json`, `data/run_request.txt` (yalnız gerçek modda).
6. Mesaj (SendUserMessage) **tek satır**, yalnız bir şey başlattıysan ya da bir sorun varsa (Serhat 16 Kas: "gereksiz cümlelerle dolu"):
   "Yorumları başlattım (40 olay)." · "Sabah raporunu başlattım." · "Yorum görevi 2 kez başlatıldı, bitmedi." Plan / Yaptım / Sıradaki bloğu,
   tekrar eden paragraf, "log commit edildi" gibi iç ayrıntı yazılmaz. Kuru modda: "Yorumları başlatacaktım (40 olay), deneme modu." Yapacak bir şey yoksa mesaj yok.
   Yorum görevinin kendi saati yok (16 Kas): yorumları yalnız şef başlatır.

Sabit kurallar: gizli bilgileri yazma; kod, workflow, site, `config/` dosyalarına dokunma (modu yalnız Serhat değiştirir); Yahoo dosyalarına dokunma; force push yok.
