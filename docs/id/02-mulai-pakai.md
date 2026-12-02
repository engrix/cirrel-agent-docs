# Mulai Pakai

## 1. Buka bot-nya

**[@cirrelbot](https://t.me/cirrelbot)** — tekan start, atau kirim `/start`.

Apa yang terjadi setelah itu tergantung konfigurasi deployment:

| `CIRREL_ACCESS` | Siapa yang dilayani |
|---|---|
| `owner` (default) | Hanya pemilik deployment, plus id apa pun di `CIRREL_ADMIN_IDS`. Yang lain dapat satu penolakan sopan dan tidak dapat apa-apa lagi — tanpa catatan, tanpa tenant, tanpa giliran. |
| `public` | Siapa pun. Tiap orang jadi tenant terisolasi dengan riwayat, memori dan kuota sendiri. Pemilik tetap punya tenant sendiri dan tetap satu-satunya identitas yang boleh bertanya soal sistemnya. |

Admin (`CIRREL_ADMIN_IDS`) dilayani di **kedua** mode, tapi admin adalah *klien*, bukan pemilik: tenant
sendiri, tanpa akses ke data pemilik, tanpa pertanyaan sistem.

"This bot is private: only its owner can use it." berarti mode `owner` bekerja sesuai desain, bukan
kerusakan.

---

## 2. Pilih bahasa

`/start` dan `/language` sama-sama mengirim pemilih bahasa:

English · Indonesia · 中文 · 日本語 · 한국어 · Español · Deutsch · Français · **Other**

- Pilihannya disimpan **per tenant**, di `data/tenants/<tenant>/languages.json`.
- Memilih **Other** meminta lo mengetik nama bahasanya. Teks bebas itu jadi label UI saja — tidak pernah
  jadi instruksi untuk model.
- Di dalam, modelnya bekerja dalam bahasa Inggris: prompt, log, hasil tool dan catatan riwayat berbahasa
  Inggris. Dia mengikuti bahasa pesan terakhir lo untuk balasannya sendiri.
- `/language id` (atau kode apa pun) mengganti langsung tanpa pemilih.
- Katalognya ada di `backend/src/cirrel/i18n/locales/*.json`; `en.json` adalah baseline dan fallback.
  Menambah bahasa cukup satu entri di `i18n/languages.py` plus satu file JSON, dan ada test yang menjaga
  paritas key supaya locale setengah jadi tidak bisa ikut rilis.

---

## 3. Command

Ini command yang didaftarkan bot ke Telegram. `/help` merender daftarnya langsung dari `getMyCommands`,
jadi selalu cocok dengan yang benar-benar terpasang.

| Command | Fungsinya |
|---|---|
| `/start` | Membuka pemilih bahasa (atau menu onboarding saat kontak pertama) |
| `/language` | Pemilih yang sama; `/language <kode>` mengganti langsung |
| `/help` | Command, kemampuan rendering, kemampuan media, menu domain tool, dan core yang always-on |
| `/mode` | Menampilkan atau mengatur mode respons |
| `/controlmode` | Menampilkan atau mengatur mode persetujuan (`approval` atau `full_control`) |
| `/id` | Mencetak objek chat mentah — berguna untuk support dan untuk mencari chat id |
| `/clear` | Melupakan riwayat chat ini dan mereset bahasanya |
| `/stars` | Menampilkan total pembayaran Stars lo |
| `/paysupport` | Mengarahkan pertanyaan pembayaran ke kontak support pemilik |
| `/approve <id>` | Menyetujui aksi yang menunggu |
| `/deny <id>` | Menolak aksi yang menunggu |

### Soal `/mode`

Hanya ada **satu** mode respons: `single`. Tiap giliran menjalankan direktif kerja yang sama, dan
jawabannya sepanjang yang memang dibutuhkan tugasnya.

Build lama punya `normal`, `uncensored`, `quick`, `deep`, `quick_uncen` dan `deep_uncen`. Nama-nama itu
masih dikenali — dinormalisasi ke `single` saat dibaca dan saat ditulis — jadi chat yang pernah memilih
mode sebelum konsolidasi tetap jalan tanpa migrasi. Itu **kunci alias, bukan mode yang hidup**.

Nada bukan mode. Kedalaman bukan mode. Sikap attempt-first yang dulu tinggal di mode "uncensored" sekarang
jadi bagian dari kontrak persona default.

### Soal `/controlmode`

Dua mode, disimpan per tenant:

| Mode | Perilakunya |
|---|---|
| `approval` (**default**) | Setiap aksi keluar yang berisiko menghentikan giliran dan mengirim kartu persetujuan ke principal. |
| `full_control` | Penulisan pihak ketiga yang bisa dibatalkan lanjut **tanpa** kartu. Gate-nya tetap aktif: kredensial, pembayaran, pembuatan managed bot dan operasi deployment-global tetap pada keputusannya, dan setiap aksi yang lanjut ditulis ke `full_control_log` supaya lo diberi tahu setelahnya. |

`full` diterima sebagai alias input dan dinormalisasi ke `full_control`. Nilai tersimpan yang tidak dikenal
atau tidak terbaca dibaca sebagai `approval` — fail closed, jangan pernah fail open.

**Siapa yang boleh mengubahnya:** pemilik deployment, atau id milik tenant orang itu sendiri. Anggota grup
atau pihak ketiga di thread secretary tidak bisa mematikan gate persetujuan untuk tenant orang lain. Tenant
chat dan grup tidak punya principal tunggal yang bisa diautentikasi, jadi mereka ditolak alih-alih ditebak.

---

## 4. Ngobrol dengannya

Tidak ada sintaks khusus. Lo kirim pesan; dia menjawab.

Yang bisa dia lihat dalam satu giliran: 32 giliran terakhir chat ini (`DEFAULT_HISTORY_CAP`), jurnal aksi
tersimpan berisi 40 aksi terakhir, klaim memori durable tentang lo, dan pengingat yang lo jadwalkan. Itu
jendela konteksnya — bukan transkrip tanpa batas.

Yang bisa lo kirim:

- **Teks** — pertanyaan, tugas, permintaan mengubah sesuatu di chat.
- **Foto** — dia bisa melihatnya. Foto sampai 6 MB; file yang lebih besar ditolak, bukan dipotong diam-diam.
- **Voice note** — sampai 12 MB, ditranskrip lalu dijawab.
- **PDF** — sampai 20 MB, teksnya diekstrak lalu dijawab. Batas 20 MB itu batas unduh bot dari Telegram
  sendiri, bukan angka sembarangan.
- **Album** — sampai 10 foto; dia menunggu 1,2 detik untuk sisa grupnya supaya menjawab sekali, bukan
  sepuluh kali.

Selagi bekerja, lo melihat **draft langsung** yang terisi bertahap, dengan tombol **Stop** bawaan. Stop
mengakhiri generasinya dan mengirim pesan "stopped" eksplisit, bukan meninggalkan stream setengah jadi.

---

## 5. Persetujuan

Saat sebuah aksi butuh izin, gilirannya **berhenti**. Dia tidak lanjut di latar belakang, dan tidak diam-diam
melewati aksinya.

Lo dapat kartu yang menjelaskan apa yang mau dia lakukan, dengan tombol **Setujui** dan **Tolak**.
`/approve <id>` dan `/deny <id>` melakukan hal yang sama.

Tiga sifat alur persetujuannya:

1. **Panggilan yang persis itu ditahan, bukan diundi ulang.** Saat disetujui, tool call yang tersimpan
   dijalankan apa adanya. Model tidak dapat percobaan kedua untuk memutuskan maksudnya.
2. **Sekali pakai.** Sebuah checkpoint hanya bisa diputuskan sekali. Ketukan kedua tidak bisa
   mengeksekusinya dua kali.
3. **Ada kedaluwarsanya.** Kartu yang tidak dijawab lebih dari 24 jam ditandai `STALLED` oleh sweep, dan
   aksi yang stalled tidak pernah bisa dilanjutkan.

`ASK_TIMEOUT` untuk tombol interaktif adalah **90 detik**. Tombol yang menyandera satu worker thread selama
empat menit lebih buruk daripada tombol yang kedaluwarsa dan membiarkan gilirannya lanjut.

---

## 6. Coba apa dulu

Urutan pendek yang menyentuh permukaan utamanya:

1. `/start` → pilih bahasa.
2. Tanya sesuatu yang butuh fakta terkini: *"harga X sekarang berapa"* — perhatikan dia memakai tool web.
3. Kirim foto dan tanya isinya apa.
4. Minta dia *"ingatkan gue besok jam 9 buat kirim invoice"* — itu pengingat terjadwal, bukan catatan
   untuk dirinya sendiri.
5. Minta dia melakukan sesuatu di chat lain — itu menghasilkan kartu persetujuan, bukan aksi.
6. Kirim `/controlmode` untuk melihat lo sedang di mode mana sebelum mengubahnya.

Kalau salah satu berperilaku beda dari deskripsi ini, itu bug yang layak dilaporkan.

---

## 7. Kalau lo yang menjalankan deployment-nya

Deployment bukan urusan pengguna, tapi dua fakta tetap penting:

- Bot dan Mini App adalah **dua proses terpisah** di satu VPS: `cirrel-bot.service` (long-poll Telegram) dan
  `cirrel-ops.service` (server HTTP di `127.0.0.1:8787`). Caddy hanya mengekspos `/miniapp`,
  `/miniapp.html` dan `/api/webapp/*` — konsol ops tidak pernah terjangkau dari luar.
- Storage-nya **PostgreSQL saja**. Tidak ada pemilih backend; boot yang masih menyebut backend lain
  ditolak, bukan diturunkan diam-diam.

Langkah deployment lengkap ada di repo produk (`deploy/DEPLOY.md`) dan di luar cakupan halaman ini.

---

Lanjut: [Fitur](03-fitur.md) — apa yang ada, dengan status per fitur.
