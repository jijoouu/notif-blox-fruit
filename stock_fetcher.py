"""
Modul pengambil data Live Stock Blox Fruits (Normal Dealer & Mirage Island Dealer).
Menggunakan 3 sumber data dengan fallback otomatis:
1. Vulcan Values (/fragments/stock) - sangat ringan, lengkap dengan harga Beli, Robux, dan Rarity.
2. BloxFruitsCalc (/stock) - SSR HTML terstruktur dengan harga Beli.
3. BloxFruitsValues (/stock) - Embedded Next.js JSON payload.
"""

from __future__ import annotations

import logging
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger("blox_stock")

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

# Database katalog resmi buah Blox Fruits untuk melengkapi info harga/rarity jika sumber cadangan tidak menyertakannya
FRUIT_CATALOG: Dict[str, Dict[str, object]] = {
    "Rocket": {"beli": 5_000, "robux": 50, "rarity": "Common", "emoji": "🚀"},
    "Spin": {"beli": 7_500, "robux": 75, "rarity": "Common", "emoji": "🌀"},
    "Blade": {"beli": 30_000, "robux": 100, "rarity": "Common", "emoji": "⚔️"},
    "Chop": {"beli": 30_000, "robux": 100, "rarity": "Common", "emoji": "🪓"},
    "Spring": {"beli": 60_000, "robux": 180, "rarity": "Common", "emoji": "弹簧"},
    "Bomb": {"beli": 80_000, "robux": 220, "rarity": "Common", "emoji": "💣"},
    "Smoke": {"beli": 100_000, "robux": 250, "rarity": "Common", "emoji": "💨"},
    "Spike": {"beli": 180_000, "robux": 380, "rarity": "Common", "emoji": "🌵"},
    "Flame": {"beli": 250_000, "robux": 550, "rarity": "Uncommon", "emoji": "🔥"},
    "Eagle": {"beli": 550_000, "robux": 975, "rarity": "Uncommon", "emoji": "🦅"},
    "Falcon": {"beli": 300_000, "robux": 650, "rarity": "Uncommon", "emoji": "🦅"},
    "Ice": {"beli": 350_000, "robux": 750, "rarity": "Uncommon", "emoji": "❄️"},
    "Sand": {"beli": 420_000, "robux": 850, "rarity": "Uncommon", "emoji": "🏜️"},
    "Dark": {"beli": 500_000, "robux": 950, "rarity": "Uncommon", "emoji": "🌑"},
    "Diamond": {"beli": 600_000, "robux": 1_000, "rarity": "Uncommon", "emoji": "💎"},
    "Light": {"beli": 650_000, "robux": 1_100, "rarity": "Rare", "emoji": "✨"},
    "Rubber": {"beli": 750_000, "robux": 1_200, "rarity": "Rare", "emoji": "🥊"},
    "Barrier": {"beli": 800_000, "robux": 1_250, "rarity": "Rare", "emoji": "🛡️"},
    "Creation": {"beli": 800_000, "robux": 1_250, "rarity": "Rare", "emoji": "🧱"},
    "Ghost": {"beli": 940_000, "robux": 1_275, "rarity": "Rare", "emoji": "👻"},
    "Magma": {"beli": 960_000, "robux": 1_300, "rarity": "Rare", "emoji": "🌋"},
    "Magnet": {"beli": 980_000, "robux": 1_350, "rarity": "Rare", "emoji": "🧲"},
    "Quake": {"beli": 1_000_000, "robux": 1_500, "rarity": "Legendary", "emoji": "🌊"},
    "Buddha": {"beli": 1_200_000, "robux": 1_650, "rarity": "Legendary", "emoji": "🧘"},
    "Love": {"beli": 1_300_000, "robux": 1_700, "rarity": "Legendary", "emoji": "💖"},
    "Spider": {"beli": 1_500_000, "robux": 1_800, "rarity": "Legendary", "emoji": "🕷️"},
    "Sound": {"beli": 1_700_000, "robux": 1_900, "rarity": "Legendary", "emoji": "🎵"},
    "Phoenix": {"beli": 1_800_000, "robux": 2_000, "rarity": "Legendary", "emoji": "🐦‍🔥"},
    "Portal": {"beli": 1_900_000, "robux": 2_000, "rarity": "Legendary", "emoji": "🌀"},
    "Rumble": {"beli": 2_100_000, "robux": 2_100, "rarity": "Legendary", "emoji": "⚡"},
    "Lightning": {"beli": 2_100_000, "robux": 2_100, "rarity": "Legendary", "emoji": "⚡"},
    "Pain": {"beli": 2_300_000, "robux": 2_200, "rarity": "Legendary", "emoji": "🐾"},
    "Blizzard": {"beli": 2_400_000, "robux": 2_250, "rarity": "Legendary", "emoji": "🌨️"},
    "Gravity": {"beli": 2_500_000, "robux": 2_300, "rarity": "Mythical", "emoji": "☄️"},
    "Mammoth": {"beli": 2_700_000, "robux": 2_350, "rarity": "Mythical", "emoji": "🦣"},
    "T-Rex": {"beli": 2_700_000, "robux": 2_350, "rarity": "Mythical", "emoji": "🦖"},
    "Dough": {"beli": 2_800_000, "robux": 2_400, "rarity": "Mythical", "emoji": "🍩"},
    "Shadow": {"beli": 2_900_000, "robux": 2_425, "rarity": "Mythical", "emoji": "🦇"},
    "Venom": {"beli": 3_000_000, "robux": 2_450, "rarity": "Mythical", "emoji": "☠️"},
    "Control": {"beli": 3_200_000, "robux": 2_500, "rarity": "Mythical", "emoji": "🎛️"},
    "Gas": {"beli": 3_200_000, "robux": 2_500, "rarity": "Mythical", "emoji": "🧪"},
    "Spirit": {"beli": 3_400_000, "robux": 2_550, "rarity": "Mythical", "emoji": "☯️"},
    "Tiger": {"beli": 3_500_000, "robux": 2_600, "rarity": "Mythical", "emoji": "🐯"},
    "Leopard": {"beli": 5_000_000, "robux": 3_000, "rarity": "Mythical", "emoji": "🐆"},
    "Yeti": {"beli": 5_000_000, "robux": 3_000, "rarity": "Mythical", "emoji": "🦍"},
    "Kitsune": {"beli": 8_000_000, "robux": 4_000, "rarity": "Mythical", "emoji": "🦊"},
    "Dragon": {"beli": 15_000_000, "robux": 5_000, "rarity": "Mythical", "emoji": "🐉"},
}
# Perbaiki emoji Spring agar kompatibel di semua font HP
FRUIT_CATALOG["Spring"]["emoji"] = "🪀"

