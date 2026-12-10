"""
Blox Fruits Stock Notifier (Normal Shop & Mirage Shop) -> Telegram Bot.

Fitur Utama:
- Deteksi otomatis setiap ada pergantian buah di Normal Stock (4 jam) & Mirage Stock (2 jam).
- Mengirim seluruh daftar buah terbaru + HIGHLIGHT KHUSUS jika ada buah di Wishlist Anda!
- Tidak perlu repot cari Chat ID manual: cukup jalankan bot dan kirim /start ke bot Anda di Telegram.
- Perintah interaktif di chat Telegram:
  /start          - Daftarkan chat untuk menerima notifikasi otomatis & lihat stock sekarang
  /stock          - Cek seluruh stock saat ini (Normal & Mirage)
  /normal         - Cek Normal Stock saja
  /mirage         - Cek Mirage Stock saja
  /wishlist       - Lihat daftar buah incaran (Wishlist)
  /add <buah>     - Tambah buah ke Wishlist (contoh: /add Kitsune, Buddha, Portal)
  /remove <buah>  - Hapus buah dari Wishlist (contoh: /remove Portal)
  /fruits         - Lihat daftar semua nama buah yang tersedia
  /stop           - Berhenti menerima notifikasi otomatis
  /help           - Panduan perintah bot
"""

from __future__ import annotations

import argparse
import html
import json
import logging
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from multi_notifier import notify_extra_channels
from stock_fetcher import (
    FRUIT_CATALOG,
    FruitItem,
    ShopStock,
    fetch_best_stock,
    get_next_reset_countdowns,
)
from web_server import start_background_web_server, update_web_status

BASE_DIR = Path(__file__).resolve().parent
STATE_FILE = BASE_DIR / "state.json"

