---
mode: agent
description: Yahoo Japan Auctions'da ikinci el fiyatları araştır. Kullanım: /yahoo-auctions Nintendo 3DS
---

Araştırılacak ürün: **${input:Ürün adı veya arama sorgusu}**

Aşağıdaki adımları sırayla uygula:

## 1. Japonca arama varyantları üret

Ürün için 3 farklı Japonca/İngilizce arama varyantı oluştur ve her birini çalıştır:

```bash
python3.13 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP 中古" --max 10 --status all
python3.13 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_JP 本体" --max 10 --status all
python3.13 ~/Documents/any-researcher/yahoo_auction_research.py "SORGU_EN" --max 10 --status all
```

## 2. Verileri analiz et

Sonuçlara bakarak:

- Junk/ジャンク ilanları fiyat karşılaştırmasından çıkar
- `current_price_jpy` alanından fiyat dağılımını hesapla
- `free_shipping: true` olanları not et

## 3. Raporu Türkçe yaz

```
## Yahoo Japan Auctions — [ÜRÜN]

| Ürün | Fiyat (¥) | Kargo | Bitiş | Link |
|------|-----------|-------|-------|------|
| ... | ... | ... | ... | ... |

### Fiyat Özeti
- En ucuz (normal durum): ¥X
- Ortalama: ¥X
- En pahalı (yeni/kutulu): ¥X
```

Tüm linkler tıklanabilir markdown formatında olsun. Fiyatları JPY olarak göster.
