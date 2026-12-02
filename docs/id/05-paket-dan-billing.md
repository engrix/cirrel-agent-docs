# Paket dan Billing

Empat paket. Pembayaran dengan Telegram Stars, mingguan. Tidak ada billing bulanan dan tidak ada SKU
untuknya.

---

## 1. Paketnya

| | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Harga | 0★ | 100★ / minggu | 250★ / minggu | 300★ / minggu |
| Kredit per hari | 50 | 150 | 250 | 300 |
| Context window | 200k token | 750k | 750k | 750k |
| Sandbox | Daytona, tanpa jaringan, 30 menit | Daytona, tanpa jaringan, 30 menit | E2B, jaringan, 60 menit | E2B, jaringan, 60 menit |
| Aksi guard per hari | 0 | 300 | 300 | 500 |
| Broadcast per hari | 0 | 100 | 300 | 500 |
| Aturan automation (stok) | 0 | 2 | 5 | 10 |
| Dump job per hari | 0 | 5 | 10 | 20 |

Sumber: `billing/entitlements.py` (`PLANS`, `QUOTA_DAILY`), `billing/subscription.py`
(`SUBSCRIPTION_SKUS`, `SUBSCRIPTION_DAYS = 7`), `config/tier_config.py` (`DEFAULT_WINDOW_TOKENS`),
`config/limits.py` (`CREDIT_DAILY`), `tools/execution/execution_providers.py`
(`DEFAULT_FREE_TTL_SECONDS = 1800`, `DEFAULT_PRO_TTL_SECONDS = 3600`).

Paket adalah peringkat: `free < guard < pro < bundle`. Sebuah tool menyatakan paket minimum yang
dibutuhkannya, dan registry menolak panggilan bila peringkat pemanggil lebih rendah. Sebelas tool
menuntut `guard`. Tidak ada yang menuntut `pro` atau `bundle`; tier itu membeli kuota dan kemampuan
sandbox, dan set tool-nya sama.

---

## 2. Kredit

**Satu kredit adalah satu panggilan model.** Bukan satu pesan: satu giliran bisa membuat sampai 24
ronde tool dan beberapa panggilan model, dan masing-masing dimeter.

| | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Kredit per hari | 50 | 150 | 250 | 300 |

Kredit dibelanjakan oleh gate panggilan model, `billing/credit_quota.py::chat_turn_admission`, yang
dipanggil dari `agent/loop.py` sebelum setiap panggilan model. Pemeriksaan dan penambahan adalah satu
`UPDATE` kondisional atomik, sehingga dua worker tidak bisa sama-sama melihat kredit terakhir.

Media dimeter terpisah, dalam kredit:

| Aksi | Kredit |
|---|---|
| Satu gambar yang dihasilkan | 1 kredit per panggilan, tunduk pada cap harian |
| Satu voice note | 1 kredit per panggilan, tunduk pada cap harian |

Cap per hari itu **dideklarasikan tetapi tidak ditegakkan**. Lihat bagian 6.

### Membeli kredit

| Paket | Stars |
|---|---|
| 25 kredit | 25★ |
| 50 kredit | 50★ |
| 100 kredit | 100★ |
| 250 kredit | 250★ |
| 500 kredit | 500★ |

Satu Star adalah satu kredit, dan kredit tidak kedaluwarsa selama akun ada.

---

## 3. Yang terjadi saat batas tercapai

Setiap batas adalah penolakan keras. Tidak ada yang menurun diam-diam, tidak ada yang dipotong.

| Batas | Yang dilihat pengguna | Di mana |
|---|---|---|
| Kredit harian | Giliran berhenti dengan pesan yang menyebut waktu reset | `agent/loop.py`, `raise RuntimeError(denial)` |
| Tool bergerbang paket | "This action requires the {plan} plan. Upgrade in Plan." | `tools/_registry.py::plan_denial` |
| Kuota broadcast | Pengiriman tidak dicatat dan dicoba lagi pada tick berikutnya | `broadcast/runner.py` |
| Kuota automation | Baris `skipped` dengan alasannya | `automation/automation_hook.py` |
| Dump job | Ditolak sebelum job dibuat | `tools/dump/dump_tools.py` |
| Mini App | HTTP 403 dengan `plan_required` atau `quota_exceeded` | `ops/webapp_features_helpers.py` |

Pemakaian yang melewati kuota tetap dicatat (`billing/entitlements.py::usage_incr`), sehingga
operator bisa melihat seberapa jauh sebuah tenant melewatinya alih-alih kehilangan buktinya.

