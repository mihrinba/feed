# Görev: Hafta röntgeni konu önerileri (pazartesi)

**Önce: `docs/gorevler/ortak.md`** (kopyayı güncelle, mesaj biçimi, hafta planı; K331).

Zamanlanmış görev "MihriNBA röntgen önerileri (pazartesi)" (Pazartesi ~11:00 Amsterdam) bu dosyayı okur ve uygular. Asıl talimat buradadır.
Serhat 14 Kas (KR-21): "Her hafta pazartesi sabahı 11 gibi bu hafta için önerilerini sunmalısın. Önemli olan ilginç olanı bulmak; her hafta
her şeyi her takım için detaylı göstermek bayar. Yeni konu önerileri de yapmanı istiyorum."

Gözetimsiz çalıştırma: soru sorma. **Resim üretme**; yalnız öneri. Serhat seçince röntgeni etkileşimli oturumda skill üretir.

1. `CLAUDE.md`, `docs/kararlar.md` (KR-7, KR-21) ve `docs/rontgen_konular.md`'yi oku (havuz, sıklıklar, yayın kaydı).
2. Biten hafta N (dün biten). Hafta dosyası `final: false` ise skill'deki gibi ESPN box score'dan final yap
   (`site/rontgen/box_weeks.week_stats`; `teams`, `final: true`, `snapshot`), `python3 -m pytest -q`, main'e commit + push.
   `data/run_request.txt` YAZMA. Dünkü maçların box score'u eksikse (son "hat:" commit'i bu sabahtan eskiyse) final yapma, mesajda söyle.
3. Sayıları çıkar: `site/rontgen/facts.py --week N`, `facts_v2.py --week N`, gerekirse `draft_value.py`, `box_weeks`
   (scratch dizininde; repoya yazma). Havuzdaki her aday konu için **ilginçlik ölçütüne** bak: bu hafta hikâye var mı?
   "Kısmi / fikir" durumundaki konular için de kabaca hesapla (scratch betiği) ki önerdiğin şeyin sayısı elinde olsun.
4. Seç: sabit çekirdek (kapak + güç + kulis) + **en çok 2–3 ek konu**, ilginçlik sırasıyla. Sıklık süresi dolmamış konuyu önerme
   (büyük haber hariç). Sayısı sıradan olan konuyu "bu hafta geç" de. Tam 14 takım dökümü önerme: ilk 3 / son 3, tek kazanan.
5. **En az 1 yeni konu fikri** üret (havuzda olmayan; o haftanın verisinden doğan bir gözlem en iyisi) ve `docs/rontgen_konular.md`
   havuzuna yeni T satırı olarak ekle (kaynak "Claude (<tarih>)", durum "fikir"). Önceki hafta üretilenleri Serhat söylediyse yayın
   kaydına işle. Commit: "röntgen: hafta N önerileri, yeni konu T<n>"; `git pull -q --rebase && git push -q`.
6. SendUserMessage ile Türkçe, kısa (telefon; en çok ~15 satır):
   - Hafta N'nin 7 sonucu tek satırda. **Sonuç Yahoo'nunkidir (K601 / F209, 23 Kas):** `data/league/2026-27/sources/yahoo_results/W<N>.json`
     varsa sonuçlar ondan; yoksa ESPN hesabını `sources/yahoo_totals/` ile kıyasla (hafta = haftadan sonraki Pazartesi − haftanın Pazartesi'si,
     `collectors/checks.py` yahoo_week; yalnız sayı kategorileri): sayı kategorisinde fark varsa Yahoo'nunki esas, satırda "(Yahoo: …)" yaz;
     FG% / FT% Yahoo'dan doğrulanamıyorsa ve fark ≤ .001 ise "FT% kıl payı, Yahoo ekranından teyit" de. "Yahoo skor tablosu yok" deme.
   - **Manşet adayı** (tek cümle, sayıyla).
   - **Bu haftanın ek önerileri (2–3):** her biri tek satır: konu + onu ilginç yapan sayı ("Sakatlık mağdurları: GTD planın %21'ini kaçırdı,
     ikinciye 2 kat fark") + hazır mı yoksa çizici mi lazım.
   - **Bu hafta geç:** 1 satır (hangi konular sıradan çıktı).
   - **Yeni fikir:** 1–2 satır.
   - Son satır: "Seç, 'röntgen' de; üreteyim."
   Değişiklik yapmadan bitirdiğin her şeyi (final yapılamadı vb.) açıkça yaz.

Sabit kurallar: gizli bilgileri yazma; Yahoo dosyalarına, site koduna (çiziciler dahil), advisor/ ve workflow'lara dokunma; hattı ve dev'i
çalıştırma; force push yok; uydurma sayı yok; lige tarafsız (Underwood'a özel tavsiye yok).
