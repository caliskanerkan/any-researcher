---
applyTo: "**"
description: >
  Proje mimarisi kararları ve yapı kuralları. Tüm dosyalara uygulanır.
  Frontend (Vercel) + Backend FastAPI (Railway) + Redis ayrımı.
---

# Proje Mimarisi — any-researcher Web App

## Sistem Diyagramı

```
Tarayıcı
  │
  ▼
Vercel (React SPA — statik)
  │  SSE stream + REST
  ▼
Railway (FastAPI + Docker) ──► Redis (45 dk TTL cache)
  │
  ├── /scrapers/mercari.py    ← Playwright headless
  ├── /scrapers/youtube.py    ← yt-dlp + faster-whisper
  ├── /scrapers/yahoo.py      ← requests + BeautifulSoup
  ├── /scrapers/amazon.py     ← requests + BeautifulSoup
  └── /scrapers/reddit.py     ← requests (public JSON API)
```

---

## Neden Bu Ayrım?

| Platform       | Vercel Serverless                     | Railway Docker |
| -------------- | ------------------------------------- | -------------- |
| Reddit         | ✅ (2–5 s, 2 MB)                      | ✅             |
| Yahoo Auctions | ❌ (15 s+ timeout)                    | ✅             |
| Amazon Japan   | ❌ (15 s+ + CAPTCHA)                  | ✅             |
| Mercari        | ❌ (Playwright = 300 MB, limit 50 MB) | ✅             |
| YouTube        | ❌ (yt-dlp subprocess = 30–120 s)     | ✅             |

**Kural:** Tüm scraper'lar Railway'de çalışır. Vercel yalnızca statik frontend serve eder.  
**Vercel Functions kullanma** — backend için tek kaynak Railway.

---

## Klasör Yapısı (Monorepo)

```
any-researcher/
├── web/                         # Vite React TS MUI — Vercel'e deploy
│   ├── src/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── package.json
│
├── api/                         # FastAPI — Railway'e deploy
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── mercari.py           # mercari_japan_research.py → modül
│   │   ├── youtube.py           # yt_research.py → modül
│   │   ├── yahoo.py             # yahoo_auction_research.py → modül
│   │   ├── amazon.py            # amazon_japan_research.py → modül
│   │   └── reddit.py            # reddit_research.py → modül
│   ├── routes/
│   │   ├── research.py          # GET /research/stream (SSE)
│   │   └── health.py            # GET /health
│   ├── cache.py                 # Redis wrapper + TTL=2700 (45 dk)
│   ├── main.py                  # FastAPI app, CORS
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml           # Local dev: api + redis
├── .env.example
├── vercel.json                  # Vercel: root=web/
└── .github/
    ├── copilot-instructions.md
    ├── instructions/
    │   ├── react-developer.instructions.md
    │   ├── project-architecture.instructions.md  ← bu dosya
    │   ├── amazon-japan.instructions.md
    │   ├── mercari-japan.instructions.md
    │   ├── reddit-research.instructions.md
    │   ├── yahoo-auctions-japan.instructions.md
    │   └── youtube-research.instructions.md
    ├── skills/
    └── prompts/
```

---

## API Kontrat

### Birincil Endpoint: SSE Stream

```
GET /research/stream?q=nintendo+3ds&platforms=mercari,yahoo,amazon,reddit,youtube
Content-Type: text/event-stream
```

Her event:

```json
{
  "platform": "mercari",
  "status": "ok",
  "cached": false,
  "query": "nintendo 3ds",
  "items": [...],
  "error": null
}
```

Status değerleri: `"ok"` | `"error"` | `"timeout"` | `"captcha_blocked"`

### Sağlık Kontrolü

```
GET /health
→ { "status": "ok", "redis": "ok" }
```

---

## FastAPI Kural Listesi

