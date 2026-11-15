# Oyuncu defteri (KR-30, Serhat 15 Kas 2026)

> "Oyuncu hakkında tuttuğumuz şeyler çok statik ve katı ve hataya çok açık. Bir yere bir rakam atmışız, nereden çıkardık, ne işe
> yarayacak belli değil. Oyuncunun hikâyesi olmalı, madde madde şeyler değil; konu konu ayrılmalı. Yeni bir gün, olaylar, maç,
> sakatlık o defterdeki geçmişi değil bugünün durumunu değiştirir."

Her oyuncu için tek dosya: `data/nba/2026-27/defter/<ad>.json` (yardımcı: `lib/defter.py`, denetim: `tools/defter_check.py`).
Örnek ve gerekçe: `docs/defter/ornek_2026-11-15.md` (Missi, Braun, Huerter).

## Dört katman
1. **sections** (kalıcı, konu konu; her biri kısa bir anlatı paragrafı + `at`):
   - `who`: oyuncu tipi, değeri nereden geliyor, neyi bozuyor, hangi kurguya uyuyor.
   - `role`: rol ve dakika, kimle paylaşıyor, kimin dönüşü neyi değiştirir; **dakikanın en iyi tahmini ve nedeni**.
   - `categories`: `text` + `rows` [{`cat`, `per30` (30 dakikada; FG / FT için yüzde), `conf` (high / medium / low), `basis`}].
     **`per30` bu sezon beklenen orandır, geçmiş bir sezonun kopyası değil** (Serhat 15 Kas 20:46: "top kaç olduğunu projeksiyondan
     çıkarmalıyız: bu sene beklediğimiz dakikada yapacağı istatistikten; belki adam gelişti, daha çok blok yapıyor ya da daha iyi serbest
     atış atıyor"). Bu sezonun oranı, kategorinin oturma hızına göre (K333: REB ~1, AST ~1.5, PTS ~2, 3PM ~3, BLK ~3, TO ~5, STL ~12 maç
     yarı sinyal) geçmiş sezonlarla karıştırılır; geçmişte yakın sezon daha ağır; yıllara yayılan gelişme (Missi'nin bloğu 1.5 → 2.3 → 4.0)
     ya da gerileme açıkça hesaba katılır. Her satırın dayanağı yazılır (sezonlar, dakika, maç sayısı).
   - `health`: sakatlıklar ve dönüş biçimi.
   - `schedule`: takım bağlamı ve takvim (arka arkaya maç dinlenmeleri, yoğun haftalar; K338).
2. **chapters** (dönemler): [{`id`, `title`, `from`, `to`, `text`, `lesson`, `closed`}]. Biten dönem `closed: true` olur ve
   **bir daha değişmez**. Açık dönem (`to: null`) olaylarla büyür. `lesson`: o dönemden öğrenilen, bugünkü yorumun dayanağı olabilecek şey.
3. **today**: {`text`, `at`, `min`, `available`}. Tek değişen katman: maç, sakatlık, haber geldikçe.
4. **view** (defterden çıkar):
   - `line` = `defter.line(nb)`: categories × dakika → beklenen maç başı satır.
   - `rank_est` = `defter.rank_est(nb)`: o satırın projeksiyon havuzundaki sırası (aynı değer hesabı). **Kademe bu sıranın özetidir**;
     `ros` ve `range` buna uyar (range = varsayım aralığının uçlarının sırası).
   - `assumptions` [{`id`, `what`, `value`, `conf`, `basis`, `test`}]: görüşün dayandığı birkaç kilit varsayım. Her biri **tek bir en iyi
     tahmin** (KR-29: "bilinmiyor / bekleyelim" yok); belirsizlik `conf` ve görüş aralığıyla söylenir.
   - `scenarios` [{`id`, `dir`, `tier`, `if`, `p` (likely / possible / long shot), `status` (waiting / happening / happened / dropped), `why`}]:
     **silinmez**; düşerse `dropped` + neden.
   - `changes` [{`at`, `what`, `why`, `event`}]: görüş ya da kilit varsayım her değiştiğinde bir satır.

## Yazma kuralları
- **Kuruluş** (bir kerelik): bütün kaynaklar (player_notes hikâye / log / sakatlık / profil, player_history sezonlar ve dakika dilimleri,
  box.jsonl, görüş geçmişi) okunur, dört katmana yerleştirilir. Sıra: `python3 tools/defter_check.py --queue N` (kadrolu → görüşü Top 150
  olan boştaki → kalan). Yorum görevi her çalışmada en çok 25 defter kurar.
- **Güncelleme**: yeni olay yalnız dokunduğu katmanı değiştirir (`today`, açık dönem, ilgili bölüm, gerekirse varsayım / senaryo / görüş).
  Defter baştan yazılmaz; yalnız Serhat "baştan yaz" derse.
- **Dış kaynak yok (KR-28)**: Dan / BBM / başkasının hükmü defterde yer almaz; onlardan alınan muhakeme yorum kurallarına girer.
- Metin İngilizce (sitede görünür), sade; jargon yok (2P%, usage36 gibi alan adları yazılmaz).
- Outlook = `today` + görüşün okunur özeti (3–5 cümle): şu an ne; değer nereden, ne bozuyor; en kilit varsayım ve güveni; ne değişirse görüş
  değişir. Çipler varsayımlardan gelir.

## Denetim (`tools/defter_check.py`, HATA = commit yok)
Boş bölüm; dayanaksız kategori / varsayım; değeri olmayan varsayım (KR-29); bilinmeyen güven / olasılık / durum; nedeni yazılmadan düşen ya
da silinen senaryo; kapanmış dönemin değişmesi ya da silinmesi; görüş değişip `changes`'te yeni neden olmaması; defterde dış kaynak adı
(KR-28).

## Geçiş
1. (15 Kas) yapı, denetim, üç örnek defter.
2. Yorum görevi: kurulum sırasıyla her çalışmada ≤ 25 defter; güncelleme kuralları.
3. Görüş defterden: `player_state` görüşü defterin `view`'undan yazılır; projeksiyonun sabit ağırlıkları yerine defterin satırı (K333 ile).
4. Site: kartta Outlook'un üstünde beklenen satır ve sıra; altında "Notebook" (dönemler, kategoriler, rol ve sağlık).
