/**
 * ============================================================================
 * 🍎 BLOX FRUITS 24/7 LIVE WEB DASHBOARD & MULTI-CHANNEL NOTIFIER
 * Platform : Cloudflare Workers (100% GRATIS SELAMANYA, TANPA KARTU KREDIT, ANTI-SLEEP!)
 * Fitur    :
 *   1. Website Live Dashboard modern yang TIDAK PERNAH TIDUR (0ms cold start).
 *   2. Cron Trigger otomatis mengecek pergantian Normal Shop (4 jam) & Mirage Shop (2 jam).
 *   3. Multi-Notifikasi setiap ada restock:
 *      - 📱 Telegram (Gratis via API)
 *      - 💬 WhatsApp (Gratis via Fonnte API / CallMeBot WhatsApp API)
 *      - 📧 Email (Gratis 3.000 email/bulan via Resend API tanpa kartu kredit)
 *   4. Webhook Telegram Real-Time (<0.2 detik balas /stock, /wishlist, /add, /remove)
 *      TANPA PERLU SERVER NYALA!
 * ============================================================================
 */

const FRUIT_CATALOG = {
  "Rocket": { beli: 5000, robux: 50, rarity: "Common", emoji: "🚀" },
  "Spin": { beli: 7500, robux: 75, rarity: "Common", emoji: "🌀" },
  "Blade": { beli: 30000, robux: 100, rarity: "Common", emoji: "⚔️" },
  "Chop": { beli: 30000, robux: 100, rarity: "Common", emoji: "🪓" },
  "Spring": { beli: 60000, robux: 180, rarity: "Common", emoji: "🪀" },
  "Bomb": { beli: 80000, robux: 220, rarity: "Common", emoji: "💣" },
  "Smoke": { beli: 100000, robux: 250, rarity: "Common", emoji: "💨" },
  "Spike": { beli: 180000, robux: 380, rarity: "Common", emoji: "🌵" },
  "Flame": { beli: 250000, robux: 550, rarity: "Uncommon", emoji: "🔥" },
  "Falcon": { beli: 300000, robux: 650, rarity: "Uncommon", emoji: "🦅" },
  "Ice": { beli: 350000, robux: 750, rarity: "Uncommon", emoji: "❄️" },
  "Sand": { beli: 420000, robux: 850, rarity: "Uncommon", emoji: "🏜️" },
  "Dark": { beli: 500000, robux: 950, rarity: "Uncommon", emoji: "🌑" },
  "Eagle": { beli: 550000, robux: 975, rarity: "Uncommon", emoji: "🦅" },
  "Diamond": { beli: 600000, robux: 1000, rarity: "Uncommon", emoji: "💎" },
  "Light": { beli: 650000, robux: 1100, rarity: "Rare", emoji: "✨" },
  "Rubber": { beli: 750000, robux: 1200, rarity: "Rare", emoji: "🥊" },
  "Barrier": { beli: 800000, robux: 1250, rarity: "Rare", emoji: "🛡️" },
  "Creation": { beli: 800000, robux: 1250, rarity: "Rare", emoji: "🧱" },
  "Ghost": { beli: 940000, robux: 1275, rarity: "Rare", emoji: "👻" },
  "Magma": { beli: 960000, robux: 1300, rarity: "Rare", emoji: "🌋" },
  "Magnet": { beli: 980000, robux: 1350, rarity: "Rare", emoji: "🧲" },
  "Quake": { beli: 1000000, robux: 1500, rarity: "Legendary", emoji: "🌊" },
  "Buddha": { beli: 1200000, robux: 1650, rarity: "Legendary", emoji: "🧘" },
  "Love": { beli: 1300000, robux: 1700, rarity: "Legendary", emoji: "💖" },
  "Spider": { beli: 1500000, robux: 1800, rarity: "Legendary", emoji: "🕷️" },
  "Sound": { beli: 1700000, robux: 1900, rarity: "Legendary", emoji: "🎵" },
  "Phoenix": { beli: 1800000, robux: 2000, rarity: "Legendary", emoji: "🐦‍🔥" },
  "Portal": { beli: 1900000, robux: 2000, rarity: "Legendary", emoji: "🌀" },
  "Rumble": { beli: 2100000, robux: 2100, rarity: "Legendary", emoji: "⚡" },
  "Lightning": { beli: 2100000, robux: 2100, rarity: "Legendary", emoji: "⚡" },
  "Pain": { beli: 2300000, robux: 2200, rarity: "Legendary", emoji: "🐾" },
  "Blizzard": { beli: 2400000, robux: 2250, rarity: "Legendary", emoji: "🌨️" },
  "Gravity": { beli: 2500000, robux: 2300, rarity: "Mythical", emoji: "☄️" },
  "Mammoth": { beli: 2700000, robux: 2350, rarity: "Mythical", emoji: "🦣" },
  "T-Rex": { beli: 2700000, robux: 2350, rarity: "Mythical", emoji: "🦖" },
  "Dough": { beli: 2800000, robux: 2400, rarity: "Mythical", emoji: "🍩" },
  "Shadow": { beli: 2900000, robux: 2425, rarity: "Mythical", emoji: "🦇" },
  "Venom": { beli: 3000000, robux: 2450, rarity: "Mythical", emoji: "☠️" },
  "Control": { beli: 3200000, robux: 2500, rarity: "Mythical", emoji: "🎛️" },
  "Gas": { beli: 3200000, robux: 2500, rarity: "Mythical", emoji: "🧪" },
  "Spirit": { beli: 3400000, robux: 2550, rarity: "Mythical", emoji: "☯️" },
  "Tiger": { beli: 3500000, robux: 2600, rarity: "Mythical", emoji: "🐯" },
  "Leopard": { beli: 5000000, robux: 3000, rarity: "Mythical", emoji: "🐆" },
  "Yeti": { beli: 5000000, robux: 3000, rarity: "Mythical", emoji: "🦍" },
  "Kitsune": { beli: 8000000, robux: 4000, rarity: "Mythical", emoji: "🦊" },
  "Dragon": { beli: 15000000, robux: 5000, rarity: "Mythical", emoji: "🐉" }
};

