"""
Built-in Web Server & Live Status Dashboard untuk Blox Fruits Telegram Notifier.
- 100% Python Standard Library (http.server + threading), tidak perlu install Flask/FastAPI.
- Otomatis mengikat ke PORT dari environment variable (kompatibel penuh dengan Render, Koyeb, Railway, Fly.io).
- Menyediakan endpoint `/health` untuk UptimeRobot / cron-job.org agar server cloud gratis tetap menyala 24/7.
- Menyediakan tampilan Web Dashboard modern di `/` yang menampilkan live Normal & Mirage Stock saat ini.
"""

from __future__ import annotations

import html
import json
import logging
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List

logger = logging.getLogger("web_server")

# Shared runtime status dictionary yang diupdate oleh bot utama
RUNTIME_STATUS: Dict[str, Any] = {
    "bot_username": "Connecting...",
    "started_at": datetime.now(timezone.utc).isoformat(),
    "last_check_at": "Belum dicek",
    "source": "-",
    "subscribers_count": 0,
    "normal_stock": [],
    "mirage_stock": [],
}


def update_web_status(
    *,
    bot_username: str | None = None,
    last_check_at: str | None = None,
    source: str | None = None,
    subscribers_count: int | None = None,
    normal_stock: List[Dict[str, Any]] | None = None,
    mirage_stock: List[Dict[str, Any]] | None = None,
) -> None:
    if bot_username is not None:
        RUNTIME_STATUS["bot_username"] = bot_username
    if last_check_at is not None:
        RUNTIME_STATUS["last_check_at"] = last_check_at
    if source is not None:
        RUNTIME_STATUS["source"] = source
    if subscribers_count is not None:
        RUNTIME_STATUS["subscribers_count"] = subscribers_count
    if normal_stock is not None:
        RUNTIME_STATUS["normal_stock"] = normal_stock
    if mirage_stock is not None:
        RUNTIME_STATUS["mirage_stock"] = mirage_stock


def _render_cards(items: List[Dict[str, Any]]) -> str:
    if not items:
        return '<div class="empty">Menunggu pengambilan data pertama...</div>'
    cards: List[str] = []
    for item in items:
        name = html.escape(str(item.get("name", "")))
        emoji = html.escape(str(item.get("emoji", "🍎")))
        rarity = html.escape(str(item.get("rarity", "Common")))
        beli = int(item.get("beli", 0))
        robux = int(item.get("robux", 0))
        cards.append(
            f"""
            <div class="fruit-row">
              <div class="fruit-left">
                <span class="emoji">{emoji}</span>
                <div>
                  <div class="fname">{name}</div>
                  <div class="frar rar-{rarity.lower()}">{rarity}</div>
                </div>
              </div>
              <div class="fruit-right">
                <div class="fbeli">${beli:,}</div>
                <div class="frobux">R$ {robux:,}</div>
              </div>
            </div>
            """
        )
    return "".join(cards)


