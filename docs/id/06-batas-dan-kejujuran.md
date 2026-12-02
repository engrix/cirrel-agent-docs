# Batas dan Kejujuran

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `config/limits.py`, `docs/backlog.md`, `docs/reference/*.md`,
> `frontend/src/nests/NestSecretary.jsx`, `guardrails/control_gate.py`,
> `storage/rag_rls.py`, `docs/architecture.md` §7

Halaman ini ada karena situs dokumentasi yang hanya mencantumkan kelebihan adalah halaman jualan, bukan
dokumentasi. Semua di bawah ini adalah batas nyata, dan kalau itu celah sementara, disebutkan apa yang
dibutuhkan untuk menutupnya.

---

## 1. Batas keras yang akan lo temui

Ini bukan bug. Ini angka yang dipilih, dan ada alasannya.

| Batas | Nilai | Kenapa angka ini |
|---|---|---|
| Ukuran foto | 6 MB | Di atas ini payload vision jadi tidak andal; ditolak dengan jujur alih-alih dipotong |
| Ukuran voice note | 12 MB | Alasan sama untuk audio |
| Ukuran PDF | 20 MB | Bot API Telegram membatasi unduhan bot di 20 MB. Bukan pilihan produk |
| Album | 10 foto, debounce 1,2 detik | Tunggu sisa grupnya, lalu jawab sekali bukan sepuluh kali |
| Riwayat chat | 32 giliran | Mencakup 16 pertukaran. Pekerjaan panjang dibawa oleh pemampatan dan episode recall, bukan transkrip tanpa batas |
| Jurnal aksi | 40 entri | Disuntik ulang tiap giliran supaya model tahu apa yang sudah dia lakukan |
| Ronde tool per giliran | 24 | Penjaga runaway, bukan mekanisme tugas panjang. Deployment bisa menaikkannya dengan `CIRREL_MAX_TOOL_ROUNDS` |
| Timeout tombol persetujuan | 90 detik | Tombol yang memblokir worker thread selama empat menit lebih buruk daripada yang kedaluwarsa |
| Umur kartu persetujuan | 24 jam | Kartu yang tidak dijawab disapu ke `STALLED` dan tidak akan pernah bisa dilanjutkan |
| Edit draft streaming | ≥1,5 detik, ≥24 karakter tambahan | Di bawah ini pembaca melihat kedipan, bukan progres |
| Giliran per menit per tenant | 20 | Satu tenant tidak boleh membuat slot worker tenant lain kelaparan |
| Panggilan model per 60 detik per tenant | 240 | Membatasi dimensi mahal, karena satu giliran bisa memanggil 24 kali |
| Rate broadcast | 20 kirim/detik agregat | Clamp pada budget massal bersama, terlepas dari rate per tenant |
| TTL workspace E2B | 30 menit | Workspace yang ditinggal tidak boleh memegang slot akun. Di-pause saat idle, dihapus saat kedaluwarsa |

Semuanya adalah knob deployment di kodenya, bukan angka ajaib yang di-hardcode — tapi default-nya
adalah yang lo dapat, dan default-nya adalah yang dideskripsikan dokumen ini.

---

## 2. Batas platform (tidak bisa diperbaiki Cirrel)

| Batas | Kenyataannya |
|---|---|
| Menjangkau chat yang bot-nya tidak pernah ditambahkan | Mustahil lewat Bot API. Cirrel memberi tahu model jangkauan sebenarnya tiap giliran di blok `[SURFACE]` — termasuk celahnya — alih-alih membiarkannya menebak |
| Secretary Mode / Chat Automation | **Belum dibuka untuk @cirrelbot.** Rollout dari sisi Telegram. Jalur kodenya ada dan teruji, prasyaratnya belum ada |
| Rich streaming di mode business | `sendMessage` biasa jalan atas nama akun business; draft rich live tidak. Balasan business memakai pesan status HTML yang bisa diedit alih-alih berpura-pura rich streaming jalan |
| Unduhan Bot API | 20 MB per file, dari sisi bot. Aturan Telegram |
| Pesan bot-ke-bot | Hanya kalau feature flag-nya dinyalakan untuk bot itu di BotFather |
| Guest mode | Sama — feature flag BotFather, default mati |
| Atribusi di sisi penerima | **Terblokir.** Tidak bisa diuji dalam kondisi saat ini, jadi tidak diklaim |

