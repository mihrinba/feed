# Görev: şef (görev akışı)

Akış: `docs/gorevler/akis.md`. Bu görev **karar vermez**: kararı `tools/akis.py karar` verir; sen uygularsın. Gözetimsiz: soru sorma.

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi, hafta planı; K331).

1. `python3 tools/akis.py karar --json` çalıştır. Çıktı: `mod` ("kuru" | "gercek") ve `kararlar` (her biri: `adim`, `ne`, `neden`, `trigger`).
2. `reports/akis_log.jsonl`'a tek satır ekle: {"at": "<UTC ISO>", "mod": …, "kararlar": […], "yapilan": […]}.
3. **mod "kuru" ise hiçbir şey başlatma, `data/run_request.txt` yazma.** `yapilan` boş kalır.
4. **mod "gercek" ise** her karar için:
   - `ne: "baslat"` → **başka görevi tetikleme** (K389, 17 Kas: gözetimsiz oturumda `fire_trigger` izin almıyor). Yorum görevi kendi saatinde
     (şeften 7 dk sonra) bu kararı okuyup kendisi başlar ve başlatma kaydını kendisi yazar; sen `akis.py baslat` çalıştırma. Mesajda:
     "Yorumlar birazdan başlayacak: <neden>".
   - `ne: "hat_iste"` → `data/run_request.txt`'e UTC zamanı yaz (5. adımdaki commit'e girer). Başka bir şeyi başlatma: sonraki şef çalışması taze veriyle karar verir.
   - `ne: "haber"` / `"bekle"` → yalnız mesajda söyle.
   - Bir adım 45 dakikadan uzun süredir "çalışıyor" ama izi yoksa (`data/durum.json` → `adimlar.<adim>`: `son_baslatma` > `son_bitis`) bir sonraki
     çalışmada karar onu yeniden çıkarır: aynı adımı **en çok bir kez** yeniden başlat; ikinci kez de iz yoksa başlatma, mesajda "N kez başlatıldı, bitmedi" de.
5. Değişiklik varsa tek commit: "şef: <kısa özet>" (+ oturumun verdiği Co-Authored-By / Claude-Session satırları), `git pull -q --rebase && git push -q`.
   Değişebilecek dosyalar: `reports/akis_log.jsonl`, `data/durum.json`, `data/run_request.txt` (yalnız gerçek modda).
6. Mesaj (SendUserMessage), yalnız bir şey başlattıysan ya da bir `haber` varsa; her karar bir satır, kararın `neden`'i olduğu gibi (Serhat 16 Kas 12:54:
   "bu 5 olayı bilmek istiyorum… Yahoo'dan çektiğimiz bilgi varsa şefte görmek istiyorum"):
   - "Yorumları başlattım: 5 olay — Poole, Herbert Jones (kademe hesapla tutmuyor); Barlow, Nurkic, Harris (yeni kurala göre yeniden)."
   - "Yahoo: 6 hareket — Underwood +Goodwin −Aldama; Nevermind +Wolf −Williams; …"
   - "Röntgen: Hafta 4 hazırlanabilir; Yahoo kontrolü bu gece."
   Plan / Yaptım / Sıradaki bloğu, tekrar eden paragraf, iç ayrıntı ("log commit edildi") yok. Kuru modda: "… başlatacaktım (deneme modu)". Yapacak / söylenecek
   bir şey yoksa mesaj yok. Mesajdan sonra `python3 tools/akis.py goruldu` (Yahoo hareketleri ve o haftanın röntgen haberi bir daha bildirilmez; röntgen yayın kaydında (`docs/rontgen_konular.md`, H<n> satırı) varsa hiç söylenmez; `data/durum.json`, 5. adımdaki commit'e girer
   — bu yüzden 5. adımı mesajdan sonra yap). Yorum görevi şefin kararını kendi saatinde okur (K389).

Sabit kurallar: gizli bilgileri yazma; kod, workflow, site, `config/` dosyalarına dokunma (modu yalnız Serhat değiştirir); Yahoo dosyalarına dokunma; force push yok.
