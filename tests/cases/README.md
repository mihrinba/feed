# Vaka seti (KR-74, D seti)

Yorum talimatına (`docs/claude_yorum.md`) bir aday kural (`docs/claude_yorum_aday.md`) girmeden önce, kuralın bilinen durumlarda yorumu
iyileştirip iyileştirmediğine ve önceden doğru yazılan bir şeyi bozup bozmadığına bakar. Haftalık iyileştirme turu (`docs/gorevler/iyilestirme.md`
4. adım) koşar; başka zaman yalnız talimat değişirse.

- `vaka.json`: her vaka bir **durum** (oyuncu yalnız örnek), girdisi o gecenin kayıtlı olayı (`data/nba/<sezon>/inputs/*.jsonl`, ctx dahil),
  kabul ölçütü iki türlü: **oto** (`tools/vaka.py` denetler: iç atıf yasağı, uzunluk, geçmesi gereken ad, görüş rolü, bayat now_why) ve
  **hakem** (koşan Claude evet / hayır, gerekçesiyle).
- Yeni vaka: Serhat'ın bir şikâyeti, dış kaynak karşılaştırmasında bizim yanıldığımız bir muhakeme ya da karnede tekrar eden bir hata. Durumu
  genel yaz; girdi kayıtta olmalı (`grep '"id": "<olay id>"' data/nba/2026-27/inputs/*.jsonl`). Vaka silinmez (bir kez geçen bozulmasın diye).

## Koşu
1. `python3 tools/vaka.py prep /tmp/vk` → `/tmp/vk/in_1.json` (yorum görevinin parça biçimi; her olay `must`).
2. İki kez yaz, yorum görevinin alt ajan çıktı biçiminde (`tools/event_chunks.py` başı), alt ajan başlatmadan:
   - `/tmp/vk/out_once.json`: yalnız etkin talimatla (`docs/claude_yorum.md`).
   - `/tmp/vk/out_sonra.json`: etkin talimat + bu tura alınan aday kurallar.
   Her olaya bir take; review ve görüşü değişen olaylarda view. `python3 tools/check_chunk.py /tmp/vk 1` ile değil (in/out adları farklı);
   ölçüt `vaka.py score`.
3. `python3 tools/vaka.py score /tmp/vk once` ve `… score /tmp/vk sonra` → `score_<ad>.json`. Her hakem sorusunu doldur: `"ok": true|false`,
   `"why"`: tek cümle, metinden ve ctx'ten kanıtla. Sıkı ol: soru tam karşılanmıyorsa false.
4. `python3 tools/vaka.py gate /tmp/vk once sonra --hedef=V1,V2` (hedef = adayın "Ölçüm" satırında andığı vakalar). Çıkış 0 = kapı açık.
5. `score_once.json` ve `score_sonra.json`'ı `reports/vaka/<tarih>/`'e kopyala (commit edilir; out dosyaları edilmez).

## Kapı
Önceki sürümün geçtiği hiçbir vaka bozulmaz **ve** adayın hedef vakaları geçer. Geçen aday `docs/claude_yorum.md`'ye taşınır (sürüm notu),
aday dosyasından silinir. Kalan aday kalır, nedeni yazılır.

## Başlangıç (30 Kas)
O gecelerin gerçek yazılan yorumlarıyla (`out_kayit`) oto denetim: 10 vakadan 5'i geçti; düşenler iç atıf ("we wanted", "the view"),
dakika nedenini anmamak (V1 Turner, V5 Schröder), ödünç rolü kalıcı yazmak (V3), sezonun ilk maçından sonra bayat sakatlık metni (V4).

## 2 Ara (Serhat 18:11 "hemen + örnek seti bugün", KR-74 istisnası)
V11–V15 eklendi (Dan karşılaştırması: zikzak / jargon, gözlenemeyen kaldıraç, tarih kayması, kuyruk tekrarı). Etkin v13.1 ile 10/15, v13.2 adaylarıyla 15/15; kapı açık. Hakem aynı oturumdaki Claude (yazan ile puanlayan aynı: Pazartesi turu bağımsız bir koşuyla tekrar eder).