Pembedaan yang penting: Cirrel tidak menjanjikan perilaku yang tidak bisa dia lakukan. Model surface ada
justru karena build sebelumnya memberi tahu client "gue tidak bisa melihat chat lain" padahal tool-nya
nyatanya tersedia — sebuah *penolakan palsu*, yang merupakan bug sekeluarga dengan klaim palsu.

---

## 3. Celah terbuka yang diketahui

Dibaca langsung dari backlog produk sendiri (`docs/backlog.md`), jadi ini daftar timnya, bukan daftar
kritikus.

| ID | Celah | Dampak | Severity |
|---|---|---|---|
| **B-009** | Row-level security sudah hidup di 5 tabel korpus RAG tapi **belum** di 18 tabel tenant lainnya. Policy-nya sudah digenerate dan siap; menerapkannya hari ini akan menyebabkan outage karena GUC tenant belum diikat per transaksi | Celah defence-in-depth, bukan kebocoran aktif: store tetap memfilter per tenant di kode aplikasi | major |
| **B-012** | Index HNSW-nya ada dan sehat, tapi planner PostgreSQL tidak memilihnya selagi korpusnya kecil. Diukur pada 400 chunk: bahkan dengan `enable_seqscan=off` planner lebih memilih sort | Pencarian semantik jalan; hanya belum dapat akselerasi index sampai korpusnya melewati titik crossover yang belum diukur | minor |
| **B-010** | Penghitung pemakaian di pemampatan konteks tidak memasukkan blok memori yang disuntikkan di seam giliran | Pemampatan bisa jalan sedikit terlambat. Belum ada gejala yang terlihat user | minor |
| **B-011** | Pemampatan tidak menulis klaim memori — memang disengaja, karena ringkasan bukan kutipan verbatim | Fakta bertahan sebagai catatan dan satu episode, bukan sebagai klaim durable | minor |
| **B-008** | `cmd_serve` tidak menutup runtime saat ada exception antara build dan serve | Koneksi PostgreSQL diserahkan ke OS saat proses mati. Prosesnya tetap keluar | minor |
| **B-007** | Satu query koreksi pembayaran memakai nama kolom tanpa kualifikasi tabel | Inkonsistensi gaya yang akan rusak kalau nanti ditambah JOIN | minor |
| **B-006** | `deploy/pg/rls.sql` memberi grant ke role `cirrel_app`; role produksinya bernama `cirrel` | Ketidakcocokan dokumentasi deployment | minor |
| **B-002** | Beberapa docstring backend menunjuk path test flat yang lama | Kebingungan developer saja | minor |
| **B-001** | Satu komentar basi menyebut tool yang sudah dihapus | Komentar source saja | minor |

Ada di daftar ini bukan janji untuk segera diperbaiki. Itu janji bahwa hal itu ditulis, bukan
diabaikan diam-diam.

---

## 4. Hal yang Cirrel menolak klaim

Ini ditegakkan oleh struktur kode, bukan oleh niat baik.

### Dia tidak akan mengarang hasil pencarian

Retrieval punya empat state eksplisit:

| State | Artinya |
|---|---|
| `FAILED` | Mesin buktinya sendiri yang rusak |
| `KB_MISS` | Korpusnya tidak punya kecocokan |
| `HIT_WEAK` | Hanya bukti leksikal, tanpa konfirmasi semantik |
| `HIT` | Di-rerank dengan sitasi `[K1]…[KN]` |

`FAILED` **bukan** `KB_MISS`. Keduanya tidak boleh berubah jadi jawaban. Hasil web tidak pernah di-ingest
ke korpus, jadi halaman web basi tidak bisa diam-diam menjadi "dokumen lo sendiri".

Hasil pencarian kembali sebagai **data kutipan mentah** dengan penanda baris `path#L` dan URI — tanpa
skor internal, tanpa instruksi di dalam kontennya. Aturan *cara membaca* hasil pencarian hidup di system
prompt, jadi sebuah dokumen tidak bisa menyamarkan dirinya sebagai instruksi.

### Dia tidak akan mengklaim memori yang tidak dia tulis

`memory_write_claim` mewajibkan **kutipan verbatim** dari sumbernya. Store-nya menolak secara mekanis
kutipan yang bukan substring persis. Jadi "gue ingat itu" tanpa tool call adalah kebohongan yang dibuat
sulit oleh arsitekturnya.

