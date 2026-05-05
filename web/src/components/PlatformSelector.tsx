import FormControlLabel from "@mui/material/FormControlLabel";
import Checkbox from "@mui/material/Checkbox";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Platform } from "../types/research";

const PLATFORM_LABELS: Record<Platform, string> = {
  mercari: "Mercari JP",
  yahoo: "Yahoo Auctions",
  amazon: "Amazon JP",
  reddit: "Reddit",
  youtube: "YouTube",
};

interface Props {
  selected: Platform[];
  onChange: (platforms: Platform[]) => void;
  disabled?: boolean;
}

export default function PlatformSelector({
  selected,
  onChange,
  disabled,
}: Props) {
  const toggle = (p: Platform) => {
    onChange(
      selected.includes(p) ? selected.filter((x) => x !== p) : [...selected, p],
    );
  };

  return (
    <Stack direction='row' spacing={1} flexWrap='wrap' alignItems='center'>
      <Typography variant='body2' color='text.secondary' sx={{ mr: 1 }}>
        Platform:
      </Typography>
      {(Object.keys(PLATFORM_LABELS) as Platform[]).map((p) => (
        <FormControlLabel
          key={p}
          control={
            <Checkbox
              size='small'
              checked={selected.includes(p)}
              onChange={() => toggle(p)}
              disabled={disabled}
            />
          }
          label={PLATFORM_LABELS[p]}
          sx={{ mr: 0.5 }}
        />
      ))}
    </Stack>
  );
}
