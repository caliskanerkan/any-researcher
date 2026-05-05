---
mode: agent
description: Reddit'te kullanıcı deneyimleri, fiyat bilgisi ve mağaza tavsiyeleri ara. En az 10 farklı sorgu, megathread dahil. Kullanım: /reddit-research nintendo 3ds japan
---

Araştırılacak konu: **${input:Konu veya ürün}**

Aşağıdaki adımları sırayla uygula:

---

## 1. 10+ Sorgu Varyantı Oluştur

Konuya göre aşağıdaki kategorilerde sorgu üret. Her kategori 1-2 varyant:

| Kategori           | Örnek format                                           |
| ------------------ | ------------------------------------------------------ |
| Fiyat (İngilizce)  | `ÜRÜN japan price`                                     |
| Satın alma         | `buy ÜRÜN japan` / `where to buy ÜRÜN japan`           |
| İkinci el          | `used ÜRÜN japan` / `ÜRÜN secondhand japan`            |
| Mağaza odaklı      | `ÜRÜN hard off` / `ÜRÜN book off japan`                |
| Şehir odaklı       | `ÜRÜN akihabara` / `ÜRÜN tokyo osaka`                  |
| Mercari/Yahoo      | `ÜRÜN mercari japan` / `ÜRÜN yahoo auction japan`      |
| Megathread         | `ÜRÜN megathread` / `ÜRÜN price check` / `ÜRÜN weekly` |
| Topluluk tavsiyesi | `ÜRÜN worth buying japan` / `ÜRÜN cheap japan`         |
| Japonca/karma      | `ÜRÜN 日本` / `ÜRÜN yen`                               |
| Tarih odaklı       | `ÜRÜN japan 2025` / `ÜRÜN japan 2026`                  |

Hepsini `|` ile birleştir.

---

## 2. Geniş Subreddit Listesi ile İlk Geçiş — Son 1 Yıl

```bash
python3.13 ~/Documents/any-researcher/reddit_research.py \
  "SORGU1|SORGU2|SORGU3|SORGU4|SORGU5|SORGU6|SORGU7|SORGU8|SORGU9|SORGU10" \
  --subreddits japanlife,JapanTravelTips,japanfinance,RetroGameCollect,Gameboy,nintendo,hardwareswap,BuyItForLife,Cameras,Watches \
  --max 15 \
  --pages 2 \
  --comments 5 \
  --min-score 1 \
  --sort relevance \
  --time year
```

---

## 3. Megathread + Tarihsel Veri — Tüm Zamanlar

Megathread ve klasik rehber postlar için ek arama:

```bash
python3.13 ~/Documents/any-researcher/reddit_research.py \
  "ÜRÜN megathread|ÜRÜN price check|ÜRÜN weekly discussion|ÜRÜN buying guide japan|ÜRÜN hard off book off" \
  --subreddits japanlife,JapanTravelTips,RetroGameCollect,Gameboy,nintendo \
  --max 10 \
  --pages 2 \
  --comments 5 \
  --min-score 0 \
  --sort top \
  --time all
```

---

## 4. Veri Kalitesi Değerlendirme

Her post için öncelik sırası:

1. `created` ≥ 2025 → yüksek öncelik (güncel fiyat)
2. `score` ≥ 10 → topluluk onaylı
3. `num_comments` yüksek → megathread/tartışma
4. `top_comments` içinde ara: `¥`, `yen`, `Hard Off`, `Book Off`, `Mercari`, `Surugaya`, `Akihabara`, `Nagoya`, `Kanazawa`

Tekrarlayan post ID'leri zaten script tarafından tekilleştiriliyor.

---

## 5. Raporu Türkçe Yaz

```
## Reddit — [KONU] Japonya Araştırması

### Özet
(2-3 cümle genel bulgu)

### Fiyat Bilgisi
| Ürün/Durum | Fiyat | Kaynak | Tarih |
|---|---|---|---|
| GBA orijinal (iyi) | ¥X,XXX (~$Y) | r/Gameboy | 2025-XX |

### Tavsiye Edilen Mağazalar & Şehirler
- ...

### Kaçınılacak Yerler
- ...

### Megathread / Rehber Postlar
(varsa listelenir)

### Tüm Kaynak Postlar
| Post | Subreddit | Skor | Yorum | Tarih |
|------|-----------|------|-------|-------|
| [Başlık](URL) | r/X | ★N | N | YYYY-MM |
```

Önemli yorumlardan doğrudan alıntı ekle (fiyat/konum içeriyorsa).
