"""
Modul Multi-Channel Notifier (Email + WhatsApp + Telegram) menggunakan 100% Python Standard Library.
Tidak memerlukan kartu kredit sama sekali!

Channel yang didukung:
1. EMAIL:
   - Opsi A (Paling Mudah): Gmail App Password (EMAIL_TO + GMAIL_USER + GMAIL_APP_PASSWORD)
   - Opsi B: Resend.com Free API (EMAIL_TO + RESEND_API_KEY) — gratis 3.000 email/bulan tanpa kartu kredit
2. WHATSAPP:
   - Opsi A: Fonnte.com WA Gateway Indonesia (WHATSAPP_TARGET + FONNTE_TOKEN) — scan QR WA biasa, gratis trial/paket ringan tanpa kartu kredit
   - Opsi B: CallMeBot Free WhatsApp API (CALLMEBOT_PHONE + CALLMEBOT_APIKEY) — 100% gratis
3. TELEGRAM:
   - Telegram Bot API (TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID) — 100% gratis
"""

from __future__ import annotations

import json
import logging
import os
import smtplib
import ssl
import urllib.parse
import urllib.request
from email.message import EmailMessage
from typing import Dict, List, Set

from stock_fetcher import ShopStock, get_next_reset_countdowns

logger = logging.getLogger("multi_notifier")


def build_plain_stock_text(
    stock: ShopStock,
    wishlist: List[str],
    header_title: str,
) -> str:
    wish_lower: Set[str] = {w.lower() for w in wishlist}
    normal_cd, mirage_cd = get_next_reset_countdowns()

    hits: List[str] = []
    for f in stock.normal:
        if f.name.lower() in wish_lower:
            hits.append(f"{f.name} {f.emoji} (Normal Shop)")
    for f in stock.mirage:
        if f.name.lower() in wish_lower:
            hits.append(f"{f.name} {f.emoji} (Mirage Shop)")

    lines: List[str] = []
    if hits:
        lines.append("🚨🔥 BUAH WISHLIST MUNCUL DI SHOP! 🔥🚨")
        lines.append("🎯 " + " | ".join(hits))
        lines.append("━━━━━━━━━━━━━━━━━━━━━━")

    lines.append(header_title)
    lines.append("")
    lines.append(f"🏪 NORMAL DEALER STOCK (Reset ± {normal_cd} lagi):")
    for f in stock.normal:
        tag = " ⭐️ [WISHLIST!]" if f.name.lower() in wish_lower else ""
        lines.append(f"• {f.emoji} {f.name} ({f.rarity}) — ${f.beli:,} | R${f.robux:,}{tag}")

    lines.append("")
    lines.append(f"🏝️ MIRAGE ISLAND STOCK (Reset ± {mirage_cd} lagi):")
    for f in stock.mirage:
        tag = " ⭐️ [WISHLIST!]" if f.name.lower() in wish_lower else ""
        lines.append(f"• {f.emoji} {f.name} ({f.rarity}) — ${f.beli:,} | R${f.robux:,}{tag}")

    lines.append("")
    lines.append(f"📡 Sumber: {stock.source}")
    return "\n".join(lines)


def send_email_notification(subject: str, body_text: str) -> bool:
    """Mengirim notifikasi ke Email via Gmail SMTP (App Password) atau Resend API."""
    email_to = os.getenv("EMAIL_TO", "").strip()
    if not email_to:
        return False

    sent = False

    # 1. Coba via Gmail SMTP (Gratis 100%, cukup pakai Gmail sendiri + App Password 16 huruf)
    gmail_user = os.getenv("GMAIL_USER", "").strip()
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "").strip().replace(" ", "")
    if gmail_user and gmail_pass:
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = f"Blox Fruits Notifier <{gmail_user}>"
            msg["To"] = email_to
            msg.set_content(body_text)

            ctx = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx, timeout=15) as server:
                server.login(gmail_user, gmail_pass)
                server.send_message(msg)
            logger.info("📧 Email berhasil dikirim via Gmail ke %s", email_to)
            sent = True
        except Exception as exc:
            logger.error("Gagal kirim Email via Gmail: %s", exc)

    # 2. Coba via Resend.com API (Gratis tanpa kartu kredit)
    resend_key = os.getenv("RESEND_API_KEY", "").strip()
    if resend_key and not sent:
        try:
            payload = json.dumps(
                {
                    "from": os.getenv(
                        "EMAIL_FROM", "Blox Fruits Notifier <onboarding@resend.dev>"
                    ),
                    "to": [email_to],
                    "subject": subject,
                    "text": body_text,
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=payload,
                headers={
                    "Authorization": f"Bearer {resend_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                if 200 <= resp.status < 300:
                    logger.info("📧 Email berhasil dikirim via Resend ke %s", email_to)
                    sent = True
        except Exception as exc:
            logger.error("Gagal kirim Email via Resend: %s", exc)

    return sent


def send_whatsapp_notification(body_text: str) -> bool:
    """Mengirim notifikasi ke WhatsApp via CallMeBot (Gratis) atau Fonnte (WA Gateway Indonesia)."""
    sent = False

    # 1. CallMeBot Free WhatsApp API
    cmb_phone = os.getenv("CALLMEBOT_PHONE", "").strip()
    cmb_key = os.getenv("CALLMEBOT_APIKEY", "").strip()
    if cmb_phone and cmb_key:
        try:
            qs = urllib.parse.urlencode(
                {"phone": cmb_phone, "text": body_text, "apikey": cmb_key}
            )
            url = f"https://api.callmebot.com/whatsapp.php?{qs}"
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=15) as resp:
                if 200 <= resp.status < 300:
                    logger.info("💬 WhatsApp berhasil dikirim via CallMeBot ke %s", cmb_phone)
                    sent = True
        except Exception as exc:
            logger.error("Gagal kirim WhatsApp via CallMeBot: %s", exc)

    # 2. Fonnte WhatsApp Gateway (Scan QR WA sendiri, populer di Indonesia, tanpa kartu kredit)
    fonnte_token = os.getenv("FONNTE_TOKEN", "").strip()
    wa_target = os.getenv("WHATSAPP_TARGET", "").strip()
    if fonnte_token and wa_target:
        try:
            payload = json.dumps({"target": wa_target, "message": body_text}).encode(
                "utf-8"
            )
            req = urllib.request.Request(
                "https://api.fonnte.com/send",
                data=payload,
                headers={
                    "Authorization": fonnte_token,
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                if 200 <= resp.status < 300:
                    logger.info("💬 WhatsApp berhasil dikirim via Fonnte ke %s", wa_target)
                    sent = True
        except Exception as exc:
            logger.error("Gagal kirim WhatsApp via Fonnte: %s", exc)

    return sent


def notify_extra_channels(
    stock: ShopStock,
    wishlist: List[str],
    header_title: str,
) -> Dict[str, bool]:
    """Mengirim notifikasi ke Email dan WhatsApp jika kredensialnya diisi."""
    plain_text = build_plain_stock_text(stock, wishlist, header_title)
    email_ok = send_email_notification(subject=f"🍎 {header_title}", body_text=plain_text)
    wa_ok = send_whatsapp_notification(body_text=plain_text)
    return {"email": email_ok, "whatsapp": wa_ok}