const DEFAULT_WISHLIST = ["Kitsune", "Dragon", "Leopard", "Yeti", "Gas", "Dough", "Buddha", "Portal"];

const RARITY_BADGE = {
  Common: "⚪",
  Uncommon: "🔵",
  Rare: "🟣",
  Legendary: "🟡",
  Mythical: "🔴"
};

function enrichFruit(rawName, beli = 0, robux = 0, rarity = "") {
  let cleanName = (rawName || "").trim();
  let meta = FRUIT_CATALOG[cleanName];
  if (!meta) {
    for (const [k, v] of Object.entries(FRUIT_CATALOG)) {
      if (k.toLowerCase() === cleanName.toLowerCase()) {
        cleanName = k;
        meta = v;
        break;
      }
    }
  }
  return {
    name: cleanName,
    beli: beli || (meta ? meta.beli : 0),
    robux: robux || (meta ? meta.robux : 0),
    rarity: rarity || (meta ? meta.rarity : "Common"),
    emoji: meta ? meta.emoji : "🍎"
  };
}

function ensureAlwaysInStock(list) {
  const map = new Map();
  for (const item of list) map.set(item.name.toLowerCase(), item);
  if (list.length > 0) {
    if (!map.has("rocket")) map.set("rocket", enrichFruit("Rocket"));
    if (!map.has("spin")) map.set("spin", enrichFruit("Spin"));
  }
  return Array.from(map.values()).sort((a, b) => (a.beli || 999999999) - (b.beli || 999999999));
}

function parseIntClean(str) {
  const d = String(str || "").replace(/[^\d]/g, "");
  return d ? parseInt(d, 10) : 0;
}

