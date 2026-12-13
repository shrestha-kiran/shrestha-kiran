#!/usr/bin/env node
// Draws the profile's island: worldofaiagent as a small world. A website goes
// in, it becomes a business book, a presenter makes posts and they go out daily.
// The island stands while worldofaiagent.com answers and fades to dashed
// outlines when it does not.
// Usage: node scripts/build-world.mjs [outDir]
// Preview without the network: WORLD_OFFLINE=1 WORLD_UP=1 node scripts/build-world.mjs out
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const OUT = process.argv[2] ?? "dist";
const SITE = "https://www.worldofaiagent.com";

// Each building is one part of the product, named in the product's own words.
const PROJECTS = [
  { id: "woaa", name: "worldofaiagent" },
  { id: "ireland", name: "Your website" },
  { id: "quant", name: "Business book" },
  { id: "foundry", name: "AI presenter" },
  { id: "bite", name: "Daily posts" },
];

async function answers() {
  if (process.env.WORLD_OFFLINE) return Boolean(process.env.WORLD_UP);
  try {
    const res = await fetch(SITE, { redirect: "follow", signal: AbortSignal.timeout(10_000) });
    return res.status < 400;
  } catch {
    return false;
  }
}

// ---- isometric projection -------------------------------------------------
const W = 880, H = 600, OX = 440, OY = 178, TW = 64, TH = 32, ZH = 30;
const P = (x, y, z = 0) => [OX + ((x - y) * TW) / 2, OY + ((x + y) * TH) / 2 - z * ZH];
const pts = (list) => list.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
const poly = (list, fill, extra = "") => `<polygon points="${pts(list)}" fill="${fill}"${extra}/>`;
const noise = (i, j, s = 1) => {
  const n = Math.sin(i * 127.1 * s + j * 311.7 + s * 74.7) * 43758.5453;
  return n - Math.floor(n);
};

// A box drawn as its three visible faces.
function box(b, c) {
  const { x0, y0, x1, y1, z0 = 0, z1 } = b;
  return (
    poly([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], c.left) +
    poly([P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0), P(x1, y0, z0)], c.right) +
    poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], c.top)
  );
}
function roof(b, h, c) {
  const { x0, y0, x1, y1, z1 } = b;
  const apex = P((x0 + x1) / 2, (y0 + y1) / 2, z1 + h);
  return poly([P(x0, y1, z1), P(x1, y1, z1), apex], c.left) + poly([P(x1, y0, z1), P(x1, y1, z1), apex], c.right);
}
// Windows on the left (y = y1) and right (x = x1) faces.
function windows(b, cols, rows, fill) {
  const { x0, y0, x1, y1, z0 = 0, z1 } = b;
  let s = "";
  const cw = (x1 - x0) / cols, ch = (y1 - y0) / cols, rh = (z1 - z0) / rows;
  for (let r = 0; r < rows; r++) {
    const za = z0 + r * rh + rh * 0.3, zb = z0 + r * rh + rh * 0.78;
    for (let k = 0; k < cols; k++) {
      const xa = x0 + k * cw + cw * 0.25, xb = x0 + k * cw + cw * 0.75;
      s += poly([P(xa, y1, zb), P(xb, y1, zb), P(xb, y1, za), P(xa, y1, za)], fill);
      const ya = y0 + k * ch + ch * 0.25, yb = y0 + k * ch + ch * 0.75;
      s += poly([P(x1, ya, zb), P(x1, yb, zb), P(x1, yb, za), P(x1, ya, za)], fill, ' opacity="0.8"');
    }
  }
  return s;
}
function ghost(b, c) {
  const { x0, y0, x1, y1, z1 } = b;
  const a = ` fill="${c.ghostFill}" stroke="${c.ghost}" stroke-width="1.5" stroke-dasharray="5 5" stroke-linejoin="round"`;
  const f = (l) => `<polygon points="${pts(l)}"${a}/>`;
  return (
    f([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, 0), P(x0, y1, 0)]) +
    f([P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, 0), P(x1, y0, 0)]) +
    f([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)])
  );
}