def _render_dashboard_html() -> str:
    bot_user = html.escape(str(RUNTIME_STATUS.get("bot_username", "Unknown")))
    last_check = html.escape(str(RUNTIME_STATUS.get("last_check_at", "-")))
    source = html.escape(str(RUNTIME_STATUS.get("source", "-")))
    subs = int(RUNTIME_STATUS.get("subscribers_count", 0))
    normal_html = _render_cards(RUNTIME_STATUS.get("normal_stock", []))
    mirage_html = _render_cards(RUNTIME_STATUS.get("mirage_stock", []))

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="refresh" content="60" />
  <title>Blox Fruits Notifier — @{bot_user}</title>
  <style>
    :root {{
      --bg: #0b1020;
      --card: #141c33;
      --border: #243156;
      --text: #eef2ff;
      --muted: #94a3b8;
      --green: #22c55e;
      --blue: #38bdf8;
      --purple: #c084fc;
      --gold: #facc15;
      --red: #f87171;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: radial-gradient(circle at top, #172554 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      padding: 2rem 1rem;
    }}
    .container {{ max-width: 920px; margin: 0 auto; }}
    .header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
      background: rgba(20, 28, 51, 0.85);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.25rem 1.5rem;
      margin-bottom: 1.5rem;
    }}
    .title h1 {{ font-size: 1.35rem; margin-bottom: 0.25rem; }}
    .title p {{ color: var(--muted); font-size: 0.9rem; }}
    .badge-live {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      background: rgba(34, 197, 94, 0.15);
      color: var(--green);
      border: 1px solid rgba(34, 197, 94, 0.35);
      padding: 0.45rem 0.9rem;
      border-radius: 999px;
      font-weight: 600;
      font-size: 0.85rem;
    }}
    .dot {{
      width: 9px; height: 9px; border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 8px var(--green);
    }}
    .meta {{
      display: flex; flex-wrap: wrap; gap: 0.75rem 1.5rem;
      color: var(--muted); font-size: 0.85rem; margin-bottom: 1.25rem;
      padding: 0 0.25rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 1.25rem;
    }}
    .board {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
    }}
    .board-head {{
      padding: 1rem 1.25rem;
      border-bottom: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center;
    }}
    .board-head.normal {{ background: linear-gradient(90deg, rgba(56,189,248,0.18), transparent); }}
    .board-head.mirage {{ background: linear-gradient(90deg, rgba(192,132,252,0.22), transparent); }}
    .board-head h2 {{ font-size: 1.05rem; }}
    .board-head span {{ font-size: 0.78rem; color: var(--muted); }}
    .fruit-row {{
      display: flex; justify-content: space-between; align-items: center;
      padding: 0.8rem 1.25rem;
      border-bottom: 1px solid rgba(36, 49, 86, 0.55);
    }}
    .fruit-row:last-child {{ border-bottom: none; }}
    .fruit-left {{ display: flex; align-items: center; gap: 0.75rem; }}
    .emoji {{ font-size: 1.45rem; }}
    .fname {{ font-weight: 600; font-size: 0.95rem; }}
    .frar {{ font-size: 0.75rem; font-weight: 600; }}
    .rar-common {{ color: #cbd5e1; }}
    .rar-uncommon {{ color: var(--blue); }}
    .rar-rare {{ color: var(--purple); }}
    .rar-legendary {{ color: var(--gold); }}
    .rar-mythical {{ color: var(--red); }}
    .fruit-right {{ text-align: right; }}
    .fbeli {{ font-weight: 700; color: #4ade80; font-size: 0.9rem; }}
    .frobux {{ font-size: 0.75rem; color: var(--muted); }}
    .empty {{ padding: 1.5rem; color: var(--muted); font-size: 0.9rem; text-align: center; }}
    a.tg-btn {{
      color: #fff; background: #0284c7; text-decoration: none;
      padding: 0.45rem 0.9rem; border-radius: 8px; font-size: 0.85rem; font-weight: 600;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="title">
        <h1>🍎 Blox Fruits Telegram Stock Notifier</h1>
        <p>Bot Aktif: <strong>@{bot_user}</strong> • Penerima Terdaftar: <strong>{subs}</strong> chat</p>
      </div>
      <div style="display:flex; gap:0.6rem; align-items:center;">
        <span class="badge-live"><span class="dot"></span> 24/7 ONLINE</span>
        <a class="tg-btn" href="https://t.me/{bot_user}" target="_blank">Buka Telegram</a>
      </div>
    </div>

    <div class="meta">
      <span>🕒 Cek Terakhir: <strong>{last_check}</strong></span>
      <span>📡 Sumber Data: <strong>{source}</strong></span>
      <span>🔗 Health Endpoint: <code>/health</code></span>
    </div>

    <div class="grid">
      <div class="board">
        <div class="board-head normal">
          <h2>🏪 Normal Dealer Stock</h2>
          <span>Reset tiap 4 jam</span>
        </div>
        {normal_html}
      </div>

      <div class="board">
        <div class="board-head mirage">
          <h2>🏝️ Mirage Island Stock</h2>
          <span>Reset tiap 2 jam</span>
        </div>
        {mirage_html}
      </div>
    </div>
  </div>
</body>
</html>"""


class StatusRequestHandler(BaseHTTPRequestHandler):
    def do_HEAD(self) -> None:
        """Penting untuk UptimeRobot gratis yang sering memakai metode HEAD request!"""
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in ("/health", "/ping"):
            payload = json.dumps(
                {
                    "ok": True,
                    "status": "online",
                    "bot": RUNTIME_STATUS.get("bot_username"),
                    "last_check_at": RUNTIME_STATUS.get("last_check_at"),
                    "source": RUNTIME_STATUS.get("source"),
                }
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if path == "/api/stock":
            payload = json.dumps(RUNTIME_STATUS, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        body = _render_dashboard_html().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        # Redam log spam setiap kali UptimeRobot melakukan ping /health
        return


def start_background_web_server(port: int, host: str = "0.0.0.0") -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), StatusRequestHandler)
    thread = threading.Thread(
        target=server.serve_forever,
        name="WebStatusServer",
        daemon=True,
    )
    thread.start()
    logger.info("🌐 Web Server & Live Dashboard aktif di http://%s:%d (Healthcheck: /health)", host, port)
    return server