// ============================================================================
// 1. MULTI-SOURCE LIVE STOCK SCRAPER (Vulcan Values + BloxFruitsCalc Fallback)
// ============================================================================
async function fetchFromVulcan() {
  const res = await fetch("https://vulcanvalues.com/fragments/stock", {
    headers: {
      "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0.0.0",
      "Accept": "text/html"
    }
  });
  if (!res.ok) throw new Error(`Vulcan HTTP ${res.status}`);
  const html = await res.text();

  const sections = html.match(/<section class="board"[\s\S]*?<\/section>/g) || [];
  let normal = [];
  let mirage = [];

  for (const sec of sections) {
    const h2 = sec.match(/<h2[^>]*>([\s\S]*?)<\/h2>/i);
    if (!h2) continue;
    const title = h2[1].toLowerCase();
    const tiles = sec.match(/<a class="tile"[\s\S]*?<\/a>/g) || [];
    const parsed = [];

    for (const tile of tiles) {
      const nameM = tile.match(/<span class="tile-name">([\s\S]*?)<\/span>/);
      const rarM = tile.match(/<span class="tile-rar">([\s\S]*?)<\/span>/);
      const prices = [...tile.matchAll(/<span class="tile-price[^"]*">([\s\S]*?)<\/span>/g)];
      if (!nameM) continue;
      let beli = 0, robux = 0;
      for (const p of prices) {
        if (p[1].includes("R$")) robux = parseIntClean(p[1]);
        else beli = parseIntClean(p[1]);
      }
      parsed.push(enrichFruit(nameM[1], beli, robux, rarM ? rarM[1].trim() : ""));
    }

    if (title.includes("normal")) normal = ensureAlwaysInStock(parsed);
    else if (title.includes("mirage")) mirage = ensureAlwaysInStock(parsed);
  }

  if (!normal.length && !mirage.length) throw new Error("Vulcan empty");
  return { normal, mirage, source: "Vulcan Values" };
}

async function fetchFromBFCalc() {
  const res = await fetch("https://bloxfruitscalc.com/stock", {
    headers: { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0.0.0" }
  });
  if (!res.ok) throw new Error(`BFCalc HTTP ${res.status}`);
  const html = await res.text();

  function parseSection(id, stopMarker) {
    const idx = html.indexOf(`id="${id}"`);
    if (idx === -1) return [];
    let chunk = html.slice(idx, idx + 14000);
    const stopIdx = chunk.indexOf(stopMarker);
    if (stopIdx !== -1) chunk = chunk.slice(0, stopIdx);

    const re = /<span class="flex-1 font-semibold text-sm">([^<]+)<\/span>[\s\S]*?<span class="text-xs font-bold[^"]*">([^<]+)<\/span>/g;
    const list = [];
    let m;
    while ((m = re.exec(chunk)) !== null) {
      list.push(enrichFruit(m[1], parseIntClean(m[2])));
    }
    return ensureAlwaysInStock(list);
  }

  const normal = parseSection("normal", 'id="mirage"');
  const mirage = parseSection("mirage", "Previous Blox Fruits");
  if (!normal.length && !mirage.length) throw new Error("BFCalc empty");
  return { normal, mirage, source: "BloxFruitsCalc" };
}

async function fetchBestStock() {
  try {
    return await fetchFromVulcan();
  } catch (e1) {
    return await fetchFromBFCalc();
  }
}

function getSignature(items) {
  return items
    .map(f => f.name)
    .filter(n => !["rocket", "spin"].includes(n.toLowerCase()))
    .sort()
    .join(",");
}

function getCountdowns() {
  const now = new Date();
  const secToday = now.getUTCHours() * 3600 + now.getUTCMinutes() * 60 + now.getUTCSeconds();
  const fmt = (sec) => {
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    return h > 0 ? `${h}j ${m}m` : `${m}m`;
  };
  return {
    normalLeft: fmt(14400 - (secToday % 14400)),
    mirageLeft: fmt(7200 - (secToday % 7200))
  };
}

// ============================================================================
// 2. FORMATTERS & MULTI-CHANNEL SENDERS (TELEGRAM + WHATSAPP + EMAIL)
// ============================================================================
function getWishlist(env, storedWishlist) {
  if (Array.isArray(storedWishlist) && storedWishlist.length) return storedWishlist;
  if (env.WISHLIST) {
    return env.WISHLIST.split(",").map(s => s.trim()).filter(Boolean);
  }
  return DEFAULT_WISHLIST;
}

function buildPlainMessage(stock, wishlist, headerTitle) {
  const wishSet = new Set(wishlist.map(w => w.toLowerCase()));
  const { normalLeft, mirageLeft } = getCountdowns();
  const hits = [];

  for (const f of stock.normal) if (wishSet.has(f.name.toLowerCase())) hits.push(`${f.name} (Normal)`);
  for (const f of stock.mirage) if (wishSet.has(f.name.toLowerCase())) hits.push(`${f.name} (Mirage)`);

  const lines = [];
  if (hits.length) {
    lines.push(`🚨🔥 WISHLIST MUNCUL: ${hits.join(" | ")} 🔥🚨`);
    lines.push("━━━━━━━━━━━━━━━━━━━━");
  }
  lines.push(headerTitle);
  lines.push("");
  lines.push(`🏪 NORMAL SHOP (Reset ± ${normalLeft}):`);
  for (const f of stock.normal) {
    const mark = wishSet.has(f.name.toLowerCase()) ? "🎯 [WISHLIST!]" : "";
    lines.push(`• ${f.emoji} ${f.name} (${f.rarity}) — $${f.beli.toLocaleString()} ${mark}`);
  }
  lines.push("");
  lines.push(`🏝️ MIRAGE SHOP (Reset ± ${mirageLeft}):`);
  for (const f of stock.mirage) {
    const mark = wishSet.has(f.name.toLowerCase()) ? "🎯 [WISHLIST!]" : "";
    lines.push(`• ${f.emoji} ${f.name} (${f.rarity}) — $${f.beli.toLocaleString()} ${mark}`);
  }
  lines.push("");
  lines.push(`📡 Sumber: ${stock.source}`);
  return lines.join("\n");
}

function buildTelegramHtml(stock, wishlist, headerTitle) {
  const wishSet = new Set(wishlist.map(w => w.toLowerCase()));
  const { normalLeft, mirageLeft } = getCountdowns();
  const hits = [];

  for (const f of stock.normal) if (wishSet.has(f.name.toLowerCase())) hits.push(`<b>${f.name}</b> ${f.emoji} (Normal)`);
  for (const f of stock.mirage) if (wishSet.has(f.name.toLowerCase())) hits.push(`<b>${f.name}</b> ${f.emoji} (Mirage)`);

  const lines = [];
  if (hits.length) {
    lines.push("🚨🔥 <b>ALERT BUAH WISHLIST MUNCUL!</b> 🔥🚨");
    lines.push("🎯 " + hits.join(" | "));
    lines.push("━━━━━━━━━━━━━━━━━━━━━━");
  }
  lines.push(`<b>${headerTitle}</b>\n`);
  lines.push(`🏪 <b>NORMAL DEALER</b> <i>(Reset ± ${normalLeft})</i>`);
  for (const f of stock.normal) {
    const badge = RARITY_BADGE[f.rarity] || "⚪";
    if (wishSet.has(f.name.toLowerCase())) {
      lines.push(`  🔥🎯 <b><u>${f.name.toUpperCase()}</u></b> ${f.emoji} — <b>$${f.beli.toLocaleString()}</b> ⭐️`);
    } else {
      lines.push(`  ${badge} <b>${f.name}</b> ${f.emoji} <i>(${f.rarity})</i> — <code>$${f.beli.toLocaleString()}</code>`);
    }
  }
  lines.push(`\n🏝️ <b>MIRAGE DEALER</b> <i>(Reset ± ${mirageLeft})</i>`);
  for (const f of stock.mirage) {
    const badge = RARITY_BADGE[f.rarity] || "⚪";
    if (wishSet.has(f.name.toLowerCase())) {
      lines.push(`  🔥🎯 <b><u>${f.name.toUpperCase()}</u></b> ${f.emoji} — <b>$${f.beli.toLocaleString()}</b> ⭐️`);
    } else {
      lines.push(`  ${badge} <b>${f.name}</b> ${f.emoji} <i>(${f.rarity})</i> — <code>$${f.beli.toLocaleString()}</code>`);
    }
  }
  lines.push(`\n📡 <i>Sumber: ${stock.source}</i>`);
  return lines.join("\n");
}

// --- A. Kirim ke TELEGRAM ---
async function sendTelegram(env, chatId, htmlText) {
  if (!env.TELEGRAM_BOT_TOKEN || !chatId) return { skipped: true };
  const res = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      chat_id: String(chatId),
      text: htmlText,
      parse_mode: "HTML",
      disable_web_page_preview: true
    })
  });
  return await res.json();
}