### `api/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET"],
    allow_headers=["*"],
)
```

**Kural:** `CORS_ORIGINS` ortam değişkeninden gelir, hardcoded değil.

### `api/scrapers/*.py` — Modül Dönüşümü

Mevcut script'lerden `argparse` + `if __name__ == "__main__"` bloklarını kaldır.  
Ana fonksiyon async `search_*()` olarak export edilir:

```python
# api/scrapers/reddit.py
async def search(query: str, **kwargs) -> list[dict]:
    """Mevcut search_multi() / search_reddit() mantığını sarmalar."""
    ...
```

### `api/cache.py`

```python
import hashlib, json, redis, os

r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))
TTL = 2700  # 45 dakika

def cache_key(platform: str, query: str, params: dict) -> str:
    raw = f"{platform}:{query}:{sorted(params.items())}"
    return hashlib.sha256(raw.encode()).hexdigest()

def get(key: str) -> list | None:
    val = r.get(key)
    return json.loads(val) if val else None

def set(key: str, data: list) -> None:
    r.setex(key, TTL, json.dumps(data, ensure_ascii=False))
```

### `api/routes/research.py` — SSE

```python
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import asyncio, json
from api.scrapers import mercari, yahoo, amazon, reddit, youtube
from api.cache import cache_key, get as cache_get, set as cache_set

router = APIRouter()

SCRAPERS = {
    "mercari": mercari.search,
    "yahoo":   yahoo.search,
    "amazon":  amazon.search,
    "reddit":  reddit.search,
    "youtube": youtube.search,
}

@router.get("/research/stream")
async def research_stream(q: str, platforms: str = "mercari,yahoo,amazon,reddit,youtube"):
    selected = [p.strip() for p in platforms.split(",") if p.strip() in SCRAPERS]

    async def generate():
        for platform in selected:
            key = cache_key(platform, q, {})
            cached_data = cache_get(key)
            if cached_data is not None:
                result = {"platform": platform, "status": "ok", "cached": True, "query": q, "items": cached_data}
                yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"
                continue
            try:
                items = await asyncio.wait_for(SCRAPERS[platform](q), timeout=45.0)
                cache_set(key, items)
                result = {"platform": platform, "status": "ok", "cached": False, "query": q, "items": items}
            except asyncio.TimeoutError:
                result = {"platform": platform, "status": "timeout", "cached": False, "query": q, "items": [], "error": "Timeout"}
            except Exception as e:
                result = {"platform": platform, "status": "error", "cached": False, "query": q, "items": [], "error": str(e)}
            yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
```

---

## Docker (`api/Dockerfile`)

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium --with-deps

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Çevre Değişkenleri

```bash
# api/.env (local — git'e commit edilmez)
REDIS_URL=redis://localhost:6379
CORS_ORIGINS=http://localhost:5173

# Railway dashboard'da ayarla:
REDIS_URL=redis://railway-internal-url:6379
CORS_ORIGINS=https://your-app.vercel.app

# web/.env.local (local)
VITE_API_BASE_URL=http://localhost:8000

# Vercel dashboard'da ayarla:
VITE_API_BASE_URL=https://your-api.up.railway.app
```

---

## docker-compose.yml (Local Dev)

```yaml
services:
  api:
    build: ./api
    ports: ["8000:8000"]
    environment:
      - REDIS_URL=redis://redis:6379
      - CORS_ORIGINS=http://localhost:5173
    volumes:
      - ./api:/app
    depends_on: [redis]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
```

---

## vercel.json

```json
{
  "buildCommand": "cd web && npm run build",
  "outputDirectory": "web/dist",
  "installCommand": "cd web && npm install",
  "framework": "vite"
}
```

---

## Riskler ve Önlemler

| Risk                                 | Önlem                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------ |
| Mercari bot tespiti                  | `playwright-stealth`, rastgele delay, User-Agent rotasyonu               |
| Amazon CAPTCHA                       | BS4'te tespit et → `status: captcha_blocked` döndür                      |
| Railway cold start (ücretsiz)        | Hobby plan ($5/mo) veya `/health` pinge cron                             |
| SSE tab arka plana alınırsa kesilir  | `EventSource` reconnect `3000ms`, kısmi sonuçlar TanStack Query cache'de |
| CORS URL değişimi (Railway redeploy) | Railway statik custom domain kullan                                      |
| yt-dlp IP throttle                   | YouTube Data API v3 ile fallback; yt-dlp yalnızca transcript için        |

---

## Geliştirme Akışı

```bash
# Local başlatma
docker-compose up       # api + redis
cd web && npm run dev   # Vite dev server (http://localhost:5173)

# Deploy
git push origin main    # Vercel otomatik deploy (web/ değişti ise)
                        # Railway otomatik deploy (api/ değişti ise)
```

---

## Kesin Yasaklar

- Vercel serverless function içinde scraper çalıştırma
- Redis URL'yi koda yazma
- Playwright veya yt-dlp bağımlılığını `web/` altına koyma
- `CORS_ORIGINS=*` kullanma (production'da)
- `.env` dosyalarını git'e commit etme
