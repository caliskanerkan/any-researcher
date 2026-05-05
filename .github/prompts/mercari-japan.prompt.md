---
mode: agent
description: Mercari Japan'da ikinci el anlık fiyatları araştır. Kullanım: /mercari-japan Nintendo 3DS
---

Araştırılacak ürün: **${input:Ürün adı veya arama sorgusu}**

Aşağıdaki adımları sırayla uygula:

## 1. Japonca arama varyantları üret ve çalıştır

```bash
# Satışta olanlar
python3.13 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 本体" --max 10 --status active

# Satılmışlar (gerçek piyasa fiyatı)
python3.13 ~/Documents/any-researcher/mercari_japan_research.py "SORGU_JP 本体" --max 10 --status sold
```

## 2. Verileri analiz et

- `sold: false` → anlık satış fiyatı (satıcının istediği)
- `sold: true` → gerçek gerçekleşmiş satış fiyatı (en güvenilir)
- `price_jpy: 0` olan kayıtları atla

## 3. Raporu Türkçe yaz

```
## Mercari Japan — [ÜRÜN]

### Aktif İlanlar
| Ürün | Fiyat (¥) | Link |
|------|-----------|------|
| ... | ... | ... |

### Fiyat Özeti
- Satıştaki min–max: ¥X – ¥X
- Ortalama: ¥X
- Gerçekleşmiş satış ortalaması: ¥X
```

Tüm linkler tıklanabilir markdown formatında olsun.
