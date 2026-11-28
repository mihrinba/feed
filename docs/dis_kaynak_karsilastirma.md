# Dış kaynak karşılaştırması — standart (Serhat 8 Kas 2026)

Serhat dış kaynak attığında (BM box score PDF / ekran görüntüsü, Dan'in YouTube transkripti, Dan'in X "recap storm" tweeti, BBM sıralama dosyası, podcast)
yapılacak karşılaştırma. Amaç: **bizim yorum ve görüşlerimizi denetlemek**, kim haklı çıkacak diye kayıt tutmak (OD20).
Dış kaynaklar **kontroldür, girdi değildir** (KR-28, Serhat 15 Kas: "muhakemeyi alacağız, sonucu değil"): görüşü onlara göre değiştirmeyiz, hükümleri defterde / görüşte / Outlook'ta yer almaz; çıktı olarak yalnız **muhakeme dersi** (hangi soruyu sordular, biz neden sormadık) yorum kuralına ya da backlog'a girer; ayrışma bulursak gerekçeyi kendi verimizle kontrol eder, hata ise backlog'a yazarız.
**KR-72 (Serhat 28 Kas):** kaynağı doğru kabul etmeyiz, kendi kuralımızı da doğru kabul etmeyiz. Her ayrışmada **farkın kaynağı** bulunur ve iki gerekçe kurallardan bağımsız, veriyle tartılır: kimin muhakemesi daha sağlam. Kazanan muhakemeden **genel** kural çıkar: önce aday (`docs/claude_yorum_aday.md`), Pazartesi iyileştirme turunda vaka setinden geçince `docs/claude_yorum.md`'ye (KR-74); oyuncuya özel backlog maddesi açılmaz. Lig boyutu her seferinde not edilir: kaynak 10–12 takım diliyle konuşuyorsa ("droppable", "doesn't matter") 14 takımda #120–150 sınırdadır.

## 0. Hazırlık
- `git pull`. Kaynakların hangi geceyi / tarihi anlattığını belirle (ABD maç günü). Dan YT "Friday recap" = cuma maçları; tweet "Saturday storm" = cumartesi maçları.
- Okunacaklar: `player_state.json` (v11 görüş: `ros`, `ros_range`, `now_range`, `window`, `scenarios`, `rank_now`, `rv`), `advice.json` (o gecenin `kind: game` notları + son review),
  `box.jsonl` (o gece), `lib/tiers.label` (etiket), `experts/*` (aynı kaynağın önceki görüşleri).

## 1. Kaydet (her seferinde, önce)
- Kendi cümlemizle, kısa (≤ 15 kelime alıntı yok): `python3 collectors/experts.py add --source <kaynak> --file F.json`.
  - Kaynak adları: `bbm_box` (BM maç kutusu yorumları), `dan_youtube`, `dan_x`, `bbm` (sıralama), `dan_board`, `yahoo`.
  - Satır: `{player, action?, rank?, basis?, note, confidence}`; `action` ∈ must_add / add / maybe_add / hold / buy_low / sell_high / stream / watch / droppable.
  - Dan bir sıra ya da aralık söylediyse `rank` (sayı, aralığın ortası) + `basis: "rest of season"`; **`tier` yazma** (experts.py eski ölçekte, K196).
  - Bulunamayan ad (görüşümüz olmayan oyuncu) çıktıda listelenir: bunlar kapsam açığıdır (§3).

## 2. Karşılaştırma tablosu (oyuncu başına bir satır)
| Kaynak hükmü | Bizim görüş (ros · aralık · etiket · #şimdi) | O geceki notumuz var mı | Uyum | Not |
- **Uyum** üç değer: **aynı** (yön ve seviye aynı), **biz iyimser**, **biz kötümser** (en az bir kademe fark ya da eylem farkı: kaynak drop / biz ROSTER gibi).
- Eylem ↔ görüş eşlemesi (14 takım): droppable ≈ ROS 150+; hold / add ≈ Top 150 içi; buy low ≈ bugünkü sıra görüşün altında; sell high ≈ bugünkü sıra görüşün üstünde; stream ≈ tarihli dönem.

## 3. Denetim listesi (her seferinde aynı sırayla)
1. **Kapsam:** o gece 10+ dk oynayanların kaçına not yazdık (box.jsonl ile). Kaynağın andığı her oyuncunun görüşü var mı (yoksa → kapsam açığı).
2. **Olgu:** notlarımızdaki dakika / istatistik / seri iddiaları box ile tutuyor mu (K183). Kaynağın olgu hataları da not edilir (Dan'in rakamları bazen yanlış).
3. **Gecenin sebebi (BM box'tan ölçülebilir):** BM "fouls" ve "Blowout" etiketleri, USG. Faul / fark işaretli oyuncunun notu bunu anıyor mu (OD17). Sayı olarak yaz: "faul işaretli 17 notun 7'si anıyor".
4. **Metin ↔ görüş tutarlılığı:** notta yazan kademe görüşteki kademeyle aynı mı (K187).
5. **Etiket:** kaynağın eylemiyle etiketimiz çelişiyor mu (ör. kaynak "waiver'da bırak", bizde SELL HIGH) → etiket kuralı sorunu (OD21).
6. **Ayrışmalar (KR-72):** her biri için tablo satırı: bizim gerekçe · kaynağın gerekçesi · farkın kaynağı (dakika / kullanım / rol bitişi / regresyon / ufuk / lig boyutu) · veriyle hangisi sağlam (sezon ve son 14 gün sırası, o roldeki maçlar). Sonuç üç grup: kaynak daha sağlam / biz daha sağlam / berabere. Kaynağın kazandığı muhakemeler genel kural önerisi olur, Serhat onaylar.
7. **Kaynağın bizden iyi yaptığı:** atladığımız bağlam (rotasyon rakibi, takvim, back-to-back, punt / kurgu, piyasa / takas değeri). Tekrar edenler kural adayıdır.

## 4. Çıktı
- **Rapor dosyası:** `reports/karsilastirma/YYYY-MM-DD.md` (gece / kaynaklar başlıkta; §2 tablosu; §3 sayıları; ayrışma listesi). Repoya commit edilir (OD20 ölçümünün ham kaydı).
- **Serhat'a mesaj (Türkçe, kısa):** kapsam ve olgu sayıları → aynı çizgide olanlar (tek satır, isimler) → biz iyimser / kötümser (isim + bir cümle) → kaynağın yakalayıp bizim kaçırdıklarımız → bulunan hatalar (backlog numarasıyla).
- **Backlog:** yeni hata / kural adayı varsa `docs/backlog.md`'ye (varsa mevcut maddeye "tekrar: tarih"). Düzeltme yapılmaz (CLAUDE.md varsayılan akış).
- Hattı çalıştırma; `run_request` yazma. Tek commit: experts + rapor + backlog.

## 5. Kaynak notları
- **BM box score PDF (ücretsiz görünüm):** analist yorumu yok (üye); sadece sayılar, "fouls" ve "Blowout" etiketleri, maç içi sıra / değer, USG. Yorum karşılaştırması değil, **sebep ve olgu** denetimi için.
- **Dan YouTube transkripti:** uzun; reklam ve üyelik kısımlarını atla. Hüküm kelimeleri: add / hold / drop / buy low / sell high / "ride the wave" / "even money". Sıra söylüyorsa sezon sonu tahminidir (rank).
- **Dan X recap storm:** maç maç kısa hükümler; çoğu "watch / hold / don't drop".
- **BBM / Dan board:** sıralama → `experts.py bbm` / `add` (rank).
