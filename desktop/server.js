const http = require('http'), fs = require('fs'), path = require('path');
const MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.aac': 'audio/aac', '.ogg': 'audio/ogg',
  '.oga': 'audio/ogg', '.opus': 'audio/ogg', '.wav': 'audio/wav', '.flac': 'audio/flac', '.woff': 'font/woff', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.otf': 'font/otf'};

function make(root) {
  return http.createServer((req, res) => {
    let p;
    try { p = decodeURIComponent(req.url.split('?')[0]); } catch (e) { res.writeHead(400); return res.end(); }
    if (p === '/') p = '/index.html';
    const f = path.normalize(path.join(root, p));
    if (f !== root && !f.startsWith(root + path.sep)) { res.writeHead(403); return res.end(); }
    fs.stat(f, (e, st) => {
      if (e || !st.isFile()) { res.writeHead(404); return res.end(); }
      const h = {'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream',
        'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache'};
      const m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
      if (m && (m[1] || m[2])) {
        let s = m[1] ? +m[1] : st.size - +m[2], en = m[1] && m[2] ? +m[2] : st.size - 1;
        en = Math.min(en, st.size - 1);
        if (s > en || s >= st.size) { res.writeHead(416, {'Content-Range': `bytes */${st.size}`}); return res.end(); }
        res.writeHead(206, {...h, 'Content-Range': `bytes ${s}-${en}/${st.size}`, 'Content-Length': en - s + 1});
        fs.createReadStream(f, {start: s, end: en}).pipe(res);
      } else {
        res.writeHead(200, {...h, 'Content-Length': st.size});
        fs.createReadStream(f).pipe(res);
      }
    });
  });
}

function listen(root, port) {
  return new Promise((ok, no) => {
    const s = make(root);
    s.once('error', no);
    s.listen(port, '127.0.0.1', () => ok(s.address().port));
  });
}
module.exports = {listen};