---

## 4. Free pass 24 jam

Akun baru mendapat **paket Pro selama 24 jam**, sekali, tanpa metode pembayaran.

| Properti | Nilai |
|---|---|
| Paket yang diberikan | `pro` (`subscription.py::FREE_PASS_PLAN`) |
| Durasi | 24 jam (`FREE_PASS_HOURS`) |
| Berapa kali per tenant | Sekali |
| Butuh pembayaran | Tidak |

Ia membuka 250 kredit, jendela 750k, dan sandbox E2B dengan akses jaringan.

Ia ditolak bila tenant sudah pernah mengklaimnya, bila sudah ada pembayaran langganan di
`credit_ledger`, bila paket efektif bukan `free`, atau bila tanggal trial lama masih tersetel. Klaim
adalah satu `INSERT … ON CONFLICT DO NOTHING` di bawah lock koneksi, sehingga ketukan ganda tidak
bisa menghasilkan dua pass.

---

## 5. Mekanika pembayaran

| Pertanyaan | Jawaban |
|---|---|
| Mata uang | Telegram Stars. Tanpa kartu, tanpa transfer bank, tanpa invoice |
| Periode | 7 hari per pembayaran langganan |
| Perpanjangan | Manual. Langganan tidak diperpanjang otomatis; saat minggu berakhir tenant kembali ke `free` |
| Refund | Ditangani lewat `/paysupport` di dalam bot |
| Di mana buktinya | `stars_payments` dan `credit_ledger` di PostgreSQL, keduanya tenant-scoped |

Harga dikutip dalam Stars karena itu satu-satunya mata uang yang diterima produk. Tidak ada konversi
mata uang di produk, dan tidak ada daftar harga lokal.

---

## 6. Yang ditampilkan tetapi tidak ditegakkan

Bagian ini ada karena Mini App menampilkan angka yang tidak diperiksa backend. Menyatakannya lebih
berguna daripada membiarkan pembeli menemukannya sendiri.

| Batas yang ditampilkan | Ditampilkan sebagai | Kenyataannya |
|---|---|---|
| Giliran chat per hari | 15 / 100 / 300 / 300 | **Tidak pernah dimeter.** Batas yang ditegakkan adalah anggaran kredit (50 / 150 / 250 / 300 panggilan model). Penghitung chat tidak punya penulis di mana pun di backend |
| Aksi guard per hari | 0 / 300 / 300 / 500 | **Tidak pernah dimeter.** Nilainya didefinisikan dan dirender; tidak ada jalur kode yang menambah atau memeriksanya |
| Cap pembuatan gambar | 2 / 5 / 25 / 25 per hari | **Tidak terjangkau.** Cap-nya berkunci `generate_image` dan `tts`, tapi tool sebenarnya route-only (`media_generate_image`, `media_speak_aloud`) dan melewati gate registry yang akan menegakkannya |
| Aturan automation | "per hari" | Unitnya salah. Ia menghitung aturan yang aktif bersamaan, dan tidak reset harian |

Dua konsekuensi yang perlu diketahui:

Meter kredit ditagihkan ke tenant `""` alih-alih tenant pemanggil, karena `AgentLoop` dibangun tanpa
argumen `tenant` di `transport/telegram/control_wiring.py`. Setiap tenant karena itu menarik dari satu
pool plafon Free yang sama. Pada deployment single-tenant ini tidak terlihat; pada yang publik ini
defect nyata.

Pembuatan media tetap membelanjakan kredit, jadi anggarannya terbatas. Yang hilang adalah cap
per-tool yang lebih halus; meter keseluruhannya bekerja.

---

## 7. Yang tidak dibeli oleh sebuah paket

| Tidak termasuk | Catatan |
|---|---|
| Akses model prioritas | Setiap paket memakai rantai model yang sama dengan timeout yang sama |
| Respons lebih cepat | Tidak ada tiering latensi |
| Tool lebih banyak | Sebelas tool butuh Guard. Tidak ada yang butuh Pro atau Bundle |
| SLA dukungan | Dukungan adalah satu handle Telegram dengan tanpa antrean tiket |
| Ekspor data sesuai permintaan | Ekspor riwayat ada sebagai fitur dengan tanpa jaminan kontraktual |
| Jaminan uptime | Satu VPS, tanpa redundansi. Ini dinyatakan di [Batas](06-batas.md) |

---

Lanjut: [Batas](06-batas.md).
