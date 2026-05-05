---
applyTo: "**"
description: >
  Amazon Japan (amazon.co.jp) araştırma stratejisi. Japonya'daki yeni ürün fiyatları,
  resmi fiyatlandırma ve ürün kullanılabilirliği için kullanılır.
  Trigger: "amazon japan", "amazon.co.jp", "amazon japonya fiyatı", "japan retail price"
---

# Amazon Japan Araştırma Stratejisi

## Platform Özellikleri

- **URL**: `https://www.amazon.co.jp`
- **Dil**: Japonca + İngilizce (her ikisi de iyi çalışır)
- **Para Birimi**: JPY (¥)
- **İçerik**: Yeni ürünler, resmi fiyatlar, Amazon JP satışı + üçüncü taraf satıcılar
- **Script**: `~/Documents/any-researcher/amazon_japan_research.py`

## Amazon JP vs Diğer Platformlar

| Kullanım             | Platform                            |
| -------------------- | ----------------------------------- |
| Resmi/yeni fiyat     | Amazon Japan ✅                     |
| İkinci el ucuz       | Mercari / Yahoo Auctions            |
| Gerçek piyasa fiyatı | Yahoo Auctions tamamlanmış satışlar |
| Nadir/koleksiyonluk  | Yahoo Auctions                      |

## Arama Stratejisi

### URL Formatı

```
https://www.amazon.co.jp/s?k=QUERY&language=ja_JP
```

### Fiyat Tipleri

- **Amazon JP satışı**: `販売: Amazon.co.jp` — en güvenilir fiyat
- **Satıcıdan**: Üçüncü taraf — fiyat değişken
- **Kullanılmış**: `中古品` — Amazon JP ikinci el bölümü
- **Prime**: Prime üyesi fiyatı

### Önemli Fiyat Göstergeleri

- `¥X,XXX` + `税込` = KDV dahil (Japonya'da %10 KDV)
- `参考価格` = önerilen perakende fiyatı (referans)
- `割引` veya `OFF` = indirim
- `在庫あり` = stokta var
- `在庫切れ` = tükendi (fiyat referans olarak kullanılabilir ama satın alınamaz)

## Veri Çıkarımı

| Alan             | Açıklama                             |
| ---------------- | ------------------------------------ |
| `price`          | Mevcut satış fiyatı (JPY, KDV dahil) |
| `original_price` | İndirim öncesi fiyat (varsa)         |
| `seller`         | Amazon.co.jp mi, üçüncü taraf mı?    |
| `availability`   | Stok durumu                          |
| `rating`         | Ürün puanı (5 üzerinden)             |
| `review_count`   | Yorum sayısı                         |
| `asin`           | Amazon ürün ID'si                    |

## Fiyat Yorumlama Kuralları

- KDV dahil fiyatlar kullan (`税込`)
- "Satıcıdan" fiyatlar %10-30 daha yüksek olabilir
- Prime fiyatı = en güvenilir Amazon resmi fiyatı
- Tükenmiş ürünler için son bilinen fiyatı not et
