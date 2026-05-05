---
mode: agent
description: Amazon Japan'da yeni ürün fiyatı ve stok durumu araştır. Kullanım: /amazon-japan Nintendo Switch
---

Araştırılacak ürün: **${input:Ürün adı veya model numarası}**

Aşağıdaki adımları sırayla uygula:

## 1. Amazon Japan'da ara

```bash
python3.13 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_EN" --max 8
python3.13 ~/Documents/any-researcher/amazon_japan_research.py "SORGU_JP" --max 8
```

## 2. Öncelik sırası

1. `seller == "Amazon.co.jp"` → en güvenilir fiyat
2. `availability == "在庫あり"` → stokta var
3. Yüksek `review_count` (>50)
4. `price_jpy > 0` → fiyat bilgisi mevcut

## 3. Raporu Türkçe yaz

```
## Amazon Japan — [ÜRÜN]

| Ürün | Fiyat (¥) | Satıcı | Stok | Puan | Link |
|------|-----------|--------|------|------|------|
| ... | ... | ... | ... | ... | ... |

### Notlar
- Resmi fiyat: ¥X (KDV dahil)
- Üretim durumu: Devam ediyor / Sonlandırıldı
```

Fiyatı olmayan ürünleri tabloya ekle ama fiyat sütununa "—" yaz.
