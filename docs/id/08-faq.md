# FAQ

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02

Jawaban singkat. Kalau jawabannya "tidak" atau "belum", itu ada di kalimat pertama.

---

### Cirrel itu apa, satu kalimat?

Agent manajemen Telegram — [@cirrelbot](https://t.me/cirrelbot) — yang menjawab, memoderasi, dan
mengurus sesuatu atas nama satu pemilik akun, dan berhenti minta izin sebelum apa pun yang tidak bisa
dibatalkan.

---

### Ini chatbot?

Bukan. Tidak ada framing teman ngobrol, tidak ada produk personality, tidak ada permukaan "ngobrol sama
AI". Dia diarahkan ke pekerjaan yang masuk lewat Telegram. Lo *bisa* ngobrol dengannya — itu cuma cara lo
memberi instruksi.

---

### Perlu install sesuatu?

Tidak. Buka [@cirrelbot](https://t.me/cirrelbot) di Telegram dan kirim `/start`.

---

### Bisa bahasa apa saja?

Sembilan pilihan UI: English, Indonesia, 中文, 日本語, 한국어, Español, Deutsch, Français, dan Other. Diatur
dengan `/start` atau `/language`.

Secara internal dia selalu bekerja dalam bahasa Inggris — prompt, log, hasil tool, catatan riwayat. Dia
meniru bahasa pesan terakhir lo di jawabannya.

---

### Biayanya berapa?

| Paket | Harga |
|---|---|
| Free | 0 |
| Guard | 100 ★ / minggu |
| Pro | 250 ★ / minggu |
| Bundle | 300 ★ / minggu |

Plus top-up kredit opsional (25/50/100/250/500 Stars, 1 Star = 1 kredit, tidak kedaluwarsa). Harganya
mingguan, dibayar dengan Telegram Stars. Belum ada paket bulanan.

---

### Kredit itu apa?

**Satu panggilan LLM.** Bukan satu pesan. Satu giliran yang memakai lima tool memakan sekitar enam
kredit, karena tiap iterasi tool-loop adalah satu panggilan.

Itu satuan yang jujur: yang mahal adalah panggilan model, jadi kuotanya menghitung panggilan model.

---

### Sehari bisa kirim berapa pesan?

Dua batas terpisah berlaku:

- **Kredit** — Free 50, Guard 150, Pro 250, Bundle 300 panggilan model per hari (reset tengah malam UTC).
- **Giliran chat** — Free 15, Guard 100, Pro 300, Bundle 300 per hari.

Mana yang habis dulu, itu yang menghentikan lo. Jadi Free dibatasi 15 giliran/hari, bukan 50 kredit.

---

### Ada trial gratis?

Ada **free pass 24 jam** setara Pro, sekali per tenant. Trial 3 hari yang lama sudah dipensiunkan.

Empat gerbang harus lolos semua: belum pernah klaim, belum pernah bayar, sekarang di `free`, belum pernah
pakai trial lama. Tidak bisa diperpanjang — klaim, pakai, selesai.

---

### Kenapa dia minta izin ke gue?

Karena aksinya diklasifikasi sebagai tidak bisa dibatalkan atau tidak dikenal. Mengirim ke orang baru,
menjanjikan harga, menyentuh uang, membuat bot, mengubah policy — itu menghentikan giliran dan mengirim
kartu.

Tekan **Approve** atau **Deny**, atau pakai `/approve <id>` / `/deny <id>`. Call yang persis ditahan
dijalankan saat disetujui — dia tidak memikir ulang maksudnya. Dan kartunya kedaluwarsa: tidak dijawab 24
jam, dia stalled permanen.

---

### Bisa matikan prompt persetujuan?

Sebagian. `/controlmode full_control` menghapus kartu untuk **tulisan pihak ketiga yang reversible**. Ini
tetap pada keputusannya:

- Kredensial
- Pembayaran
- Pembuatan managed bot
- Operasi deployment-global
- Apa pun yang ditolak gerbang internal-harm

Setiap aksi yang lanjut tanpa kartu ditulis ke `full_control_log`, jadi lo diberi tahu setelahnya. "Tanpa
kartu" berarti "tanpa interupsi", tidak pernah "tanpa catatan".

Hanya pemilik (atau id orang dari tenant itu sendiri) yang bisa mengubahnya. Anggota grup tidak bisa
mematikannya.

---

### Dia bisa baca chat gue yang lain?

Hanya di permukaan yang memang memungkinkan, dan dia diberi tahu dia sedang di permukaan mana sebelum
tiap giliran:

- **Grup / channel / inline** → tidak. Bot API tidak punya aksesnya.
- **DM client** → hanya kalau session akun user ada.
- **Secretary Mode** (menjawab sebagai akun lo sendiri) → ya, saat session-nya ada.

Kalau jangkauannya tidak ada, prompt-nya bilang begitu secara eksplisit — termasuk celahnya — alih-alih
membiarkan model menebak. Build sebelumnya salah di sini dan menghasilkan penolakan palsu; bug itulah
yang model surface dibangun untuk membunuh.

---

### Secretary Mode sudah jalan sekarang?

**Belum.** Jalur kodenya ada dan teruji, tapi Telegram belum membuka Chat Automation untuk @cirrelbot. Itu
rollout platform, bukan saklar yang bisa dinyalakan produk.

Halaman Mini App-nya bilang ini terus terang: dia menampilkan walkthrough resmi Telegram dan menawarkan
satu aksi yang memang ada — membuka @cirrelbot di Telegram. Tanpa spinner, tanpa waitlist, tanpa status
"terhubung" palsu.

---

### Dia bisa bikinin bot buat gue?

Bisa — di Guard ke atas. Dia hanya menyimpan metadata non-rahasia: bot id, username, timestamp. Token
tidak pernah disimpan.

Membuat managed bot adalah aksi elevated: butuh persetujuan di kedua mode kontrol.

---

### Di grup dia bisa ngapain?

Moderasi (Guard ke atas): ban, unban, mute, unmute, warn, delete, toggle captcha. Plus tool pesan biasa —
pin, react, forward, poll, media.

Dia menjawab kalau disapa dan diam kalau tidak. Pesan grup yang tidak menyapanya tidak memulai giliran.

---

### Bisa kirim broadcast?

Bisa, di Guard ke atas, sebagai fitur bermeter — bukan sebagai produk pengiriman massal. Guard 100 / Pro
300 / Bundle 500 kirim per hari, dengan clamp agregat 20 kirim per detik untuk seluruh deployment.

---

### Data gue disimpan di mana?

Di PostgreSQL pada VPS deployment, satu folder tenant per client di bawah `data/tenants/`:

| File | Isinya |
|---|---|
| `profile.json` | Nama tampilan, timezone, consent koneksi |
| `memory.json` | Riwayat, catatan, jurnal aksi, id media |
| `languages.json` | Pin bahasa lo |
| `reminders.json` | Pengingat terjadwal |
| `media.sqlite3` | Id pesan, id file, caption |

Secret **tidak** ada di database. Mereka hidup di `.env` di VPS dan direferensikan lewat nama.

---

### Bisa hapus memori gue?

Bisa — dari Mini App, `POST /api/webapp/memory/purge`. Masuk audit.

Klaim memori yang kedaluwarsa **ditandai**, tidak dihapus, dan klaim duplikat digabung alih-alih
menumpuk. Klaim yang bisa lo lihat adalah klaim yang punya kutipan di belakangnya.

---

### Dia memutuskan apa yang diingat bagaimana?

Dia menulis **klaim** lewat tool yang mewajibkan kutipan verbatim dari sumbernya. Store-nya menolak secara
mekanis kutipan yang bukan substring persis. Jadi "gue ingat itu" tanpa tool call adalah kebohongan yang
dibuat sulit oleh arsitekturnya.

Saat fakta berubah, klaim baru menggantikan yang lama di tempatnya — jejak bertanggalnya tetap disimpan,
tapi lo tidak akan dapat dua memori yang saling bertentangan.

---

### Dia suka ngarang?

Dia dibangun supaya mode kegagalan spesifiknya sulit secara struktural:

- **Pencarian:** empat state eksplisit. Meleset dilaporkan sebagai meleset. Hasil web tidak pernah
  di-ingest ke korpus dokumen lo.
- **Memori:** kutipan wajib, ditegakkan mekanis.
- **Laporan:** aturannya "tidak ada temuan dalam cakupan ini", plus cakupannya — tidak pernah "tidak ada
  masalah" telanjang.
- **Taksiran waktu:** tidak ada tool durasi di sistem ini, jadi model diinstruksikan untuk tidak menaksir.
- **Penulisan:** selesaikan → baca → tulis → **baca ulang untuk verifikasi**. Tidak ada klaim tulisan
  berhasil tanpa pembacaan ulang.

Tidak ada sistem yang kebal dari kesalahan model. Bedanya di sini: guardrail-nya kode, bukan kesopanan.

---

### Kalau provider AI-nya down?

Rantainya **Hy4 Flash → DeepSeek V4.1 Flash**, keduanya lewat satu gateway dengan satu client key. Kalau
model kepala gagal dengan error *transient* (408/409/425/429/5xx, timeout, koneksi putus), gilirannya
pindah ke fallback otomatis.

Error 4xx **tidak** memicu perpindahan — request atau kredensial yang salah akan ditolak semua model, jadi
berganti model hanya menyembunyikan penyebabnya.

Tanpa kredensial sama sekali, dia jatuh ke brain lokal deterministik dan mencatatnya di audit trail.

---

### Open source?

Tidak. Cirrel adalah produk privat dan closed-source milik Engrix. Repo dokumentasi ini publik supaya user
dan calon user bisa menilainya dengan jujur.

---

### Bisa self-host?

Kodenya tidak didistribusikan, jadi tidak. Repo produknya privat.

---

### Kenapa dokumentasinya dua bahasa?

Bahasa Inggris adalah bahasa primer repo ini; Bahasa Indonesia adalah terjemahan penuh, bukan ringkasan.
Keduanya dijaga sinkron, dan tiap dokumen membawa baris `Diverifikasi terhadap:` dengan commit yang
dipakai untuk memeriksanya.

Kalau keduanya berbeda, versi Inggris yang menang dan versi Indonesia adalah bug — tolong laporkan.

---

### Ada dokumen di sini yang bertentangan dengan perilaku bot. Sekarang gimana?

Buka issue di repo ini. Sertakan dokumennya, bagiannya, dan apa yang sebenarnya dilakukan bot.

Aturan yang dipakai repo ini: **tidak ada klaim tanpa sumber**. Pertentangan berarti dokumentasinya basi
atau produknya melenceng — keduanya layak diketahui, dan keduanya bisa diperbaiki.

---

### Di mana lapor bug atau minta support?

- Support produk: [@engrix](https://t.me/engrix)
- Pertanyaan pembayaran: `/paysupport` di dalam bot
- Masalah dokumentasi: issue di repo ini

---

Kembali ke: [README](../../README.id.md) · [Apa itu Cirrel](01-apa-itu-cirrel.md)
