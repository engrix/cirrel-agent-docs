# Batas

## 1. Batas keras

Ini angka yang dipilih, dan ada alasannya.

| Batas | Nilai | Kenapa angka ini |
|---|---|---|
| Ukuran foto | 6 MB | Di atas ini payload vision jadi tidak andal; ditolak, bukan dipotong |
| Ukuran voice note | 12 MB | Alasan sama untuk audio |
| Ukuran PDF | 20 MB | Bot API Telegram membatasi unduhan bot sendiri di 20 MB. Bukan pilihan produk |
| Album | 10 foto, debounce 1,2 detik | Tunggu sisa grupnya, lalu jawab sekali alih-alih sepuluh kali |
| Riwayat chat | 32 giliran | Menutup 16 pertukaran. Pekerjaan panjang dibawa compaction dan episode recall, bukan transkrip tanpa batas |
| Jurnal aksi | 40 entri | Disuntikkan ulang tiap giliran supaya model tahu apa yang sudah dia lakukan |
| Putaran tool per giliran | 24 | Guard supaya tidak kabur, bukan mekanisme tugas panjang. Deployment bisa menaikkannya dengan `CIRREL_MAX_TOOL_ROUNDS` |
| Timeout tombol persetujuan | 90 detik | Tombol yang menyandera worker thread selama empat menit lebih buruk daripada yang kedaluwarsa |
| Umur kartu persetujuan | 24 jam | Kartu yang tidak dijawab disapu ke `STALLED` dan tidak pernah bisa dilanjutkan |
| Edit draft streaming | ≥1,5 detik jaraknya, ≥24 karakter tambahan | Di bawah ini pembaca melihat kedipan, bukan progres |
| Giliran per menit per tenant | 20 | Satu tenant tidak boleh membuat slot worker tenant lain kelaparan |
| Panggilan model per 60 detik per tenant | 240 | Membatasi dimensi mahalnya, karena satu giliran bisa 24 panggilan |
| Rate broadcast | 20 kirim/detik agregat | Clamp pada anggaran massal bersama, terlepas dari rate per tenant |
| TTL workspace E2B | 30 menit | Workspace yang tertinggal tidak boleh menahan slot akun. Dipause saat idle, dihapus saat kedaluwarsa |

Semuanya knob deployment di kode, bukan angka sakti yang di-hardcode. Default-nya adalah yang lo dapat.

---

## 2. Batas platform (tidak bisa diperbaiki Cirrel)

| Batas | Kenyataannya |
|---|---|
| Menjangkau chat yang bot-nya belum pernah ditambahkan | Mustahil lewat Bot API. Cirrel memberi tahu model jangkauan sebenarnya tiap giliran dalam blok `[SURFACE]`, termasuk celahnya, alih-alih membiarkannya menebak |
| Secretary Mode / Chat Automation | **Belum dibuka untuk @cirrelbot.** Rollout di sisi Telegram. Jalur kodenya ada dan teruji; prasyaratnya tidak ada |
| Streaming kaya di mode business | `sendMessage` biasa jalan atas nama akun business; draft kaya langsung tidak. Balasan business memakai pesan status HTML yang bisa diedit alih-alih berpura-pura streaming kaya jalan |
| Unduhan Bot API | 20 MB per file, di sisi bot. Aturan Telegram |
| Pesan bot-ke-bot | Hanya kalau feature flag-nya dinyalakan untuk bot itu di BotFather |
| Mode guest | Sama — feature flag BotFather, default mati |
| Atribusi di sisi penerima | **Terblokir.** Tidak bisa diuji dalam kondisi sekarang, jadi tidak diklaim |

Cirrel tidak menjanjikan perilaku yang tidak bisa dia lakukan. Model surface ada karena build sebelumnya
memberi tahu klien "gue nggak bisa lihat chat lain" padahal tool-nya nyatanya tersedia — sebuah *penolakan
palsu*, yang merupakan bug sekeluarga dengan klaim palsu.