// --- B. Kirim ke WHATSAPP (Mendukung CallMeBot Gratis ATAU Fonnte WA Gateway Indonesia) ---
async function sendWhatsApp(env, plainText) {
  const results = [];

  // Opsi WA 1: CallMeBot (100% Gratis, cukup chat ke nomor CallMeBot untuk dapat apikey)
  if (env.CALLMEBOT_PHONE && env.CALLMEBOT_APIKEY) {
    const url = `https://api.callmebot.com/whatsapp.php?phone=${encodeURIComponent(env.CALLMEBOT_PHONE)}&text=${encodeURIComponent(plainText)}&apikey=${encodeURIComponent(env.CALLMEBOT_APIKEY)}`;
    const res = await fetch(url);
    results.push({ provider: "CallMeBot", status: res.status });
  }

  // Opsi WA 2: Fonnte (Gateway WhatsApp paling populer di Indonesia, tanpa kartu kredit)
  if (env.FONNTE_TOKEN && env.WHATSAPP_TARGET) {
    const res = await fetch("https://api.fonnte.com/send", {
      method: "POST",
      headers: {
        "Authorization": env.FONNTE_TOKEN,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        target: env.WHATSAPP_TARGET,
        message: plainText
      })
    });
    results.push({ provider: "Fonnte", status: res.status });
  }

  return results.length ? results : { skipped: true };
}