RARITY_BADGE = {
    "Common": "⚪",
    "Uncommon": "🔵",
    "Rare": "🟣",
    "Legendary": "🟡",
    "Mythical": "🔴",
}


@dataclass
class FruitItem:
    name: str
    beli: int = 0
    robux: int = 0
    rarity: str = "Unknown"

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        meta = FRUIT_CATALOG.get(self.name)
        if not meta:
            # Case-insensitive lookup
            for k, v in FRUIT_CATALOG.items():
                if k.lower() == self.name.lower():
                    self.name = k
                    meta = v
                    break
        if meta:
            if not self.beli:
                self.beli = int(meta["beli"])
            if not self.robux:
                self.robux = int(meta["robux"])
            if self.rarity in ("Unknown", ""):
                self.rarity = str(meta["rarity"])

    @property
    def emoji(self) -> str:
        meta = FRUIT_CATALOG.get(self.name)
        return str(meta["emoji"]) if meta else "🍎"

    @property
    def rarity_icon(self) -> str:
        return RARITY_BADGE.get(self.rarity, "⚪")


@dataclass
class ShopStock:
    normal: List[FruitItem] = field(default_factory=list)
    mirage: List[FruitItem] = field(default_factory=list)
    source: str = ""
    normal_updated_at: Optional[str] = None
    mirage_updated_at: Optional[str] = None
    fetched_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def normal_signature(self) -> List[str]:
        """Signature unik untuk mendeteksi pergantian Normal Stock (mengabaikan Rocket/Spin agar konsisten antar sumber)."""
        names = [
            f.name
            for f in self.normal
            if f.name.lower() not in ("rocket", "spin")
        ]
        return sorted(names) if names else sorted(f.name for f in self.normal)

    def mirage_signature(self) -> List[str]:
        """Signature unik untuk mendeteksi pergantian Mirage Stock."""
        names = [
            f.name
            for f in self.mirage
            if f.name.lower() not in ("rocket", "spin")
        ]
        return sorted(names) if names else sorted(f.name for f in self.mirage)


