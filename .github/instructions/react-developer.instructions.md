---
applyTo: "web/**"
description: >
  React frontend geliştirici kuralları. Vite + React 18 + TypeScript + Material UI v6 projesi.
  Tüm web/ altındaki dosyalara uygulanır.
---

# React Developer Instructions — any-researcher Web

## Tech Stack

| Katman       | Teknoloji         | Versiyon |
| ------------ | ----------------- | -------- |
| Build        | Vite              | 5.x      |
| Framework    | React             | 18.x     |
| Dil          | TypeScript        | 5.x      |
| UI           | Material UI (MUI) | v6       |
| Server State | TanStack Query    | v5       |
| HTTP         | axios             | 1.x      |
| Deploy       | Vercel (static)   | —        |

---

## Klasör Yapısı

```
web/src/
├── api/
│   ├── client.ts          # axios instance — base URL env'den, interceptors
│   └── research.ts        # typed API çağrıları (streamResearch, getHealth)
├── components/
│   ├── SearchBar.tsx       # ürün/konu arama formu
│   ├── PlatformSelector.tsx # hangi platformlar aktif (checkbox group)
│   ├── ResultCard.tsx      # tek platform sonuç kartı
│   ├── ResultGrid.tsx      # tüm platform kartları grid layout
│   └── ProgressStream.tsx  # SSE bağlantı durumu + per-platform yükleniyor
├── hooks/
│   └── useResearch.ts      # SSE consumer + TanStack Query entegrasyonu
├── types/
│   └── research.ts         # PlatformResult, ResearchItem, SearchRequest tipleri
├── theme/
│   └── index.ts            # MUI theme (palette, typography, components)
├── App.tsx
└── main.tsx
```

---

## Tipler (`web/src/types/research.ts`)

```typescript
export type Platform = "mercari" | "yahoo" | "amazon" | "reddit" | "youtube";

export interface SearchRequest {
  query: string;
  platforms: Platform[];
}

export interface ResearchItem {
  id: string;
  title: string;
  url: string;
  price_jpy?: number;
  condition?: string;
  description?: string;
  image_url?: string;
  metadata: Record<string, unknown>;
}

export interface PlatformResult {
  platform: Platform;
  status: "ok" | "error" | "timeout" | "captcha_blocked";
  cached: boolean;
  query: string;
  items: ResearchItem[];
  error?: string;
}
```

---

## API Client (`web/src/api/client.ts`)

```typescript
import axios from "axios";

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 120_000, // scrapers yavaş olabilir
});
```

**Kural:** `import.meta.env.VITE_API_BASE_URL` her zaman env'den gelir.  
Asla URL'yi koda sabit yazma.

---

## SSE Hook (`web/src/hooks/useResearch.ts`)

```typescript
import { useQueryClient } from "@tanstack/react-query";
import type { PlatformResult } from "../types/research";

export function useResearch() {
  const queryClient = useQueryClient();

  const startResearch = (query: string, platforms: string[]) => {
    const key = ["research", query];
    queryClient.setQueryData(key, []); // reset

    const url = `${import.meta.env.VITE_API_BASE_URL}/research/stream?q=${encodeURIComponent(query)}&platforms=${platforms.join(",")}`;
    const es = new EventSource(url);

    es.onmessage = (e) => {
      const result: PlatformResult = JSON.parse(e.data);
      queryClient.setQueryData<PlatformResult[]>(key, (prev) => [
        ...(prev ?? []),
        result,
      ]);
    };

    es.onerror = () => es.close();
    return () => es.close();
  };

  return { startResearch };
}
```

**Kural:** SSE bağlantısı component unmount'ta kapatılmalı (cleanup return).

---

## Bileşen Kuralları

### Genel

- Tüm bileşenler `React.FC` yerine function declaration (`function Foo() {}`) kullan
- Props tipi bileşenin hemen üstünde `interface FooProps {}` olarak tanımla
- MUI `sx` prop kullan, `styled()` sadece tekrar eden pattern için

### SearchBar

- `onSearch(query: string, platforms: Platform[])` callback alır
- Submit: Enter veya buton
- Loading state'de disabled

### ResultCard

- Her platform için ayrı kart
- Status `error`/`timeout`/`captcha_blocked` → `Alert` component ile göster
- `cached: true` → kart başlığında `<Chip label="Önbellek" size="small" />`
- `price_jpy` varsa: `¥X,XXX` formatla (`toLocaleString("ja-JP")`)

### ProgressStream

- Platform sırası sabit: mercari → yahoo → amazon → reddit → youtube
- Her platform: `CircularProgress` (bekliyor) → `CheckCircle` (tamam) → `Error` (hata)

---

## MUI Tema Kuralları

```typescript
// web/src/theme/index.ts
import { createTheme } from "@mui/material";

export const theme = createTheme({
  palette: {
    mode: "dark",
    primary: { main: "#FF6B35" }, // turuncu — araştırma teması
    background: { default: "#0A0A0A", paper: "#141414" },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", sans-serif',
  },
  components: {
    MuiCard: {
      defaultProps: { variant: "outlined" },
    },
  },
});
```

---

## Çevre Değişkenleri

```bash
# web/.env.local  (git'e commit edilmez)
VITE_API_BASE_URL=http://localhost:8000

# web/.env.production  (Vercel'de env olarak ayarla, dosyayı commit etme)
VITE_API_BASE_URL=https://your-api.up.railway.app
```

---

## Yasaklar

- `any` tipi — `unknown` kullan, gerekirse type guard ekle
- `useEffect` içinde fetch — TanStack Query veya SSE hook kullan
- Inline hardcoded API URL
- `console.log` production kodunda
- MUI bileşeni olmayan HTML elementleri için global CSS class

---

## Platform İkon Eşleşmesi

```typescript
export const PLATFORM_META: Record<Platform, { label: string; color: string }> =
  {
    mercari: { label: "Mercari JP", color: "#FF0211" },
    yahoo: { label: "Yahoo Auctions", color: "#FF0033" },
    amazon: { label: "Amazon Japan", color: "#FF9900" },
    reddit: { label: "Reddit", color: "#FF4500" },
    youtube: { label: "YouTube", color: "#FF0000" },
  };
```
