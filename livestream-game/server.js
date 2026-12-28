// Shows the game at http://localhost:3000 and passes gifts, comments and likes from TikTok to it.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { WebSocketServer } from 'ws';
import { TikTokLink } from './lib/tiktok.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };

export function createServer({ makeConnection, configFile = path.join(here, 'config.json'), retryMs } = {}) {
  const root = path.join(here, 'public');
  const server = http.createServer((req, res) => {
    let p;
    try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { res.writeHead(400).end(); return; }
    const file = path.join(root, p === '/' ? 'index.html' : p);
    if (!file.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404).end('Not found'); return; }
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-cache' }).end(data);
    });
  });
  // Only pages opened from this computer may talk to the game.
  const wss = new WebSocketServer({ server, path: '/live', verifyClient: ({ origin }) => !origin || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin) });
  const send = (e) => { const s = JSON.stringify(e); for (const c of wss.clients) if (c.readyState === 1) c.send(s); };
  const link = new TikTokLink(send, makeConnection, { retryMs });
  let config = {};
  try { config = JSON.parse(fs.readFileSync(configFile, 'utf8')); } catch { /* first start */ }
  wss.on('connection', (ws) => {
    ws.send(JSON.stringify({ t: 'config', config }));
    ws.send(JSON.stringify(link.status));
    ws.on('message', (raw) => {
      let m; try { m = JSON.parse(raw); } catch { return; }
      if (m.t !== 'start') return;
      config = { user: String(m.user ?? '').slice(0, 60), gift1: String(m.gift1 ?? '').slice(0, 60), gift2: String(m.gift2 ?? '').slice(0, 60), seconds: Number(m.seconds) || 40 };
      try { fs.writeFileSync(configFile, JSON.stringify(config, null, 2)); } catch (e) { console.error('Could not save settings:', e.message); }
      if (config.user) link.start(config.user);
    });
  });
  server.on('close', () => link.stop());
  return { server, link, wss };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { TikTokLiveConnection } = await import('tiktok-live-connector');
  const { server } = createServer({ makeConnection: (user) => new TikTokLiveConnection(user, { processInitialData: false }) });
  const port = Number(process.env.PORT) || 3000;
  const url = `http://localhost:${port}`;
  server.on('error', (e) => { console.error(e.code === 'EADDRINUSE' ? `The game is already running: open ${url}` : e.message); process.exit(1); });
  server.listen(port, '127.0.0.1', () => {
    console.log(`\n  Game: ${url}\n  Keep this window open during the stream.\n`);
    if (process.env.NO_BROWSER) return;
    const [cmd, args] = process.platform === 'win32' ? ['cmd', ['/c', 'start', '', url]] : process.platform === 'darwin' ? ['open', [url]] : ['xdg-open', [url]];
    spawn(cmd, args, { stdio: 'ignore', detached: true }).on('error', () => {}).unref();
  });
}
