# Recording Kocco

The profile uses recordings of the product's own 3D Kocco. This rig makes them.

```mermaid
flowchart LR
  A[3D Kocco component] --> B[entry.tsx bundle]
  B --> C[record.js, virtual clock]
  C --> D[PNG frames]
  D --> E[pack_kocco.py]
  E --> F[four film sprite sheets]
  F --> G[build_film.py]
```

## Steps

- Needs a checkout of the product repo; `entry.tsx` imports the avatar from it by path.
- Install `react`, `react-dom`, `three`, `@react-three/fiber` and `esbuild`, then bundle `entry.tsx` to `bundle.js`.
- `node record.js <name> <fps> '<timeline>'` writes transparent frames to `frames/<name>`. Use a frame rate that divides 60; the film uses 30.
- `python3 scripts/pack_kocco.py` turns frames into the sprite sheet or a looping WebP.
- `python3 scripts/build_film.py` rebuilds `assets/film.svg`.
