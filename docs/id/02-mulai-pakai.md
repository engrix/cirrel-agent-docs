# Mulai Pakai

## 1. Buka botnya

**[@cirrelbot](https://t.me/cirrelbot)**: ketuk start, atau kirim `/start`.

Apa yang terjadi setelahnya tergantung konfigurasi deployment.

| `CIRREL_ACCESS` | Siapa yang dilayani |
|---|---|
| `owner` (default) | Hanya owner deployment, plus id apa pun di `CIRREL_ADMIN_IDS`. Selain itu mendapat satu penolakan sopan dan tidak lebih: tanpa catatan, tanpa tenant, tanpa giliran |
| `public` | Setiap pengirim. Tiap orang menjadi tenant terisolasi dengan riwayat, memori, dan kuotanya sendiri |

Admin dilayani di kedua mode, tapi admin adalah client, bukan owner: tenant-nya sendiri, tanpa jalan
ke data owner.

"This bot is private: only its owner can use it" adalah mode `owner` bekerja sebagaimana dirancang,
bukan kegagalan.

---

## 2. Pilih bahasa

`/start` dan `/language` sama-sama mengirim pemilih bahasa:

English · Indonesia · 中文 · 日本語 · 한국어 · Español · Deutsch · Français · Other

- Pilihan disimpan per tenant, di `data/tenants/<tenant>/languages.json`.
- Memilih **Other** meminta Anda mengetik nama bahasa. Teks bebas itu hanya menjadi label UI. Ia
  tidak pernah menjadi instruksi bagi model.
- Secara internal model bekerja dalam bahasa Inggris: prompt, log, hasil tool, dan catatan riwayat
  berbahasa Inggris. Ia memirror bahasa pesan terakhir Anda di jawabannya.
- `/language id` berganti langsung tanpa pemilih.
- Katalognya di `backend/src/cirrel/i18n/locales/*.json`, dengan `en.json` sebagai baseline dan
  fallback. Menambah bahasa berarti satu entri di `i18n/languages.py` plus satu berkas JSON, dan
  sebuah test menegakkan paritas key sehingga locale yang setengah diterjemahkan tidak bisa dikirim.

---

## 3. Perintah

Sembilan perintah terdaftar di menu Telegram bot. `/help` merender daftar itu langsung dari
`getMyCommands`, sehingga selalu cocok dengan yang terpasang.

| Perintah | Fungsinya |
|---|---|
| `/start` | Membuka pemilih bahasa, atau menu onboarding pada kontak pertama |
| `/language` | Pemilih yang sama. `/language <kode>` berganti langsung |
| `/help` | Perintah, kemampuan rendering, kemampuan media, menu domain tool, inti always-on |
| `/mode` | Menampilkan atau menyetel mode respons |
| `/controlmode` | Menampilkan atau menyetel mode approval |
| `/id` | Mencetak objek chat mentah, berguna untuk dukungan dan mencari chat id |
| `/clear` | Melupakan riwayat chat ini dan mereset bahasanya |
| `/stars` | Menampilkan total pembayaran Stars Anda |
| `/paysupport` | Mengarahkan pertanyaan pembayaran ke kontak dukungan |

Dua lagi ditangani tapi sengaja absen dari menu, karena diketik sebagai jawaban atas kartu tertentu:

| Perintah | Fungsinya |
|---|---|
| `/approve <id>` | Menyetujui aksi yang tertunda |
| `/deny <id>` | Menolak aksi yang tertunda |

### Tentang `/mode`

Ada tepat satu mode respons: `single`. Setiap giliran menjalankan direktif kerja yang sama, dan
jawabannya sepanjang yang dibutuhkan tugas.

Build lama punya `normal`, `uncensored`, `quick`, `deep`, `quick_uncen`, dan `deep_uncen`. Nama-nama
itu masih terselesaikan karena dinormalisasi ke `single` saat baca dan saat tulis, sehingga chat yang
memilih mode sebelum konsolidasi tetap berjalan tanpa migrasi. Itu kunci alias, bukan mode hidup.

Nada bukan mode, dan kedalaman bukan mode. Sikap attempt-first yang dulu hidup di mode "uncensored"
sekarang bagian dari kontrak sikap default.

### Tentang `/controlmode`

Dua mode, disimpan per tenant.

| Mode | Perilaku |
|---|---|
| `approval` (default) | Setiap aksi keluar yang berisiko menjeda giliran dan mengirim kartu ke principal |
| `full_control` | Tulisan pihak ketiga yang bisa dibalik berjalan tanpa kartu. Lantainya tetap: kredensial, pembayaran, pembuatan managed bot, dan operasi deployment-global mempertahankan keputusannya, dan setiap aksi yang berjalan ditulis ke `full_control_log` |

`full` diterima sebagai alias masukan dan dinormalisasi ke `full_control`. Nilai tersimpan yang tidak
dikenal atau tidak terbaca dibaca sebagai `approval`, sehingga arah kegagalannya tertutup.

**Siapa yang boleh mengubahnya:** owner deployment, atau id milik tenant orang itu sendiri. Anggota
grup tidak bisa melumpuhkan gerbang approval untuk tenant orang lain. Tenant chat dan grup tidak punya
satu principal yang bisa diautentikasi, jadi mereka ditolak alih-alih ditebak.

`full_control` punya celah yang diketahui: eksekusi shell dan berkas terklasifikasi auto di kedua mode,
tanpa kartu. Itu didaftarkan di [Batas](06-batas.md).

---

## 4. Berbicara dengannya

Tidak ada sintaks khusus. Anda mengirim pesan dan ia menjawab.

Yang dilihatnya dalam satu giliran: 32 giliran terakhir chat ini, jurnal 40 aksi terakhir yang
tersimpan, klaim memori durable tentang Anda, dan pengingat apa pun yang Anda jadwalkan. Itulah
seluruh konteksnya; transkripnya tidak tak terbatas.

| Anda mengirim | Ia melakukan |
|---|---|
| Teks | Menjawab, atau bertindak |
| Foto sampai 6 MB | Melihatnya. Berkas lebih besar ditolak, bukan dipotong diam-diam |
| Voice note sampai 12 MB | Mentranskripsi, lalu menjawab |
| PDF sampai 20 MB | Mengekstrak teks, lalu menjawab. Cap-nya batas unduhan sisi bot Telegram |
| Album sampai 10 foto | Menunggu 1,2 detik untuk sisa grupnya, lalu menjawab sekali |

Selama bekerja Anda melihat draft langsung yang terisi bertahap, dengan tombol **Stop** bawaan. Stop
mengakhiri generasi dan mengirim pesan "stopped" eksplisit alih-alih meninggalkan stream setengah
jadi.

---

## 5. Approval

Saat sebuah aksi butuh izin, giliran berhenti. Ia tidak berlanjut di latar belakang, dan ia tidak
diam-diam melewati aksinya.

Anda mendapat kartu yang menjelaskan apa yang ingin dilakukannya, dengan tombol **Approve** dan
**Deny**. `/approve <id>` dan `/deny <id>` melakukan hal yang sama.

Tiga sifat alur approval:

**Panggilan persisnya ditahan.** Saat disetujui, panggilan tool yang tersimpan berjalan apa adanya.
Model tidak mendapat percobaan kedua untuk memutuskan maksudnya.

**Sekali pakai.** Sebuah checkpoint hanya bisa diputuskan sekali. Ketukan kedua tidak bisa
menjalankannya dua kali.

**Ia kedaluwarsa.** Kartu tak terjawab lebih dari 24 jam ditandai `STALLED` oleh sapuan, dan aksi
yang stalled tidak pernah bisa dilanjutkan. Tombol interaktif timeout pada 90 detik.

Apa yang tidak dicakup gerbang ini perlu diketahui sebelum Anda bergantung padanya. Eksekusi shell
dan berkas berjalan tanpa kartu di kedua mode. Itu defect, dan didokumentasikan di [Batas](06-batas.md).

---

## 6. Yang perlu dicoba lebih dulu

Urutan singkat yang menguji permukaan utamanya:

1. `/start`, lalu pilih bahasa Anda.
2. Tanyakan sesuatu yang butuh fakta terkini, dan perhatikan ia meraih tool web.
3. Kirim foto dan tanyakan isinya.
4. Minta ia mengingatkan Anda besok jam sembilan. Itu membuat pengingat terjadwal yang akan menyala
   sendiri.
5. Minta ia melakukan sesuatu di chat lain. Itu menghasilkan kartu approval dan menunggu.
6. Kirim `/controlmode` untuk melihat mode mana yang Anda pakai sebelum mengubahnya.

Bila salah satu berperilaku berbeda dari uraian ini, itu bug yang layak dilaporkan.

---

## 7. Bila Anda menjalankan deployment

Dua fakta penting bahkan untuk pengguna yang tidak pernah menyentuh server.

Bot dan Mini App adalah dua proses terpisah di satu VPS: `cirrel-bot.service` untuk long poll Telegram,
dan `cirrel-ops.service` untuk server HTTP di `127.0.0.1:8787`. Caddy hanya mengekspos `/miniapp`,
`/miniapp.html`, `/api/webapp/*`, dan `/api/skills/*`. Ops console tidak pernah terjangkau dari luar.

Penyimpanan hanya PostgreSQL. Tidak ada selektor backend; boot yang masih menyebut backend lain
ditolak alih-alih diturunkan diam-diam.

Langkah deployment lengkap ada di repo produk pada `deploy/DEPLOY.md` dan di luar cakupan halaman ini.

---

Lanjut: [Fitur](03-fitur.md).
