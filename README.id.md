# Cirrel

Cirrel adalah agent manajemen multi-tenant yang berjalan di Telegram. Satu deployment melayani banyak
akun; setiap akun adalah tenant dengan store, memori, kuota, dan kreditnya sendiri. Ia membaca apa
yang masuk, menjawab, memoderasi, dan berhenti untuk meminta persetujuan sebelum melakukan apa pun
yang tidak bisa dibatalkan.

Bot-nya **[@cirrelbot](https://t.me/cirrelbot)**, dibangun dan dioperasikan oleh **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

**Status: beta, versi 0.1.0.** Produk berjalan terhadap lalu lintas Telegram nyata di satu VPS dan
belum selesai. Setiap celah yang diketahui ditulis di [Batas](docs/id/06-batas.md) alih-alih
dibiarkan pembeli menemukannya sendiri.

---

## Yang terukur

Setiap angka di bawah dibaca dari repo produk pada commit `173fff3`. Skrip
[`scripts/verify_claims.py`](scripts/verify_claims.py) membaca ulang angka itu dari source produk dan
gagal bila sebuah halaman melenceng.

| | |
|---|---|
| Python, backend | 350 modul, 65.780 baris |
| Python, test | 240 berkas terlacak, 56.025 baris |
| Frontend | 69 berkas terlacak, 37.113 baris (Mini App React) |
| Suite test, eksekusi terakhir | 3146 lulus, 12 gagal, 4 di-skip, 1 xfailed, 735 subtest, 25m 37s |
| Tool registry | 96, plus 4 tawaran route-only |
| Laci tool | 28 laci di 6 domain, 12 tool selalu aktif |
| Tabel database | 47 dibuat, 16 berpagar row-level security |
| Commit | 218 |
| Dependency runtime wajib | 0 |
| Deployment | 2 service systemd, 1 VPS, PostgreSQL 16 + pgvector |

Ke-12 kegagalan tidak disembunyikan. Semuanya didaftarkan dengan nama dan penyebabnya di
[Batas](docs/id/06-batas.md).

---

## Bagaimana satu giliran bekerja

```
Telegram  ──►  long poll  ──►  dedupe  ──►  resolve tenant  ──►  kuota
                                                                    │
                              ┌─────────────────────────────────────┘
                              ▼
                        agent loop  ──►  model  ──►  panggilan tool
                              │                          │
                              │                 gerbang: auto / approval / deny
                              │                          │
                              ▼                          ▼
                        rantai audit             eksekusi, atau jeda dengan kartu
                    (append-only, rantai hash)
```

Dua properti ditegakkan oleh kode, bukan oleh prompt.

**Model tidak bisa menurunkan risiko sebuah aksi.** Gerbang mengklasifikasikan panggilan tool itu
sendiri, memakai enum yang sama dengan bagian sistem lainnya. Di mana opini model digabungkan, ia
digabungkan dengan `worst(rule_based, llm_suggested)`, sehingga hanya bisa membuat keputusan lebih
ketat. Itu bisa diuji sebagai tabel kebenaran tanpa melibatkan model.

**Rantai audit tidak bisa diedit.** Trigger database menolak `UPDATE` dan `DELETE`; setiap baris
menyimpan SHA-256 baris sebelumnya, sehingga menulis ulang satu baris memutus rantainya; append
memegang advisory transaction lock, sehingga dua proses tidak bisa bercabang rantai.

---

## Paket

Empat paket, ditagih dalam Telegram Stars, mingguan.

| Paket | Stars / minggu | Kredit / hari | Context window | Sandbox |
|---|---|---|---|---|
| Free | 0 | 50 | 200k token | Daytona, tanpa jaringan |
| Guard | 100 | 150 | 750k token | Daytona, tanpa jaringan |
| Pro | 250 | 250 | 750k token | E2B, 60 menit |
| Bundle | 300 | 300 | 750k token | E2B, 60 menit |

Satu kredit adalah satu panggilan model. Kredit juga membeli gambar dan voice note. Akun baru
mendapat satu pass 24 jam pada paket Pro, sekali, tanpa metode pembayaran terlampir.

Apa yang sebenarnya dibuka tiap paket, dan batas mana yang ditampilkan tapi belum ditegakkan, ada di
[Paket dan Billing](docs/id/05-paket-dan-billing.md). Halaman itu menyatakan terus terang bahwa tiga
kuota yang diiklankan ditampilkan di Mini App tetapi tidak pernah dimeter.

---

## Dokumentasi

Bahasa Inggris adalah bahasa utama. Bahasa Indonesia adalah terjemahan penuh setiap halaman.

| # | Halaman | Cakupan |
|---|---|---|
| 1 | [Apa Itu Cirrel](docs/id/01-apa-itu-cirrel.md) | Desainnya, apa yang sengaja bukan dirinya, dan apa yang ditolaknya |
| 2 | [Mulai Pakai](docs/id/02-mulai-pakai.md) | @cirrelbot: kontak pertama, bahasa, sembilan perintah, mode kontrol, approval |
| 3 | [Fitur](docs/id/03-fitur.md) | Setiap fitur dengan status: live, gated, dormant, partial, absent |
| 4 | [Kemampuan](docs/id/04-kemampuan.md) | 96 tool registry, 4 tawaran route, 28 laci, 6 domain, 12 always-on |
| 5 | [Paket dan Billing](docs/id/05-paket-dan-billing.md) | Free/Guard/Pro/Bundle, kredit, kuota, Stars, pass 24 jam, yang tidak ditegakkan |
| 6 | [Batas](docs/id/06-batas.md) | Batas keras, batas platform, defect terbuka, 12 test gagal, fitur yang dihapus |
| 7 | [Arsitektur](docs/id/07-arsitektur.md) | Kedua jalur, gerbang, rantai audit, penyimpanan, rantai model, deployment |
| 8 | [FAQ](docs/id/08-faq.md) | Jawaban singkat untuk pertanyaan yang benar-benar ditanyakan |

English: [`docs/en/`](docs/en/). Satu halaman per halaman Indonesia, penomoran sama, diperiksa skrip
yang sama.

---

## Memakainya

1. Buka [@cirrelbot](https://t.me/cirrelbot) dan kirim `/start`.
2. Pilih salah satu dari sembilan bahasa.
3. Tanyakan sesuatu. Tidak ada sintaks perintah yang perlu dipelajari; `/help` mendaftar sembilan
   perintah bila Anda mau.

Mode kontrol default adalah `approval`. Apa pun yang tidak bisa dibalik akan berhenti dan mengirim
kartu dengan Approve dan Deny. `/controlmode full_control` menghapus kartu untuk tulisan pihak ketiga
yang bisa dibalik dan mempertahankannya untuk pembayaran, pembuatan managed bot, dan operasi
deployment-global. Setiap aksi yang berjalan tanpa kartu ditulis ke `full_control_log`, jadi "tanpa
kartu" berarti "tanpa interupsi" dan tetap meninggalkan catatan.

Panduan lengkap: [Mulai Pakai](docs/id/02-mulai-pakai.md).

---

## Yang tidak ada di repo ini

- **Tidak ada kode produk.** Cirrel closed source. Repo ini adalah dokumentasi.
- **Tidak ada kredensial, token, atau DSN.** Skrip verifikasi memindai setiap halaman untuk string
  berbentuk kredensial dan gagal bila menemukannya.
- **Tidak ada roadmap.** Fitur yang tidak ada di kode tidak ada di halaman ini.
- **Tidak ada benchmark karangan.** Tidak ada angka latensi, skor akurasi, atau biaya per tugas di
  sini, karena belum ada yang diukur. Rencana benchmark-nya ada di backlog produk, bukan di repo ini.

---

## Dukungan

- Dukungan produk: [@engrix](https://t.me/engrix)
- Pembayaran dan billing: `/paysupport` di dalam bot
- Kesalahan dokumentasi: buka issue di repo ini
