---
name: reddit-research
description: >
  Reddit araştırma skill'i. Japonya alışveriş deneyimleri, fiyat tavsiyeleri,
  mağaza önerileri ve topluluk görüşleri için kullanılır.
  Trigger: "reddit'te ara", "community görüşü bul", "reddit japan", "/reddit-research"
  Helper script: ~/Documents/any-researcher/reddit_research.py
---

# Reddit Research Skill

## Workflow

### Adım 0 — Subreddit + Sorgu Kombinasyonları

```bash
# Japonya odaklı — belirli subreddit'ler
python3 ~/Documents/any-researcher/reddit_research.py "SORGU japan price" --subreddits japanlife,JapanTravelTips --max 10

# Genel arama
python3 ~/Documents/any-researcher/reddit_research.py "SORGU buy japan" --max 10

# Kategori bazlı
python3 ~/Documents/any-researcher/reddit_research.py "SORGU" --subreddits RetroGameCollect,nintendo --max 10
```

Çıktı JSON: `[{id, title, url, subreddit, score, num_comments, text, created}]`

### Adım 1 — Post Kalite Filtresi

**Dahil et:**

- `score > 5` — topluluk onaylı
- İçerikte fiyat/konum/mağaza adı geçiyor
- `num_comments > 3` — tartışmalı = bilgi yoğun

**Atla:**

- `score < 0` — topluluk olumsuz bulmuş
- 3+ yıl öncesi (fiyat eskimiş olabilir — ama not et)
- Sadece soru, cevap yok

### Adım 2 — Veri Çıkarımı

Post `text` ve yorumlarda şunları ara:

- Fiyat ifadeleri: `¥X`, `X yen`, `X JPY`, `X dollars`, `around X`
- Konum: `Akihabara`, `Den-Den Town`, `Hard Off`, `Book Off`, `Nakano Broadway`
- Platform: `Mercari`, `Yahoo Auctions`, `Amazon JP`
- Öneri tonu: `worth it`, `overpriced`, `great deal`, `avoid`

### Adım 3 — Rapor Formatı

```
## Reddit — [ÜRÜN/KONU]

### Öne Çıkan Görüşler
| Post | Subreddit | Puan | Özet |
|------|-----------|------|------|
| [Başlık](URL) | r/X | ↑N | "Ana bulgu" |

### Fiyat/Konum Bulguları
- **Fiyat aralığı**: ¥X - ¥Y (N post/yorum bazında)
- **Önerilen mağazalar**: X, Y, Z
- **Kaçınılması gerekenler**: —
- **En güncel bilgi**: [post linki] (tarih)

### Topluluk Konsensüsü
[Genel görüş 2-3 cümle]
```

## Hata Durumları

- Rate limit (429): `--delay 2` parametresiyle yavaşlat
- Subreddit private: Genel arama yap
- Az sonuç: Farklı anahtar kelimeler dene
