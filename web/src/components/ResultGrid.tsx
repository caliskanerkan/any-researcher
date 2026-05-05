import Grid from "@mui/material/Grid2";
import ResultCard from "./ResultCard";
import type { Platform, PlatformState } from "../types/research";

interface Props {
  platforms: Record<Platform, PlatformState>;
  visiblePlatforms: Platform[];
}

export default function ResultGrid({ platforms, visiblePlatforms }: Props) {
  if (visiblePlatforms.length === 0) return null;

  return (
    <Grid container spacing={2}>
      {visiblePlatforms.map((p) => (
        <Grid key={p} size={{ xs: 12, md: 6, xl: 4 }}>
          <ResultCard platform={p} state={platforms[p]} />
        </Grid>
      ))}
    </Grid>
  );
}
