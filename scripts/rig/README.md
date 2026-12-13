# Recording Kocco

The profile uses recordings of the product's own 3D Kocco. This rig makes them.

```mermaid
flowchart LR
  A[3D Kocco component] --> B[entry.tsx bundle]
  B --> C[record.js, virtual clock]
  C --> D[PNG frames]
  D --> E[pack_kocco.py]
  E --> F[film sprite sheet and mood strips]
  F --> G[build_film.py and build_moods.py]
  H[visitor issue or hourly run] --> I[kocco_live.py]
  I --> J[status card and README block]
```

## Steps

- Needs a checkout of the product repo; `entry.tsx` imports the avatar from it by path.
- Install `react`, `react-dom`, `three`, `@react-three/fiber` and `esbuild`, then bundle `entry.tsx` to `bundle.js`.
- `node record.js <name> <fps> '<timeline>'` writes transparent frames to `frames/<name>`. Use a frame rate that divides 60; the film uses 30.
- `python3 scripts/pack_kocco.py` turns frames into the sprite sheet or a looping WebP.
- `python3 scripts/build_film.py` rebuilds `assets/film.svg`.
- `python3 scripts/build_moods.py` rebuilds the six mood cards, `assets/kocco-<mood>.svg`.

## Live Kocco

- `.github/workflows/kocco.yml` runs `scripts/kocco_live.py` when a visitor opens an issue titled `kocco|<action>`, and once an hour.
- State is `data/kocco.json`; the script rewrites `assets/status.svg` and the block between the kocco markers in `README.md`.
- Kocco keeps a visitor's mood for an hour, then sleeps from 23:00 to 07:00 in the timezone set in the script.
