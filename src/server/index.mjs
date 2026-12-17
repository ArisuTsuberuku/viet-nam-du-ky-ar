import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { NativeWsBridge } from './NativeWsBridge.mjs';
import { RoomManager } from './RoomManager.mjs';
import { SocketServer } from './SocketServer.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PUBLIC_DIR = path.resolve(__dirname, '../../public');
const DATA_DIR = path.resolve(__dirname, '../../data');
const ENGINE_DIR = path.resolve(__dirname, '../engine');
const PRESET_FILE = path.resolve(__dirname, '../../art/preset.json');
const ALLOWED_DATA_FILES = new Set([
  'board_graph.json',
  'journey_cards.json',
  'landmarks_lore.json'
]);
const ALLOWED_ENGINE_FILES = new Set([
  'GraphBoardCore.mjs',
  'GraphGameEngineCore.mjs',
  'LocalClientCore.mjs'
]);

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon'
};

export function createMonopolyWebServer(options = {}) {
  const roomManager = new RoomManager();
  const wsBridge = new NativeWsBridge();
  const socketServer = new SocketServer(wsBridge, roomManager, options.socketOptions || {});
  socketServer.attach();

  const httpServer = http.createServer((req, res) => {
    const reqUrl = (req.url || '/').split('?')[0];
    if (reqUrl === '/health') {
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ ok: true, engine: 'Monopoly Viet 3D Web Server v2' }));
      return;
    }

    if (reqUrl === '/art/preset.json') {
      fs.readFile(PRESET_FILE, (err, buf) => {
        if (err) {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Preset Not Found');
          return;
        }
        res.writeHead(200, {
          'Content-Type': 'application/json; charset=utf-8',
          'Cache-Control': 'no-store'
        });
        res.end(buf);
      });
      return;
    }

    if (reqUrl.startsWith('/data/')) {
      const rel = reqUrl.slice('/data/'.length);
      const resolved = path.resolve(DATA_DIR, rel);
      const safeInside = resolved.startsWith(DATA_DIR + path.sep);
      if (!safeInside || !ALLOWED_DATA_FILES.has(rel)) {
        res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Forbidden');
        return;
      }
      fs.readFile(resolved, (err, buf) => {
        if (err) {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Not Found');
          return;
        }
        res.writeHead(200, {
          'Content-Type': MIME_TYPES['.json'],
          'Cache-Control': 'no-store'
        });
        res.end(buf);
      });
      return;
    }

    if (reqUrl.startsWith('/engine/')) {
      const rel = reqUrl.slice('/engine/'.length);
      const resolved = path.resolve(ENGINE_DIR, rel);
      const safeInside = resolved.startsWith(ENGINE_DIR + path.sep);
      if (!safeInside || !ALLOWED_ENGINE_FILES.has(rel)) {
        res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Forbidden');
        return;
      }
      fs.readFile(resolved, (err, buf) => {
        if (err) {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Not Found');
          return;
        }
        res.writeHead(200, {
          'Content-Type': MIME_TYPES['.mjs'],
          'Cache-Control': 'no-store'
        });
        res.end(buf);
      });
      return;
    }

    const relPath = reqUrl === '/' ? 'index.html' : reqUrl.replace(/^\/+/, '');
    const resolved = path.resolve(PUBLIC_DIR, relPath);
    if (resolved !== PUBLIC_DIR && !resolved.startsWith(PUBLIC_DIR + path.sep)) {
      res.writeHead(403);
      res.end('Forbidden');
      return;
    }

    fs.stat(resolved, (err, stat) => {
      if (err || !stat.isFile()) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Not Found');
        return;
      }
      const ext = path.extname(resolved).toLowerCase();
      const isImageAsset = ext === '.webp' || ext === '.png' || ext === '.jpg';
      res.writeHead(200, {
        'Content-Type': MIME_TYPES[ext] || 'application/octet-stream',
        'Cache-Control': isImageAsset ? 'public, max-age=86400' : 'no-store'
      });
      const stream = fs.createReadStream(resolved);
      stream.on('error', () => {
        if (!res.headersSent) {
          res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Read Error');
        } else {
          res.destroy();
        }
      });
      stream.pipe(res);
    });
  });

  wsBridge.attachToHttpServer(httpServer, '/ws');
  return { httpServer, wsBridge, roomManager, socketServer };
}

function getLanAddresses() {
  const result = [];
  const nets = os.networkInterfaces();
  for (const name of Object.keys(nets)) {
    for (const net of nets[name] || []) {
      if (net.family === 'IPv4' && !net.internal) {
        result.push(net.address);
      }
    }
  }
  return result;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === __filename;
if (isMain) {
  const PORT = Number(process.env.PORT) || 3001;
  const { httpServer } = createMonopolyWebServer();
  httpServer.listen(PORT, '0.0.0.0', () => {
    console.log(`\n🎲 Monopoly Việt 3D Web Server đang chạy tại:`);
    console.log(`   - Máy tính này:        http://localhost:${PORT}`);
    for (const ip of getLanAddresses()) {
      console.log(`   - Điện thoại / iPad:   http://${ip}:${PORT}`);
    }
  });
}
