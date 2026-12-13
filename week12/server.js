const http = require('http');
const fs = require('fs');
const path = require('path');
const { add } = require('./src/utils');

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost:3000');

  if (url.pathname === '/api/add') {
    const a = Number(url.searchParams.get('a'));
    const b = Number(url.searchParams.get('b'));

    res.writeHead(200, {
      'Content-Type': 'application/json'
    });

    return res.end(JSON.stringify({
      result: add(a, b)
    }));
  }

  if (url.pathname === '/') {
    res.writeHead(200, {
      'Content-Type': 'text/html; charset=utf-8'
    });

    return res.end(
      fs.readFileSync(path.join(__dirname, 'public/index.html'))
    );
  }

  res.writeHead(404);
  res.end('Not Found');
});

server.listen(3000, () => {
  console.log('Server running at http://localhost:3000');
});
