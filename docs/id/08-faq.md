# FAQ

Jawaban singkat. Kalau jawabannya "tidak" atau "belum", kalimat pertamanya bilang begitu.

---

### Apa itu Cirrel, dalam satu kalimat?

Agent manajemen untuk Telegram — [@cirrelbot](https://t.me/cirrelbot) — yang menjawab, memoderasi dan
mengurus sesuatu atas nama satu pemilik akun, dan berhenti untuk minta izin sebelum apa pun yang tidak bisa
dibatalkan.

---

### Ini chatbot?

Bukan. Tidak ada framing teman, tidak ada produk kepribadian, tidak ada permukaan "ngobrol sama AI". Dia
ditujukan untuk pekerjaan yang masuk ke Telegram. Lo *bisa* ngobrol dengannya — itu cara lo memberi
instruksi.

---

### Perlu install sesuatu?

Tidak. Buka [@cirrelbot](https://t.me/cirrelbot) di Telegram dan kirim `/start`.

---

### Bisa bahasa apa saja?

Sembilan pilihan UI: English, Indonesia, 中文, 日本語, 한국어, Español, Deutsch, Français dan Other. Diatur
dengan `/start` atau `/language`.

Di dalam, dia bekerja dalam bahasa Inggris — prompt, log, hasil tool, catatan riwayat. Dia mengikuti bahasa
pesan terakhir lo untuk balasannya.

---

### Biayanya berapa?

| Paket | Harga |
|---|---|
| Free | 0 |
| Guard | 100 ★ / minggu |
| Pro | 250 ★ / minggu |
| Bundle | 300 ★ / minggu |

Plus top up kredit opsional (25/50/100/250/500 Stars, 1 Star = 1 kredit, tidak pernah kedaluwarsa).
Harganya mingguan, dibayar dengan Telegram Stars. Belum ada paket bulanan.

---

### Kredit itu apa?

**Satu panggilan model.** Bukan satu pesan. Satu giliran yang memakai lima tool menghabiskan sekitar enam
kredit, karena tiap iterasi tool-loop adalah satu panggilan.

Kuotanya menghitung panggilan model karena panggilan model adalah bagian yang mahal.

---

### Sehari bisa kirim berapa pesan?

Dua batas terpisah berlaku:

- **Kredit** — Free 50, Guard 150, Pro 250, Bundle 300 panggilan model per hari (reset 00:00 UTC).
- **Giliran chat** — Free 15, Guard 100, Pro 300, Bundle 300 per hari.

Mana yang habis dulu, itu yang menghentikan lo. Free dibatasi 15 giliran/hari, bukan 50 kredit.

---

### Ada trial gratis?

Ada **free pass 24 jam** setara Pro, sekali per tenant. Trial 3 hari yang lama sudah dipensiunkan.

Empat gerbang harus lolos semua: belum pernah klaim, belum pernah bayar, sekarang di `free`, belum pernah
pakai trial lama. Tidak bisa diperpanjang — klaim, pakai, selesai.

---

### Kenapa dia minta izin ke gue?

Karena aksinya diklasifikasikan sebagai tidak bisa dibatalkan atau tidak dikenal. Mengirim ke orang asing,
menjanjikan harga, menyentuh uang, membuat bot, mengubah kebijakan — itu menghentikan giliran dan mengirim
kartu.

Tekan **Setujui** atau **Tolak**, atau pakai `/approve <id>` / `/deny <id>`. Panggilan yang ditahan dijalankan
apa adanya saat disetujui; dia tidak memikir ulang maksudnya. Kartunya kedaluwarsa: tidak dijawab 24 jam,
statusnya stalled permanen.

---

### Bisa matikan prompt persetujuannya?

Sebagian. `/controlmode full_control` menghapus kartu untuk **penulisan pihak ketiga yang bisa dibatalkan**.
Ini tetap pada keputusannya:

- Kredensial
- Pembayaran
- Pembuatan managed bot
- Operasi deployment-global
- Apa pun yang ditolak gate internal-harm

Setiap aksi yang lanjut tanpa kartu ditulis ke `full_control_log`, jadi lo diberi tahu setelahnya. "Tanpa
kartu" berarti "tanpa interupsi", tidak pernah "tanpa catatan".

Hanya pemilik (atau id milik tenant orang itu sendiri) yang bisa mengubahnya. Anggota grup tidak bisa
mematikannya.

---

### Dia bisa baca chat gue yang lain?

Hanya di surface yang memungkinkan, dan dia diberi tahu sedang di surface mana sebelum tiap giliran:

- **Grup / channel / inline** → tidak. Bot API tidak punya aksesnya.
- **DM klien** → hanya kalau ada session akun pengguna.
- **Secretary Mode** (menjawab sebagai akun lo sendiri) → ya, saat ada session.

Saat jangkauannya tidak ada, prompt-nya mengatakan itu eksplisit, termasuk celahnya, alih-alih membiarkan
model menebak. Build sebelumnya salah di titik ini dan menghasilkan penolakan palsu; model surface dibangun
untuk menghapus mode kegagalan itu.

---

### Secretary Mode sudah jalan hari ini?

**Belum.** Jalur kodenya ada dan teruji, tapi Telegram belum membuka Chat Automation untuk @cirrelbot. Itu
rollout platform, bukan saklar yang bisa dinyalakan produknya.

Halaman Mini App-nya menampilkan panduan dari Telegram sendiri dan menawarkan satu aksi yang ada — membuka
@cirrelbot di Telegram. Tanpa spinner, tanpa waitlist, tanpa status "terhubung" palsu.

---

### Dia bisa buatkan bot untuk gue?

Bisa — di Guard ke atas. Yang disimpan hanya metadata non-rahasia: bot id, username, timestamp. Tokennya
tidak pernah disimpan.

Membuat managed bot adalah aksi elevated: butuh persetujuan di kedua mode kontrol.

---

### Di grup dia bisa apa?

Moderasi (Guard ke atas): ban, unban, mute, unmute, warn, hapus, toggle captcha. Plus tool pesan biasa — pin,
react, forward, poll, media.

Dia menjawab kalau disapa dan diam kalau tidak. Pesan grup yang tidak menyapanya tidak memulai giliran.

---

### Bisa kirim broadcast?

Bisa, di Guard ke atas, sebagai fitur bermeter bukan produk pengiriman massal. Guard 100 / Pro 300 / Bundle
500 kirim per hari, dengan clamp agregat 20 kirim per detik di seluruh deployment.

---

### Data gue disimpan di mana?

Di PostgreSQL di VPS deployment-nya, dengan satu folder tenant per klien di bawah `data/tenants/`:

| File | Isinya |
|---|---|
| `profile.json` | Nama tampilan, timezone, consent koneksi |
| `memory.json` | Riwayat, catatan, jurnal aksi, media id |
| `languages.json` | Pin bahasa lo |
| `reminders.json` | Pengingat terjadwal |
| `media.sqlite3` | Message id, file id, caption |

Secret **tidak** ada di database. Mereka tinggal di `.env` di VPS dan dirujuk lewat namanya.

---

### Bisa hapus memori gue?

Bisa — dari Mini App, `POST /api/webapp/memory/purge`. Teraudit.

Klaim memori yang kedaluwarsa **ditandai**, tidak dihapus, dan klaim duplikat digabung alih-alih menumpuk.
Setiap klaim yang bisa lo lihat punya kutipan di belakangnya.

---

### Gimana dia memutuskan apa yang diingat?

Dia menulis **klaim** lewat tool yang mewajibkan kutipan verbatim dari sumbernya. Store-nya menolak secara
mekanis kutipan yang bukan substring persis, jadi "gue ingat itu" tanpa pemanggilan tool adalah klaim yang
sulit dibuat oleh arsitekturnya.

Saat fakta berubah, klaim baru menggantikan yang lama di tempatnya — jejak bertanggalnya tetap disimpan, dan
lo tidak dapat dua memori yang bertentangan.

---

### Dia suka mengarang?

Mode kegagalan spesifiknya dibuat sulit secara struktural:

- **Pencarian:** empat status eksplisit. Meleset dilaporkan sebagai meleset. Hasil web tidak pernah di-ingest
  ke korpus dokumen lo.
- **Memori:** kutipan wajib, ditegakkan secara mekanis.
- **Laporan:** aturannya "tidak ada temuan dalam cakupan ini", plus cakupannya — tidak pernah "tidak ada
  masalah" telanjang.
- **Taksiran waktu:** tidak ada tool durasi di sistemnya, jadi model tidak menaksir.
- **Penulisan:** selesaikan → baca → tulis → **baca ulang untuk verifikasi**. Tidak ada klaim tulisan
  berhasil tanpa pembacaan ulang.

Tidak ada sistem yang kebal dari kesalahan model. Bedanya di sini, guardrail-nya kode, bukan kesopanan.

---

### Kalau provider modelnya mati?

Rantainya **Hy4 Flash → DeepSeek V4.1 Flash**, keduanya lewat satu gateway dengan satu client key. Kalau model
kepala gagal dengan error *transien* (408/409/425/429/5xx, timeout, connection reset), gilirannya pindah ke
fallback otomatis.

Error 4xx **tidak** memicu ganti model — request buruk atau kredensial buruk akan ditolak semua model, jadi
berganti hanya menyembunyikan penyebabnya.

Tanpa kredensial sama sekali, dia jatuh ke otak lokal yang deterministik dan mencatat itu di jejak audit.

---

### Open source?

Tidak. Cirrel adalah produk privat dan closed-source milik Engrix. Repo dokumentasi ini publik supaya user dan
calon user bisa menilainya sebelum bicara dengan kami.

---

### Bisa gue self-host?

Kodenya tidak didistribusikan, jadi tidak. Repo produknya privat.

---

### Kenapa dokumentasinya dua bahasa?

Bahasa Inggris adalah bahasa primer repo ini; Bahasa Indonesia adalah terjemahan penuh, bukan ringkasan.

Kalau keduanya berbeda, versi Inggris yang benar dan versi Indonesia yang jadi bug — tolong laporkan.

---

### Ada halaman di sini yang bertentangan dengan perilaku bot. Gimana?

Buka issue di repo ini. Sertakan halamannya, bagiannya, dan apa yang sebenarnya dilakukan bot.

Pertentangan berarti halamannya sudah basi atau produknya melenceng. Keduanya layak diketahui.

---

### Di mana lapor bug atau minta bantuan?

- Dukungan produk: [@engrix](https://t.me/engrix)
- Pertanyaan pembayaran: `/paysupport` di dalam bot
- Masalah dokumentasi: issue di repo ini

---

Kembali ke: [README](../../README.id.md) · [Apa Itu Cirrel](01-apa-itu-cirrel.md)
