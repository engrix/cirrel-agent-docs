# Paket dan Billing

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `billing/entitlements.py`, `billing/subscription.py`, `billing/credits.py`,
> `config/limits.py`, `config/tier_config.py`, `frontend/src/data.js`, `docs/architecture.md` §5
> **Nilai live:** dibaca dengan mengimpor modul billing, bukan disalin dari prosa.

---

## Empat paket

| Paket | Harga | SKU Stars mingguan |
|---|---|---|
| **Free** | 0 | — |
| **Guard** | 100 ★ / minggu | `guard_w` |
| **Pro** | 250 ★ / minggu | `pro_w` |
| **Bundle** | 300 ★ / minggu | `bundle_w` |

Harganya **mingguan** dan dibayar dengan **Telegram Stars**. Paket bulanan adalah fase 2 dan tidak
dipasarkan sekarang — tidak ada SKU bulanan di kodenya, jadi tidak ada yang bisa membelinya.

Framing publiknya **"Pro 5x Free"**, yang merujuk ke pool kredit (250 vs 50), bukan berarti lima kali
lipat untuk segalanya.

Paket yang sedang lo pakai **tidak bisa dibeli lagi**: pembayaran kedua akan mereset minggunya alih-alih
memperpanjang. Tombolnya dinonaktifkan alih-alih menerima uang yang tidak bisa dia hormati.

---

## Kredit — satuan yang benar-benar memakan biaya

**1 kredit = 1 panggilan LLM.** Bukan satu pesan. Setiap iterasi tool-loop adalah satu panggilan, jadi
satu giliran yang memakai lima tool memakan sekitar enam kredit.

Definisi itu lebih penting daripada angka lain di halaman ini, karena itulah yang membuat kuotanya
terprediksi: yang mahal adalah panggilan model, jadi kuotanya menghitung panggilan model.

| Paket | Kredit per hari (UTC) |
|---|---|
| Free | 50 |
| Guard | 150 |
| Pro | 250 |
| Bundle | 300 |

Sumber: `CREDIT_DAILY` di `config/limits.py`.

- Harinya reset tengah malam **UTC**, bukan tengah malam waktu lo. Itu trade-off kesederhanaan yang
  disengaja: satu batas global alih-alih jendela bergulir per tenant.
- Top-up: 25 / 50 / 100 / 250 / 500 Stars, di mana **1 Star = 1 kredit**, minimum 25 per transaksi.
  Kredit tidak pernah kedaluwarsa.
- Data paket yang tidak dikenal atau tidak ada dibaca **0**, bukan tanpa batas — fail closed.

---

## Kuota fitur (terpisah dari kredit)

Kredit mengukur panggilan model. Kuota fitur mengukur **aksi**, per fitur, per hari. Keduanya berlaku.

| Fitur | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Giliran chat | 15 | 100 | 300 | 300 |
| Aksi guard (moderasi) | — | 300 | 300 | 500 |
| Kirim broadcast | — | 100 | 300 | 500 |
| Aturan otomasi (aktif) | — | 2 | 5 | 10 |
| Dump job | — | 5 | 10 | 20 |
| Eksekusi otomasi | — | 2 | 5 | 10 |

Sumber: `QUOTA_DAILY` di `billing/entitlements.py`. Tanda pisah berarti fiturnya tidak ada di paket itu
sama sekali — bukan "hari ini jatahnya nol", tapi "tidak termasuk".

Perhatikan satuannya baik-baik:

- **Aturan otomasi** adalah *stok* aturan aktif, bukan hitungan per hari. Kartu di Mini App menulis
  "rules", tidak pernah "per hari", justru karena alasan ini.
- **Eksekusi otomasi** adalah penghitung per hari terpisah untuk message hook yang menjalankan
  aturan-aturan itu.

---

## Tool media bermeter

Dua tool punya cap harian sendiri **di atas** pool kredit:

| Tool | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| `media_generate_image` | 2 | 5 | 25 | 25 |
| `media_speak_aloud` | 10 | 20 | 100 | 100 |

Sumber: `PER_TOOL_DAILY` di `config/limits.py`. Paket yang tidak tercantum untuk sebuah tool dibaca
**0**.

Kenapa cap-nya ada: pembuatan gambar dan TTS memakan uang provider nyata per panggilan, jauh lebih besar
daripada satu completion chat. Tool gambar tanpa meteran di paket 50 kredit adalah cara kehilangan uang
lebih cepat daripada paketnya menghasilkan.

---

## Jendela konteks per paket

| Paket | Jendela konteks | Pemampatan otomatis |
|---|---|---|
| Free | 200.000 token | nyala |
| Guard | 750.000 token | nyala |
| Pro | 750.000 token | nyala |
| Bundle | 750.000 token | nyala |

Sumber: `DEFAULT_WINDOW_TOKENS` di `config/tier_config.py`. Pemampatan jalan di 0,7 dari jendela, atau
saat jendela giliran mencapai 0,5 dari cap riwayat — mana yang lebih dulu.