// --- C. Kirim ke EMAIL (Via Resend.com - Gratis 3.000 Email/Bulan Tanpa Kartu Kredit!) ---
async function sendEmail(env, stock, wishlist, headerTitle) {
  if (!env.RESEND_API_KEY || !env.NOTIFY_EMAIL_TO) return { skipped: true };
  const plain = buildPlainMessage(stock, wishlist, headerTitle);
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.RESEND_API_KEY}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      from: env.NOTIFY_EMAIL_FROM || "Blox Fruits Notifier <onboarding@resend.dev>",
      to: [env.NOTIFY_EMAIL_TO],
      subject: `🍎 ${headerTitle}`,
      text: plain
    })
  });
  return await res.json();
}

async function broadcastAllChannels(env, state, stock, headerTitle) {
  const wishlist = getWishlist(env, state.wishlist);
  const tgHtml = buildTelegramHtml(stock, wishlist, headerTitle);
  const plain = buildPlainMessage(stock, wishlist, headerTitle);

  const chatIds = new Set(state.subscribers || []);
  if (env.TELEGRAM_CHAT_ID) chatIds.add(String(env.TELEGRAM_CHAT_ID).trim());

  const report = { telegram: [], whatsapp: null, email: null };

  for (const cid of chatIds) {
    if (cid) report.telegram.push(await sendTelegram(env, cid, tgHtml));
  }
  report.whatsapp = await sendWhatsApp(env, plain);
  report.email = await sendEmail(env, stock, wishlist, headerTitle);
  return report;
}

// ============================================================================
// 3. PENYIMPANAN STATE (Cloudflare KV Gratis) & DETEKSI PERGANTIAN RESTOCK
// ============================================================================
async function loadState(env) {
  const fallback = {
    normalSig: "",
    mirageSig: "",
    wishlist: getWishlist(env, null),
    subscribers: env.TELEGRAM_CHAT_ID ? [String(env.TELEGRAM_CHAT_ID).trim()] : [],
    lastCheckedAt: null
  };
  if (!env.STOCK_KV) return fallback;
  try {
    const raw = await env.STOCK_KV.get("BLOX_STATE");
    if (!raw) return fallback;
    return { ...fallback, ...JSON.parse(raw) };
  } catch {
    return fallback;
  }
}

async function saveState(env, state) {
  if (!env.STOCK_KV) return;
  await env.STOCK_KV.put("BLOX_STATE", JSON.stringify(state));
}

async function checkRestockAndNotify(env, forceSend = false) {
  const stock = await fetchBestStock();
  const state = await loadState(env);

  const currNormal = getSignature(stock.normal);
  const currMirage = getSignature(stock.mirage);

  const isFirstRun = !state.normalSig && !state.mirageSig;
  const normalChanged = !isFirstRun && currNormal && currNormal !== state.normalSig;
  const mirageChanged = !isFirstRun && currMirage && currMirage !== state.mirageSig;

  state.normalSig = currNormal || state.normalSig;
  state.mirageSig = currMirage || state.mirageSig;
  state.lastCheckedAt = new Date().toISOString();
  await saveState(env, state);

  if (forceSend || isFirstRun || normalChanged || mirageChanged) {
    let header = "📦 LIVE STOCK BLOX FRUITS SAAT INI";
    if (forceSend) header = "🔔 TES NOTIFIKASI LIVE STOCK BLOX FRUITS";
    else if (isFirstRun) header = "🟢 WEB NOTIFIER 24/7 AKTIF — STOCK SAAT INI";
    else if (normalChanged && mirageChanged) header = "🔔 RESTOCK BARU: NORMAL & MIRAGE SHOP!";
    else if (normalChanged) header = "🔔 RESTOCK BARU: NORMAL SHOP!";
    else if (mirageChanged) header = "🔔 RESTOCK BARU: MIRAGE ISLAND SHOP!";

    const delivery = await broadcastAllChannels(env, state, stock, header);
    return { notified: true, header, stock, delivery };
  }

  return { notified: false, stock };
}

