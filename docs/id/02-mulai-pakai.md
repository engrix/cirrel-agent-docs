# Mulai Pakai

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `backend/src/cirrel/branding.py`, `transport/telegram/commands.py`,
> `prompt/texts.py::bot_commands`, `i18n/languages.py`, `i18n/modes.py`,
> `tools/control_modes.py`, `tenant/access.py`

---

## 1. Buka bot-nya

**[@cirrelbot](https://t.me/cirrelbot)** — tekan start, atau kirim `/start`.

Apa yang terjadi setelahnya tergantung konfigurasi deployment-nya:

| `CIRREL_ACCESS` | Siapa yang dilayani |
|---|---|
| `owner` (default) | Hanya pemilik deployment, plus id yang ada di `CIRREL_ADMIN_IDS`. Semua orang lain dapat satu penolakan sopan dan tidak lebih — tanpa catatan, tanpa tenant, tanpa giliran. |
| `public` | Siapa pun. Tiap orang jadi tenant terisolasi sendiri dengan riwayat, memori, dan kuota sendiri. Pemilik tetap punya tenant sendiri dan tetap satu-satunya identitas yang bisa bertanya soal sistemnya. |

Admin (`CIRREL_ADMIN_IDS`) dilayani di **kedua** mode, tapi admin adalah *client*, bukan pemilik:
tenant sendiri, tanpa jangkauan ke data pemilik, tanpa pertanyaan sistem.

Kalau lo dapat "This bot is private: only its owner can use it." — itu mode `owner` bekerja sesuai
desain, bukan bug.

---

## 2. Pilih bahasa

`/start` dan `/language` sama-sama mengirim pemilih bahasa:

English · Indonesia · 中文 · 日本語 · 한국어 · Español · Deutsch · Français · **Other**

- Pilihannya disimpan **per tenant**, di `data/tenants/<tenant>/languages.json`.
- Memilih **Other** meminta lo mengetik nama bahasanya. Teks bebas itu hanya dipakai sebagai label UI —
  tidak pernah jadi instruksi ke model.
- Secara internal model selalu bekerja dalam bahasa Inggris: prompt, log, hasil tool, dan catatan
  riwayat semuanya Inggris. Dia meniru bahasa pesan terakhir lo untuk jawabannya sendiri.
- `/language id` (atau kode apa pun) langsung berpindah tanpa pemilih.
- Katalognya di `backend/src/cirrel/i18n/locales/*.json`; `en.json` adalah baseline sekaligus fallback.
  Menambah bahasa = satu entri di `i18n/languages.py` plus satu file JSON, dan ada tes yang menegakkan
  paritas key supaya locale setengah jadi tidak bisa ikut rilis.

---

## 3. Command

Ini command yang didaftarkan bot ke Telegram. `/help` menampilkan daftar ini secara live dari
`getMyCommands`, jadi selalu cocok dengan yang benar-benar terpasang.

| Command | Fungsinya |
|---|---|
| `/start` | Membuka pemilih bahasa (atau menu onboarding saat kontak pertama) |
| `/language` | Pemilih yang sama; `/language <kode>` langsung berpindah |
| `/help` | Command, kemampuan rendering, kemampuan media, menu domain tool, dan core yang selalu aktif |
| `/mode` | Menampilkan atau mengatur mode respons |
| `/controlmode` | Menampilkan atau mengatur mode persetujuan (`approval` atau `full_control`) |
| `/id` | Mencetak objek chat mentah — berguna untuk support dan untuk mencari chat id |
| `/clear` | Melupakan riwayat chat ini dan mereset bahasanya |
| `/stars` | Menampilkan total pembayaran Stars lo |
| `/paysupport` | Mengarahkan pertanyaan pembayaran ke kontak support pemilik |
| `/approve <id>` | Menyetujui aksi yang tertunda |
| `/deny <id>` | Menolak aksi yang tertunda |

### Soal `/mode`

Mode responsnya cuma **satu**: `single`. Tiap giliran menjalankan direktif kerja yang sama, dan
jawabannya sepanjang yang benar-benar dibutuhkan tugasnya.

Build lama punya `normal`, `uncensored`, `quick`, `deep`, `quick_uncen`, `deep_uncen`. Nama-nama itu
masih dikenali — dinormalisasi ke `single` saat dibaca dan saat ditulis — jadi chat yang pernah memilih
mode sebelum konsolidasi tetap jalan tanpa skrip migrasi. Mereka **alias key, bukan mode hidup**.

Nada bukan mode. Kedalaman bukan mode. Sikap "coba dulu" yang dulu hidup di mode "uncensored" sekarang
adalah kontrak persona default.

### Soal `/controlmode`

Dua mode, disimpan per tenant:

| Mode | Perilakunya |
|---|---|
| `approval` (**default**) | Setiap aksi keluar yang berisiko menghentikan giliran dan mengirim kartu persetujuan ke principal. |
| `full_control` | Tulisan pihak ketiga yang reversible lanjut **tanpa** kartu. Gerbangnya tetap aktif: kredensial, pembayaran, pembuatan managed bot, dan operasi deployment-global tetap pada keputusannya, dan setiap aksi yang lanjut dicatat ke `full_control_log` supaya lo diberi tahu setelahnya. |

`full` diterima sebagai alias input dan dinormalisasi ke `full_control`. Nilai tersimpan yang tidak
dikenal atau tidak terbaca dibaca sebagai `approval` — fail closed, tidak pernah fail open.

**Siapa yang boleh mengubahnya:** hanya pemilik deployment, atau id orang dari tenant itu sendiri.
Anggota grup atau pihak ketiga di thread secretary tidak bisa mematikan gerbang persetujuan untuk tenant
orang lain. Tenant chat dan grup tidak punya satu principal yang bisa diautentikasi, jadi mereka
ditolak alih-alih ditebak.

---

## 4. Ngobrol seperti biasa

Tidak ada sintaks khusus. Lo kirim pesan; dia menjawab.

Yang bisa dia lihat dalam satu giliran: 32 giliran terakhir chat ini (`DEFAULT_HISTORY_CAP`), jurnal
aksi tersimpan berisi 40 aksi terakhir, klaim memori durable tentang lo, dan pengingat yang lo
jadwalkan. Itu jendela konteksnya — bukan transkrip tanpa batas.

Lo bisa mengirim:

- **Teks** — pertanyaan, tugas, permintaan mengubah sesuatu di chat.
- **Foto** — dia bisa melihatnya. Foto sampai 6 MB; yang lebih besar ditolak dengan jujur, bukan
  dipotong diam-diam.
- **Voice note** — sampai 12 MB, ditranskrip lalu dijawab.
- **PDF** — sampai 20 MB, teksnya diekstrak lalu dijawab. Batas 20 MB itu batas unduhan bot dari
  Telegram sendiri, bukan pilihan sembarangan.
- **Album** — sampai 10 foto; dia menunggu 1,2 detik untuk sisa grupnya supaya menjawab sekali, bukan
  sepuluh kali.

Selagi bekerja, lo melihat **draft live** yang terisi progresif, dengan tombol **Stop** native. Menekan
Stop mengakhiri generasinya dan mengirim pesan "stopped" eksplisit — bukan meninggalkan stream
setengah jadi menggantung.

---

## 5. Persetujuan

Kalau sebuah aksi butuh izin, gilirannya **berhenti** — tidak lanjut di latar belakang dan tidak
diam-diam melewati aksinya.

Lo dapat kartu yang menjelaskan apa yang mau dia lakukan, dengan tombol **Approve** dan **Deny**. Lo juga
bisa menjawab dengan `/approve <id>` atau `/deny <id>`.

Tiga properti yang layak diketahui:

1. **Call yang persis ditahan, bukan diulang dari awal.** Saat disetujui, tool call yang tersimpan
   dieksekusi apa adanya. Model tidak dapat percobaan kedua untuk memutuskan maksudnya.
2. **Sekali pakai.** Sebuah checkpoint hanya bisa diputuskan sekali. Tap kedua tidak bisa
   mengeksekusinya dua kali.
3. **Kedaluwarsa.** Kartu yang tidak dijawab lebih dari 24 jam ditandai `STALLED` oleh sweep, dan aksi
   yang stalled tidak akan pernah bisa dilanjutkan. Fail closed.

`ASK_TIMEOUT` untuk tombol interaktif adalah **90 detik** — sengaja pendek. Tombol yang memblokir worker
thread selama empat menit lebih buruk daripada tombol yang kedaluwarsa dan membiarkan gilirannya lanjut
dengan jujur.

---

## 6. Yang sebaiknya dicoba dulu

Urutan singkat yang menguji permukaan utamanya:

1. `/start` → pilih bahasa lo.
2. Tanya sesuatu yang butuh fakta terkini: *"harga X sekarang berapa"* — perhatikan dia memakai tool web.
3. Kirim foto dan tanya isinya apa.
4. Minta *"ingatkan gue besok jam 9 buat kirim invoice"* — itu pengingat terjadwal, bukan catatan buat
   dirinya sendiri.
5. Minta dia melakukan sesuatu di chat lain — itu seharusnya menghasilkan kartu persetujuan, bukan aksi.
6. Kirim `/controlmode` untuk melihat lo sedang di mode mana sebelum mengubahnya.

Kalau salah satu berperilaku beda dari deskripsi ini, itu layak dilaporkan — dokumen ini mengklaim
jalur-jalur itu ada dan diuji.

---

## 7. Kalau lo operator

Deployment bukan urusan user, tapi dua fakta tetap penting bahkan buat user:

- Bot dan Mini App adalah **dua proses terpisah** di satu VPS: `cirrel-bot.service` (long-poll Telegram)
  dan `cirrel-ops.service` (HTTP server di `127.0.0.1:8787`). Caddy hanya mengekspos `/miniapp`,
  `/miniapp.html`, dan `/api/webapp/*` — ops console tidak pernah terjangkau dari luar.
- Storage-nya **hanya PostgreSQL**. Tidak ada lagi pemilih backend; boot yang masih menyebut backend
  lain ditolak, bukan diturunkan diam-diam.

Langkah deployment lengkap ada di repo produk (`deploy/DEPLOY.md`) dan di luar cakupan dokumen ini.

---

Lanjut: [Fitur](03-fitur.md) — apa yang benar-benar ada, dengan status per fitur.
