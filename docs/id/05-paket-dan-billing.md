# Paket dan Billing

## Empat paket

| Paket | Harga | SKU Stars mingguan |
|---|---|---|
| **Free** | 0 | — |
| **Guard** | 100 ★ / minggu | `guard_w` |
| **Pro** | 250 ★ / minggu | `pro_w` |
| **Bundle** | 300 ★ / minggu | `bundle_w` |

Harganya **mingguan** dan dibayar dengan **Telegram Stars**. Paket bulanan adalah fase 2: tidak ada SKU
bulanan di kodenya, jadi tidak ada yang bisa membelinya.

"Pro itu 5× Free" merujuk ke kolam kredit (250 vs 50), bukan ke lima kali semua hal.

Paket yang sedang lo pakai **tidak bisa dibeli**: pembayaran kedua akan mereset minggunya alih-alih
memperpanjang. Tombolnya dinonaktifkan daripada menerima uang yang tidak bisa dia hormati.

---

## Kredit

**1 kredit = 1 panggilan model.** Bukan satu pesan. Tiap iterasi tool-loop adalah satu panggilan, jadi satu
giliran yang memakai lima tool menghabiskan sekitar enam kredit.

Kuotanya menghitung panggilan model karena panggilan model adalah bagian yang mahal.

| Paket | Kredit per hari (UTC) |
|---|---|
| Free | 50 |
| Guard | 150 |
| Pro | 250 |
| Bundle | 300 |

Sumber: `CREDIT_DAILY` di `config/limits.py`.

- Harinya reset jam **00:00 UTC**, bukan tengah malam waktu lo. Satu batas global alih-alih jendela
  bergulir per tenant.
- Top up: 25 / 50 / 100 / 250 / 500 Stars, di mana **1 Star = 1 kredit**, minimum 25 per transaksi. Kredit
  tidak pernah kedaluwarsa.
- Data paket yang tidak dikenal atau tidak ada dibaca sebagai **0**, bukan tanpa batas — fail closed.

---

## Kuota fitur (terpisah dari kredit)

Kredit memeter panggilan model. Kuota fitur memeter **aksi**, per fitur, per hari. Keduanya berlaku.

| Fitur | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Giliran chat | 15 | 100 | 300 | 300 |
| Aksi guard (moderasi) | — | 300 | 300 | 500 |
| Kirim broadcast | — | 100 | 300 | 500 |
| Aturan automation (aktif) | — | 2 | 5 | 10 |
| Dump job | — | 5 | 10 | 20 |
| Eksekusi automation | — | 2 | 5 | 10 |

Sumber: `QUOTA_DAILY` di `billing/entitlements.py`. Tanda pisah berarti fiturnya tidak ada di paket itu
sama sekali, bukan "nol hari ini".

Perhatikan satuannya:

- **Aturan automation** adalah *stok* aturan aktif, bukan hitungan harian. Kartu di Mini App menulis
  "aturan", tidak pernah "per hari".
- **Eksekusi automation** adalah penghitung harian terpisah untuk hook pesan yang menjalankan aturan itu.

---

## Tool media bermeter

Dua tool punya cap harian sendiri **di atas** kolam kredit:

| Tool | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| `media_generate_image` | 2 | 5 | 25 | 25 |
| `media_speak_aloud` | 10 | 20 | 100 | 100 |

Sumber: `PER_TOOL_DAILY` di `config/limits.py`. Paket yang tidak tercantum untuk sebuah tool dibaca **0**.

Generasi gambar dan TTS memakan biaya provider per panggilan, jauh lebih besar dari satu completion chat.
Tool gambar tanpa meter di paket 50 kredit kehilangan uang lebih cepat daripada paketnya menghasilkan.

---

## Jendela konteks per paket

| Paket | Jendela konteks | Compaction otomatis |
|---|---|---|
| Free | 200.000 token | nyala |
| Guard | 750.000 token | nyala |
| Pro | 750.000 token | nyala |
| Bundle | 750.000 token | nyala |

Sumber: `DEFAULT_WINDOW_TOKENS` di `config/tier_config.py`. Compaction menyala di 0,7 jendelanya, atau saat
jendela giliran mencapai 0,5 cap riwayat, mana yang lebih dulu.

Nilai ini **bisa ditimpa per tier lewat DB** melalui tabel `settings`, jadi operator bisa mengubah jendela
tanpa deploy. Konstanta di atas adalah fallback fail-closed saat store-nya tidak terjangkau.

