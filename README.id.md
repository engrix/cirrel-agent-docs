# Cirrel

Cirrel adalah agent manajemen untuk Telegram. Dia membaca apa yang masuk ke sebuah akun, menjawab dan
memoderasi, lalu berhenti untuk minta izin sebelum melakukan apa pun yang tidak bisa dibatalkan.

Bot-nya **[@cirrelbot](https://t.me/cirrelbot)**. Dibuat dan dijalankan oleh **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

```
Lo         →  @cirrelbot  →  baca chat, pilih tool, jawab
                            ↓
                        kartu persetujuan, kalau aksinya tidak bisa dibatalkan
                            ↓
                        jejak audit dengan hash chain
```

---

## Yang bisa dia lakukan

| | |
|---|---|
| Menjawab di chat | Percakapan multi-giliran dengan riwayat 32 giliran, draft streaming langsung, dan rendering kaya — tabel, task list, LaTeX, blok kode |
| Mengolah media | Membaca foto (6 MB), voice note (12 MB) dan PDF (20 MB); membuat gambar dan voice note dengan cap harian |
| Mengoperasikan Telegram | Kirim, edit, hapus, pin, react, forward, poll, media group, venue, kontak, dadu, widget |
| Memoderasi grup | Ban, mute, warn, hapus, captcha — di paket Guard ke atas |
| Mencari ke luar | Web search berlapis dengan fallback, fetch, map situs, crawl |
| Mencari di dokumen lo | Retrieval hibrida leksikal + semantik atas korpus yang lo kendalikan, dengan empat status eksplisit supaya "tidak ketemu" dilaporkan sebagai tidak ketemu |
| Mengingat | Klaim durable, masing-masing disertai kutipan verbatim dari sumbernya, lengkap dengan lineage dan supersession |
| Menjadwalkan | Pengingat, morning brief, aturan broadcast, aturan automation, ekspor riwayat |
| Menjalankan perintah | Eksekusi sandbox lewat E2B, sekali pakai atau workspace 30 menit |
| Menampilkan statusnya | Mini App Telegram untuk paket, pemakaian, persona, memori dan workflow; konsol ops localhost untuk persetujuan dan audit |

Daftar lengkap 100 aksi yang bisa dipanggil ada di [Kemampuan](docs/id/04-kemampuan.md).

---

## Fakta singkat

| | |
|---|---|
| Produk | Cirrel — agent manajemen untuk Telegram |
| Bot | [@cirrelbot](https://t.me/cirrelbot) |
| Vendor | Engrix |
| Runtime | Python 3.11+, tanpa dependensi pihak ketiga wajib, PostgreSQL |
| Deployment | Dua service systemd di satu VPS di belakang Caddy |
| Antarmuka | Chat Telegram (utama), Mini App Telegram, konsol ops localhost |
| Paket | Free · Guard 100★/minggu · Pro 250★/minggu · Bundle 300★/minggu |
| Bahasa | English, Indonesia, 中文, 日本語, 한국어, Español, Deutsch, Français, Other |

---

## Dokumentasi

Bahasa Inggris adalah bahasa primer. Bahasa Indonesia adalah terjemahan penuh, bukan ringkasan.

| # | Halaman | Isinya |
|---|---|---|
| 1 | [Apa Itu Cirrel](docs/id/01-apa-itu-cirrel.md) | Desainnya, apa yang sengaja bukan dia, dan tiga hal yang tidak dia lakukan |
| 2 | [Mulai Pakai](docs/id/02-mulai-pakai.md) | @cirrelbot: kontak pertama, bahasa, command, mode kontrol, persetujuan |
| 3 | [Fitur](docs/id/03-fitur.md) | Semua fitur dengan status — live, gated, dormant, partial, absent |
| 4 | [Kemampuan](docs/id/04-kemampuan.md) | 100 aksi, 8 domain, 30 laci, 11 tool always-on |
| 5 | [Paket dan Billing](docs/id/05-paket-dan-billing.md) | Free/Guard/Pro/Bundle, kredit, kuota, Stars, free pass 24 jam |
| 6 | [Batas](docs/id/06-batas.md) | Batas keras, batas platform, celah terbuka, perilaku yang dilarang kode |
| 7 | [Arsitektur](docs/id/07-arsitektur.md) | Dua jalur, pipeline sembilan tahap, enam surface, storage, rantai model, audit |
| 8 | [FAQ](docs/id/08-faq.md) | Jawaban singkat untuk pertanyaan yang memang ditanyakan |

English: [`docs/en/`](docs/en/) — satu halaman untuk tiap halaman Indonesia.

---

## Cara memakainya

1. Buka [@cirrelbot](https://t.me/cirrelbot) dan kirim `/start`.
2. Pilih bahasa.
3. Tanya sesuatu. Tidak ada sintaks command yang perlu dihafal — `/help` menampilkan sembilan command
   kalau lo butuh.

Mode kontrol default adalah `approval`: apa pun yang tidak bisa dibatalkan akan berhenti dan mengirim
kartu berisi tombol Setujui dan Tolak. `/controlmode full_control` menghapus kartu untuk penulisan pihak
ketiga yang bisa dibatalkan, dan tetap mempertahankannya untuk kredensial, pembayaran, pembuatan bot, dan
operasi deployment-global.

Panduan lengkap: [Mulai Pakai](docs/id/02-mulai-pakai.md).

---

## Yang tidak ada di repo ini

- **Tidak ada kode produk.** Cirrel closed source.
- **Tidak ada kredensial, token atau DSN.**
- **Tidak ada roadmap.** Fitur yang tidak ada di kode tidak ada di halaman ini.
- **Tidak ada benchmark yang tidak diukur.** Setiap angka di sini dibaca dari kode produk atau probe
  langsung, dan `scripts/verify_claims.py` membaca ulang nilai itu dari repo produk lalu
  membandingkannya dengan halaman ini.

---

## Bantuan

- Dukungan produk: [@engrix](https://t.me/engrix)
- Pembayaran dan billing: `/paysupport` di dalam bot
- Masalah dokumentasi: buka issue di repo ini
