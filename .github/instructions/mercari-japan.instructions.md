---
applyTo: "**"
description: >
  Mercari Japan araştırma stratejisi. Japonya'daki ikinci el tüketici ürünleri,
  anlık satış fiyatları ve gerçek piyasa verileri için kullanılır.
  Trigger: "mercari japan", "メルカリ", "mercari'de ara", "japan secondhand mercari"
---

# Mercari Japan Araştırma Stratejisi

## Platform Özellikleri

- **URL**: `https://jp.mercari.com`
- **Dil**: Japonca (zorunlu — İngilizce arama zayıf sonuç verir)
- **Para Birimi**: JPY (¥)
- **İçerik**: Bireyden bireye ikinci el satışlar, sabit fiyat (açık artırma yok)
- **Script**: `~/Documents/any-researcher/mercari_japan_research.py`

## Mercari vs Yahoo Auctions Farkı

| Özellik             | Mercari                  | Yahoo Auctions       |
| ------------------- | ------------------------ | -------------------- |
| Fiyat tipi          | Sabit                    | Açık artırma         |
| Satıcı              | Bireysel                 | Bireysel + Dealer    |
| Fiyat güvenilirliği | Yüksek (satıcı belirler) | Değişken             |
| Nadir ürün          | Az                       | Çok                  |
| Hız                 | Anlık satış              | Bitiş süresini bekle |

## Arama Stratejisi

### Japonca Anahtar Kelimeler

- `中古` = ikinci el
- `未使用` = kullanılmamış / yeni gibi
- `美品` = çok iyi durum
- `送料込み` = kargo dahil
- `値下げ` = indirimli

### Durum Kategorileri (Mercari)

| Kod                  | Türkçe             | Açıklama                |
| -------------------- | ------------------ | ----------------------- |
| 新品・未使用         | Yeni/Kullanılmamış | Kutu açılmamış          |
| 未使用に近い         | Yeni gibi          | Minimal kullanım        |
| 目立った傷や汚れなし | Çok iyi            | Gözle görülür hasar yok |
| やや傷や汚れあり     | İyi                | Küçük çizik/leke        |
| 傷や汚れあり         | Orta               | Belirgin hasar          |
| 全体的に状態が悪い   | Kötü               | Çok hasarlı             |

## Veri Çıkarımı

| Alan                | Açıklama                             |
| ------------------- | ------------------------------------ |
| `price`             | Satış fiyatı (JPY) — sabit           |
| `condition`         | Durum kategorisi                     |
| `likes`             | Beğeni sayısı (talep göstergesi)     |
| `sold`              | Satıldı mı? (gerçek fiyat referansı) |
| `seller_rating`     | Satıcı değerlendirmesi               |
| `shipping_included` | Kargo dahil mi?                      |

## Fiyat Yorumlama Kuralları

- **Aktif ilan fiyatı**: Satıcının istediği fiyat — gerçek satış fiyatından %10-20 yüksek olabilir
- **Satılmış ürünler**: Gerçek piyasa fiyatı (en güvenilir)
- **Yüksek beğeni + düşük fiyat**: Hızlı satılan = altında fiyat
- **Kargo ayrı**: Fiyata ~¥500-1000 ekle (Japonya içi ortalama kargo)