Ada plafon 1 juta token di seluruh proses; nilai tier di atasnya ditolak dan default-nya yang dipakai.

---

## Free pass 24 jam

Ini menggantikan trial 3 hari yang lama, yang sudah dipensiunkan.

- **Apa:** akses setara Pro selama 24 jam.
- **Siapa:** sekali per tenant, dan hanya kalau keempat syaratnya terpenuhi:

| # | Syarat |
|---|---|
| a | Belum pernah klaim |
| b | Belum pernah bayar langganan — termasuk yang sudah kedaluwarsa |
| c | Paket efektifnya saat ini `free` |
| d | Belum pernah memakai trial 3 hari yang lama |

- **Kode hasil:** `ok` / `already_claimed` / `already_paid` / `trial_used` / `not_eligible`.
- **Tidak bisa diperpanjang.** Klaim, pakai 24 jam, selesai. Klaim kedua ditolak, bukan diantrekan.
- Diklaim dari halaman Paket di Mini App, lewat `/api/webapp/free-pass/claim`.

Rasenya ditangani di level database: dua klaim bersamaan bertabrakan di `INSERT … ON CONFLICT DO NOTHING`
dan rowcount memilih tepat satu pemenang. Yang kalah membaca `already_claimed`.

---

## Cara pembayarannya bekerja

1. Mini App meminta server mencetak invoice untuk sebuah **SKU**, bukan untuk sebuah nominal.
2. Server mengunci harganya: `cirrel:<tenant>:<sku>` adalah payload-nya, dan tabel SKU yang memiliki
   nominal Stars-nya.
3. Lembar pembayaran Telegram sendiri yang menyelesaikan pembayarannya.
4. Saat `successful_payment`, server memvalidasi ulang: payload-nya memetakan ke SKU, dan nominal yang
   dibayar **persis** sama dengan harga SKU itu?
   - Cocok → diberikan.
   - Payload cocok SKU tapi nominalnya beda → **ditolak** sebagai `amount_mismatch`.
   - Payload legacy yang tidak bisa dipetakan → diberikan sebagai kredit sebesar nominal yang benar-benar
     dibayar, karena uangnya sudah berpindah dan refund lebih buruk daripada menghormatinya.

Server tidak pernah membiarkan *nominal yang dibayar* menentukan produknya, dan tidak pernah menahan uang
tanpa memberi apa pun.

Pemberiannya lewat **outbox idempoten**, bukan penulisan langsung di handler pembayaran. Webhook yang
diputar ulang dengan charge id sama mengembalikan `already_charged` dan tidak memperpanjang langganan lagi.

---

## Aturan soal uang

- **Dia tidak menyesuaikan atau me-refund uang di chat.** `/paysupport` mengarahkan lo ke kontak support
  pemilik. Bot tidak punya kata kerja refund.
- **Dia tidak menghormati invoice palsu.** Payload dan harga divalidasi server-side.
- **Dia tidak memberikan paket dari pesan chat.** Status paket tinggal di tabel entitlement, bukan di
  percakapan.
- **Dia tidak berpura-pura pembayaran berhasil.** Layar Stars menampilkan status gagal, dan layar Paket
  menonaktifkan pembelian selagi daftar paketnya tidak bisa dimuat.

---

## Di mana melihat angka lo sendiri

Di dalam bot: `/stars` menampilkan total pembayaran lo.

Di Mini App:

| Layar | Isinya |
|---|---|
| Paket | Paket lo, isi tiap paket, beli / top up / klaim free pass |
| Pemakaian | `credits {used, limit, reset_at}` dan pemakaian per tool |
| Stars | Status dan riwayat pembayaran |

Mini App dan bot membaca baris PostgreSQL yang **sama**, jadi paket yang dibeli di Mini App langsung muncul
di bot. Sebelum konsolidasi storage keduanya membaca database berbeda, dan itu bug yang kelihatan pengguna.

---

## Batas fair-use

Dua batas ini ada untuk stabilitas, bukan monetisasi, dan berlaku terlepas dari paketnya:

- **20 giliran per menit per tenant** (`TURN_RATE_LIMIT`). Mencegah satu tenant membuat slot worker tenant
  lain kelaparan.
- **240 panggilan model per 60 detik per tenant** (`MODEL_CALL_LIMIT`). Membatasi dimensi mahalnya, bukan
  cuma jumlah giliran, karena satu giliran sah-sah saja memanggil model 24 kali.

Kena salah satunya menghasilkan balasan rate-limit, bukan drop diam-diam.

---

Lanjut: [Batas](06-batas.md).