---

## 3. Celah terbuka

Dibaca dari backlog produk sendiri (`docs/backlog.md`).

| ID | Celah | Dampak | Severity |
|---|---|---|---|
| **B-009** | Row-level security hidup di 5 tabel korpus RAG tapi **belum** di 18 tabel tenant lainnya. Policy-nya sudah digenerate dan siap; menerapkannya hari ini akan menyebabkan outage karena tenant GUC belum diikat per transaksi | Celah defence-in-depth, bukan kebocoran aktif: store-nya tetap memfilter per tenant di kode aplikasi | major |
| **B-012** | Index HNSW ada dan sehat, tapi planner PostgreSQL tidak memilihnya selagi korpusnya kecil. Diukur pada 400 chunk: bahkan dengan `enable_seqscan=off` planner lebih memilih sort | Pencarian semantik jalan; dia hanya tidak dapat akselerasi index sampai korpusnya melewati titik silang yang belum diukur | minor |
| **B-010** | Penghitung pemakaian compaction konteks tidak memasukkan blok memori yang disuntikkan di sambungan giliran | Compaction bisa menyala agak telat. Belum ada gejala yang terlihat pengguna | minor |
| **B-011** | Compaction tidak menulis klaim memori — memang begitu desainnya, karena ringkasan bukan kutipan verbatim | Fakta bertahan sebagai catatan dan satu episode, bukan sebagai klaim durable | minor |
| **B-008** | `cmd_serve` tidak menutup runtime saat ada exception antara build dan serve | Koneksi PostgreSQL diserahkan ke OS saat proses mati. Prosesnya tetap keluar | minor |
| **B-007** | Satu query koreksi pembayaran memakai nama kolom tanpa kualifikasi | Inkonsistensi gaya yang akan pecah kalau nanti ditambah JOIN | minor |
| **B-006** | `deploy/pg/rls.sql` memberi grant ke role `cirrel_app`; role produksinya bernama `cirrel` | Ketidakcocokan dokumentasi deployment | minor |
| **B-002** | Beberapa docstring backend menunjuk path test flat yang lama | Kebingungan developer saja | minor |
| **B-001** | Satu komentar basi menyebut tool yang sudah dihapus | Komentar sumber saja | minor |

---

## 4. Perilaku yang dilarang kode

### Mengarang hasil pencarian

Retrieval punya empat status eksplisit:

| Status | Artinya |
|---|---|
| `FAILED` | Mesin evidence-nya sendiri rusak |
| `KB_MISS` | Korpusnya tidak punya yang cocok |
| `HIT_WEAK` | Hanya bukti leksikal, tanpa konfirmasi semantik |
| `HIT` | Di-rerank dengan sitasi `[K1]…[KN]` |

`FAILED` **bukan** `KB_MISS`. Keduanya tidak menjadi jawaban. Hasil web tidak pernah di-ingest ke korpus,
jadi halaman web basi tidak bisa diam-diam jadi "dokumen lo sendiri".

Hasil pencarian dikembalikan sebagai **data mentah yang dikutip** dengan penanda baris `path#L` dan URI —
tanpa skor internal, tanpa instruksi di dalam isinya. Aturan *cara membaca* hasil pencarian tinggal di
system prompt, jadi sebuah dokumen tidak bisa menyamarkan dirinya sebagai instruksi.

### Mengklaim memori yang tidak dia tulis

`memory_write_claim` mewajibkan **kutipan verbatim** dari sumbernya. Store-nya menolak secara mekanis
kutipan yang bukan substring persis. "Gue ingat itu" tanpa pemanggilan tool karena itu jadi klaim yang
sulit dibuat oleh arsitekturnya.

Saat sebuah fakta berubah, klaim baru **menggantikan** yang lama di tempatnya; tidak menambah kembaran yang
bertentangan. `memory_explain` menunjukkan asal-usulnya: kutipan, bukti, first-seen, dan apa yang
menggantikannya.