def _parse_int(raw: str) -> int:
    digits = re.sub(r"[^\d]", "", raw or "")
    return int(digits) if digits else 0


def _ensure_always_in_stock(items: List[FruitItem], include_defaults: bool = True) -> List[FruitItem]:
    """Rocket dan Spin selalu ada di dealer Blox Fruits; pastikan urutan harga rapi dari termurah ke termahal."""
    by_name: Dict[str, FruitItem] = {item.name.lower(): item for item in items}
    if include_defaults and items:
        if "rocket" not in by_name:
            by_name["rocket"] = FruitItem(name="Rocket")
        if "spin" not in by_name:
            by_name["spin"] = FruitItem(name="Spin")
    result = list(by_name.values())
    result.sort(key=lambda x: (x.beli if x.beli > 0 else 999_999_999, x.name))
    return result


def _http_get_text(url: str, extra_headers: Optional[Dict[str, str]] = None, timeout: int = 15) -> str:
    headers = {"User-Agent": USER_AGENT}
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def fetch_from_vulcan(timeout: int = 12) -> ShopStock:
    """Sumber 1: Vulcan Values fragment endpoint (paling ringan ~12KB & akurat)."""
    url = "https://vulcanvalues.com/fragments/stock"
    html = _http_get_text(url, extra_headers={"Accept": "text/html"}, timeout=timeout)

    normal_items: List[FruitItem] = []
    mirage_items: List[FruitItem] = []
    normal_ago: Optional[str] = None
    mirage_ago: Optional[str] = None

    sections = re.findall(r'<section class="board".*?</section>', html, re.DOTALL)
    for sec in sections:
        h2_match = re.search(r"<h2[^>]*>(.*?)</h2>", sec, re.IGNORECASE)
        if not h2_match:
            continue
        title = h2_match.group(1).strip().lower()

        ago_match = re.search(r'data-ago="([^"]+)"', sec)
        ago_val = ago_match.group(1) if ago_match else None

        parsed_tiles: List[FruitItem] = []
        tiles = re.findall(r'<a class="tile".*?</a>', sec, re.DOTALL)
        for tile in tiles:
            name_m = re.search(r'<span class="tile-name">(.*?)</span>', tile)
            rar_m = re.search(r'<span class="tile-rar">(.*?)</span>', tile)
            prices = re.findall(r'<span class="tile-price[^"]*">(.*?)</span>', tile)
            if not name_m:
                continue
            beli_val = 0
            robux_val = 0
            for p in prices:
                if "R$" in p or "robux" in p.lower():
                    robux_val = _parse_int(p)
                else:
                    beli_val = _parse_int(p)
            parsed_tiles.append(
                FruitItem(
                    name=name_m.group(1),
                    beli=beli_val,
                    robux=robux_val,
                    rarity=rar_m.group(1).strip() if rar_m else "Unknown",
                )
            )

        if "normal" in title:
            normal_items = _ensure_always_in_stock(parsed_tiles)
            normal_ago = ago_val
        elif "mirage" in title:
            mirage_items = _ensure_always_in_stock(parsed_tiles)
            mirage_ago = ago_val

    if not normal_items and not mirage_items:
        raise ValueError("Vulcan Values tidak mengembalikan daftar buah.")

    return ShopStock(
        normal=normal_items,
        mirage=mirage_items,
        source="Vulcan Values",
        normal_updated_at=normal_ago,
        mirage_updated_at=mirage_ago,
    )


def fetch_from_bfcalc(timeout: int = 15) -> ShopStock:
    """Sumber 2: BloxFruitsCalc (/stock) SSR HTML."""
    url = "https://bloxfruitscalc.com/stock"
    html = _http_get_text(url, timeout=timeout)

    def parse_card(card_id: str, stop_marker: str) -> List[FruitItem]:
        idx = html.find(f'id="{card_id}"')
        if idx == -1:
            return []
        chunk = html[idx : idx + 12000]
        stop_idx = chunk.find(stop_marker)
        if stop_idx != -1:
            chunk = chunk[:stop_idx]

        rows = re.findall(
            r'<span class="flex-1 font-semibold text-sm">([^<]+)</span>.*?'
            r'<span class="text-xs font-bold[^"]*">([^<]+)</span>',
            chunk,
            re.DOTALL,
        )
        items = [
            FruitItem(name=name.strip(), beli=_parse_int(price))
            for name, price in rows
        ]
        return _ensure_always_in_stock(items)

    normal_items = parse_card("normal", 'id="mirage"')
    mirage_items = parse_card("mirage", "Previous Blox Fruits")

    if not normal_items and not mirage_items:
        raise ValueError("BloxFruitsCalc tidak mengembalikan daftar buah.")

    return ShopStock(
        normal=normal_items,
        mirage=mirage_items,
        source="BloxFruitsCalc",
    )


