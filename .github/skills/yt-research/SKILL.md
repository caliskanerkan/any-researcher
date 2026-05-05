---
name: yt-research
description: >
  YouTube video research skill. Takes a search query + extract parameters, finds relevant
  YouTube videos, fetches transcripts (auto-subs or whisper fallback), summarizes each video,
  and extracts requested data (price, location, specs, etc.) into a structured report.
  Trigger: "youtube'dan araştır", "youtube'da bul", "videoları izle ve özetle",
  "youtube'dan fiyat/konum bul", "/yt-research", "yt araştır".
  Helper script: ~/Documents/any-researcher/yt_research.py
  Requires: yt-dlp (brew), faster-whisper (~/whisper-env), ffmpeg
---

# YouTube Research Skill

Input alan: **arama sorgusu** + **çıkartılacak parametreler** (fiyat, konum, özellik, vb.)

## Workflow

### Adım 0 — Alternatif Sorgu Üret ve Multi-Search Yap

Kullanıcının sorgusundan **3-5 farklı arama varyantı** üret. Amaç: farklı açılardan içerik bulmak, tek sorguda kaçırılanları yakalamak.

**Varyant kuralları:**

- Orijinal dil + İngilizce versiyonu
- Farklı anahtar kelimeler (fiyat→price, inceleme→review, satın alma→buying guide)
- Zaman filtreli varyant: Konuşmanın gerçekleştiği **güncel yılı** kullan — sabit yıl yazma
- Konum/pazar odaklı varyant (örn. "japan", "tokyo", "türkiye")
- Karşılaştırma odaklı (örn. "vs", "best", "cheapest")

**Örnek — "japonyadaki nintendo 3ds fiyatları":**

```
1. "nintendo 3ds japan price [GÜNCEL YIL]"
2. "nintendo 3ds second hand japan buy"
3. "japonya nintendo 3ds ikinci el fiyat"
4. "japan retro gaming store 3ds cheap"
5. "nintendo 3ds xl japan yen price"
```

Her sorgu için arama çalıştır (`--max 5`), tüm sonuçları birleştir, **duplicate video ID'leri kaldır**:

```bash
python3 ~/Documents/any-researcher/yt_research.py "SORGU_1" --max 5
python3 ~/Documents/any-researcher/yt_research.py "SORGU_2" --max 5
# ... her varyant için
```

Birleştirilen havuzdan Adım 2'ye geç.

### Adım 1 — Video Listesi Al

```bash
python3 ~/Documents/any-researcher/yt_research.py "SORGU" --max 10
```

JSON döner: `[{id, title, url, duration, description, transcript}]`

Transcript olmadan hızlı liste için `--transcript` flag'i **ekleme**.

### Adım 2 — Alaka Filtresi + Kalite Skorlama

Birleştirilen video havuzundan her video için `title` + `description` oku. Önce eleme, sonra skora göre sırala.

**Eleme (kesin atla):**

- Başlık/açıklama sorguyla alakasız
- Reklam, tanıtım, sponsored içerik
- Çok uzun (>30 dk) + bilgi yoğunluğu düşük görünüyorsa

**Kalite Skoru (0-10):**
| Kriter | Puan |
|--------|------|
| Başlıkta hedef kelimeler var | +3 |
| Açıklamada fiyat/konum/spesifik veri var | +3 |
| Makul süre (3-20 dk) | +2 |
| Yeni tarih (son 2 yıl) | +1 |
| İngilizce veya yerel dil eşleşiyor | +1 |

En yüksek skorlu **3-6 video** seç. Hangi sorgu varyantından geldiğini not et.

### Adım 3 — Transcript Çek

Seçilen video ID'leri için ayrı ayrı transcript al:

```bash
python3 ~/Documents/any-researcher/yt_research.py "SORGU" --max 10 --transcript
```

Ya da tek video için doğrudan yt-dlp:

```bash
yt-dlp "https://www.youtube.com/watch?v=VIDEO_ID" \
  --write-auto-subs --skip-download \
  --sub-lang "tr,en" --sub-format vtt \
  -o "/tmp/yt_%(id)s" --quiet
```

### Adım 4 — Analiz ve Veri Çıkarımı

Her transcript için:

1. **Özet** (3-5 cümle): Video ne anlatıyor?
2. **İstenen parametreler**: Kullanıcının istediği verileri çıkar
   - Fiyat → TL/USD/EUR değerleri, fiyat aralıkları
   - Konum → Şehir, adres, mağaza adı
   - Özellik/spec → Ürün özellikleri
   - Öneri/yorum → Olumlu/olumsuz görüşler
3. Transcript boşsa → description'dan çıkar, "[transcript yok]" yaz

### Adım 5 — Rapor Formatı

Her video için şu yapıyı kullan:

---

## [Video Başlığı](URL)

**Kanal** · **Süre** · **Link**: URL

### Özet

[3-5 cümle özet]

### Çıkarılan Veriler

| Parametre | Değer | Kaynak/Bağlam             |
| --------- | ----- | ------------------------- |
| Fiyat     | ...   | "videoda söylenen bağlam" |
| Konum     | ...   | ...                       |

---

Tüm videolardan sonra **Genel Özet Tablosu** ekle:

| Video         | [Param 1] | [Param 2] | ... |
| ------------- | --------- | --------- | --- |
| [Başlık](URL) | ...       | ...       |

## Kurallar

- **Alakasız videoları kesinlikle dahil etme** — kalite > miktar
- Transcript yoksa açıklamadan ne bulunursa yaz, "[transcript mevcut değil]" ekle
- Fiyat/konum bulunamazsa "—" yaz, uydurma
- Tüm linkler tıklanabilir markdown formatında olsun
- Video başlıklarını orijinal dilde bırak, özeti kullanıcının dilinde yaz
- Eğer hiç alakalı video yoksa bunu söyle, sahte rapor üretme

## Hata Durumları

- `yt-dlp` bulunamazsa: `brew install yt-dlp`
- faster-whisper hatası: `~/whisper-env/bin/pip install faster-whisper`
- "Sign in" / private video: atla
- Transcript ve ses yoksa: description ile devam et

## Örnek Kullanım

Kullanıcı: "iphone 16 pro türkiye fiyatları youtube'dan araştır"

- Varyantlar: `iphone 16 pro türkiye fiyat`, `iphone 16 pro turkey price [GÜNCEL YIL]`, `iphone 16 pro inceleme satın alma`, `iphone 16 pro ne kadar`, `iphone 16 pro TL price`
- Parametreler: fiyat (TL), satış yeri/mağaza
- Dil: tr önce, en fallback

Kullanıcı: "japonyadaki nintendo 3ds fiyatları"

- Varyantlar: `nintendo 3ds japan price [GÜNCEL YIL]`, `nintendo 3ds second hand japan buy`, `japonya nintendo 3ds ikinci el`, `japan retro gaming 3ds cheap`, `nintendo 3ds yen price tokyo`
- Parametreler: fiyat (JPY/TL), satış yeri (mağaza/online), model varyantları
- Dil: en önce, ja fallback

Kullanıcı: "istanbul kahve dükkanları youtube"

- Varyantlar: `istanbul en iyi kahve dükkanı`, `istanbul specialty coffee [GÜNCEL YIL]`, `istanbul cafe review`, `beyoğlu kadıköy kahve`, `istanbul third wave coffee`
- Parametreler: konum (semt/adres), fiyat aralığı, puan/yorum
