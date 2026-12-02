# Cirrel — Dokumentasi

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9` (branch `feat/jarvis-closure-f0-f6`), 2026-12-02
> **Bahasa:** [English](README.md) · [Bahasa Indonesia](README.id.md)

Dokumentasi publik untuk **Cirrel** — agent manajemen Telegram yang menjawab, memoderasi, dan
mengurus sesuatu atas nama satu pemilik akun, dengan gerbang persetujuan di depan setiap tindakan yang
tidak bisa dibatalkan.

Bot-nya **[@cirrelbot](https://t.me/cirrelbot)**. Dibangun dan dioperasikan oleh **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

---

## Repo ini apa

Ini repo **khusus dokumentasi**. Tidak ada kode produk di sini.

Semua yang ditulis di sini bisa ditelusuri ke repo sumber — entah ke sebuah path file di
`cirrel-agent`, atau ke sebuah nilai yang dibaca langsung dari kodenya. Kalau ada kemampuan yang
sebagian, belum rilis, atau terhalang Telegram sendiri, dokumennya bilang begitu, bukan
mengimplikasikan sudah jalan. Tujuan repo ini: pembaca bisa percaya isinya tanpa harus membaca 100 ribu
baris Python.

| | |
|---|---|
| Produk | Cirrel — agent manajemen untuk Telegram |
| Bot | [@cirrelbot](https://t.me/cirrelbot) |
| Vendor | Engrix |
| Runtime | Python 3.11+, nol dependency wajib, PostgreSQL |
| Deployment | Dua service systemd di satu VPS di belakang Caddy |
| Antarmuka | Chat Telegram (utama) + Telegram Mini App + ops console lokal |

---

## Baca dokumentasinya

Bahasa Inggris adalah bahasa primer; Bahasa Indonesia adalah terjemahan penuh, bukan ringkasan.

| # | Dokumen | Menjawab apa |
|---|---|---|
| 1 | [Apa itu Cirrel](docs/id/01-apa-itu-cirrel.md) | Konsepnya, prinsip desainnya, dan apa yang sengaja **bukan** dia |
| 2 | [Mulai pakai](docs/id/02-mulai-pakai.md) | Cara benar-benar memakai @cirrelbot: kontak pertama, command, bahasa, mode kontrol |
| 3 | [Fitur](docs/id/03-fitur.md) | Semua fitur yang ada, dikelompokkan per pekerjaan, dengan kolom status yang jujur |
| 4 | [Kemampuan](docs/id/04-kemampuan.md) | 100 aksi yang bisa dipanggil, 8 domain tool, dan cara kerja sistem laci |
| 5 | [Paket dan billing](docs/id/05-paket-dan-billing.md) | Free/Guard/Pro/Bundle, kredit, kuota harian, harga Stars, free pass 24 jam |
| 6 | [Batas dan kejujuran](docs/id/06-batas-dan-kejujuran.md) | Batas keras, celah yang diketahui, dan hal-hal yang Cirrel menolak klaim |
| 7 | [Arsitektur](docs/id/07-arsitektur.md) | Cara dibangunnya, kenapa begitu, dan apa yang jalan di mana |
| 8 | [FAQ](docs/id/08-faq.md) | Jawaban singkat untuk pertanyaan yang benar-benar ditanyakan orang |

English version: [`docs/en/`](docs/en/) — 1:1 dengan versi Indonesia.

---

## Ringkasan satu paragraf

Cirrel bukan chatbot yang lo ajak ngobrol. Dia agent yang lo arahkan ke **pekerjaan akun Telegram lo
sendiri**: dia membaca apa yang masuk, memutuskan hal-hal rutin, dan mengganggu lo hanya kalau
keputusannya memang milik lo. Apa pun yang tidak bisa dibatalkan — mengirim ke orang baru, menjanjikan
harga, menyentuh uang, mengubah policy-nya sendiri — berhenti dan minta izin. Setiap tindakan yang dia
ambil masuk ke audit trail append-only dengan hash chain, jadi "dia ngapain aja selama gue pergi"
punya jawaban faktual, bukan ringkasan yang ditulis model yang sama yang mengerjakannya.

Itu niat desainnya. Apakah sebuah fitur tertentu sudah hidup hari ini adalah pertanyaan terpisah, dan
[Fitur](docs/id/03-fitur.md) menjawabnya per fitur dengan status, bukan dengan bahasa marketing.

---

## Cara menjaga dokumentasi ini tetap benar

Dokumentasi yang melenceng lebih buruk daripada tidak ada dokumentasi, jadi repo ini punya satu aturan:

> **Tidak ada klaim tanpa sumber.** Setiap pernyataan yang tidak jelas di `docs/` menyebut file,
> konstanta, atau command asalnya.

Kalau produknya berubah:

1. Baca ulang sumbernya (`README.md`, `docs/reference/*.md`, `config/limits.py`,
   `billing/entitlements.py`, `billing/subscription.py`, `tools/_registry.py` di `cirrel-agent`).
2. Perbarui dokumen Inggris dulu — dia sumber kebenaran untuk repo ini.
3. Cerminkan perubahan yang sama ke dokumen Indonesia. Struktur sama, angka sama.
4. Naikkan baris `Diverifikasi terhadap:` di atas file yang lo sentuh, dengan short SHA commit baru dan
   tanggalnya.
5. Perbarui `README.md` dan `README.id.md` kalau peta dokumennya berubah.

Dokumen yang baris `Diverifikasi terhadap:`-nya lebih tua daripada kode yang dijelaskannya adalah
**draft**, dan harus diperlakukan begitu.

---

## Yang sengaja tidak ada di sini

- **Tidak ada kredensial, token, DSN, atau session string.** Selamanya, di file mana pun.
- **Tidak ada rencana internal, backlog, atau catatan sprint.** Itu hidup di repo produk.
- **Tidak ada janji roadmap.** Fitur yang tidak ada di kode tidak ada di dokumen ini.
- **Tidak ada angka benchmark yang tidak diukur.** Kalau ada angka, dia dibaca dari kode atau dari
  probe langsung.

---

## Lisensi dan kontak

Cirrel adalah produk privat dan closed-source milik Engrix. Dokumentasi ini dipublikasikan supaya user
dan calon user bisa menilainya dengan jujur.

- Support: [@engrix](https://t.me/engrix)
- Pertanyaan pembayaran dan billing: pakai `/paysupport` di dalam bot
- Masalah dengan dokumentasi ini: buka issue di repo ini
