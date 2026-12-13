// Records the 3D Kocco with a virtual clock, so every frame is exact however slow the machine is.
// usage: node record.js <name> <fps> '<json timeline>'   timeline: [[seconds, "mood:waving" | "emit:poke" | "end"], ...]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [name, fpsArg, timelineArg] = process.argv.slice(2);
  const fps = Number(fpsArg);
  const timeline = JSON.parse(timelineArg);
  const end = timeline.find(([, what]) => what === 'end')[0];
  const out = path.join(__dirname, 'frames', name);
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });

  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1 });
  page.on('pageerror', error => console.log('pageerror', String(error).slice(0, 200)));
  await page.addInitScript(() => {
    let now = 0, id = 0, queue = [];
    const start = Date.now();
    performance.now = () => now;
    Date.now = () => start + now;
    window.requestAnimationFrame = callback => { queue.push([++id, callback]); return id; };
    window.cancelAnimationFrame = handle => { queue = queue.filter(entry => entry[0] !== handle); };
    window.__step = ms => { now += ms; const run = queue; queue = []; for (const [, callback] of run) { try { callback(now); } catch (error) { console.error(error); } } };
    window.__grab = () => document.querySelector('#k canvas').toDataURL('image/png');
  });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.waitForFunction(() => window.__ready && document.querySelector('#k canvas'), null, { timeout: 30000 });
  // settle: two virtual seconds so shaders compile and the idle pose is reached
  for (let i = 0; i < 120; i++) { await page.evaluate(() => window.__step(1000 / 60)); if (i % 30 === 0) await page.waitForTimeout(60); }

  const sub = 60 / fps;
  let frame = 0, next = 0;
  for (let tick = 0; tick <= end * 60; tick++) {
    const t = tick / 60;
    while (next < timeline.length && timeline[next][0] <= t) {
      const what = timeline[next][1];
      if (what.startsWith('mood:')) { await page.evaluate(mood => window.__setMood(mood), what.slice(5)); await page.waitForTimeout(30); }
      if (what.startsWith('emit:')) await page.evaluate(reaction => window.__emit(reaction), what.slice(5));
      next++;
    }
    if (tick % sub === 0 && t < end) {
      const data = await page.evaluate(() => { window.__step(1000 / 60); return window.__grab(); });
      fs.writeFileSync(path.join(out, String(frame++).padStart(4, '0') + '.png'), Buffer.from(data.split(',')[1], 'base64'));
    } else await page.evaluate(() => window.__step(1000 / 60));
  }
  console.log(name, frame, 'frames');
  await browser.close();
})();
