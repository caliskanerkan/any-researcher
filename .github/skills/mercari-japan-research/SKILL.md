---
name: mercari-japan-research
description: >
  Mercari Japan araştırma skill'i. Japonya ikinci el piyasa fiyatları, ürün durumu,
  anlık ve tamamlanmış satış verileri için kullanılır.
  Trigger: "mercari'de ara", "メルカリで検索", "mercari japan fiyatı", "/mercari-japan"
  Helper script: ~/Documents/any-researcher/mercari_japan_research.py
---

# Mercari Japan Research Skill

## Workflow

### Adım 0 — Japonca Arama Varyantları

```bash
python3 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP" --max 10
python3 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 未使用" --max 10
python3 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 中古" --max 10
```

Çıktı JSON: `[{id, title, url, price_jpy, condition, likes, sold, shipping_included}]`

### Adım 1 — Satılmış vs Aktif Ayrımı

```bash
# Aktif ilanlar
python3 ~/Documents/any-researcher/mercari_japan_research.py "SORGU" --status active

# Satılmış (gerçek fiyat referansı)
python3 ~/Documents/any-researcher/mercari_japan_research.py "SORGU" --status sold
```

### Adım 2 — Fiyat Analizi

| Metrik        | Hesaplama                        |
| ------------- | -------------------------------- |
| Piyasa fiyatı | Satılmış ilanların medyanı       |
| Anlık fiyat   | Aktif ilanların medyanı          |
| Premium       | Yeni/未使用 ilanların ortalaması |
| Bütçe seçenek | Aktif ilanların alt %25'i        |

### Adım 3 — Rapor Formatı

```
## Mercari Japan — [ÜRÜN ADI]

### Fiyat Özeti
| Durum | Fiyat Aralığı (JPY) | Notlar |
|-------|---------------------|--------|
| 新品・未使用 (yeni) | ¥X - ¥Y | N ilan |
| 美品 (çok iyi) | ¥X - ¥Y | N ilan |
| 中古 (orta) | ¥X - ¥Y | N ilan |

### Gerçek Satış Fiyatları (Tamamlanmış)
- Ortalama: ¥X (N satış)
- En düşük: ¥X
- En yüksek: ¥X

### Aktif İlanlar (Örnek)
- [Başlık](URL) — ¥X — Durum: X — ❤️ N beğeni
```

## Hata Durumları

- Mercari JS tabanlı, script çalışmazsa: manuel arama `https://jp.mercari.com/search?keyword=QUERY` yap ve sonuçları paylaş
- Rate limit: `--delay 2` parametresiyle yavaşlat
