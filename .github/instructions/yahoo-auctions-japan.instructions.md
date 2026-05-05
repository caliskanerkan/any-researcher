---
applyTo: "**"
description: >
  Yahoo Japan Auctions (ヤフオク) araştırma stratejisi. Japonya'daki ikinci el fiyatları,
  açık artırma sonuçları, nadir ürün fiyatları için kullanılır.
  Trigger: "yahoo japan", "ヤフオク", "japan auction", "ikinci el japan", "secondhand japan price"
---

# Yahoo Japan Auctions Araştırma Stratejisi

## Platform Özellikleri

- **URL**: `https://auctions.yahoo.co.jp`
- **Dil**: Japonca (Japonca arama kelimeleri kullanmak sonuçları dramatik artırır)
- **Para Birimi**: JPY (¥)
- **İçerik**: İkinci el + yeni ürünler, anlık açık artırmalar + "Buy It Now" (即決)
- **Script**: `~/Documents/any-researcher/yahoo_auction_research.py`

## Arama Stratejisi

### Japonca Anahtar Kelime Kullanımı

İngilizce arama çalışır ama Japonca çok daha iyi sonuç verir:

- Ürün adını Romaji'den Japonca'ya çevir (model numaraları genelde aynı kalır)
- `中古` = ikinci el / used
- `美品` = çok iyi durumda
- `ジャンク` = junk/bozuk (ucuz parçalar için)
- `即決` = hemen al fiyatı (buy it now)
- `送料無料` = ücretsiz kargo

### Örnek Arama Varyantları

Ürün: "Nintendo 3DS"

```
1. "ニンテンドー3DS 本体" (ana konsol)
2. "Nintendo 3DS 中古" (ikinci el)
3. "3DS LL 本体 美品" (iyi durumda 3DS LL)
4. "nintendo 3ds 即決" (hemen al)
5. "3DS 本体 セット" (set halinde)
```

## Veri Çıkarımı

| Alan            | Açıklama                                      |
| --------------- | --------------------------------------------- |
| `current_price` | Anlık teklif / satış fiyatı (JPY)             |
| `buy_now_price` | 即決 fiyatı (varsa)                           |
| `condition`     | 状態 — 新品/未使用/美品/良品/中古/ジャンク    |
| `bid_count`     | Teklif sayısı (yüksek = gerçek piyasa fiyatı) |
| `end_time`      | Bitiş zamanı                                  |
| `seller_rating` | Satıcı puanı                                  |
| `shipping`      | Kargo dahil mi?                               |

## Fiyat Yorumlama Kuralları

- **Aktif açık artırmalar**: Anlık fiyat final değil, bitiş fiyatını tahmin et (+%20-50)
- **Tamamlanmış satışlar**: Gerçek piyasa fiyatı (en güvenilir)
- **即決 fiyatı**: Maksimum piyasa fiyatı referansı
- **Teklif sayısı > 10**: Ürün talep görüyor, fiyat artabilir
- **ジャンク**: Parça/bozuk — normal fiyatın %10-30'u

## JPY → Diğer Para Birimleri

Raporda her zaman JPY göster, yanına parantez içinde TRY/USD ekle:

- Anlık kur için: "~X JPY (≈Y TL / Z USD, kur: [tarih])" formatını kullan
- Kur tahmini yapma, "güncel kura göre hesaplayın" de