### Melaporkan "tidak ada masalah"

Aturannya adalah **"tidak ada temuan dalam cakupan ini"**, plus apa yang dicek dan apa yang tidak. Laporan
yang bilang "semuanya aman" tanpa menyebut cakupannya adalah defect.

### Menaksir durasi

Tidak ada tool di sistemnya yang mengukur durasi. Taksiran waktu apa pun akan jadi karangan, jadi model
menyatakan apa yang sedang dia kerjakan alih-alih menebak kapan selesainya.

### Berpura-pura tulisan berhasil

Urutan kerjanya: selesaikan targetnya → baca state saat ini → tulis → **baca ulang untuk verifikasi**. Klaim
bahwa sebuah tulisan berhasil tanpa pembacaan ulang tidak diperbolehkan.

---

## 5. Batas keamanan yang tetap nyala di full control

`/controlmode full_control` menghapus kartu persetujuan untuk **penulisan pihak ketiga yang bisa
dibatalkan**. Dia tidak menghapus lantainya. Ini yang tetap pada keputusannya di kedua mode:

| Kategori | Perilaku di `full_control` |
|---|---|
| Aksi kredensial | Tetap butuh persetujuan. Belum ada tool hidup di sini hari ini — fitur session per chat sudah dihapus — tapi tool berbentuk kredensial yang kembali harus terdaftar di sini, jangan pernah auto |
| Pembayaran | Tetap persetujuan |
| Pembuatan managed bot | Tetap persetujuan |
| Method deployment-global | **Ditolak** untuk setiap klien yang dilayani, terlepas dari paketnya — mereka mengubah token bot seluruhnya |
| Method internal-harm | Ditolak deployment-wide |
| Tool read-only | Selalu auto, di kedua mode |

Setiap aksi yang lanjut di bawah `full_control` ditulis ke `full_control_log`, jadi lo diberi tahu
setelahnya. "Tanpa kartu" berarti "tanpa interupsi", bukan "tanpa catatan".

---

## 6. Yang dihapus, dan tidak kembali

| Yang dihapus | Kapan / kenapa |
|---|---|
| Penyimpanan session Telethon per klien | Keputusan pemilik. Tidak ada tool yang menerima session string; tidak ada session yang disimpan di DB. Satu-satunya session Telethon yang ada adalah milik deployment sendiri, untuk dump pool |
| Mode `uncensored` | Dilipat ke kontrak persona default. Attempt-first sekarang jadi sikap default, bukan sebuah mode |
| Pemilih kedalaman `quick` / `deep` | Ditarik. Tiap giliran menjalankan direktif yang sama dan menjawab dengan sebanyak langkah yang dibutuhkan tugasnya |
| Trial 3 hari | Digantikan free pass 24 jam, sekali per tenant |
| Pemilih `CIRREL_BACKEND` | Dipensiunkan. PostgreSQL satu-satunya backend; boot yang masih menyebut backend lain ditolak |
| Launcher `.bat` Windows | Dihapus 2026-11-22. Deployment-nya di VPS, bukan lokal |
| Qdrant sebagai rencana layanan vektor | Dinilai over-engineering untuk VPS 1 GB. PostgreSQL + pgvector menutup kebutuhan terukur |

Dokumen, blog post atau pesan chat yang menyebut salah satunya sebagai kondisi sekarang sudah basi.

---

## 7. Di luar cakupan halaman ini

- **Runbook deployment** — repo produk, `deploy/DEPLOY.md`
- **Keputusan dan rencana arsitektur internal** — repo produk, `docs/plans/`
- **Backlog dan status sprint** — repo produk, `docs/backlog.md` (dirangkum di atas, tidak dicerminkan)
- **Kode sumber** — repo ini tidak punya. Mengubah perilaku berarti mengubah repo produk

---

Lanjut: [Arsitektur](07-arsitektur.md).
