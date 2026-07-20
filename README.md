# ManhwaAI

> Aplikasi AI **Image-to-Image** yang berjalan **sepenuhnya di lokal** untuk
> mengubah foto kamu menjadi ilustrasi **manhwa / anime** berkualitas tinggi
> sambil mempertahankan identitas karakter, pose, dan komposisi.

ManhwaAI dibangun dengan backend **FastAPI** (mesin Diffusers / ComfyUI / Auto1111)
dan frontend **Next.js + Tailwind + Shadcn UI**. Semua berjalan di komputermu
sendiri — tanpa API berbayar, hanya model open-source gratis.

---

## 📋 Daftar Isi

- [Apa itu ManhwaAI?](#-apa-itu-manhwaai)
- [Yang Dibutuhkan (Prasyarat)](#-yang-dibutuhkan-prasyarat)
- [Cara Instalasi](#-cara-instalasi)
  - [Metode 1: Docker (Paling Mudah & Direkomendasikan)](#metode-1-docker-paling-mudah--direkomendasikan)
  - [Metode 2: Skrip start.sh (Otomatis)](#metode-2-skrip-startsh-otomatis)
  - [Metode 3: Manual (Backend + Frontend Terpisah)](#metode-3-manual-backend--frontend-terpisah)
- [Konfigurasi](#-konfigurasi)
- [Menjalankan Pertama Kali (Unduh Model)](#-menjalankan-pertama-kali-unduh-model)
- [Cara Menggunakan Aplikasi](#-cara-menggunakan-aplikasi)
- [Mode Mesin (Engine)](#-mode-mesin-engine)
- [Struktur Proyek](#-struktur-proyek)
- [Masalah Umum (Troubleshooting)](#-masalah-umum-troubleshooting)
- [Lisensi](#-lisensi)

---

## 🧐 Apa itu ManhwaAI?

ManhwaAI mengubah gambar biasa (foto wajah, pose, atau scene) menjadi gaya
gambar manhwa/anime. Beberapa fitur utamanya:

| Area | Kemampuan |
|------|-----------|
| **Generasi** | Image-to-Image, Text-to-Image, batch, denoise, CFG, seed, resolusi |
| **Model** | Flux Dev, SDXL, Illustrious XL, Pony Diffusion, NoobAI XL (pilih di UI) |
| **ControlNet** | OpenPose, Canny, Depth, Lineart, SoftEdge, Scribble, NormalMap |
| **IP-Adapter** | Face ID, Face Plus, Style Reference (pakai gambar referensi) |
| **LoRA** | Pasang / aktifkan / nonaktifkan / atur bobot |
| **Upscaler** | ESRGAN, 4x UltraSharp, AnimeSharp |
| **Inpainting** | Kuas / mask / penghapus untuk area tertentu |
| **Outpainting** | Perluas kiri / kanan / atas / bawah |
| **Galeri** | Riwayat dengan prompt, model, seed, resolusi, tanggal |
| **Lainnya** | Progress realtime, antrean, slider perbandingan, unduh 1 klik, preset prompt |

---

## 💻 Yang Dibutuhkan (Prasyarat)

Sebelum memulai, pastikan komputer kamu memenuhi hal berikut:

- **Python 3.10+**
- **Node.js 18+** (untuk frontend)
- **Git**
- **(Sangat direkomendasikan)** GPU NVIDIA dengan CUDA — generasi akan jauh lebih cepat.
  Tanpa GPU, aplikasi tetap bisa jalan di CPU tapi **sangat lambat**.
- **Ruang disk minimal 10–20 GB** untuk menyimpan model AI.
- Koneksi internet saat pertama kali untuk mengunduh model.

> 💡 Tips: Jika kamu tidak punya GPU NVIDIA, gunakan metode **Docker** dengan
> pengaturan CPU, atau siapkan kesabaran ekstra karena prosesnya lambat.

---

## 🚀 Cara Instalasi

Ada tiga cara untuk menjalankan ManhwaAI. Pilih salah satu:

### Metode 1: Docker (Paling Mudah & Direkomendasikan)

Cara ini menginstal backend dan frontend sekaligus dalam container, tanpa
harus mengatur Python/Node secara manual.

**Prasyarat:** Install [Docker](https://docs.docker.com/get-docker/) dan
[Docker Compose](https://docs.docker.com/compose/install/). Untuk GPU NVIDIA,
install juga [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/).

1. Clone repositori ini (jika belum):
   ```bash
   git clone https://github.com/ripkimaulana1210-del/Manhwa.git ManhwaAI
   cd ManhwaAI
   ```

2. (Opsional) Buat file `.env` dari contoh:
   ```bash
   cp .env.example .env
   ```
   Sesuaikan nilainya jika perlu (lihat bagian [Konfigurasi](#-konfigurasi)).

3. Jalankan dengan Docker Compose:
   ```bash
   docker compose up --build
   ```
   Untuk menjalankan di background:
   ```bash
   docker compose up -d --build
   ```

4. Buka browser dan kunjungi:
   - Frontend: **http://localhost:3000**
   - Backend API: **http://localhost:8000**

Untuk menghentikan:
```bash
docker compose down
```

---

### Metode 2: Skrip start.sh (Otomatis)

Skrip `start.sh` akan membuat virtual environment Python, menginstal dependensi
backend, dan menjalankan backend + frontend sekaligus.

1. Pastikan Python 3.10+ dan Node.js 18+ sudah terpasang.
2. Dari folder root proyek, jalankan:
   ```bash
   bash start.sh
   ```
   Atau jika permission belum diizinkan:
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

3. Buka **http://localhost:3000** di browser.

Skrip ini akan:
- Membuat `backend/.venv` dan menginstal `requirements.txt`
- Menjalankan `uvicorn` (backend) di port `8000`
- Menjalankan `npm install` dan `npm run dev` (frontend) di port `3000`

Tekan `Ctrl+C` untuk menghentikan keduanya.

---

### Metode 3: Manual (Backend + Frontend Terpisah)

Gunakan cara ini jika kamu ingin mengontrol tiap bagian secara mandiri.

#### A. Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend akan berjalan di **http://localhost:8000**.
Dokumentasi API otomatis tersedia di **http://localhost:8000/docs**.

#### B. Frontend (Next.js)

Buka terminal baru:

```bash
cd frontend
npm install
npm run dev
```

Frontend akan berjalan di **http://localhost:3000**.

> ⚠️ Pastikan backend sudah berjalan duluan sebelum membuka frontend, agar
> API bisa terhubung.

---

## ⚙️ Konfigurasi

Sebagian besar pengaturan sudah bagus secara default. Jika ingin menyesuaikan,
salin file contoh dan edit:

```bash
cp .env.example .env
```

Beberapa variabel penting di `.env`:

| Variabel | Keterangan | Default |
|----------|-----------|---------|
| `ENGINE_BACKEND` | Mesin generasi: `diffusers` \| `comfyui` \| `auto1111` | `diffusers` |
| `DEVICE` | Perangkat: `auto` \| `cuda` \| `cpu` \| `mps` | `auto` |
| `HF_TOKEN` | Token HuggingFace (untuk model gated seperti Flux Dev) | kosong |
| `USE_FP16` | Gunakan presisi setengah (hemat VRAM) | `true` |
| `ENABLE_MODEL_CPU_OFFLOAD` | Pindahkan model ke CPU saat idle (hemat VRAM) | `false` |
| `NEXT_PUBLIC_API_BASE` | Alamat backend yang diakses frontend | `http://localhost:8000` |

Pengaturan lebih lanjut (model, ControlNet, IP-Adapter, upscaler, parameter
default) berada di **`config/config.yaml`**. Kamu bisa menambah model baru
cukup dengan menambahkan entri di sana.

---

## 📦 Menjalankan Pertama Kali (Unduh Model)

Saat pertama kali digunakan, ManhwaAI akan mengunduh model AI dari HuggingFace
ke folder `models/`. Proses ini **hanya terjadi sekali** dan membutuhkan
koneksi internet serta waktu beberapa menit tergantung kecepatan jaringan.

- Model default adalah **Flux Dev**. Jika model ini *gated* (terkunci),
  masukkan `HF_TOKEN` milikmu di `.env` agar bisa diunduh.
- Untuk menghemat ruang/VRAM, kamu bisa mengubah model default di
  `config/config.yaml` (misal ke `sdxl-base` yang lebih ringan).
- Semua model, hasil generasi, dan unggahan disimpan di folder lokal
  (`models/`, `outputs/`, `uploads/`) — tidak ada yang dikirim ke server luar.

---

## 🖱️ Cara Menggunakan Aplikasi

Setelah server berjalan dan kamu membuka **http://localhost:3000**, ikuti
langkah berikut:

1. **Unggah gambar** — Klik area unggah atau seret foto ke halaman utama.
   Ini akan menjadi gambar dasar (image-to-image).
2. **Tulis prompt** — Masukkan deskripsi gaya yang diinginkan, misal:
   `manhwa style, clean lineart, soft shading, detailed eyes`.
3. **Pilih model** — Pilih model dasar dari dropdown (Flux Dev, SDXL, dll).
4. **Atur parameter** — Sesuaikan denoise, CFG scale, steps, seed, dan resolusi
   sesuai selera.
5. **(Opsional) Tambahkan ControlNet / IP-Adapter / LoRA** — Untuk menjaga
   pose, wajah, atau gaya tertentu.
6. **Generate** — Klik tombol generate. Progress akan muncul secara realtime.
7. **Lihat hasil** — Hasil muncul di galeri. Kamu bisa mengunduhnya, membandingkan
   dengan asli (slider), atau melanjutkan mengedit (inpaint/outpaint).

### Tips Penggunaan
- **Denoise rendah (0.3–0.5)** = hasil mirip foto asli. **Denoise tinggi (0.7–0.9)**
  = hasil lebih berubah jadi gaya anime/manhwa.
- Gunakan **IP-Adapter Face ID** agar wajah tetap mirip aslinya.
- Gunakan **ControlNet OpenPose** agar pose tubuh tidak berubah.

---

## 🔧 Mode Mesin (Engine)

ManhwaAI bisa menggunakan tiga mesin berbeda. Atur via `ENGINE_BACKEND`
atau `engine.backend` di `config/config.yaml`:

- `diffusers` — menjalankan model di dalam proses backend (default, fully local).
- `comfyui` — mendelegasikan ke server **ComfyUI** lokal (atur `COMFYUI_URL`).
- `auto1111` — mendelegasikan ke server **Automatic1111** lokal (atur `AUTO1111_URL`).

API tetap sama untuk semua mode, jadi frontend tidak perlu diubah.

---

## 📁 Struktur Proyek

```
ManhwaAI/
├── backend/            # Aplikasi FastAPI
│   ├── api/routers/    # Endpoint REST
│   ├── core/           # Config, device, logging, queue
│   ├── services/       # Generation, ControlNet, IP-Adapter, LoRA, upscale, inpaint
│   ├── models/         # Model Pydantic/DB
│   ├── schemas/        # Skema request/response API
│   └── utils/          # Helper image, files, gpu
├── frontend/           # Aplikasi Next.js + Tailwind + Shadcn
├── models/             # Bobot model yang diunduh
├── outputs/            # Gambar hasil + database galeri
├── uploads/            # Unggahan pengguna
├── config/             # Konfigurasi YAML
├── docs/               # Dokumentasi (ARCHITECTURE.md, API.md)
├── docker-compose.yml  # Orkestrasi Docker
├── start.sh            # Skrip quick-start
└── README.md
```

---

## 🛠️ Masalah Umum (Troubleshooting)

**1. Generasi sangat lambat / out of memory (OOM)**
- Aktifkan `ENABLE_MODEL_CPU_OFFLOAD=true` dan `ENABLE_ATTENTION_SLICING=true`
  di `.env` / `config.yaml`.
- Gunakan model yang lebih ringan (SDXL daripada Flux Dev).
- Turunkan resolusi (misal 512×512 atau 768×768).

**2. Model gagal diunduh (Flux Dev)**
- Model Flux Dev terkunci. Isi `HF_TOKEN` di `.env` dengan token dari
  https://huggingface.co/settings/tokens, lalu coba lagi.

**3. Frontend tidak bisa terhubung ke backend**
- Pastikan backend jalan di `http://localhost:8000`.
- Cek `NEXT_PUBLIC_API_BASE` di `frontend/.env.local` sudah benar.
- Cek `CORS_ORIGINS` di config mencakup `http://localhost:3000`.

**4. `xformers` gagal diinstal (bukan Linux/CUDA)**
- Biarkan komentar (beri `#`) pada baris `xformers` di `requirements.txt`.
  Aplikasi tetap berjalan tanpanya.

**5. Docker tidak mendeteksi GPU**
- Pastikan NVIDIA Container Toolkit terpasang dan `docker compose` menggunakan
  bagian `deploy.resources` GPU (sudah ada di `docker-compose.yml`).

---

## 📜 Lisensi

MIT — bebas digunakan untuk keperluan pribadi maupun komersial. Menggunakan
hanya model open-source.
