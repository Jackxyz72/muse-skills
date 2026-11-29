# dl / Autopilot (DeepSeek) — Pendamping AI buat Muse

Paket ini yang dipakai @Jackxyz72 buat memasang **dl (Directionally Local) + Autopilot** sebagai pendamping / "otak DeepSeek" di sebelah agent utama: agent utama tetap yang memutuskan dan mengeksekusi, dl dipanggil untuk pendapat kedua soal coding dan saat agent utama buntu.

dl menjalankan **Autopilot**, agent coding terminal yang di free tier-nya menyediakan akses gratis ke beberapa model — termasuk **DeepSeek V4.1 Flash (1017)**: model MoE 552B parameter yang cuma mengaktifkan ~8B/16B parameter per token, jadi cepat dan irit, kuat di kerjaan terminal/coding agentik, dengan konteks 1 juta token.

---

## Mulai dari sini — daftar free tier + bonus token

Free tier dl: **50 juta token/minggu, tanpa kartu kredit**, reset tiap Senin 07:00. Login-nya pakai akun GitHub (device code).

1. **Buka link undangan ini dulu:** https://dl.new/r/jackxyz72 — tiap orang yang mulai pakai dl lewat undangan ini bikin **dua-duanya dapat bonus +10 juta token/minggu**.
2. **Pasang dl** lewat npm (langkah instal di bawah — jalur npm ini yang terbukti aman; jangan jalankan installer shell dari sumber yang tidak kamu verifikasi sendiri).
3. **Login free tier:** jalankan `autopilot auth directionally-local`, lalu setujui kode device dari HP/browser pakai akun GitHub kamu. Kalau halaman device-code menampilkan kolom **invite code**, isi `jackxyz72` (dari link undangan di langkah 1).
4. Selesai — free tier langsung aktif, tidak ada pembayaran apa pun.

---

## Yang dibutuhkan buat instal

| # | Kebutuhan | Keterangan |
|---|---|---|
| 1 | **Akun GitHub** | Buat login free tier directionally-local (device code). Tidak ada API key yang perlu dibuat atau disimpan. |
| 2 | **Node.js ≥ 22** | Buat menjalankan paket npm `directionallylocal`. |
| 3 | **Koneksi internet** | Buat unduh paket npm + akses layanan free tier saat login dan pemakaian. |

Tidak butuh: kartu kredit, API key berbayar, server sendiri, atau database.

**Kredensial TIDAK disediakan di repo ini** — tiap orang login pakai akun GitHub-nya sendiri. File konfigurasi Autopilot (`~/.config/autopilot/config.json`) berisi kredensial login; jangan pernah dibagikan, di-commit, atau ditempel ke chat.

---

## Cara instal

```bash
mkdir -p ~/workspace/tools/dl
cd ~/workspace/tools/dl
npm install directionallylocal@0.34.0
```

Binary-nya ada di `~/workspace/tools/dl/node_modules/.bin/` (`dl` dan `autopilot`). Cek cepat:

```bash
~/workspace/tools/dl/node_modules/.bin/dl --version
~/workspace/tools/dl/node_modules/.bin/dl status
```

Lalu login free tier:

```bash
~/workspace/tools/dl/node_modules/.bin/autopilot auth directionally-local
```

Ikuti kode device yang muncul: buka halaman verifikasi GitHub dari HP/browser, masukkan kodenya, setujui. (Kolom invite code di halaman itu: isi `jackxyz72` kalau kamu datang dari link undangan di atas.)

## Atur model default ke DeepSeek

Model free tier yang tersedia: `gpt-6-luna`, `gpt-6.1-sol`, `gpt-6-astra`, `deepseek/deepseek-v4.1-flash-1017`.

Buat peran "otak DeepSeek", jadikan DeepSeek model default provider `directionally-local` lewat pengaturan Autopilot, atau sebut modelnya di tiap panggilan dengan `-m deepseek/deepseek-v4.1-flash-1017`.

## Cara pakai (mode sekali jalan)

```bash
~/workspace/tools/dl/node_modules/.bin/autopilot -p "<prompt>" -m deepseek/deepseek-v4.1-flash-1017 < /dev/null
```

- **stdin WAJIB dari `/dev/null`** di mode non-interaktif — kalau tidak, Autopilot menunggu input stdin dan terlihat hang.
- Terverifikasi di setup @Jackxyz72 (2026-11-15, diperbarui 2026-11-29): DeepSeek menjawab ±8–11 detik per panggilan pendek; `gpt-6-luna` ±5 detik.
- Kalau jalan di VM/server yang egress-nya lewat proxy TLS dengan sertifikat khusus, sertakan env sertifikatnya saat launch, contoh: `NODE_EXTRA_CA_CERTS=<path-ca-bundle> NODE_USE_ENV_PROXY=1 autopilot -p "..."`.

## Batasan & aturan main pendamping

- dl/DeepSeek adalah **pendamping**: pendapat kedua, bukan pengambil keputusan. Agent utama yang menilai hasil dan mengeksekusi.
- **Jangan pernah kirim data sensitif** ke jalur ini: kredensial, API key, data wallet, data pribadi, isi akun.
- Kuota free tier 50 juta token/minggu dibagi semua model di provider `directionally-local` — pakai seperlunya buat panggilan pendamping, bukan buat pekerjaan massal.
- Cek sisa/undangan kamu kapan aja dengan `autopilot invite` (menampilkan link undanganmu sendiri, siapa yang bergabung, dan bonusmu).

---

*Dipakai dan terverifikasi oleh @Jackxyz72 sejak 2026-11-15. Link undangan di paket ini adalah link milik @Jackxyz72 — bonus +10 juta token/minggu berlaku dua arah (pengundang dan yang diundang) sesuai aturan free tier dl saat paket ini ditulis.*
