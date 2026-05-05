# Copilot Agent Instructions — Any Researcher

## Proje Bağlamı

Bu workspace çok platformlu bir **ürün araştırma aracıdır**. Kullanıcı bir konu/ürün ve istenen bilgiler verir; agent ilgili platformlarda araştırır, veri analiz eder, yapılandırılmış rapor üretir.

**Öncelikli hedef pazar: Japonya** (JPY bazlı fiyatlar, Japonca içerik, JP platformları)

## Helper Script'ler

| Script                      | Platform          | Kullanım                                                                                                          |
| --------------------------- | ----------------- | ----------------------------------------------------------------------------------------------------------------- |
| `yt_research.py`            | YouTube           | `python3 ~/Documents/any-researcher/yt_research.py "sorgu" --max 5 [--transcript]`                                |
| `yahoo_auction_research.py` | Yahoo Auctions JP | `python3 ~/Documents/any-researcher/yahoo_auction_research.py "sorgu" --max 10 [--status all\|active\|closed]`    |
| `mercari_japan_research.py` | Mercari Japan     | `python3 ~/Documents/any-researcher/mercari_japan_research.py "sorgu" --max 10 [--status active\|sold\|all]`      |
| `amazon_japan_research.py`  | Amazon Japan      | `python3 ~/Documents/any-researcher/amazon_japan_research.py "sorgu" --max 10`                                    |
| `reddit_research.py`        | Reddit            | `python3 ~/Documents/any-researcher/reddit_research.py "sorgu" --max 10 [--subreddits japanlife,JapanTravelTips]` |

Gereksinimler: `pip3 install requests beautifulsoup4` + `yt-dlp` (brew) + `faster-whisper` (`~/whisper-env`)

## Skill'ler & Instructions

| Platform          | Skill                                             | Instructions                                                | Tetikleyici                                |
| ----------------- | ------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------ |
| YouTube           | `.github/skills/yt-research/SKILL.md`             | `.github/instructions/youtube-research.instructions.md`     | "youtube'dan araştır", "/yt-research"      |
| Yahoo Auctions JP | `.github/skills/yahoo-auctions-research/SKILL.md` | `.github/instructions/yahoo-auctions-japan.instructions.md` | "yahoo japan", "ヤフオク", "japan auction" |
| Mercari Japan     | `.github/skills/mercari-japan-research/SKILL.md`  | `.github/instructions/mercari-japan.instructions.md`        | "mercari japan", "メルカリ"                |
| Amazon Japan      | `.github/skills/amazon-japan-research/SKILL.md`   | `.github/instructions/amazon-japan.instructions.md`         | "amazon japan", "amazon.co.jp"             |
| Reddit            | `.github/skills/reddit-research/SKILL.md`         | `.github/instructions/reddit-research.instructions.md`      | "reddit", "community görüşü"               |

## Platform Seçim Rehberi

| Amaç                           | Öncelikli Platform                    |
| ------------------------------ | ------------------------------------- |
| İkinci el gerçek piyasa fiyatı | Yahoo Auctions (tamamlanmış satışlar) |
| İkinci el anlık fiyat          | Mercari Japan                         |
| Yeni ürün resmi fiyatı         | Amazon Japan                          |
| Kullanıcı deneyimi / tavsiye   | Reddit                                |
| Video inceleme / vlog          | YouTube                               |
| Kapsamlı araştırma             | Tüm platformlar kombine               |

## Çoklu Platform Araştırması

Kapsamlı araştırmada şu sırayı izle:

1. **YouTube** → Genel bilgi, inceleme videoları
2. **Reddit** → Topluluk deneyimleri, tavsiyeler
3. **Amazon Japan** → Resmi/yeni fiyat referansı
4. **Mercari + Yahoo Auctions** → İkinci el gerçek fiyatlar
5. **Raporda** → Platform karşılaştırma tablosu ekle

## Genel Kurallar

- Araştırma sonuçlarında **asla uydurma** — kaynakta yoksa "—" yaz
- Arama sorgularında **sabit yıl yazma** — her zaman konuşmanın gerçekleştiği güncel yılı kullan
- Tüm linkler tıklanabilir markdown formatında olsun
- Özet her zaman kullanıcının dilinde (Türkçe) yaz
- Fiyatlar JPY olarak göster, parantez içinde yaklaşık TL/USD ekle (kur tahmini yapma)
- Eğer hiç alakalı içerik bulunamazsa dürüstçe söyle
