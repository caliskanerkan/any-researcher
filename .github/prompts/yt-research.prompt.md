---
mode: agent
description: YouTube'dan video araştır, fiyat/konum/inceleme bilgisi çıkar. Kullanım: /yt-research nintendo 3ds japan
---

Araştırılacak konu: **${input:Konu veya ürün}**

Aşağıdaki adımları sırayla uygula:

## 1. Çoklu sorgu üret ve çalıştır

Konudan 4 farklı arama varyantı oluştur. Güncel yılı kullan (sabit yıl yazma):

```bash
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU japan price [YIL]" --max 5
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU second hand japan buy" --max 5
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU review [YIL]" --max 5
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU türkçe japonya" --max 5
```

Duplicate video ID'leri kaldır.

## 2. Kalite skoru hesapla (0–10)

| Kriter                               | Puan |
| ------------------------------------ | ---- |
| Başlıkta hedef kelimeler             | +3   |
| Açıklamada fiyat/konum/spesifik veri | +3   |
| Süre 3–20 dk                         | +2   |
| Son 2 yıl içinde                     | +1   |
| Hedef dil eşleşiyor                  | +1   |

Skoru 5+ olan videoları raporla.

## 3. Transcript gerekirse çek

Fiyat/konum verisi içerdiği tahmin edilen videolar için:

```bash
python3.13 ~/Documents/any-researcher/yt_research.py "SORGU" --max 3 --transcript
```

## 4. Raporu Türkçe yaz

```
## YouTube — [KONU]

| Video | Kanal | Süre | Skor | Özet |
|-------|-------|------|------|------|
| [Başlık](URL) | ... | Xdk | N/10 | ... |

### Öne Çıkan Bilgiler
- Fiyat: ...
- Mağaza/Konum: ...
- Tavsiye: ...
```
