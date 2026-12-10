# 🌐 Panduan Web 24/7 Anti-Tidur + Notif Email / WA / Telegram (100% TANPA KARTU KREDIT!)

Render meminta kartu kredit? **Lupakan Render!** Sekarang Anda punya **2 pilihan Website 24/7 yang TIDAK PERNAH TIDUR** dan **100% TIDAK MEMINTA KARTU KREDIT**, lengkap dengan pengiriman otomatis ke **Email, WhatsApp, dan Telegram** setiap kali buah Normal maupun Mirage restock!

---

## ⭐ PILIHAN A (PALING MUDAH — PAKAI GITHUB YANG SUDAH ANDA BUAT!)
> **GitHub Pages (Website 24/7 Anti-Sleep) + GitHub Actions (Auto-Notif Email/WA/Tele)**  
> **0 Rupiah, 0 Kartu Kredit, Tidak Perlu Daftar Website Baru!**

### 1. Push Update Terbaru Ini ke GitHub
Buka PowerShell di `D:\jijo\Project\Notif_Fruit` lalu jalankan:
```powershell
git pull --rebase origin main
git push
```

### 2. Aktifkan Website 24/7 (GitHub Pages) — Sekali Klik!
1. Buka repository GitHub Anda: `https://github.com/jijoouu/notif-blox-fruit/settings/pages`  
   *(Menu **Settings** → di menu kiri klik **Pages**)*.
2. Pada bagian **Build and deployment**:
   - **Source:** biarkan `Deploy from a branch`
   - **Branch:** ubah dari `None` menjadi **`main`**, lalu folder di sebelahnya ubah dari `/(root)` menjadi **`/docs`**, klik **Save**!
3. Tunggu 30 detik, Website 24/7 Anda langsung aktif selamanya (tidak pernah tidur!) di alamat:  
   👉 **`https://jijoouu.github.io/notif-blox-fruit/`**  
   *(Di website tersebut juga ada tombol **Aktifkan Bunyi Notif Browser** dan kotak **Filter Wishlist**!)*

### 3. Aktifkan Pengiriman ke Email / WhatsApp / Telegram (Pilih Sesuka Hati!)
Buka `https://github.com/jijoouu/notif-blox-fruit/settings/secrets/actions` (**Settings → Secrets and variables → Actions**), lalu tambahkan channel mana saja yang ingin Anda pakai:

- **📱 Telegram (Sudah Aktif di Repo Anda!):**
  - `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID` *(sudah Anda pasang sebelumnya, otomatis langsung jalan!)*

- **📧 Email (100% Gratis Pakai Gmail Sendiri):**
  1. Buka [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) → buat nama bebas `BloxFruit` → salin **16 huruf kode App Password** yang muncul.
  2. Tambahkan 3 Secret di GitHub:
     - `EMAIL_TO` = alamat email tujuan Anda (contoh: `emailanda@gmail.com`)
     - `GMAIL_USER` = alamat Gmail pengirim (bisa sama dengan `EMAIL_TO`)
     - `GMAIL_APP_PASSWORD` = 16 huruf App Password tadi

- **💬 WhatsApp (Tanpa Kartu Kredit):**
  - **Cara 1 — Fonnte (Scan QR WA Indonesia):** Daftar gratis di [fonnte.com](https://fonnte.com), sambungkan perangkat WA, salin Token, lalu isi Secret di GitHub:
    - `FONNTE_TOKEN` = Token dari Fonnte
    - `WHATSAPP_TARGET` = Nomor WA tujuan Anda (contoh: `6281234567890`)
  - **Cara 2 — CallMeBot (Gratis):** Simpan nomor `+34 644 51 95 23` ke kontak HP lalu kirim chat WA: `I allow callmebot to send me messages`, lalu isi Secret di GitHub:
    - `CALLMEBOT_PHONE` = Nomor WA Anda (contoh: `6281234567890`)
    - `CALLMEBOT_APIKEY` = API Key balasan dari CallMeBot

---

## ⚡ PILIHAN B (CLOUDFLARE WORKERS — EDGE WEB 0ms + CRON TIAP 2 MENIT TANPA KARTU KREDIT)
Jika Anda ingin menjalankan semuanya di jaringan Edge Cloudflare (juga **100% tanpa kartu kredit** dan membalas webhook dalam **0.1 detik**):
1. Daftar gratis di **[dash.cloudflare.com](https://dash.cloudflare.com)** (tidak minta kartu kredit).
2. Buka menu **Compute (Workers) → Workers & Pages → Create Worker**.
3. Klik **Edit Code**, hapus isinya, lalu copy-paste seluruh isi file **`cloudflare_worker.js`** dari folder ini → klik **Deploy**.
4. Di tab **Settings → Trigger Events**, tambahkan **Cron Trigger** setiap `*/2 * * * *` (cek tiap 2 menit nonstop).
5. Di tab **Settings → Variables and Secrets**, masukkan `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, atau variabel WA/Email (`FONNTE_TOKEN`, `RESEND_API_KEY`, dll.).
