---
name: yahoo-auctions-research
description: >
  Yahoo Japan Auctions (ヤフオク) araştırma skill'i. Japonya ikinci el piyasa fiyatları,
  açık artırma sonuçları, ürün durumu ve satıcı bilgilerini çeker.
  Trigger: "yahoo japan'da ara", "ヤフオク'ta bul", "japan auction fiyatı", "/yahoo-auctions"
  Helper script: ~/Documents/any-researcher/yahoo_auction_research.py
---

# Yahoo Japan Auctions Research Skill

## Workflow

### Adım 0 — Japonca Arama Varyantları Üret

Her ürün için **4-5 Japonca + İngilizce varyant** oluştur:

```bash
python3 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP" --max 10
python3 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_EN" --max 10
python3 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP 中古" --max 10
```

Çıktı JSON: `[{id, title, url, current_price, buy_now_price, condition, bid_count, end_time, seller_rating}]`

### Adım 1 — Sonuç Filtresi

**Dahil et:**

- Tamamlanmış satışlar (gerçek fiyat)
- `即決` fiyatlı aktif ilanlar
- Teklif sayısı > 3 olan aktif ilanlar

**Atla:**

- `ジャンク` (junk) — fiyat karşılaştırması için yanıltıcı
- Tek teklifli ilanlar (teklif edilmemiş = gerçek piyasa fiyatı değil)
- Çok eski ilanlar (>30 gün)

### Adım 2 — Fiyat Analizi

Toplanan fiyatlardan:

- **Minimum**: En ucuz sağlam ürün
- **Maksimum**: En pahalı (genelde yeni/kutu açılmamış)
- **Median**: Gerçekçi ortalama piyasa fiyatı
- **Tamamlanmış satış ortalaması**: En güvenilir referans

### Adım 3 — Rapor Formatı

```
## Yahoo Japan Auctions — [ÜRÜN ADI]

### Fiyat Özeti
| Kategori | Fiyat (JPY) | Açıklama |
|----------|-------------|----------|
| En Ucuz (iyi durum) | ¥X | [ilan linki] |
| Ortalama | ¥X | N ilan bazında |
| En Pahalı (yeni/kutulu) | ¥X | [ilan linki] |

### Durum Bazlı Fiyatlar
| Durum | Fiyat Aralığı | Açıklama |
|-------|---------------|----------|
| 新品/未使用 (yeni) | ¥X - ¥Y | |
| 美品/良品 (iyi) | ¥X - ¥Y | |
| 中古 (standart) | ¥X - ¥Y | |

### Öne Çıkan İlanlar
- [Başlık](URL) — ¥X — Durum: X — Teklif: N
```

## Hata Durumları

- Captcha / rate limit: 30 sn bekle ve tekrar dene
- Japonca karakter sorunu: UTF-8 encoding kontrol et
- Sonuç yok: İngilizce model numarasıyla dene