// ============================================================================
// 4. WEBHOOK TELEGRAM INSTAN (0.1 DETIK TANPA SERVER POLLING!)
// ============================================================================
async function handleTelegramWebhook(request, env) {
  const update = await request.json();
  const msg = update.message || update.edited_message;
  if (!msg || !msg.chat || !msg.text) return new Response("OK");

  const chatId = String(msg.chat.id);
  const text = msg.text.trim();
  const [rawCmd, ...rest] = text.split(/\s+/);
  const cmd = rawCmd.toLowerCase().split("@")[0];
  const arg = rest.join(" ").trim();

  const state = await loadState(env);
  const wishlist = getWishlist(env, state.wishlist);

  if (cmd === "/start") {
    if (!state.subscribers.includes(chatId)) {
      state.subscribers.push(chatId);
      await saveState(env, state);
    }
    const stock = await fetchBestStock();
    await sendTelegram(
      env,
      chatId,
      `✅ <b>WEB NOTIFIER 24/7 AKTIF!</b>\nChat ID: <code>${chatId}</code>\nWishlist: <code>${wishlist.join(", ")}</code>\n\n` +
        buildTelegramHtml(stock, wishlist, "📦 LIVE STOCK SAAT INI")
    );
  } else if (cmd === "/stock" || cmd === "/normal" || cmd === "/mirage") {
    const stock = await fetchBestStock();
    const filtered = {
      ...stock,
      normal: cmd === "/mirage" ? [] : stock.normal,
      mirage: cmd === "/normal" ? [] : stock.mirage
    };
    await sendTelegram(env, chatId, buildTelegramHtml(filtered, wishlist, "📦 LIVE STOCK BLOX FRUITS"));
  } else if (cmd === "/wishlist") {
    await sendTelegram(
      env,
      chatId,
      `🎯 <b>WISHLIST AKTIF:</b>\n<code>${wishlist.join(", ") || "(Kosong)"}</code>\n\nTambah: <code>/add Kitsune</code>\nHapus: <code>/remove Portal</code>`
    );
  } else if (cmd === "/add" && arg) {
    const items = arg.split(",").map(s => s.trim()).filter(Boolean);
    for (const raw of items) {
      const found = Object.keys(FRUIT_CATALOG).find(k => k.toLowerCase() === raw.toLowerCase());
      if (found && !wishlist.some(w => w.toLowerCase() === found.toLowerCase())) {
        wishlist.push(found);
      }
    }
    state.wishlist = wishlist;
    await saveState(env, state);
    await sendTelegram(env, chatId, `✅ Wishlist diperbarui:\n<code>${wishlist.join(", ")}</code>`);
  } else if (cmd === "/remove" && arg) {
    const targets = arg.split(",").map(s => s.trim().toLowerCase());
    state.wishlist = arg.toLowerCase() === "all" ? [] : wishlist.filter(w => !targets.includes(w.toLowerCase()));
    await saveState(env, state);
    await sendTelegram(env, chatId, `✅ Wishlist sekarang:\n<code>${state.wishlist.join(", ") || "(Kosong)"}</code>`);
  } else {
    await sendTelegram(
      env,
      chatId,
      "🍎 <b>Blox Fruits 24/7 Cloud Web</b>\n• /stock — Cek Normal & Mirage\n• /wishlist — Lihat buah incaran\n• /add <code>NamaBuah</code>\n• /remove <code>NamaBuah</code>"
    );
  }
  return new Response("OK");
}

