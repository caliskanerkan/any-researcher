---
name: amazon-japan-research
description: >
  Amazon Japan (amazon.co.jp) araştırma skill'i. Japonya resmi yeni ürün fiyatları,
  stok durumu, ürün puanı ve satıcı bilgilerini çeker.
  Trigger: "amazon japan'da ara", "amazon.co.jp fiyatı", "japonya resmi fiyat", "/amazon-japan"
  Helper script: ~/Documents/any-researcher/amazon_japan_research.py
---

# Amazon Japan Research Skill

## Workflow

### Adım 0 — Arama Varyantları

```bash
python3 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_EN" --max 10
python3 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_JP" --max 10
python3 ~/Documents/any-researcher/amazon_japan_research.py "ASIN_veya_MODEL_NO" --max 5
```

Çıktı JSON: `[{asin, title, url, price_jpy, original_price_jpy, seller, availability, rating, review_count}]`

### Adım 1 — Sonuç Önceliklendirme

Sıralama:

1. `seller == "Amazon.co.jp"` → En güvenilir
2. Prime uyumlu ürünler
3. Yüksek review sayısı (>50)
4. `availability == "在庫あり"` (stokta)

### Adım 2 — Fiyat Karşılaştırması

Amazon JP fiyatı + Yahoo Auctions + Mercari ile karşılaştır:

- **Yeni fiyat farkı**: Amazon JP vs resmi perakende
- **İkinci el tasarruf**: `(Amazon JP fiyatı - Mercari/Yahoo ikinci el fiyatı) / Amazon JP fiyatı × 100`

### Adım 3 — Rapor Formatı

```
## Amazon Japan — [ÜRÜN ADI]

### Fiyat Özeti
| Ürün | Fiyat (JPY) | Satıcı | Stok | Puan |
|------|-------------|--------|------|------|
| [Başlık](URL) | ¥X (KDV dahil) | Amazon.co.jp | ✅ | ⭐X.X (N yorum) |

### Platform Karşılaştırması
| Platform | Fiyat (JPY) | Durum |
|----------|-------------|-------|
| Amazon JP (yeni) | ¥X | Stokta |
| Mercari (ikinci el iyi) | ¥X | Aktif |
| Yahoo Auctions | ¥X | Tamamlanmış satış |
```

## Hata Durumları

- Amazon bot koruması: `--delay 3` ile yavaşlat
- CAPTCHA: Manuel arama `https://www.amazon.co.jp/s?k=QUERY` yap
- ASIN biliyorsan: `https://www.amazon.co.jp/dp/ASIN` direkt aç
