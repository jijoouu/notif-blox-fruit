## ☁️ Cara Menjalankan 24/7 di Cloud Gratis (GitHub Actions — Tetap Jalan Walaupun PC Mati!)

Dengan **GitHub Actions**, bot akan dijalankan otomatis oleh server GitHub setiap 5 menit selama **24 jam penuh secara gratis (tanpa kartu kredit)** meskipun laptop/PC Anda dimatikan total. Token bot Anda juga 100% aman karena disimpan di **GitHub Secrets** (tidak ikut ter-upload karena file `.env` sudah dikecualikan di `.gitignore`).

### Langkah 1 — Buat Repository Baru di GitHub
1. Buka [github.com/new](https://github.com/new) dan login ke akun GitHub Anda.
2. Isi **Repository name** bebas, misalnya: `notif-blox-fruit`
3. Pilih **Public** *(disarankan Public agar kuota menit GitHub Actions 100% Unlimited & Gratis selamanya; aman karena token rahasia Anda tidak ada di dalam kode!)*.
4. Klik tombol **Create repository**.

### Langkah 2 — Upload Proyek Ini ke GitHub
Buka terminal / PowerShell di folder proyek ini (`d:\jijo\Project\Notif_Fruit`), lalu jalankan perintah berikut (ganti URL dengan URL repository GitHub Anda):
```powershell
git init
git add .
git commit -m "Initial commit: Blox Fruits Cloud Notifier"
git branch -M main
git remote add origin https://github.com/USERNAME_ANDA/notif-blox-fruit.git
git push -u origin main
```

### Langkah 3 — Masukkan Token Rahasia di GitHub Secrets
1. Buka halaman repository GitHub Anda di browser.
2. Klik menu **Settings** (di tab atas repository) -> di menu kiri pilih **Secrets and variables** -> klik **Actions**.
3. Klik tombol hijau **New repository secret**:
   - **Name:** `TELEGRAM_BOT_TOKEN`
   - **Secret:** *(Tempel token bot dari `@BotFather`)*
   - Klik **Add secret**.
4. *(Opsional)* Tambahkan satu secret lagi agar Chat ID Anda selalu otomatis terdaftar:
   - **Name:** `TELEGRAM_CHAT_ID`
   - **Secret:** `8432840408` *(atau Chat ID Telegram Anda)*
   - Klik **Add secret**.

### Langkah 4 — Tes Jalankan Sekali di Tab Actions!
1. Klik tab **Actions** di bagian atas repository GitHub Anda.
2. Klik workflow **"Blox Fruits Cloud Notifier"** di sebelah kiri.
3. Klik tombol **Run workflow** -> klik tombol hijau **Run workflow**.
4. Selesai! 🎉 Mulai saat itu, server GitHub akan otomatis mengecek **Normal Shop** & **Mirage Shop** setiap 5 menit (serta memproses perintah `/stock`, `/add`, `/remove` yang Anda kirimkan ke bot) selama 24 jam nonstop walaupun laptop/PC Anda mati!

> **⚠️ Catatan Penting:** Jangan menjalankan `python bot.py` di laptop dan di GitHub Actions secara bersamaan dengan token bot yang sama supaya tidak berebut pesan masuk (`getUpdates`). Jika sudah aktif di GitHub Actions, Anda bebas menutup terminal dan mematikan PC!