// ============================================================================
// 5. TAMPILAN WEBSITE LIVE DASHBOARD MODERN (TIDAK PERNAH TIDUR!)
// ============================================================================
function renderWebHtml(stock, wishlist, channelsActive, baseUrl) {
  const wishSet = new Set(wishlist.map(w => w.toLowerCase()));
  const { normalLeft, mirageLeft } = getCountdowns();

  const renderRows = (items) =>
    items
      .map((f) => {
        const isWish = wishSet.has(f.name.toLowerCase());
        return `
        <div class="row ${isWish ? "wish-hit" : ""}">
          <div class="left">
            <span class="emo">${f.emoji}</span>
            <div>
              <div class="name">${f.name} ${isWish ? '<span class="wish-pill">🎯 WISHLIST</span>' : ""}</div>
              <div class="rar rar-${f.rarity.toLowerCase()}">${f.rarity}</div>
            </div>
          </div>
          <div class="right">
            <div class="beli">$${f.beli.toLocaleString()}</div>
            <div class="robux">R$ ${f.robux.toLocaleString()}</div>
          </div>
        </div>`;
      })
      .join("");

  return `<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="refresh" content="60" />
  <title>Blox Fruits 24/7 Live Stock & Multi-Notifier</title>
  <style>
    :root {
      --bg: #070b18; --card: #11182d; --border: #23325b;
      --text: #f1f5f9; --muted: #94a3b8; --green: #22c55e;
      --blue: #38bdf8; --purple: #c084fc; --gold: #facc15; --red: #f87171;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: radial-gradient(circle at top, #1e1b4b 0%, var(--bg) 60%);
      color: var(--text); min-height: 100vh; padding: 1.75rem 1rem 3rem;
    }
    .wrap { max-width: 980px; margin: 0 auto; }
    .hero {
      background: rgba(17, 24, 45, 0.9); border: 1px solid var(--border);
      border-radius: 18px; padding: 1.4rem 1.6rem; margin-bottom: 1.2rem;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem;
    }
    .hero h1 { font-size: 1.35rem; margin-bottom: 0.3rem; }
    .hero p { color: var(--muted); font-size: 0.88rem; }
    .channels { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.65rem; }
    .ch {
      font-size: 0.76rem; font-weight: 600; padding: 0.3rem 0.7rem; border-radius: 999px;
      border: 1px solid var(--border); background: #0d1326;
    }
    .ch.on { border-color: rgba(34,197,94,0.45); color: #4ade80; background: rgba(34,197,94,0.12); }
    .ch.off { color: var(--muted); opacity: 0.65; }
    .actions { display: flex; gap: 0.6rem; flex-wrap: wrap; }
    .btn {
      cursor: pointer; text-decoration: none; font-size: 0.84rem; font-weight: 600;
      padding: 0.55rem 1rem; border-radius: 10px; border: none; color: #fff;
      background: linear-gradient(135deg, #2563eb, #7c3aed);
    }
    .btn:hover { opacity: 0.92; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 1.2rem; }
    .board { background: var(--card); border: 1px solid var(--border); border-radius: 16px; overflow: hidden; }
    .bhead {
      padding: 1rem 1.25rem; border-bottom: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center;
    }
    .bhead.norm { background: linear-gradient(90deg, rgba(56,189,248,0.18), transparent); }
    .bhead.mir { background: linear-gradient(90deg, rgba(192,132,252,0.22), transparent); }
    .timer {
      font-size: 0.78rem; font-weight: 700; padding: 0.3rem 0.65rem;
      border-radius: 8px; background: rgba(0,0,0,0.35); color: var(--gold);
    }
    .row {
      display: flex; justify-content: space-between; align-items: center;
      padding: 0.82rem 1.25rem; border-bottom: 1px solid rgba(35,50,91,0.5);
    }
    .row:last-child { border-bottom: none; }
    .row.wish-hit { background: rgba(250, 204, 21, 0.1); border-left: 3px solid var(--gold); }
    .left { display: flex; align-items: center; gap: 0.75rem; }
    .emo { font-size: 1.5rem; }
    .name { font-weight: 600; font-size: 0.96rem; display: flex; align-items: center; gap: 0.45rem; }
    .wish-pill {
      font-size: 0.68rem; background: rgba(250,204,21,0.2); color: var(--gold);
      padding: 0.12rem 0.45rem; border-radius: 6px; font-weight: 700;
    }
    .rar { font-size: 0.75rem; font-weight: 600; }
    .rar-common { color: #cbd5e1; } .rar-uncommon { color: var(--blue); }
    .rar-rare { color: var(--purple); } .rar-legendary { color: var(--gold); }
    .rar-mythical { color: var(--red); }
    .right { text-align: right; }
    .beli { font-weight: 700; color: #4ade80; font-size: 0.92rem; }
    .robux { font-size: 0.75rem; color: var(--muted); }
    .footer { margin-top: 1.2rem; color: var(--muted); font-size: 0.82rem; text-align: center; }
    #toast {
      margin-bottom: 1rem; padding: 0.8rem 1rem; border-radius: 10px; display: none;
      background: rgba(34,197,94,0.16); border: 1px solid rgba(34,197,94,0.4); color: #86efac; font-size: 0.88rem;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div>
        <h1>🍎 Blox Fruits 24/7 Live Web & Restock Notifier</h1>
        <p>Serverless Anti-Sleep • Auto-refresh setiap 60 detik • Sumber: <strong>${stock.source}</strong></p>
        <div class="channels">
          <span class="ch ${channelsActive.telegram ? "on" : "off"}">📱 Telegram: ${channelsActive.telegram ? "AKTIF" : "Belum diset"}</span>
          <span class="ch ${channelsActive.whatsapp ? "on" : "off"}">💬 WhatsApp: ${channelsActive.whatsapp ? "AKTIF" : "Belum diset"}</span>
          <span class="ch ${channelsActive.email ? "on" : "off"}">📧 Email: ${channelsActive.email ? "AKTIF" : "Belum diset"}</span>
        </div>
      </div>
      <div class="actions">
        <button class="btn" onclick="testNotify()">🔔 Tes Kirim Notif Sekarang</button>
      </div>
    </div>

    <div id="toast"></div>

    <div class="grid">
      <div class="board">
        <div class="bhead norm">
          <h3>🏪 Normal Dealer</h3>
          <span class="timer">⏳ Reset ± ${normalLeft}</span>
        </div>
        ${renderRows(stock.normal)}
      </div>

      <div class="board">
        <div class="bhead mir">
          <h3>🏝️ Mirage Island Dealer</h3>
          <span class="timer">⏳ Reset ± ${mirageLeft}</span>
        </div>
        ${renderRows(stock.mirage)}
      </div>
    </div>

    <div class="footer">
      🎯 Wishlist Aktif: <strong>${wishlist.join(", ")}</strong> • API JSON: <a href="${baseUrl}/api/stock" style="color:#38bdf8">/api/stock</a>
    </div>
  </div>

  <script>
    async function testNotify() {
      const t = document.getElementById('toast');
      t.style.display = 'block';
      t.textContent = '⏳ Mengirim tes notifikasi ke channel yang aktif (Telegram / WA / Email)...';
      try {
        const r = await fetch('/api/test-notify', { method: 'POST' });
        const d = await r.json();
        t.textContent = d.ok ? '✅ Notifikasi berhasil dikirim! Cek Telegram / WhatsApp / Email Anda.' : ('⚠️ ' + (d.error || 'Gagal'));
      } catch (e) {
        t.textContent = '❌ Gagal memanggil endpoint: ' + e;
      }
    }
  </script>
</body>
</html>`;
}

