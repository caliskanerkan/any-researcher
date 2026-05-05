---
applyTo: "**"
description: >
  YouTube araştırma stratejisi. Video inceleme, fiyat bilgisi, konum/mağaza tespiti
  ve genel ürün bilgisi için kullanılır.
  Trigger: "youtube'dan araştır", "youtube'da bul", "videolardan bul", "yt araştır", "/yt-research"
---

# YouTube Araştırma Stratejisi

## Platform Özellikleri

- **URL**: `https://www.youtube.com`
- **Dil**: Türkçe + İngilizce + Japonca (hedefe göre)
- **İçerik**: Video inceleme, vlog, buying guide, mağaza turu
- **Script**: `~/Documents/any-researcher/yt_research.py`

## YouTube vs Diğer Platformlar

| Kullanım                      | Platform                 |
| ----------------------------- | ------------------------ |
| Video inceleme / unboxing     | YouTube ✅               |
| Gerçek fiyat (anlık)          | Mercari / Yahoo Auctions |
| Yeni ürün resmi fiyatı        | Amazon Japan             |
| Metin tabanlı topluluk görüşü | Reddit                   |

## Arama Stratejisi

### Script Kullanımı

```bash
# Transcript olmadan hızlı liste
python3 ~/Documents/any-researcher/yt_research.py "sorgu" --max 5

# Transcript ile tam analiz
python3 ~/Documents/any-researcher/yt_research.py "sorgu" --max 5 --transcript
```

### Arama Varyantı Kuralları

Her araştırmada **3-5 farklı varyant** kullan:

- Orijinal dil + İngilizce
- `price`, `review`, `buying guide`, `where to buy` ekleri
- Yıl eki: Mevcut yılı kullan (örn. konuşmanın gerçekleştiği yıl) — sabit yıl yazma
- Konum eki: `japan`, `tokyo`, `akihabara`

### Örnek — "nintendo 3ds japonya fiyatı":

```
1. "nintendo 3ds japan price [GÜNCEL YIL]"
2. "nintendo 3ds second hand japan buy"
3. "japonya nintendo 3ds ikinci el fiyat"
4. "japan retro gaming store 3ds"
5. "nintendo 3ds xl yen price tokyo"
```

## Transcript Tipleri

| Tip              | Ne zaman?               | Kalite   |
| ---------------- | ----------------------- | -------- |
| Auto-subs (VTT)  | Video altyazı varsa     | ✅ İyi   |
| Whisper fallback | Altyazı yoksa ses indir | ⚠️ Orta  |
| Description only | İkisi de yoksa          | ❌ Düşük |

## Veri Çıkarımı

| Alan          | Açıklama                    |
| ------------- | --------------------------- |
| `title`       | Video başlığı               |
| `url`         | YouTube linki               |
| `duration`    | Süre (saniye)               |
| `description` | Açıklama (ilk 500 karakter) |
| `transcript`  | Tam metin (varsa)           |

## Kalite Skorlama (0-10)

| Kriter                                   | Puan |
| ---------------------------------------- | ---- |
| Başlıkta hedef kelimeler var             | +3   |
| Açıklamada fiyat/konum/spesifik veri var | +3   |
| Makul süre (3-20 dk)                     | +2   |
| Yeni tarih (son 2 yıl)                   | +1   |
| Hedef dil eşleşiyor                      | +1   |

## Gereksinimler

- `yt-dlp`: `brew install yt-dlp`
- `faster-whisper`: `~/whisper-env/bin/pip install faster-whisper`
- `ffmpeg`: `brew install ffmpeg`