// ---- the plan of the island ----------------------------------------------
// `top` is the highest point of the finished building, where its name tag hangs.
const PLOTS = {
  woaa: { x0: 2.5, y0: 2.5, x1: 4.5, y1: 4.5, z1: 4.6, top: 7.5 },
  ireland: { x0: 1.9, y0: 5.7, x1: 3.4, y1: 7.2, z1: 1.2, top: 2.2 },
  quant: { x0: 5.7, y0: 1.9, x1: 7.2, y1: 3.4, z1: 3.2, top: 3.2 },
  foundry: { x0: 5.9, y0: 7.6, x1: 7.1, y1: 8.8, z1: 1.3, top: 2.8, dx: -40 },
  bite: { x0: 7.6, y0: 5.9, x1: 8.8, y1: 7.1, z1: 1.1, top: 2.0, dx: 44 },
};
// Agents leave from the square in front of the tower and walk to each open site.
const HOME = [5, 5];
const ROUTES = {
  ireland: [HOME, [5, 6.45], [3.95, 6.45]],
  quant: [HOME, [6.45, 5], [6.45, 3.95]],
  foundry: [HOME, [5, 8.2]],
  bite: [HOME, [8.2, 5]],
};
const ROADS = [
  [4.7, 1.2, 5.3, 8.8], [1.2, 4.7, 8.8, 5.3], [3.4, 6.2, 4.7, 6.7], [6.2, 3.4, 6.7, 4.7],
  [5.3, 7.95, 5.9, 8.45], [7.95, 5.3, 8.45, 5.9], [4.4, 4.4, 5.6, 5.6],
];
const TREES = [[1.6, 3.6], [3.6, 1.5], [1.3, 4.3], [4.2, 1.2], [2.0, 2.4], [5.9, 1.1], [1.1, 5.9], [8.4, 2.6], [8.6, 4.1], [2.3, 8.3], [4.1, 8.7], [7.7, 7.7]];
// Everything nearer the viewer than this is drawn over the agents.
const FRONT = 10.7;

const THEMES = {
  light: {
    ink: "#1F2340", sub: "#5A6078", pill: "#FFFFFF", pillStroke: "#1F2340",
    grassA: "#8FD4A8", grassB: "#84CB9E", soil: { left: "#B97A56", right: "#9C6446" }, rock: { left: "#85768A", right: "#6A5D70" },
    road: "#F6E7C8", wall: { top: "#FFFFFF", left: "#F6EEE2", right: "#DACFC0" }, wallAlt: { top: "#EEF1FF", left: "#DDE2FB", right: "#BFC6EC" },
    window: "#4C6FE0", coral: { top: "#FF8A7F", left: "#FF6B5E", right: "#D9534A" }, green: { left: "#2FA36B", right: "#23835A" },
    tree: { left: "#3FAE78", right: "#2E8F64" }, trunk: "#8A5A44", water: "#6CB8F5", waterShine: "#C4E4FF",
    ghost: "#6B7089", ghostFill: "rgba(107,112,137,0.08)", up: "#1E9A63", sky: "#DCE6F7", agent: "#FF6B5E", shadow: "rgba(31,35,64,0.18)",
  },
  dark: {
    ink: "#E8EAFF", sub: "#9AA0C8", pill: "#1B1E3C", pillStroke: "#8088C8",
    grassA: "#2C6E6A", grassB: "#296763", soil: { left: "#6B4A57", right: "#54394A" }, rock: { left: "#3A3350", right: "#2C2640" },
    road: "#3F8A84", wall: { top: "#646BA6", left: "#474C80", right: "#363A66" }, wallAlt: { top: "#5A6096", left: "#3E4274", right: "#2F325A" },
    window: "#FFD166", coral: { top: "#FF8A7F", left: "#F0685F", right: "#C24C47" }, green: { left: "#35A77E", right: "#278062" },
    tree: { left: "#2F9478", right: "#23745F" }, trunk: "#5B3F52", water: "#2C63B8", waterShine: "#6FA4EE",
    ghost: "#8A90B8", ghostFill: "rgba(138,144,184,0.10)", up: "#5EE0A0", sky: "#C9CEF5", agent: "#FF7A6E", shadow: "rgba(0,0,0,0.35)",
  },
};

function island(c) {
  const tiles = [];
  for (let i = 0; i < 10; i++) for (let j = 0; j < 10; j++) {
    const d = Math.hypot(i + 0.5 - 5, j + 0.5 - 5);
    if (d < 5.0 + (noise(i, j) - 0.5) * 0.7) tiles.push({ i, j, d });
  }
  tiles.sort((a, b) => a.i + a.j - (b.i + b.j));
  let s = "";
  for (const { i, j, d } of tiles) {
    const depth = Math.max(1, Math.round((0.6 + (5.3 - d) * 0.95 * (0.55 + noise(i, j, 2) * 0.8)) * 2) / 2);
    const cell = { x0: i, y0: j, x1: i + 1, y1: j + 1 };
    s += box({ ...cell, z0: -depth, z1: -0.45 }, { ...c.rock, top: c.rock.left });
    s += box({ ...cell, z0: -0.45, z1: 0 }, { ...c.soil, top: (i + j) % 2 ? c.grassA : c.grassB });
  }
  for (const [x0, y0, x1, y1] of ROADS) s += poly([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], c.road);
  const [px, py] = P(3.3, 8.0);
  s += `<ellipse cx="${px}" cy="${py}" rx="30" ry="15" fill="${c.water}"/><ellipse cx="${px - 6}" cy="${py - 3}" rx="11" ry="4" fill="${c.waterShine}" opacity="0.7"/>`;
  return s;
}

