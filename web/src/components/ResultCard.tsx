import Box from "@mui/material/Box";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import Link from "@mui/material/Link";
import Skeleton from "@mui/material/Skeleton";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import ErrorOutlineIcon from "@mui/icons-material/ErrorOutline";
import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import type { Platform, PlatformState, ResearchItem } from "../types/research";

const PLATFORM_LABELS: Record<Platform, string> = {
  mercari: "Mercari JP",
  yahoo: "Yahoo Auctions",
  amazon: "Amazon JP",
  reddit: "Reddit",
  youtube: "YouTube",
};

const PLATFORM_COLORS: Record<Platform, string> = {
  mercari: "#e53935",
  yahoo: "#7b1fa2",
  amazon: "#ff9800",
  reddit: "#ff5722",
  youtube: "#d32f2f",
};

function formatPrice(jpy?: number) {
  if (!jpy) return null;
  return `¥${jpy.toLocaleString("ja-JP")}`;
}

function ItemRow({ item }: { item: ResearchItem }) {
  return (
    <Box sx={{ py: 1 }}>
      <Stack
        direction='row'
        justifyContent='space-between'
        alignItems='flex-start'
        spacing={1}
      >
        <Link
          href={item.url}
          target='_blank'
          rel='noopener noreferrer'
          underline='hover'
          color='text.primary'
          sx={{
            fontSize: "0.875rem",
            display: "flex",
            alignItems: "center",
            gap: 0.5,
            flexGrow: 1,
          }}
        >
          {item.title}
          <OpenInNewIcon
            sx={{ fontSize: "0.75rem", opacity: 0.5, flexShrink: 0 }}
          />
        </Link>
        {item.price_jpy ? (
          <Typography
            variant='body2'
            fontWeight={700}
            color='primary'
            sx={{ whiteSpace: "nowrap" }}
          >
            {formatPrice(item.price_jpy)}
          </Typography>
        ) : null}
      </Stack>
      {item.condition && (
        <Typography variant='caption' color='text.secondary'>
          {item.condition}
        </Typography>
      )}
      {item.description && (
        <Typography
          variant='caption'
          color='text.secondary'
          sx={{
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical",
            overflow: "hidden",
          }}
        >
          {item.description}
        </Typography>
      )}
    </Box>
  );
}

interface Props {
  platform: Platform;
  state: PlatformState;
}

export default function ResultCard({ platform, state }: Props) {
  const color = PLATFORM_COLORS[platform];
  const label = PLATFORM_LABELS[platform];

  return (
    <Card sx={{ height: "100%" }}>
      <CardContent>
        <Stack
          direction='row'
          justifyContent='space-between'
          alignItems='center'
          mb={1.5}
        >
          <Stack direction='row' spacing={1} alignItems='center'>
            <Box
              sx={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                bgcolor: color,
                flexShrink: 0,
              }}
            />
            <Typography variant='h6' fontSize='0.95rem'>
              {label}
            </Typography>
          </Stack>

          {state.status === "loading" && (
            <Chip
              label='yükleniyor...'
              size='small'
              variant='outlined'
              sx={{ fontSize: "0.7rem" }}
            />
          )}
          {state.status === "ok" && state.result && (
            <Chip
              label={`${state.result.items.length} sonuç${state.result.cached ? " • önbellekten" : ""}`}
              size='small'
              color='success'
              variant='outlined'
              sx={{ fontSize: "0.7rem" }}
            />
          )}
          {(state.status === "error" ||
            state.status === "timeout" ||
            state.status === "captcha_blocked") && (
            <Chip
              label={state.status}
              size='small'
              color='error'
              variant='outlined'
              sx={{ fontSize: "0.7rem" }}
            />
          )}
        </Stack>

        {state.status === "loading" && (
          <Stack spacing={1}>
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} variant='text' height={20} />
            ))}
          </Stack>
        )}

        {state.status === "idle" && (
          <Typography variant='body2' color='text.secondary'>
            Arama başlatılmadı
          </Typography>
        )}

        {(state.status === "error" ||
          state.status === "timeout" ||
          state.status === "captcha_blocked") && (
          <Stack direction='row' spacing={1} alignItems='center'>
            <ErrorOutlineIcon fontSize='small' color='error' />
            <Typography variant='body2' color='error'>
              {state.result?.error ?? state.status}
            </Typography>
          </Stack>
        )}

        {state.status === "ok" && state.result && (
          <>
            {state.result.items.length === 0 ? (
              <Typography variant='body2' color='text.secondary'>
                Sonuç bulunamadı
              </Typography>
            ) : (
              <Stack divider={<Divider />}>
                {state.result.items.slice(0, 8).map((item) => (
                  <ItemRow key={item.id} item={item} />
                ))}
              </Stack>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