// ============================================================================
// 6. CLOUDFLARE WORKER ENTRYPOINT (HTTP FETCH + CRON TRIGGER)
// ============================================================================
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Endpoint 1: JSON Live Stock API
    if (url.pathname === "/api/stock") {
      const stock = await fetchBestStock();
      return Response.json({ ok: true, ...stock, countdowns: getCountdowns() });
    }

    // Endpoint 2: Tombol Tes Kirim Notifikasi dari Web Dashboard
    if (url.pathname === "/api/test-notify" && request.method === "POST") {
      if (env.ADMIN_KEY && url.searchParams.get("key") !== env.ADMIN_KEY) {
        return Response.json({ ok: false, error: "Unauthorized" }, { status: 401 });
      }
      const res = await checkRestockAndNotify(env, true);
      return Response.json({ ok: true, ...res });
    }

    // Endpoint 3: Daftarkan Webhook Telegram sekali klik (agar Telegram balas 0.1 detik tanpa server!)
    if (url.pathname === "/setup-telegram-webhook") {
      if (!env.TELEGRAM_BOT_TOKEN) {
        return Response.json({ ok: false, error: "TELEGRAM_BOT_TOKEN belum diisi di Variables Cloudflare!" });
      }
      const webhookUrl = `${url.origin}/telegram-webhook`;
      const tgRes = await fetch(
        `https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/setWebhook?url=${encodeURIComponent(webhookUrl)}`
      );
      return Response.json({ webhookUrl, telegramResponse: await tgRes.json() });
    }

    // Endpoint 4: Penerima Webhook Telegram Instan
    if (url.pathname === "/telegram-webhook" && request.method === "POST") {
      return await handleTelegramWebhook(request, env);
    }

    // Halaman Utama: Website Live Dashboard
    const stock = await fetchBestStock();
    const state = await loadState(env);
    const wishlist = getWishlist(env, state.wishlist);
    const channelsActive = {
      telegram: Boolean(env.TELEGRAM_BOT_TOKEN && (env.TELEGRAM_CHAT_ID || (state.subscribers && state.subscribers.length))),
      whatsapp: Boolean((env.CALLMEBOT_PHONE && env.CALLMEBOT_APIKEY) || (env.FONNTE_TOKEN && env.WHATSAPP_TARGET)),
      email: Boolean(env.RESEND_API_KEY && env.NOTIFY_EMAIL_TO)
    };

    return new Response(renderWebHtml(stock, wishlist, channelsActive, url.origin), {
      headers: { "Content-Type": "text/html; charset=utf-8" }
    });
  },

  // Cron Trigger: Otomatis dipanggil Cloudflare setiap 2 menit (24 jam nonstop, tidak pernah tidur!)
  async scheduled(event, env, ctx) {
    ctx.waitUntil(checkRestockAndNotify(env, false));
  }
};