Nilai ini **bisa ditimpa per tier lewat DB** melalui tabel `settings`, jadi operator bisa mengubah
jendela tanpa deploy. Konstanta di atas adalah fallback fail-closed saat store-nya tidak terjangkau.

Ada plafon 1 juta token di level proses; nilai tier di atas itu ditolak dan default yang dipakai.

---

## Free pass 24 jam

Menggantikan trial 3 hari yang lama, yang sudah dipensiunkan.

- **Apa:** akses setara Pro selama 24 jam.
- **Siapa:** sekali per tenant, dan hanya kalau keempat gerbangnya lolos:

| Gerbang | Syarat |
|---|---|
| a | Belum pernah klaim |
| b | Belum pernah bayar langganan — termasuk yang sudah kedaluwarsa |
| c | Paket efektifnya saat ini `free` |
| d | Belum pernah mengonsumsi trial 3 hari yang lama |

- **Kode hasil:** `ok` / `already_claimed` / `already_paid` / `trial_used` / `not_eligible`.
- **Tidak bisa diperpanjang.** Klaim, pakai 24 jam, selesai. Klaim kedua ditolak, bukan diantrekan.
- Diklaim dari halaman Paket di Mini App, lewat `/api/webapp/free-pass/claim`.

Rasenya ditangani di level database: dua klaim bersamaan bertabrakan di `INSERT … ON CONFLICT DO
NOTHING` dan rowcount memilih tepat satu pemenang. Yang kalah membaca `already_claimed`.

---

## Cara pembayaran benar-benar bekerja

1. Mini App meminta server membuat invoice untuk sebuah **SKU**, bukan untuk sebuah nominal.
2. Server mengunci harganya: `cirrel:<tenant>:<sku>` adalah payload-nya, dan tabel SKU yang memiliki
   nominal Stars-nya.
3. Sheet pembayaran Telegram sendiri yang menyelesaikan pembayarannya.
4. Saat `successful_payment`, server memvalidasi ulang: payload-nya memetakan ke SKU, dan nominal yang
   dibayar **persis** sama dengan harga SKU itu?
   - Cocok → diberikan.
   - Payload cocok SKU tapi nominalnya beda → **ditolak** sebagai `amount_mismatch`.
   - Payload legacy yang tidak bisa dipetakan → diberikan sebagai kredit senilai nominal yang
     benar-benar dibayar, karena uangnya sudah berpindah dan refund lebih buruk daripada menghormatinya.

Aturan terakhir itu trade-off kejujuran yang disengaja: server tidak pernah membiarkan *nominal yang
dibayar* menentukan produknya, tapi juga tidak pernah diam-diam menahan uang tanpa memberi apa pun.

Pemberian paket lewat **outbox idempoten**, bukan tulis langsung di handler pembayaran. Webhook yang
diputar ulang dengan charge id yang sama mengembalikan `already_charged` dan tidak memperpanjang
langganan lagi.

---

## Yang tidak akan produk ini lakukan dengan uang

- **Tidak menyesuaikan atau merefund uang di chat.** `/paysupport` mengarahkan lo ke kontak support
  pemilik. Bot tidak punya verb refund.
- **Tidak menghormati invoice palsu.** Payload dan harga divalidasi server-side.
- **Tidak memberikan paket dari pesan chat.** State paket hidup di tabel entitlement, bukan di
  percakapan.
- **Tidak berpura-pura pembayaran berhasil.** Layar Stars menampilkan status gagal dengan haptic dan
  warna yang jujur, dan layar Paket menonaktifkan pembelian selagi daftar paketnya tidak bisa dimuat.

---

## Di mana melihat angka lo sendiri

Di dalam bot: `/stars` menampilkan total pembayaran lo.

Di Mini App:

| Layar | Menampilkan |
|---|---|
| Paket | Paket lo, isi tiap paket, beli / top-up / klaim free pass |
| Pemakaian | `credits {used, limit, reset_at}` dan pemakaian per tool |
| Stars | Status dan riwayat pembayaran |

Mini App dan bot membaca **baris PostgreSQL yang sama** sejak konsolidasi storage, jadi paket yang dibeli
di Mini App langsung muncul di bot. Itu bug nyata sebelum konsolidasi — dua permukaan membaca database
berbeda — dan sudah diperbaiki, bukan didokumentasikan sebagai keanehan.

---

## Batas fair-use yang bukan harga

Dua batas ada untuk stabilitas, bukan monetisasi, dan berlaku terlepas dari paket:

- **20 giliran per menit per tenant** (`TURN_RATE_LIMIT`). Mencegah satu tenant membuat slot worker
  tenant lain kelaparan.
- **240 panggilan model per 60 detik per tenant** (`MODEL_CALL_LIMIT`). Membatasi dimensi mahalnya,
  bukan cuma jumlah giliran, karena satu giliran bisa sah-sah saja memanggil model 24 kali.

Kena salah satunya menghasilkan balasan rate-limit, bukan drop diam-diam.

---

Lanjut: [Batas dan kejujuran](06-batas-dan-kejujuran.md) — bagian yang biasanya dihilangkan produk lain.
