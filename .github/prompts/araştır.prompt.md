---
mode: agent
description: Tüm platformlarda (YouTube, Reddit, Amazon JP, Mercari, Yahoo Auctions) kapsamlı araştırma yap. Kullanım: /araştır Nintendo 3DS
---

Araştırılacak ürün/konu: **${input:Ürün adı veya araştırma konusu}**

Aşağıdaki platformları sırayla araştır, her birinden veri çek, sonunda tek bir birleşik Türkçe rapor yaz.

---

## Platform 1 — YouTube

Konuyla ilgili 3 farklı arama varyantı oluştur (güncel yılı kullan, sabit yıl yazma):

```bash
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU japan price [YIL]" --max 5
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU second hand japan buy" --max 5
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU review [YIL]" --max 4
```

---

## Platform 2 — Reddit

```bash
python3.13 ~/Documents/any-researcher/reddit_research.py \
  "SORGU japan price|SORGU buy japan|SORGU akihabara" \
  --subreddits japanlife,JapanTravelTips,RetroGameCollect \
  --max 8 --comments 5 --min-score 1
```

---

## Platform 3 — Amazon Japan

```bash
python3.13 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_EN" --max 6
python3.13 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_JP" --max 6
```

---

## Platform 4 — Mercari Japan

```bash
python3.13 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 本体" --max 10 --status active
python3.13 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 本体" --max 10 --status sold
```

---

## Platform 5 — Yahoo Auctions Japan

```bash
python3.13 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP 中古" --max 10 --status all
python3.13 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP 本体" --max 10 --status all
```

---

## Birleşik Rapor Formatı

Tüm platform verilerini şu formatta Türkçe olarak raporla:

```
# [ÜRÜN ADI] — Japonya Piyasa Araştırması ([TARİH])

## Fiyat Özeti

| Platform | Min (¥) | Ortalama (¥) | Maks (¥) | Not |
|----------|---------|--------------|---------|-----|
| Yahoo Auctions | | | | Aktif ilanlar |
| Mercari | | | | Satışta |
| Mercari (satılmış) | | | | Gerçek piyasa |
| Amazon JP | | | | Yeni/resmi |

## Yahoo Auctions — Öne Çıkan İlanlar
...

## Mercari — Öne Çıkan İlanlar
...

## Amazon Japan
...

## Reddit — Topluluk Görüşleri
...

## YouTube — İlgili Videolar
...

## Özet & Tavsiye
...
```

- Asla fiyat/bilgi uydurma — kaynakta yoksa "—" yaz
- Tüm linkler tıklanabilir markdown formatında olsun
- Fiyatlar JPY, parantez içinde yaklaşık USD ekle