Saat sebuah fakta berubah, klaim baru **menggantikan** yang lama di tempatnya — tidak menambah kembaran
yang kontradiktif. `memory_explain` menunjukkan provenansnya: kutipan, bukti, kapan pertama terlihat,
dan apa yang menggantikannya.

### Dia tidak akan melaporkan "tidak ada masalah"

Aturannya: **"tidak ada temuan dalam cakupan ini"**, plus apa yang diperiksa dan apa yang tidak. Laporan
yang bilang "semuanya baik-baik saja" tanpa menyebut cakupannya adalah defect.

### Dia tidak akan menaksir berapa lama sesuatu akan selesai

Tidak ada tool di sistem ini yang mengukur durasi. Taksiran waktu apa pun akan jadi karangan, jadi model
diinstruksikan menyatakan apa yang sedang dia kerjakan sekarang alih-alih menebak kapan selesainya.

### Dia tidak akan berpura-pura sebuah tulisan berhasil

Urutan kerjanya: selesaikan target → baca state sekarang → tulis → **baca ulang untuk verifikasi**.
Klaim bahwa sebuah tulisan berhasil tanpa pembacaan ulang tidak diperbolehkan.

---

## 5. Batas keamanan yang tetap menyala bahkan di full control

`/controlmode full_control` menghapus kartu persetujuan untuk **tulisan pihak ketiga yang reversible**.
Dia tidak menghapus lantainya. Ini semua tetap pada keputusannya di kedua mode:

| Kategori | Perilaku di `full_control` |
|---|---|
| Aksi kredensial | Tetap butuh persetujuan. (Tidak ada tool hidup di sini hari ini — fitur session per-chat sudah dihapus — tapi tool berbentuk kredensial yang kembali harus terdaftar di sini, tidak pernah auto) |
| Pembayaran | Tetap persetujuan |
| Pembuatan managed bot | Tetap persetujuan |
| Method deployment-global | **Ditolak** untuk setiap client yang dilayani, terlepas paketnya — mereka mengubah seluruh token bot |
| Method internal-harm | Ditolak deployment-wide |
| Tool read-only | Selalu auto, di kedua mode |

Setiap aksi yang lanjut di bawah `full_control` ditulis ke `full_control_log` supaya lo diberi tahu
setelahnya. "Tanpa kartu" berarti "tanpa interupsi", bukan "tanpa catatan".

---

## 6. Yang sudah dihapus dan tidak akan kembali

Layak dinyatakan terus terang, karena dokumentasi lama dan kebiasaan lama sama-sama menetap.

| Dihapus | Kapan / kenapa |
|---|---|
| Penyimpanan session Telethon per client | Keputusan pemilik. Tidak ada tool yang menerima session string; tidak ada session yang disimpan di DB. Satu-satunya session Telethon yang ada adalah milik deployment sendiri, untuk pool dump |
| Mode `uncensored` | Dilipat ke kontrak persona default. Sikap "coba dulu" sekarang jadi sikap default, bukan mode |
| Pemilih kedalaman `quick` / `deep` | Ditarik. Tiap giliran menjalankan direktif yang sama dan menjawab dengan langkah sebanyak yang dibutuhkan tugasnya |
| Trial 3 hari | Diganti free pass 24 jam, sekali per tenant |
| Pemilih `CIRREL_BACKEND` | Dipensiunkan. PostgreSQL satu-satunya backend; boot yang masih menyebut backend lain ditolak |
| Launcher `.bat` Windows | Dihapus 2026-11-22. Deployment-nya di VPS, bukan lokal |
| Qdrant sebagai rencana service vektor | Dinilai over-engineering untuk VPS 1 GB. PostgreSQL + pgvector cukup untuk kebutuhan terukur |

Kalau lo menemukan dokumen, blog post, atau pesan chat yang menyebut salah satu dari ini sebagai kondisi
sekarang, itu basi.

---

## 7. Yang tidak dicakup dokumentasi ini

Supaya lo tahu batas dokumen ini:

- **Runbook deployment** — hidup di repo produk (`deploy/DEPLOY.md`), bukan di sini
- **Keputusan dan rencana arsitektur internal** — repo produk `docs/plans/`
- **State backlog dan sprint** — repo produk `docs/backlog.md` (diringkas di atas, tidak dicerminkan)
- **Kode sumber** — repo ini tidak punya. Kalau lo perlu mengubah perilakunya, lo perlu repo produknya

---

Lanjut: [Arsitektur](07-arsitektur.md) — cara dibangunnya dan kenapa.