function tree([x, y], c) {
  const h = 1.0 + noise(x, y, 3) * 0.7, r = 0.3;
  const [tx, ty] = P(x, y), apex = P(x, y, h + 0.3);
  const l = P(x - r, y + r, 0.3), m = P(x + r, y + r, 0.3), rr = P(x + r, y - r, 0.3);
  return `<line x1="${tx}" y1="${ty}" x2="${tx}" y2="${ty - 0.4 * ZH}" stroke="${c.trunk}" stroke-width="3.5" stroke-linecap="round"/>` +
    poly([l, m, apex], c.tree.left) + poly([m, rr, apex], c.tree.right);
}

function building(id, up, c) {
  const b = PLOTS[id];
  if (!up) return ghost(b, c);
  const mid = [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2];
  if (id === "woaa") {
    const tier = { x0: 3, y0: 3, x1: 4, y1: 4, z0: b.z1, z1: b.z1 + 1.6 };
    const [ax, ay] = P(3.5, 3.5, tier.z1), [bx, by] = P(3.5, 3.5, tier.z1 + 1.3);
    return box(b, c.wall) + windows(b, 4, 6, c.window) + box(tier, c.wallAlt) + windows(tier, 2, 2, c.window) +
      `<line x1="${ax}" y1="${ay}" x2="${bx}" y2="${by}" stroke="${c.ink}" stroke-width="2"/>` +
      `<circle class="ring" cx="${bx}" cy="${by}" r="6" fill="none" stroke="${c.agent}" stroke-width="1.5"/>` +
      `<circle class="ring late" cx="${bx}" cy="${by}" r="6" fill="none" stroke="${c.agent}" stroke-width="1.5"/>` +
      `<circle cx="${bx}" cy="${by}" r="4.5" fill="${c.agent}"/>`;
  }
  if (id === "ireland") return box(b, c.wall) + windows(b, 2, 1, c.window) + roof(b, 1.0, c.green);
  if (id === "quant") {
    const [dx, dy] = P(mid[0], mid[1], b.z1);
    return box(b, c.wallAlt) + windows(b, 3, 5, c.window) +
      `<path d="M${dx - 14} ${dy + 2} l7 -5 l6 3 l8 -9 l7 2" fill="none" stroke="${c.agent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  if (id === "foundry") {
    const stack = { x0: 6.1, y0: 7.8, x1: 6.5, y1: 8.2, z0: b.z1, z1: b.z1 + 1.5 };
    const [sx, sy] = P(6.3, 8.0, stack.z1);
    const puffs = [0, 1, 2].map((n) => `<circle class="puff p${n}" cx="${sx}" cy="${sy - 4}" r="5" fill="${c.sky}"/>`).join("");
    return box(b, c.wall) + windows(b, 3, 1, c.window) + box(stack, c.coral) + puffs;
  }
  return box(b, c.wall) + windows(b, 2, 1, c.window) + roof(b, 0.9, c.coral);
}

function label(p, up, c) {
  const b = PLOTS[p.id];
  const cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2;
  const [x0, y] = P(cx, cy, b.top + 0.8);
  const x = x0 + (b.dx ?? 0);
  const [, y2] = P(cx, cy, up ? b.top : b.z1);
  const live = p.id === "woaa";
  const w = p.name.length * 7.7 + (live ? 34 : 22);
  const dot = !live ? "" : up
    ? `<circle cx="${x - w / 2 + 13}" cy="${y}" r="4" fill="${c.up}"/>`
    : `<circle cx="${x - w / 2 + 13}" cy="${y}" r="3.5" fill="none" stroke="${c.ghost}" stroke-width="1.5"/>`;
  return `<line x1="${x}" y1="${y + 12}" x2="${x0}" y2="${y2}" stroke="${c.pillStroke}" stroke-width="1.2" opacity="0.7"/>` +
    `<rect x="${x - w / 2}" y="${y - 12}" width="${w}" height="24" rx="12" fill="${c.pill}" stroke="${c.pillStroke}" stroke-width="1.2"/>` + dot +
    `<text x="${x + (live ? 8 : 0)}" y="${y + 4.5}" text-anchor="middle" font-size="13.5" font-weight="600" fill="${up ? c.ink : c.sub}">${p.name}</text>`;
}

function agent(id, n, c) {
  const route = ROUTES[id];
  const d = route.map(([x, y], k) => `${k ? "L" : "M"}${P(x, y).map((v) => v.toFixed(1)).join(" ")}`).join(" ");
  const len = route.slice(1).reduce((a, q, k) => a + Math.hypot(q[0] - route[k][0], q[1] - route[k][1]), 0);
  return `<g class="agent" style="offset-path:path('${d}');animation-duration:${(len * 1.5).toFixed(1)}s;animation-delay:-${(n * 2.3).toFixed(1)}s">` +
    `<ellipse cx="0" cy="0" rx="5.5" ry="2.5" fill="${c.shadow}"/><circle cx="0" cy="-7" r="5.5" fill="${c.agent}"/>` +
    `<circle cx="2" cy="-8" r="1.7" fill="#FFFFFF"/></g>`;
}

function sky(theme, c) {
  if (theme === "dark") {
    let s = "";
    for (let k = 0; k < 38; k++) {
      const x = noise(k, 3, 5) * W, y = noise(k, 9, 7) * 330;
      if (Math.abs(x - OX) < 300 - y * 0.2 && y > 120) continue;
      s += `<circle class="star" style="animation-delay:-${(noise(k, 1, 9) * 4).toFixed(1)}s" cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${(0.8 + noise(k, 2, 4) * 1.1).toFixed(1)}" fill="${c.sky}"/>`;
    }
    return s;
  }
  const cloud = (x, y, k, cls) => `<g class="cloud ${cls}" fill="${c.sky}"><rect x="${x}" y="${y}" width="${96 * k}" height="${22 * k}" rx="${11 * k}"/><rect x="${x + 22 * k}" y="${y - 13 * k}" width="${52 * k}" height="${26 * k}" rx="${13 * k}"/></g>`;
  return cloud(70, 120, 1, "a") + cloud(690, 80, 0.8, "b") + cloud(730, 330, 0.65, "a") + cloud(60, 360, 0.6, "b");
}

