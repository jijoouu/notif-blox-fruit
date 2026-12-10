# ☁️ Panduan Deploy Cloud 24/7 Instan (Balas Chat 1 Detik + Web Dashboard!)

Dengan fitur **Built-in Web Server** (`web_server.py`), bot Anda sekarang menjalankan:
1. **Telegram Bot Real-Time (24 Jam)**: Membalas `/stock`, `/add`, `/remove`, `/help` dalam **1 detik** kapan saja, serta otomatis mengecek pergantian **Normal Shop** & **Mirage Shop** setiap 60 detik.
2. **Halaman Web Live Dashboard (`/`)**: Menampilkan status bot dan daftar buah yang sedang dijual saat dibuka di browser.
3. **Healthcheck Endpoint (`/health`)**: Supaya bisa di-*ping* gratis oleh **UptimeRobot** setiap 5 menit agar server gratis tidak pernah tidur (*sleep*).

---

## 🚀 Langkah 1 — Push Update Web Server ke GitHub Anda
Buka PowerShell di folder `D:\jijo\Project\Notif_Fruit` lalu jalankan:
```powershell
git pull --rebase origin main
git add .
git commit -m "feat: add 24/7 live web server dashboard & Render blueprint"
git push
```

---

## 🌐 Langkah 2 — Pasang Gratis di Render.com (Tanpa Kartu Kredit!)
1. Buka **[render.com](https://render.com)** lalu klik **Get Started for Free** → pilih **Continue with GitHub** (login dengan akun GitHub `jijoouu` Anda).
2. Di Dashboard Render, klik tombol **+ New** (pojok kanan atas) → pilih **Web Service**.
3. Pilih repository **`jijoouu/notif-blox-fruit`** → klik **Connect**.
4. Isi pengaturannya (sebagian besar sudah otomatis terdeteksi):
   - **Name:** `notif-blox-fruit`
   - **Language / Runtime:** `Python 3`
   - **Build Command:** `echo "Ready"` *(kosongkan / isi itu karena tidak butuh install library)*
   - **Start Command:** `python bot.py`
   - **Instance Type:** Pilih **Free** (\$0 / month)
5. Scroll ke bawah ke bagian **Environment Variables**, klik **Add Environment Variable**:
   - Tambahkan variabel ke-1:
     - **Key:** `TELEGRAM_BOT_TOKEN`
     - **Value:** *(Tempel token bot Telegram Anda)*
   - Tambahkan variabel ke-2:
     - **Key:** `TELEGRAM_CHAT_ID`
     - **Value:** `8432840408`
6. Klik tombol **Deploy Web Service**!
7. Tunggu sekitar 1 menit sampai statusnya berubah menjadi hijau **`Live`**. Anda juga akan mendapat link website seperti `https://notif-blox-fruit.onrender.com` yang menampilkan **Live Stock Dashboard** Anda!

---

## ⏰ Langkah 3 — Pasang Anti-Sleep Gratis di UptimeRobot (Agar Online 24 Jam Penuh)
Server gratis Render biasanya akan *sleep* jika websitenya tidak dibuka selama 15 menit. Agar **tidak pernah sleep 24/7 selamanya**:
1. Buka **[uptimerobot.com](https://uptimerobot.com)** dan buat akun gratis (30 detik).
2. Klik **+ Add New Monitor**:
   - **Monitor Type:** `HTTP(s)`
   - **Friendly Name:** `Blox Fruits Bot`
   - **URL (or IP):** Masukkan link Render Anda ditambah `/health`  
     *(Contoh: `https://notif-blox-fruit.onrender.com/health`)*
   - **Monitoring Interval:** `5 minutes`
3. Klik **Create Monitor**.

**Selesai! 🎉** UptimeRobot akan mengetuk pintu `/health` setiap 5 menit sehingga bot Telegram Anda **menyala 24 jam nonstop, membalas semua chat dalam 1 detik, dan langsung mengabari setiap ada pergantian buah Normal maupun Mirage walaupun PC Anda mati!**
