# FCFS Arming Procedure — cron-based (adopted 2026-11-11 after the Sidecoin miss)

## Why
On 2026-11-11 the Sidecoin free claim was fully prepared and confirmed, but the
broadcast never happened: the long-lived background fire.js process was killed
THREE times by VM replacements/restarts (armed 14:54 → dead by 16:55; re-arm
16:56 → SIGTERM in seconds; guard re-arm 19:51 → died before the 20:00:56 open;
log stops at arming, zero trigger lines; on-chain freeSold hit 500/500 with our
balance untouched). Lesson: **never rely on a background process surviving on
this VM.** Runtime-managed cron jobs DO survive VM replacement — so the arming
itself must happen inside a cron run, minutes before T.

## Standing rules
1. Per confirmed FCFS mint, create TWO runonce crons (owner: the relevant
   goal, usually `goal:future-mint-and-free-share-round-monitoring`;
   delivery: the chat where the user confirmed):
   - **Guard at T-15 min** — checks only, never arms. Gives the user time to
     fix blockers that need their hands (devMode off, session expired).
   - **Arm+fire+report at T-2 min** — reinstalls baw if missing, verifies,
     starts fire.js, waits through the fire, verifies the result on-chain,
     and reports the outcome to the user itself.
2. fire.js is started ONLY inside the T-2 cron run (background exec from that
   run). It needs to live ~3 minutes, not hours. A manually armed background
   fire may exist as a bonus layer, but it is never the plan of record, and
   the T-2 run must check for an existing lock/result before starting a
   second fire (fire.js's own lock also guards double-broadcast).
3. All On-Chain Safety Rails still apply: the user's explicit confirmation of
   the one-line summary happens in chat BEFORE these crons are created.
   Nothing about the target (contract, calldata, value, start) may change
   after confirmation without re-confirming.
4. Start time must be the on-chain start (read the contract getter), in
   HH:MM:SS local time — sites often round to the minute (Sidecoin's site
   said 20:00, the contract said 20:00:56).

## Fill-ins per mint
- `<LABEL>` — e.g. sidecoin_free
- `<CONTRACT>` — sale contract, copied character-perfect from the official site
- `<DATA>` — full calldata hex (e.g. 0xf366afc9 for claimFree())
- `<VALUE>` — 0 for free claims; for paid, the user-stated amount, always
  paired with `--maxValue <VALUE>`
- `<START_HHMMSS>` — on-chain start, Asia/Jakarta
- `<START_UNIX>` — same instant, unix seconds
- `<T-15>` / `<T-2>` — ISO local datetimes for the two runonce schedules
- `<DESCRIBE>` — one-line human description (project, function, per-wallet
  amount, free cap) for reports

## Cron A body — guard at T-15 (checks only)
```
Kamu adalah penjaga prasyarat untuk satu fastmint FCFS yang SUDAH dikonfirmasi
user. Tugasmu HANYA memeriksa — dilarang memasang fire atau broadcast apa pun.

Target: <DESCRIBE>. Kontrak <CONTRACT>, calldata <DATA>, nilai <VALUE> BNB,
mulai <START_HHMMSS> WIB (unix <START_UNIX>), label <LABEL>, dari wallet
0x02B0c04bc7a0EB723CC8A20A592580fE23EbE9ED.

Periksa (selesaikan dalam ±5 menit):
1. baw ada? Bila 'baw: command not found', reinstall:
   npm install -g @binance/agentic-wallet
2. `baw wallet status` harus CONNECTED.
3. cd ~/workspace/fastmint && ./fastmint.sh bench — devMode harus ON,
   sesi belum kedaluwarsa, saldo cukup untuk gas (free) / nilai+gas (paid).
4. Baca ulang keadaan kontrak (eth_call): sale belum mulai / kuota free
   belum habis / fase masih pending-selling seperti saat konfirmasi.

Pelaporan:
- Semua sehat → selesai TANPA pesan (diam = sehat).
- Ada blocker → kirim SATU pesan Bahasa Indonesia ke user menyebut blocker
  spesifik + cara memperbaikinya (devMode mati → nyalakan di aplikasi
  Binance; sesi putus → setujui sign-in ulang; saldo kurang → top-up).
  Sebutkan bahwa tembakan tetap dijadwalkan dan akan dicoba lagi otomatis
  di T-2 menit.
```

## Cron B body — arm + fire + report at T-2
```
Kamu menjalankan tembakan fastmint FCFS yang SUDAH dikonfirmasi user.
Jangan minta konfirmasi ulang. Selesaikan seluruh rangkaian ini dalam run ini.

Target: <DESCRIBE>. Perintah fire (persis ini, background, TANPA --dry):
cd ~/workspace/fastmint && ./fastmint.sh fire --to <CONTRACT> --data <DATA>
--value <VALUE> [--maxValue <VALUE> bila paid] --start <START_HHMMSS>
--label <LABEL>

Langkah:
1. Prasyarat cepat: baw ada (reinstall bila hilang:
   npm install -g @binance/agentic-wallet); `baw wallet status` = CONNECTED;
   bench menunjukkan devMode ON dan saldo cukup. Bila ada yang gagal DAN
   tidak bisa diperbaiki dari sini (devMode mati / sesi putus), kirim pesan
   blocker ke user SEGERA dan akhiri — jangan broadcast dengan cara lain.
2. Cek duplikat: cari proses fire.js untuk kontrak ini dan file hasil/lock
   <LABEL> di ~/workspace/fastmint/runs/. Bila fire lain sudah bersiaga
   sehat, jangan mulai yang kedua — cukup pantau hasilnya di langkah 4.
3. Bila belum ada: mulai perintah fire di atas sebagai background exec.
   Verifikasi log awalnya: start = unix <START_UNIX>, call ter-decode
   sesuai target, from wallet user.
4. Tunggu sampai proses selesai (poll log-nya; fire tuntas ±1-3 menit
   setelah start). Baca hasil akhirnya di log runs/ (baris EXECUTE / tx hash
   / status sukses-gagal / alasan berhenti).
5. Verifikasi on-chain: saldo token hasil klaim di wallet user dan/atau
   getter klaim kontrak (mis. freeClaimed/freeSold). Bedakan tegas:
   broadcast terkirim & sukses / terkirim tapi revert / tidak terkirim.
6. Laporkan ke user dalam Bahasa Indonesia, singkat: hasil akhir, tx hash
   bila ada, jumlah token yang masuk bila sukses, atau alasan gagal yang
   sebenarnya (slot habis, revert, blocker) — jangan mengarang.
Dilarang: mengubah kontrak/calldata/nilai/jam mulai; broadcast kedua;
menyentuh proyek lain.
```

## After-action
- Log the outcome on the owning goal's timeline and update MEMORY.md
  (replace the "armed" note with the verified outcome + tx hash).
- If the fire missed because the process died even inside the T-2 window,
  escalate the design (e.g. arm at T-1 and pre-stage everything else);
  do not silently reuse a pattern that already failed twice.