def fetch_from_bfvalues(timeout: int = 15) -> ShopStock:
    """Sumber 3: BloxFruitsValues (/stock) embedded payload."""
    url = "https://bloxfruitsvalues.com/stock"
    html = _http_get_text(url, timeout=timeout)

    def parse_shop(shop_id: str) -> Tuple[List[FruitItem], Optional[str]]:
        pattern = (
            r'\\"id\\":\\"'
            + re.escape(shop_id)
            + r'\\".*?\\"readAt\\":\\"([^\\"]*)\\".*?\\"items\\":\[(.*?)\],\\"rotations\\"'
        )
        m = re.search(pattern, html)
        if not m:
            return [], None
        read_at = m.group(1) or None
        items_blob = m.group(2)
        pairs = re.findall(
            r'\\"name\\":\\"([^\\"]+)\\".*?\\"amount\\":\\"(\d+)\\"', items_blob
        )
        items = [FruitItem(name=n, beli=int(p)) for n, p in pairs]
        return (_ensure_always_in_stock(items) if items else []), read_at

    normal_items, normal_read = parse_shop("blox-fruit-dealer")
    mirage_items, mirage_read = parse_shop("mirage-dealer")

    if not normal_items and not mirage_items:
        raise ValueError("BloxFruitsValues sedang kosong / stale.")

    return ShopStock(
        normal=normal_items,
        mirage=mirage_items,
        source="BloxFruitsValues",
        normal_updated_at=normal_read,
        mirage_updated_at=mirage_read,
    )


def get_next_reset_countdowns(now: Optional[datetime] = None) -> Tuple[str, str]:
    """
    Menghitung sisa waktu menuju jadwal reset resmi Blox Fruits (UTC):
    - Normal Stock: setiap 4 jam (00:00, 04:00, 08:00, 12:00, 16:00, 20:00 UTC)
    - Mirage Stock: setiap 2 jam (00:00, 02:00, 04:00, ..., 22:00 UTC)
    """
    if now is None:
        now = datetime.now(timezone.utc)
    else:
        now = now.astimezone(timezone.utc)

    sec_today = now.hour * 3600 + now.minute * 60 + now.second

    normal_period = 4 * 3600
    mirage_period = 2 * 3600

    normal_left = normal_period - (sec_today % normal_period)
    mirage_left = mirage_period - (sec_today % mirage_period)

    def fmt_seconds(sec: int) -> str:
        h = sec // 3600
        m = (sec % 3600) // 60
        s = sec % 60
        if h > 0:
            return f"{h}j {m}m"
        if m > 0:
            return f"{m}m {s}d"
        return f"{s}d"

    return fmt_seconds(normal_left), fmt_seconds(mirage_left)


def fetch_best_stock() -> ShopStock:
    """
    Mencoba mengambil data dari semua sumber dan menggabungkan hasil terbaik
    (misal jika sumber 1 punya Normal & Mirage, langsung pakai; jika salah satu kosong, dilengkapi sumber 2/3).
    """
    fetchers = [
        ("Vulcan Values", fetch_from_vulcan),
        ("BloxFruitsCalc", fetch_from_bfcalc),
        ("BloxFruitsValues", fetch_from_bfvalues),
    ]

    best: Optional[ShopStock] = None
    errors: List[str] = []

    for name, fn in fetchers:
        try:
            stock = fn()
            if best is None:
                best = stock
            else:
                if not best.normal and stock.normal:
                    best.normal = stock.normal
                    best.source += f" + {stock.source}"
                if not best.mirage and stock.mirage:
                    best.mirage = stock.mirage
                    best.source += f" + {stock.source}"

            if best.normal and best.mirage:
                return best
        except Exception as exc:
            logger.warning("Gagal mengambil stock dari %s: %s", name, exc)
            errors.append(f"{name}: {exc}")

    if best is not None:
        return best

    raise RuntimeError(
        "Semua sumber stock Blox Fruits gagal diakses: " + " | ".join(errors)
    )