DEFAULT_WISHLIST = ["Kitsune", "Dragon", "Leopard", "Yeti", "Gas", "Dough", "Buddha", "Portal"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("notif_fruit")


def load_env_file(env_path: Path) -> None:
    """Membaca file .env secara native tanpa perlu install library tambahan."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = val


def load_state(default_chat_id: Optional[str] = None) -> Dict[str, Any]:
    state: Dict[str, Any] = {
        "subscribers": [],
        "wishlists": {},
        "last_normal_sig": [],
        "last_mirage_sig": [],
        "last_update_id": 0,
    }
    if STATE_FILE.exists():
        try:
            loaded = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                state.update(loaded)
        except Exception as exc:
            logger.warning("Gagal membaca state.json, membuat baru: %s", exc)

    if default_chat_id:
        cid = str(default_chat_id).strip()
        if cid and cid not in [str(x) for x in state["subscribers"]]:
            state["subscribers"].append(cid)
        if cid and cid not in state["wishlists"]:
            state["wishlists"][cid] = list(DEFAULT_WISHLIST)

    return state


def save_state(state: Dict[str, Any]) -> None:
    tmp_path = STATE_FILE.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_path.replace(STATE_FILE)


def get_user_wishlist(state: Dict[str, Any], chat_id: str) -> List[str]:
    wishlists = state.setdefault("wishlists", {})
    cid = str(chat_id)
    if cid not in wishlists:
        wishlists[cid] = list(DEFAULT_WISHLIST)
        save_state(state)
    return wishlists[cid]


def match_catalog_fruit(raw_name: str) -> Optional[str]:
    cleaned = raw_name.strip().lower()
    if not cleaned:
        return None
    for name in FRUIT_CATALOG:
        if name.lower() == cleaned:
            return name
    # Partial match (misal ketik "rex" -> "T-Rex")
    for name in FRUIT_CATALOG:
        if cleaned in name.lower():
            return name
    return None


def format_fruit_line(
    item: FruitItem,
    wishlist_lower: Set[str],
) -> str:
    is_wish = item.name.lower() in wishlist_lower
    beli_str = f"${item.beli:,}" if item.beli else "-"
    robux_str = f" • R${item.robux:,}" if item.robux else ""
    name_esc = html.escape(item.name)
    rar_esc = html.escape(item.rarity)

    if is_wish:
        return (
            f"🔥🎯 <b><u>{name_esc.upper()}</u></b> {item.emoji} "
            f"<i>({rar_esc})</i> — <b>{beli_str}</b>{robux_str} ⭐️ <b>[WISHLIST!]</b>"
        )
    return (
        f"{item.rarity_icon} <b>{name_esc}</b> {item.emoji} "
        f"<i>({rar_esc})</i> — <code>{beli_str}</code>{robux_str}"
    )


def format_shop_section(
    title: str,
    icon: str,
    reset_info: str,
    items: List[FruitItem],
    wishlist_lower: Set[str],
    hide_always_in_stock: bool = False,
) -> str:
    lines = [f"{icon} <b>{html.escape(title)}</b> <i>({html.escape(reset_info)})</i>"]
    if not items:
        lines.append("  <i>⚠️ Data sedang belum tersedia dari tracker.</i>")
        return "\n".join(lines)

    filtered = [
        x
        for x in items
        if not (hide_always_in_stock and x.name.lower() in ("rocket", "spin"))
    ]
    if not filtered:
        filtered = items

    for item in filtered:
        lines.append("  " + format_fruit_line(item, wishlist_lower))

    if hide_always_in_stock:
        lines.append("  <i>(+ Rocket & Spin selalu tersedia)</i>")

    return "\n".join(lines)


def build_stock_message(
    stock: ShopStock,
    wishlist: List[str],
    header_title: str = "📦 LIVE STOCK BLOX FRUITS SAAT INI",
    show_normal: bool = True,
    show_mirage: bool = True,
    hide_always_in_stock: bool = False,
) -> str:
    wishlist_lower = {w.lower() for w in wishlist}
    normal_cd, mirage_cd = get_next_reset_countdowns()

    # Cek buah wishlist yang sedang muncul di shop yang ditampilkan
    hits: List[str] = []
    if show_normal:
        for f in stock.normal:
            if f.name.lower() in wishlist_lower:
                hits.append(f"<b>{html.escape(f.name)}</b> {f.emoji} (Normal Shop)")
    if show_mirage:
        for f in stock.mirage:
            if f.name.lower() in wishlist_lower:
                hits.append(f"<b>{html.escape(f.name)}</b> {f.emoji} (Mirage Shop)")

    parts: List[str] = []

    if hits:
        parts.append("🚨🔥 <b>ALERT BUAH WISHLIST MUNCUL DI SHOP!</b> 🔥🚨")
        parts.append("🎯 " + " | ".join(hits))
        parts.append("━━━━━━━━━━━━━━━━━━━━━━")

    parts.append(f"<b>{html.escape(header_title)}</b>")

    if show_normal:
        parts.append("")
        parts.append(
            format_shop_section(
                title="NORMAL DEALER STOCK",
                icon="🏪",
                reset_info=f"Reset ± {normal_cd} lagi",
                items=stock.normal,
                wishlist_lower=wishlist_lower,
                hide_always_in_stock=hide_always_in_stock,
            )
        )

    if show_mirage:
        parts.append("")
        parts.append(
            format_shop_section(
                title="MIRAGE ISLAND STOCK",
                icon="🏝️",
                reset_info=f"Reset ± {mirage_cd} lagi",
                items=stock.mirage,
                wishlist_lower=wishlist_lower,
                hide_always_in_stock=hide_always_in_stock,
            )
        )

    now_local = datetime.now().strftime("%d %b %Y • %H:%M:%S")
    parts.append("")
    parts.append(
        f"🕒 <i>Dicek: {now_local} | Sumber: {html.escape(stock.source)}</i>"
    )
    return "\n".join(parts)


class TelegramBotClient:
    def __init__(self, token: str) -> None:
        self.token = token.strip()
        self.base_url = f"https://api.telegram.org/bot{self.token}"

    def _request_json(
        self,
        endpoint: str,
        payload: Optional[Dict[str, Any]] = None,
        timeout: int = 15,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        else:
            req = urllib.request.Request(url, method="GET")

        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="ignore"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            try:
                return json.loads(err_body)
            except Exception:
                raise RuntimeError(f"HTTP {exc.code}: {err_body}") from exc

    def get_me(self) -> Dict[str, Any]:
        data = self._request_json("getMe", timeout=10)
        if not data.get("ok"):
            raise RuntimeError(f"Telegram API error: {data}")
        return data["result"]

    def set_commands(self) -> None:
        commands = [
            {"command": "stock", "description": "Cek stock Normal & Mirage sekarang"},
            {"command": "normal", "description": "Cek stock Normal Dealer saja"},
            {"command": "mirage", "description": "Cek stock Mirage Island saja"},
            {"command": "wishlist", "description": "Lihat daftar buah incaran (Wishlist)"},
            {"command": "add", "description": "Tambah buah ke Wishlist (/add Kitsune)"},
            {"command": "remove", "description": "Hapus buah dari Wishlist (/remove Dough)"},
            {"command": "fruits", "description": "Lihat daftar semua buah di Blox Fruits"},
            {"command": "help", "description": "Panduan penggunaan bot"},
            {"command": "stop", "description": "Matikan notifikasi otomatis"},
        ]
        try:
            self._request_json("setMyCommands", payload={"commands": commands}, timeout=10)
        except Exception as exc:
            logger.debug("Gagal mengatur menu command Telegram: %s", exc)

    def send_message(self, chat_id: str | int, text: str) -> bool:
        try:
            data = self._request_json(
                "sendMessage",
                payload={
                    "chat_id": str(chat_id),
                    "text": text,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                },
                timeout=15,
            )
            if not data.get("ok"):
                logger.error("Gagal kirim pesan ke %s: %s", chat_id, data)
                return False
            return True
        except Exception as exc:
            logger.error("Error kirim pesan ke %s: %s", chat_id, exc)
            return False

    def get_updates(self, offset: int = 0, poll_timeout: int = 5) -> List[Dict[str, Any]]:
        try:
            qs = urllib.parse.urlencode({"offset": offset, "timeout": poll_timeout})
            data = self._request_json(f"getUpdates?{qs}", timeout=poll_timeout + 10)
            if data.get("ok"):
                return data.get("result", [])
        except Exception as exc:
            logger.warning("Gagal mengambil update Telegram: %s", exc)
        return []


def handle_command(
    bot: TelegramBotClient,
    state: Dict[str, Any],
    chat_id: str,
    user_name: str,
    text: str,
    hide_always_in_stock: bool,
) -> None:
    parts = text.strip().split(maxsplit=1)
    cmd = parts[0].lower().split("@")[0]  # buang @namabot di grup
    arg = parts[1].strip() if len(parts) > 1 else ""

    subscribers: List[str] = [str(x) for x in state.get("subscribers", [])]
    wishlist = get_user_wishlist(state, chat_id)

    if cmd == "/start":
        is_new = chat_id not in subscribers
        if is_new:
            subscribers.append(chat_id)
            state["subscribers"] = subscribers
            save_state(state)

        welcome = (
            f"👋 Halo <b>{html.escape(user_name)}</b>!\n\n"
            f"✅ Chat ini sekarang <b>AKTIF</b> terdaftar untuk menerima notifikasi otomatis setiap kali "
            f"<b>Normal Shop</b> (4 jam) maupun <b>Mirage Island Shop</b> (2 jam) berganti buah!\n"
            f"🆔 Chat ID Anda: <code>{html.escape(chat_id)}</code>\n\n"
            f"🎯 <b>Wishlist Highlight Anda saat ini:</b>\n"
            f"<code>{html.escape(', '.join(wishlist) if wishlist else '(Kosong)')}</code>\n\n"
            f"💡 Ketik /add <code>NamaBuah</code> untuk menambah incaran, atau /help untuk semua perintah."
        )
        bot.send_message(chat_id, welcome)

        try:
            stock = fetch_best_stock()
            state["last_normal_sig"] = stock.normal_signature()
            state["last_mirage_sig"] = stock.mirage_signature()
            save_state(state)
            msg = build_stock_message(
                stock,
                wishlist=wishlist,
                hide_always_in_stock=hide_always_in_stock,
            )
            bot.send_message(chat_id, msg)
        except Exception as exc:
            bot.send_message(
                chat_id,
                f"⚠️ Gagal mengambil live stock saat ini: <code>{html.escape(str(exc))}</code>",
            )

    elif cmd == "/stop":
        if chat_id in subscribers:
            subscribers.remove(chat_id)
            state["subscribers"] = subscribers
            save_state(state)
            bot.send_message(
                chat_id,
                "🔕 Notifikasi otomatis dimatikan untuk chat ini. Ketik /start kapan saja untuk mengaktifkan kembali.",
            )
        else:
            bot.send_message(chat_id, "ℹ️ Chat ini memang belum terdaftar di notifikasi otomatis.")

    elif cmd in ("/stock", "/normal", "/mirage"):
        try:
            stock = fetch_best_stock()
            show_n = cmd in ("/stock", "/normal")
            show_m = cmd in ("/stock", "/mirage")
            title_map = {
                "/stock": "📦 LIVE STOCK BLOX FRUITS SAAT INI",
                "/normal": "🏪 LIVE NORMAL DEALER STOCK",
                "/mirage": "🏝️ LIVE MIRAGE ISLAND STOCK",
            }
            msg = build_stock_message(
                stock,
                wishlist=wishlist,
                header_title=title_map[cmd],
                show_normal=show_n,
                show_mirage=show_m,
                hide_always_in_stock=hide_always_in_stock,
            )
            bot.send_message(chat_id, msg)
        except Exception as exc:
            bot.send_message(
                chat_id,
                f"⚠️ Gagal mengambil data stock: <code>{html.escape(str(exc))}</code>",
            )

    elif cmd == "/wishlist":
        if wishlist:
            formatted = "\n".join(
                f"  • {FRUIT_CATALOG.get(w, {}).get('emoji', '🍎')} <b>{html.escape(w)}</b>"
                for w in wishlist
            )
        else:
            formatted = "  <i>(Belum ada buah di Wishlist)</i>"
        msg = (
            f"🎯 <b>WISHLIST BUAH INCARAN ANDA:</b>\n\n"
            f"{formatted}\n\n"
            f"➕ Tambah buah: <code>/add Kitsune, Buddha</code>\n"
            f"➖ Hapus buah: <code>/remove Portal</code>\n"
            f"🗑️ Kosongkan semua: <code>/remove all</code>"
        )
        bot.send_message(chat_id, msg)

    elif cmd == "/add":
        if not arg:
            bot.send_message(
                chat_id,
                "ℹ️ Masukkan nama buah yang ingin ditambah.\nContoh: <code>/add Kitsune, Dragon, Buddha</code>",
            )
            return
        raw_items = [x.strip() for x in arg.replace(";", ",").split(",") if x.strip()]
        added: List[str] = []
        not_found: List[str] = []
        for raw in raw_items:
            matched = match_catalog_fruit(raw)
            if matched:
                if matched.lower() not in {w.lower() for w in wishlist}:
                    wishlist.append(matched)
                added.append(matched)
            else:
                not_found.append(raw)
        state["wishlists"][chat_id] = wishlist
        save_state(state)

        reply_lines: List[str] = []
        if added:
            reply_lines.append(f"✅ Ditambahkan ke Wishlist: <b>{html.escape(', '.join(added))}</b>")
        if not_found:
            reply_lines.append(
                f"⚠️ Nama buah tidak dikenali: <code>{html.escape(', '.join(not_found))}</code> (cek /fruits)"
            )
        reply_lines.append(f"\n🎯 Wishlist sekarang: <code>{html.escape(', '.join(wishlist))}</code>")
        bot.send_message(chat_id, "\n".join(reply_lines))

    elif cmd == "/remove":
        if not arg:
            bot.send_message(
                chat_id,
                "ℹ️ Masukkan nama buah yang ingin dihapus.\nContoh: <code>/remove Portal</code> atau <code>/remove all</code>",
            )
            return
        if arg.strip().lower() == "all":
            state["wishlists"][chat_id] = []
            save_state(state)
            bot.send_message(chat_id, "🗑️ Seluruh Wishlist berhasil dikosongkan.")
            return

        raw_items = [x.strip() for x in arg.replace(";", ",").split(",") if x.strip()]
        removed: List[str] = []
        for raw in raw_items:
            matched = match_catalog_fruit(raw) or raw
            before_len = len(wishlist)
            wishlist[:] = [w for w in wishlist if w.lower() != matched.lower()]
            if len(wishlist) < before_len:
                removed.append(matched)
        state["wishlists"][chat_id] = wishlist
        save_state(state)

        if removed:
            bot.send_message(
                chat_id,
                f"✅ Dihapus dari Wishlist: <b>{html.escape(', '.join(removed))}</b>\n"
                f"🎯 Wishlist sekarang: <code>{html.escape(', '.join(wishlist) or '(Kosong)')}</code>",
            )
        else:
            bot.send_message(chat_id, "ℹ️ Buah tersebut tidak ada di Wishlist Anda.")

    elif cmd == "/fruits":
        by_rarity: Dict[str, List[str]] = {}
        for fname, meta in FRUIT_CATALOG.items():
            rar = str(meta["rarity"])
            by_rarity.setdefault(rar, []).append(f"{meta['emoji']} {fname}")
        lines = ["🍎 <b>DAFTAR BUAH BLOX FRUITS:</b>"]
        for rar in ["Mythical", "Legendary", "Rare", "Uncommon", "Common"]:
            if rar in by_rarity:
                lines.append(f"\n<b>{rar}:</b>\n" + ", ".join(by_rarity[rar]))
        bot.send_message(chat_id, "\n".join(lines))

    elif cmd in ("/help", "/menu"):
        help_msg = (
            "📖 <b>PANDUAN BOT NOTIF BLOX FRUITS</b>\n\n"
            "Bot ini otomatis mengecek <b>Normal Dealer</b> (reset tiap 4 jam) dan "
            "<b>Mirage Island Dealer</b> (reset tiap 2 jam), lalu mengabari Anda begitu stock berganti!\n\n"
            "<b>Perintah Tersedia:</b>\n"
            "• /stock — Cek stock Normal & Mirage saat ini\n"
            "• /normal — Cek stock Normal Shop saja\n"
            "• /mirage — Cek stock Mirage Shop saja\n"
            "• /wishlist — Lihat buah incaran yang diberi highlight khusus\n"
            "• /add <code>NamaBuah</code> — Tambah buah incaran (bisa pisah koma)\n"
            "• /remove <code>NamaBuah</code> — Hapus buah incaran\n"
            "• /fruits — Lihat daftar lengkap nama buah\n"
            "• /start — Aktifkan notifikasi otomatis di chat ini\n"
            "• /stop — Matikan notifikasi otomatis"
        )
        bot.send_message(chat_id, help_msg)
    else:
        bot.send_message(
            chat_id,
            f"👋 Halo <b>{html.escape(user_name)}</b>! Ketik /stock untuk cek buah sekarang atau /help untuk daftar perintah.",
        )


def _sync_dashboard_stock(stock: ShopStock, subscribers: List[str]) -> None:
    update_web_status(
        last_check_at=datetime.now().strftime("%d %b %Y • %H:%M:%S"),
        source=stock.source,
        subscribers_count=len(subscribers),
        normal_stock=[
            {
                "name": f.name,
                "emoji": f.emoji,
                "rarity": f.rarity,
                "beli": f.beli,
                "robux": f.robux,
            }
            for f in stock.normal
        ],
        mirage_stock=[
            {
                "name": f.name,
                "emoji": f.emoji,
                "rarity": f.rarity,
                "beli": f.beli,
                "robux": f.robux,
            }
            for f in stock.mirage
        ],
    )


def _export_static_web_json(stock: ShopStock) -> None:
    """Menulis docs/stock.json agar Website GitHub Pages (24/7 Never Sleeps) selalu menampilkan data terbaru."""
    docs_dir = BASE_DIR / "docs"
    docs_dir.mkdir(exist_ok=True)
    payload = {
        "updated_at": datetime.now().strftime("%d %b %Y • %H:%M:%S"),
        "updated_utc": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": stock.source,
        "normal": [
            {
                "name": f.name,
                "emoji": f.emoji,
                "rarity": f.rarity,
                "beli": f.beli,
                "robux": f.robux,
            }
            for f in stock.normal
        ],
        "mirage": [
            {
                "name": f.name,
                "emoji": f.emoji,
                "rarity": f.rarity,
                "beli": f.beli,
                "robux": f.robux,
            }
            for f in stock.mirage
        ],
    }
    (docs_dir / "stock.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def check_and_broadcast_stock(
    bot: Optional[TelegramBotClient],
    state: Dict[str, Any],
    hide_always_in_stock: bool,
) -> None:
    subscribers: List[str] = [str(x) for x in state.get("subscribers", [])]
    stock = fetch_best_stock()
    _sync_dashboard_stock(stock, subscribers)
    _export_static_web_json(stock)

    curr_normal_sig = stock.normal_signature()
    curr_mirage_sig = stock.mirage_signature()

    prev_normal_sig = state.get("last_normal_sig") or []
    prev_mirage_sig = state.get("last_mirage_sig") or []

    # Pertama kali jalan dan belum ada state sebelumnya: simpan baseline & kirim status awal ke subscriber
    if not prev_normal_sig and not prev_mirage_sig:
        state["last_normal_sig"] = curr_normal_sig
        state["last_mirage_sig"] = curr_mirage_sig
        save_state(state)
        logger.info(
            "Baseline stock tersimpan | Normal=%s | Mirage=%s",
            curr_normal_sig,
            curr_mirage_sig,
        )
        for cid in subscribers:
            wishlist = get_user_wishlist(state, cid)
            if bot is not None:
                msg = build_stock_message(
                    stock,
                    wishlist=wishlist,
                    header_title="🟢 WEB NOTIFIER AKTIF — LIVE STOCK SAAT INI",
                    hide_always_in_stock=hide_always_in_stock,
                )
                bot.send_message(cid, msg)
        env_wish = [
            x.strip()
            for x in os.getenv("WISHLIST", "").split(",")
            if x.strip()
        ] or DEFAULT_WISHLIST
        notify_extra_channels(
            stock,
            wishlist=env_wish,
            header_title="🟢 WEB NOTIFIER AKTIF — LIVE STOCK SAAT INI",
        )
        return

    normal_changed = bool(curr_normal_sig) and (curr_normal_sig != prev_normal_sig)
    mirage_changed = bool(curr_mirage_sig) and (curr_mirage_sig != prev_mirage_sig)

    if not normal_changed and not mirage_changed:
        logger.debug("Belum ada pergantian stock.")
        return

    if normal_changed:
        state["last_normal_sig"] = curr_normal_sig
    if mirage_changed:
        state["last_mirage_sig"] = curr_mirage_sig
    save_state(state)

    if normal_changed and mirage_changed:
        header = "🔔 PERGANTIAN STOCK: NORMAL & MIRAGE SHOP!"
    elif normal_changed:
        header = "🔔 PERGANTIAN STOCK: NORMAL SHOP BARU!"
    else:
        header = "🔔 PERGANTIAN STOCK: MIRAGE ISLAND SHOP BARU!"

    logger.info(
        "%s | Normal=%s | Mirage=%s",
        header,
        curr_normal_sig,
        curr_mirage_sig,
    )

    # Kirim ke Email & WhatsApp (jika dikonfigurasi, tetap terkirim walaupun tanpa Telegram Bot!)
    primary_wishlist = (
        get_user_wishlist(state, subscribers[0])
        if subscribers
        else (
            [x.strip() for x in os.getenv("WISHLIST", "").split(",") if x.strip()]
            or DEFAULT_WISHLIST
        )
    )
    notify_extra_channels(stock, wishlist=primary_wishlist, header_title=header)

    if bot is None or not subscribers:
        return

    for cid in subscribers:
        wishlist = get_user_wishlist(state, cid)
        msg = build_stock_message(
            stock,
            wishlist=wishlist,
            header_title=header,
            show_normal=True,
            show_mirage=True,
            hide_always_in_stock=hide_always_in_stock,
        )
        bot.send_message(cid, msg)


def run_dry_test(hide_always_in_stock: bool) -> int:
    print("🔍 Mengambil live stock Blox Fruits (Normal & Mirage)...\n")
    stock = fetch_best_stock()
    print(f"✅ Berhasil diambil dari sumber: {stock.source}")
    print(f"🏪 Normal Stock ({len(stock.normal)} buah): {[f.name for f in stock.normal]}")
    print(f"🏝️ Mirage Stock ({len(stock.mirage)} buah): {[f.name for f in stock.mirage]}")
    print("\n--- Preview Format Pesan Telegram (HTML) ---")
    preview = build_stock_message(
        stock,
        wishlist=DEFAULT_WISHLIST + ["Light"],  # demo highlight jika Light ada di stock
        hide_always_in_stock=hide_always_in_stock,
    )
    print(preview)
    return 0


def process_pending_updates(
    bot: TelegramBotClient,
    state: Dict[str, Any],
    hide_always: bool,
    poll_timeout: int = 5,
) -> int:
    """Memproses semua pesan/perintah masuk yang tertunda di Telegram."""
    processed = 0
    while True:
        offset = int(state.get("last_update_id", 0)) + 1
        updates = bot.get_updates(offset=offset, poll_timeout=poll_timeout)
        if not updates:
            break
        for upd in updates:
            upd_id = int(upd["update_id"])
            state["last_update_id"] = max(int(state.get("last_update_id", 0)), upd_id)
            save_state(state)

            msg_obj = upd.get("message") or upd.get("edited_message")
            if not msg_obj:
                continue
            chat = msg_obj.get("chat") or {}
            chat_id = str(chat.get("id", ""))
            text = (msg_obj.get("text") or "").strip()
            user_name = (
                (msg_obj.get("from") or {}).get("first_name")
                or chat.get("title")
                or "Player"
            )
            if chat_id and text:
                logger.info("Pesan diterima dari %s (%s): %s", user_name, chat_id, text)
                handle_command(
                    bot=bot,
                    state=state,
                    chat_id=chat_id,
                    user_name=user_name,
                    text=text,
                    hide_always_in_stock=hide_always,
                )
                processed += 1
        # Jika kurang dari 100 update, berarti antrean sudah habis
        if len(updates) < 100:
            break
    return processed


def main() -> int:
    load_env_file(BASE_DIR / ".env")

    parser = argparse.ArgumentParser(description="Blox Fruits Telegram Stock Notifier")
    parser.add_argument(
        "--test-fetch",
        action="store_true",
        help="Tes ambil live stock Normal & Mirage tanpa menjalankan Telegram bot",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Mode Cloud / GitHub Actions: proses perintah masuk + cek pergantian stock 1x lalu selesai",
    )
    parser.add_argument(
        "--no-web",
        action="store_true",
        help="Matikan built-in HTTP web server (hanya jalankan bot Telegram)",
    )
    args = parser.parse_args()

    hide_always = os.getenv("HIDE_ALWAYS_IN_STOCK", "false").strip().lower() in (
        "1",
        "true",
        "yes",
    )

    if args.test_fetch:
        return run_dry_test(hide_always)

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    has_telegram = bool(token and token != "ISI_TOKEN_BOT_ANDA_DISINI")
    has_email = bool(
        os.getenv("EMAIL_TO", "").strip()
        and (
            os.getenv("GMAIL_APP_PASSWORD", "").strip()
            or os.getenv("RESEND_API_KEY", "").strip()
        )
    )
    has_wa = bool(
        (os.getenv("CALLMEBOT_PHONE", "").strip() and os.getenv("CALLMEBOT_APIKEY", "").strip())
        or (os.getenv("FONNTE_TOKEN", "").strip() and os.getenv("WHATSAPP_TARGET", "").strip())
    )

    if not (has_telegram or has_email or has_wa or args.once):
        print(
            "❌ Belum ada channel notifikasi yang diisi di .env!\n"
            "Isi minimal salah satu channel berikut di file .env:\n"
            "  • Email    : EMAIL_TO + GMAIL_USER + GMAIL_APP_PASSWORD (atau RESEND_API_KEY)\n"
            "  • WhatsApp : FONNTE_TOKEN + WHATSAPP_TARGET (atau CALLMEBOT_PHONE + CALLMEBOT_APIKEY)\n"
            "  • Telegram : TELEGRAM_BOT_TOKEN"
        )
        return 1

    default_chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip() or None
    check_interval = max(20, int(os.getenv("CHECK_INTERVAL_SECONDS", "60")))
    state = load_state(default_chat_id=default_chat_id)

    bot: Optional[TelegramBotClient] = None
    bot_username = "WebOnlyMode"
    if has_telegram:
        bot = TelegramBotClient(token)
        try:
            me = bot.get_me()
            bot_username = me.get("username", "UnknownBot")
            logger.info("🤖 Telegram Notifier aktif (@%s)", bot_username)
        except Exception as exc:
            logger.warning("Telegram dilewati (token tidak valid / gagal konek): %s", exc)
            bot = None

    # === MODE CLOUD / GITHUB ACTIONS (--once) ===
    if args.once:
        if bot is not None:
            process_pending_updates(bot=bot, state=state, hide_always=hide_always, poll_timeout=0)
        try:
            check_and_broadcast_stock(
                bot=bot,
                state=state,
                hide_always_in_stock=hide_always,
            )
        except Exception as exc:
            logger.error("Gagal mengecek stock di mode --once: %s", exc)
            return 1
        logger.info("✅ Siklus Cloud (--once) & update Website docs/stock.json selesai.")
        return 0

    if bot is not None:
        bot.set_commands()
    update_web_status(
        bot_username=bot_username,
        subscribers_count=len(state.get("subscribers", [])),
    )

    if not args.no_web:
        web_port = int(os.getenv("PORT", "8080"))
        start_background_web_server(port=web_port)

    if state.get("subscribers"):
        logger.info("📬 Subscriber terdaftar: %s", ", ".join(map(str, state["subscribers"])))
    else:
        logger.info(
            "👉 Belum ada penerima notifikasi. Silakan buka https://t.me/%s di Telegram lalu klik START (/start)!",
            bot_username,
        )

    last_stock_check = 0.0

    try:
        while True:
            # 1. Cek pesan/perintah masuk dari user di Telegram (jika Telegram diaktifkan)
            if bot is not None:
                process_pending_updates(bot=bot, state=state, hide_always=hide_always, poll_timeout=5)
            else:
                time.sleep(5)

            # 2. Cek pergantian stock sesuai interval (default tiap 60 detik)
            now_ts = time.time()
            if now_ts - last_stock_check >= check_interval:
                last_stock_check = now_ts
                try:
                    check_and_broadcast_stock(
                        bot=bot,
                        state=state,
                        hide_always_in_stock=hide_always,
                    )
                except Exception as exc:
                    logger.warning("Gagal mengecek stock pada siklus ini: %s", exc)

    except KeyboardInterrupt:
        logger.info("👋 Bot dihentikan oleh pengguna.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