function draw(theme, status, stamp) {
  const c = THEMES[theme];
  const up = (id) => status[id];
  const things = [
    ...PROJECTS.map((p) => ({ k: PLOTS[p.id].x1 + PLOTS[p.id].y1, s: building(p.id, up(p.id), c) })),
    ...TREES.map((t) => ({ k: t[0] + t[1], s: tree(t, c) })),
  ].sort((a, b) => a.k - b.k);
  const agents = PROJECTS.filter((p) => ROUTES[p.id] && up(p.id) && up("woaa")).map((p, n) => agent(p.id, n, c)).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="worldofaiagent drawn as a floating island: your website, the business book, an AI presenter and daily posts around a central tower.">
<style>
text{font-family:ui-rounded,'SF Pro Rounded','Nunito','Segoe UI',system-ui,-apple-system,sans-serif}
.float{animation:bob 7s ease-in-out infinite alternate}
.agent{offset-rotate:0deg;animation:walk 9s ease-in-out infinite alternate}
.ring{transform-box:fill-box;transform-origin:center;animation:ping 2.8s ease-out infinite}
.ring.late{animation-delay:-1.4s}
.puff{transform-box:fill-box;transform-origin:center;animation:rise 4.5s linear infinite}
.puff.p1{animation-delay:-1.5s}.puff.p2{animation-delay:-3s}
.star{animation:twinkle 4s ease-in-out infinite alternate}
.cloud{animation:drift 16s ease-in-out infinite alternate}.cloud.b{animation-duration:22s;animation-direction:alternate-reverse}
@keyframes bob{from{transform:translateY(-5px)}to{transform:translateY(5px)}}
@keyframes walk{from{offset-distance:0%}to{offset-distance:100%}}
@keyframes ping{from{transform:scale(1);opacity:.9}to{transform:scale(4.2);opacity:0}}
@keyframes rise{from{transform:translateY(0) scale(.6);opacity:.85}to{transform:translateY(-46px) scale(1.7);opacity:0}}
@keyframes twinkle{from{opacity:.25}to{opacity:1}}
@keyframes drift{from{transform:translateX(-14px)}to{transform:translateX(14px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
${sky(theme, c)}
<g class="float">
${island(c)}
${things.filter((t) => t.k < FRONT).map((t) => t.s).join("\n")}
${agents}
${things.filter((t) => t.k >= FRONT).map((t) => t.s).join("\n")}
${PROJECTS.map((p) => label(p, up(p.id), c)).join("\n")}
</g>
<text x="${W / 2}" y="${H - 14}" text-anchor="middle" font-size="13" fill="${c.sub}">worldofaiagent.com ${status.woaa ? "is answering" : "is not answering"}, checked ${stamp} UTC</text>
</svg>
`;
}

const live = await answers();
const status = Object.fromEntries(PROJECTS.map((p) => [p.id, live]));
const stamp = new Date().toISOString().slice(0, 16).replace("T", " ");
mkdirSync(OUT, { recursive: true });
for (const theme of ["light", "dark"]) writeFileSync(join(OUT, `world-${theme}.svg`), draw(theme, status, stamp));
console.log(status);
