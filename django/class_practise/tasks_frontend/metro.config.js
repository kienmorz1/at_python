// Dev-server proxy: forwards /api/* to the Django backend so the web app is
// same-origin with the API (no CORS configuration needed in Django).
// Target can be changed with DJANGO_URL, e.g. DJANGO_URL=http://127.0.0.1:8001
const { getDefaultConfig } = require("expo/metro-config");
const http = require("http");
const https = require("https");

const config = getDefaultConfig(__dirname);
const target = new URL(process.env.DJANGO_URL || "http://127.0.0.1:8000");
const client = target.protocol === "https:" ? https : http;

config.server = config.server || {};
const previous = config.server.enhanceMiddleware;
config.server.enhanceMiddleware = (middleware, server) => {
  const base = previous ? previous(middleware, server) : middleware;
  return (req, res, next) => {
    if (!req.url.startsWith("/api/")) return base(req, res, next);
    const upstream = client.request(
      {
        protocol: target.protocol,
        hostname: target.hostname,
        port: target.port,
        path: req.url,
        method: req.method,
        headers: { ...req.headers, host: target.host },
      },
      (up) => {
        res.writeHead(up.statusCode || 502, up.headers);
        up.pipe(res);
      },
    );
    upstream.on("error", (err) => {
      res.writeHead(502, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ detail: `Cannot reach Django at ${target.origin}: ${err.message}` }));
    });
    req.pipe(upstream);
  };
};

module.exports = config;
