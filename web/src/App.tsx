import { useState } from "react";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Container from "@mui/material/Container";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import PlatformSelector from "./components/PlatformSelector";
import ResultGrid from "./components/ResultGrid";
import SearchBar from "./components/SearchBar";
import { useResearch } from "./hooks/useResearch";
import type { Platform } from "./types/research";

const ALL_PLATFORMS: Platform[] = [
  "mercari",
  "yahoo",
  "amazon",
  "reddit",
  "youtube",
];

export default function App() {
  const [selected, setSelected] = useState<Platform[]>(ALL_PLATFORMS);
  const [hasSearched, setHasSearched] = useState(false);
  const { isStreaming, platforms, search, cancel } = useResearch();

  const handleSearch = (query: string) => {
    if (selected.length === 0) return;
    setHasSearched(true);
    search(query, selected);
  };

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default", py: 4 }}>
      <Container maxWidth='xl'>
        <Stack spacing={4}>
          {/* Header */}
          <Stack spacing={0.5} alignItems='center' textAlign='center'>
            <Typography variant='h4' component='h1'>
              Any Researcher
            </Typography>
            <Typography variant='body2' color='text.secondary'>
              Japonya ürün araştırma — Mercari · Yahoo Auctions · Amazon JP ·
              Reddit · YouTube
            </Typography>
          </Stack>

          {/* Search */}
          <Stack spacing={1.5}>
            <Stack
              direction={{ xs: "column", sm: "row" }}
              spacing={1.5}
              alignItems='flex-start'
            >
              <Box sx={{ flexGrow: 1 }}>
                <SearchBar onSearch={handleSearch} disabled={isStreaming} />
              </Box>
              {isStreaming ? (
                <Button
                  variant='outlined'
                  color='error'
                  onClick={cancel}
                  sx={{ whiteSpace: "nowrap" }}
                >
                  Durdur
                </Button>
              ) : (
                <Button
                  variant='contained'
                  onClick={() => {
                    const input = document.querySelector<HTMLInputElement>(
                      'input[type="text"], input:not([type])',
                    );
                    if (input?.value.trim()) handleSearch(input.value.trim());
                  }}
                  disabled={selected.length === 0}
                  sx={{ whiteSpace: "nowrap" }}
                >
                  Araştır
                </Button>
              )}
            </Stack>
            <PlatformSelector
              selected={selected}
              onChange={setSelected}
              disabled={isStreaming}
            />
          </Stack>

          {/* Results */}
          {hasSearched && (
            <ResultGrid platforms={platforms} visiblePlatforms={selected} />
          )}

          {!hasSearched && (
            <Box sx={{ textAlign: "center", py: 8 }}>
              <Typography variant='body1' color='text.secondary'>
                Bir ürün veya konu yazıp araştır butonuna tıkla
              </Typography>
            </Box>
          )}
        </Stack>
      </Container>
    </Box>
  );
}
