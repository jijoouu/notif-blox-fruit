# 🍎 Blox Fruits Stock Notifier (Normal & Mirage Shop) — Telegram Bot

Program Python ringan & stabil untuk memantau pergantian buah di **Normal Dealer** (reset tiap 4 jam) dan **Mirage Island Advanced Dealer** (reset tiap 2 jam) pada game **Blox Fruits**, lalu mengirimkan notifikasi otomatis ke **Telegram** Anda lengkap dengan **Highlight Khusus Buah Incaran (Wishlist)**!

---

## ✨ Fitur Utama
1. **Pantau Kedua Shop Sekaligus**: Mendukung **Normal Stock** dan **Mirage Stock** secara *real-time*.
2. **Multi-Sumber Otomatis (Anti-Down)**: Mengambil data dari *Vulcan Values*, dengan *fallback* otomatis ke *BloxFruitsCalc* dan *BloxFruitsValues* jika salah satu website sedang gangguan.
3. **Semua Update + Highlight Wishlist**: Setiap pergantian stock akan dikirim ke Telegram Anda, dan jika ada buah incaran Anda (misal `Kitsune`, `Dragon`, `Buddha`, `Portal`, `Dough`), pesan akan memunculkan **Banner Alert 🚨🔥** di bagian paling atas!
4. **Auto-Detect Chat ID**: Tidak perlu pusing mencari Chat ID Telegram secara manual — cukup jalankan bot lalu ketik `/start` di Telegram.
5. **Atur Wishlist Langsung dari Chat Telegram**: Tambah/hapus buah incaran kapan saja lewat perintah `/add` dan `/remove` langsung dari HP.

---

## 🚀 Cara Setup (Cuma 2 Menit!)

### Langkah 1 — Buat Bot Telegram Gratis di `@BotFather`
1. Buka aplikasi **Telegram**, cari akun resmi **`@BotFather`** (yang ada centang biru).
2. Kirim pesan: `/newbot`
3. Masukkan nama bebas untuk bot Anda (contoh: `Notif Blox Fruit Saya`).
4. Masukkan *username* bot yang diakhiri kata `bot` (contoh: `jijo_bloxfruit_bot`).
5. `@BotFather` akan memberikan **HTTP API Token** (contoh: `7123456789:AAHxyz...`). **Salin token tersebut.**

### Langkah 2 — Masukkan Token Bot ke File `.env` (Tanpa Perlu `pip install`!)
> Program ini menggunakan **100% library bawaan Python**, jadi Anda **tidak perlu** repot `pip install` apa pun!

1. Duplikat atau ubah nama file `.env.example` menjadi **`.env`** (atau klik 2x `run.bat`, file `.env` akan otomatis dibuatkan!).
2. Buka file `.env` dan tempel token dari `@BotFather`:
```env
TELEGRAM_BOT_TOKEN=7123456789:AAHxyz_TokenBotAndaDisini
TELEGRAM_CHAT_ID=
CHECK_INTERVAL_SECONDS=60
HIDE_ALWAYS_IN_STOCK=false
```

### Langkah 3 — Jalankan Bot!
Klik 2x file **`run.bat`** atau jalankan lewat terminal:
```powershell
python bot.py
```
Terakhir, buka bot yang baru Anda buat di Telegram lalu klik tombol **START** (`/start`). Selesai! Bot akan langsung mengirimkan daftar stock saat ini dan otomatis mengabari Anda setiap ada pergantian buah.

---

## 💬 Daftar Perintah di Chat Telegram

| Perintah | Fungsi |
| :--- | :--- |
| `/start` | Mengaktifkan notifikasi otomatis di chat/grup tersebut & cek stock sekarang |
| `/stock` | Cek daftar buah di **Normal Shop** & **Mirage Shop** detik ini juga |
| `/normal` | Cek daftar buah di **Normal Shop** saja |
| `/mirage` | Cek daftar buah di **Mirage Island Shop** saja |
| `/wishlist` | Melihat daftar buah incaran yang sedang aktif |
| `/add <buah>` | Menambah buah ke Wishlist (contoh: `/add Kitsune, Buddha, Portal`) |
| `/remove <buah>` | Menghapus buah dari Wishlist (contoh: `/remove Portal` atau `/remove all`) |
| `/fruits` | Melihat daftar lengkap semua nama buah di Blox Fruits |
| `/stop` | Mematikan notifikasi otomatis |
| `/help` | Menampilkan panduan perintah |

---

## 🧪 Cara Tes Tanpa Token Telegram
Jika ingin langsung mengetes pengambilan *live stock* Normal & Mirage di terminal tanpa token bot terlebih dahulu:
```powershell
python bot.py --test-fetch
```
