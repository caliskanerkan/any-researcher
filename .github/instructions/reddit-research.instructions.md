---
applyTo: "**"
description: >
  Reddit araştırma stratejisi. Japonya ürün alımı, fiyat deneyimleri, mağaza tavsiyeleri
  ve gerçek kullanıcı görüşleri için kullanılır.
  Trigger: "reddit'te ara", "reddit japan", "community görüşü", "kullanıcı deneyimi", "reddit price"
---

# Reddit Araştırma Stratejisi

## Platform Özellikleri

- **URL**: `https://www.reddit.com`
- **Dil**: İngilizce (Japonya için en aktif topluluklar İngilizce)
- **API**: Ücretsiz JSON API — `https://www.reddit.com/search.json?q=QUERY`
- **Script**: `~/Documents/any-researcher/reddit_research.py`

## Japonya Alışveriş İçin En Değerli Subreddit'ler

| Subreddit          | İçerik                                                     |
| ------------------ | ---------------------------------------------------------- |
| r/japanlife        | Japonya'da yaşayan expat'lar — gerçek fiyat/konum deneyimi |
| r/JapanTravelTips  | Japonya'da alışveriş tavsiyeleri                           |
| r/japanfinance     | Para, vergi, fiyat karşılaştırması                         |
| r/RetroGameCollect | Retro oyun fiyatları (Nintendo, Sega, vb.)                 |
| r/nintendo         | Nintendo ürün fiyatları                                    |
| r/hardwareswap     | Teknik ürün alım-satım fiyatları                           |
| r/BuyItForLife     | Uzun ömürlü ürün tavsiyeleri                               |
| r/Cameras          | Kamera fiyatları (JP çok ucuz)                             |
| r/vinyl            | Plak fiyatları Japonya'da                                  |
| r/Watches          | Saat fiyatları JP                                          |

## Arama Stratejisi

### Arama Operatörleri

```
# Belirli subreddit'te ara
site:reddit.com/r/japanlife "nintendo 3ds" price

# Genel Reddit arama
"nintendo 3DS" japan buy price subreddit:japanlife
```

### Arama Varyantları (Japonya odaklı)

- `"ÜRÜN" japan price`
- `"ÜRÜN" buy japan tokyo osaka`
- `"ÜRÜN" akihabara price`
- `where to buy "ÜRÜN" japan`
- `"ÜRÜN" secondhand japan`

## Veri Çıkarımı

| Alan           | Açıklama                                  |
| -------------- | ----------------------------------------- |
| `title`        | Post başlığı                              |
| `text`         | Post içeriği (fiyat/konum bilgisi burada) |
| `comments_url` | Yorumlar — asıl veri buradan              |
| `score`        | Upvote sayısı (güvenilirlik göstergesi)   |
| `num_comments` | Yorum sayısı                              |
| `created`      | Ne zaman yazıldı (güncellik)              |

## Önemli Yorumlama Notları

- **Tarihe dikkat**: 2+ yıllık fiyat bilgileri güncel olmayabilir
- **Upvote sayısı**: Yüksek = topluluk onaylıyor
- **Detaylı yorum**: Kısa "bence pahalı" < uzun fiyat/konum detaylı yorum
- Akihabara, Den-Den Town (Osaka), Nakano Broadway → koleksiyonluk/retro için en iyi
- Hard Off, Book Off → ikinci el zincir mağazaları, güvenilir fiyat referansı
