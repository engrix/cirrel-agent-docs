# Batas

Semua di halaman ini dibaca dari source produk atau dari eksekusi terukur. Di mana sebuah angka
adalah pilihan, alasannya diberikan. Di mana sebuah angka adalah batasan Telegram, itu dinyatakan.
Di mana ada yang rusak, itu didaftarkan, bukan dihilangkan.

---

## 1. Batas yang dipilih

| Batas | Nilai | Alasan angka ini |
|---|---|---|
| Ukuran foto | 6 MB | Di atas ini payload vision menjadi tidak andal. Ditolak, bukan dipotong |
| Ukuran voice note | 12 MB | Alasan yang sama untuk audio |
| Ukuran PDF | 20 MB | Telegram membatasi unduhan bot sendiri di 20 MB. Bukan pilihan produk |
| Album | 10 foto, debounce 1,2 detik | Tunggu grupnya lengkap, lalu jawab sekali alih-alih sepuluh kali |
| Riwayat percakapan | 32 giliran | Mencakup 16 pertukaran. Pekerjaan panjang dibawa oleh kompaksi dan recall episode, bukan transkrip tanpa batas |
| Jurnal aksi | 40 entri | Disuntikkan ulang tiap giliran supaya model tahu apa yang sudah dilakukannya |
| Ronde tool per giliran | 24 | Penjaga agar tidak kabur, bukan mekanisme tugas panjang. Naikkan lewat `CIRREL_MAX_TOOL_ROUNDS` |
| Timeout tombol approval | 90 detik | Tombol yang memblokir worker thread selama empat menit lebih buruk daripada yang kedaluwarsa |
| Masa hidup kartu approval | 24 jam | Kartu tak terjawab disapu ke `STALLED` dan tidak bisa dilanjutkan |
| Edit draft streaming | ≥1,5 detik terpisah, ≥24 karakter ditambah | Di bawah ini pembaca melihat kedipan, bukan kemajuan |
| Giliran per menit per tenant | 20 | Satu tenant tidak boleh membuat tenant lain kelaparan slot worker |
| Panggilan model per 60 detik per tenant | 240 | Membatasi dimensi mahal, karena satu giliran bisa membuat 24 panggilan |
| Laju broadcast | 20 kirim/detik agregat | Penjepit pada anggaran massal bersama, terlepas dari laju per tenant |
| TTL sandbox, Free dan Guard | 30 menit | Daytona, tanpa jaringan. Workspace yang tertinggal tidak boleh menahan slot |
| TTL sandbox, Pro dan Bundle | 60 menit | E2B, dengan jaringan. Di-pause saat idle, dihapus saat kedaluwarsa |

Setiap batas adalah knob deployment di `config/limits.py` atau
`tools/execution/execution_providers.py`, bukan literal yang ditanam. Default adalah yang Anda
dapatkan.

---

## 2. Batas platform yang tidak bisa diperbaiki Cirrel

| Batas | Kenyataannya |
|---|---|
| Menjangkau chat yang belum pernah dimasuki bot | Tidak mungkin lewat Bot API. Cirrel memberi tahu model jangkauan sebenarnya tiap giliran dalam blok `[SURFACE]`, termasuk celahnya, alih-alih membiarkannya menebak |
| Secretary Mode / Chat Automation | **Belum dibuka untuk @cirrelbot.** Rollout di sisi Telegram. Jalur kodenya ada dan teruji; prasyaratnya tidak ada |
| Streaming kaya dalam mode business | `sendMessage` biasa bekerja atas nama akun business; draft kaya langsung tidak. Balasan business memakai pesan status HTML yang bisa diedit |
| Unduhan Bot API | 20 MB per berkas, sisi bot. Aturan Telegram |
| Pesan bot-ke-bot | Hanya bila feature flag diaktifkan untuk bot di BotFather |
| Guest mode | Sama: flag BotFather, mati secara default |
| Atribusi di sisi penerima | **Terblokir.** Tidak bisa diuji dalam kondisi sekarang, jadi tidak diklaim |

Cirrel tidak menjanjikan perilaku yang tidak bisa dilakukannya. Model surface ada karena build
sebelumnya memberi tahu seorang client "saya tidak bisa melihat chat lain" padahal tool-nya tersedia.
Itu penolakan palsu, bug dalam keluarga yang sama dengan klaim palsu.

---

## 3. Suite test

Diukur pada 3 Desember 2026, eksekusi penuh, tanpa filter:

```
12 failed, 3146 passed, 4 skipped, 1 xfailed, 27 warnings,
735 subtests passed in 1537.96s (0:25:37)
```

251 berkas test: 131 di `tests/unit`, 117 di `tests/integration`, 3 di `tests/e2e`.

Suite menuntut instance PostgreSQL 16 dengan ekstensi `pgvector` dan `unaccent`, serta client
`psycopg`. Ia menolak dikoleksi alih-alih di-skip bila salah satunya hilang: `tests/conftest.py`
melempar `UsageError` saat import. GitHub Actions menyediakan service `pgvector/pgvector:pg16` dan
menjalankan suite penuh pada setiap push.

### Dua belas kegagalan

| Test | Penyebab |
|---|---|
| `integration/docs/test_tool_tiers_doc.py::test_every_registry_tool_has_a_row` | Dokumen tier milik produk sendiri sudah basi: tertulis 92 tool registry, registry berisi 96 |
| `integration/docs/test_tool_tiers_doc.py::test_registry_count_line_matches_live` | Angka basi yang sama, diuji terhadap registry hidup |
| `integration/ops/test_webhook_wire_order_and_baselines.py::test_no_new_assert_free_tests_beyond_the_recorded_baseline` | Baseline test tanpa assert yang tercatat sudah terlampaui |
| `integration/ops/test_webhook_wire_order_and_baselines.py::test_no_new_silent_except_pass_handlers_beyond_the_recorded_baseline` | Baseline handler `except: pass` yang tercatat sudah terlampaui |
| `integration/prompt/test_formatting_section_teaches_when.py::test_section_growth_is_net_zero_against_the_syntax_only_baseline` | Seksi prompt formatting tumbuh melewati baseline-nya |
| `integration/prompt/test_prompt_attempt_first_invariants.py::test_required_phrases_survive_the_rewrite` | Sebuah frasa wajib hilang saat prompt ditulis ulang |
| `integration/prompt/test_prompt_memory_discipline_invariants.py::test_every_composed_variant_stays_under_the_ceiling` | Satu varian prompt rakitan melewati plafon tokennya |
| `unit/prompt/test_language_pin_prompt_contract.py::test_confusion_exception_is_scoped_and_keeps_the_pin` | Pengecualian language pin tidak dibatasi dengan benar |
| `unit/repo/test_repo_structure_gates.py::TestPackageShape::test_danger_zone_modules_carry_a_written_reason` | Sebuah modul di zona bahaya ukuran tidak punya alasan tercatat |
| `unit/text/test_trace_vocabulary.py::TestEveryToolNarratesNaturally::test_every_registered_tool_gets_a_natural_sentence` | Sebuah tool terdaftar tidak punya kalimat narasi |
| `unit/text/test_trace_vocabulary.py::TestEveryToolNarratesNaturally::test_no_multi_word_label_survives_as_its_own_sentence` | Sebuah label multi-kata bertahan sebagai kalimatnya sendiri |
| `unit/transport/test_progress_bubble_has_no_raw_seconds.py::TestTwoToolsNeverReadAsOneRow::test_no_multi_word_tool_falls_back_to_its_own_noun_phrase` | Nama tool multi-kata jatuh kembali ke frasa nomina miliknya sendiri |

Tidak satu pun dari dua belas ini disembunyikan atau di-skip. Semuanya adalah gate test yang
menangkap drift nyata, dan drift-nya belum diperbaiki. Pembaca harus memperlakukan "suite-nya hijau"
sebagai tidak benar untuk commit ini.

### Yang tidak diukur suite

Tidak ada line coverage yang dikonfigurasi di mana pun: tidak ada `[tool.coverage]` di
`pyproject.toml`, tidak ada `.coveragerc`. Persentase coverage apa pun yang dikutip untuk proyek ini
akan dikarang.

---

## 4. Defect terbuka

Dibaca dari backlog produk sendiri (`docs/backlog.md`) dan diperiksa ulang secara independen
terhadap kode di `173fff3`.

| ID | Defect | Dampak | Severity |
|---|---|---|---|
| C-1 | **Meter kredit ditagihkan ke tenant `""`** | `AgentLoop` dibangun tanpa `tenant=` di `transport/telegram/control_wiring.py`, sehingga `self.tenant` tetap kosong dan setiap tenant menarik dari satu pool plafon Free yang sama. Tidak terlihat pada deployment single-tenant; salah pada deployment publik | major |
| C-2 | **Tiga kuota yang ditampilkan tidak pernah dimeter** | Giliran chat, aksi guard, dan cap media per-tool muncul di Mini App dan tidak diperiksa di mana pun. Lihat [Paket](05-paket-dan-billing.md) | major |
| C-3 | **Balasan bot tidak punya idempotensi keluar** | `TelegramReplySurface.finalize` mengirim langsung tanpa key dan tanpa store. Finalize yang diulang setelah timeout Telegram mengirim dua kali. Penekanan duplikat hanya mencakup sisi masuk | major |
| C-4 | **Ops console tidak bisa melanjutkan approval bot** | Bot menulis jeda ke `turn_checkpoints`; console membaca tabel `approvals`. `/api/approve` melempar `KeyError` untuk checkpoint bot mana pun | major |
| B-012 | Index HNSW ada dan sehat, tapi planner tidak memilihnya selama korpus kecil | Pencarian semantik bekerja; ia tidak mendapat percepatan index sampai korpus melewati titik persilangan yang belum diukur | minor |
| B-010 | Penghitung pemakaian kompaksi tidak memasukkan blok memori yang disuntikkan di seam giliran | Kompaksi bisa terpicu agak terlambat. Belum ada gejala yang terlihat pengguna | minor |
| B-011 | Kompaksi tidak menulis klaim memori. Memang disengaja, karena ringkasan bukan kutipan verbatim | Fakta bertahan sebagai catatan dan satu episode, bukan sebagai klaim durable | minor |
| B-008 | `cmd_serve` tidak menutup runtime saat exception antara build dan serve | Koneksi PostgreSQL ditinggal ke OS saat proses mati. Prosesnya tetap berhenti | minor |
| B-007 | Satu query koreksi pembayaran memakai nama kolom tanpa kualifikasi | Inkonsistensi gaya yang akan rusak bila `JOIN` ditambahkan | minor |
| B-006 | `deploy/pg/README.md` masih mendokumentasikan ketidakcocokan nama role yang tidak lagi dihasilkan generator | Drift dokumentasi saja | minor |
| B-002 | Beberapa docstring backend menunjuk path test datar yang lama | Kebingungan developer saja | minor |
| B-001 | Satu komentar basi menyebut tool yang sudah dihapus | Komentar source saja | minor |

### Yang sudah ditutup, dan mengapa tetap didaftarkan

Dua defect yang dulu terbuka sekarang sudah diperbaiki, dan dokumen lama masih menggambarkannya
sebagai terbuka. Jika Anda membaca bahwa row-level security belum ada, Anda membaca halaman basi.

| ID | Dulu | Sekarang |
|---|---|---|
| B-003 | Tabel korpus RAG tidak berpagar | Lima tabel RAG berpagar saat boot oleh `storage/rag_rls.py::ensure_rag_rls` |
| B-009 | 18 tabel tenant tidak berpagar | **16 tabel tenant berpagar** di `deploy/pg/rls.sql`, dipasang otomatis saat boot oleh `storage/tenant_rls.py::ensure_tenant_rls` dan diikat per statement oleh `storage/pg_backend.py::sync_scope_tenant`. `CIRREL_RLS_AUTO=0` satu-satunya cara melewatinya |

`deploy/DEPLOY.md` dan `deploy/pg/README.md` milik produk masih membawa peringatan lama yang
menyuruh operator tidak menjalankan `rls.sql`. Peringatan itu basi dan bertentangan dengan jalur boot
yang dikirim.

---

## 5. Perilaku yang dilarang kode

### Berpura-pura tulisan berhasil

Urutan kerjanya: selesaikan target, baca keadaan sekarang, tulis, lalu **baca ulang untuk
memverifikasi**. Klaim bahwa tulisan berhasil tanpa baca ulang tidak diizinkan.

### Melaporkan "tidak ada masalah"

Aturannya adalah "tidak ada temuan dalam lingkup ini", plus apa yang diperiksa dan apa yang tidak.
Laporan yang mengatakan "semuanya baik-baik saja" tanpa menyebut cakupannya adalah defect.

### Mengarang durasi

Tidak ada tool di sistem ini yang mengukur durasi. Taksiran apa pun akan dikarang, jadi model
menyatakan apa yang sedang dikerjakannya sekarang alih-alih menebak kapan selesai.

### Menaksir angka yang tidak diukurnya

Bila sebuah nilai tidak bisa dibaca dari tool, berkas, atau query, jawabannya adalah bahwa nilai itu
tidak bisa ditentukan. Angka yang terlihat masuk akal lebih buruk daripada pengakuan, karena ia
terlihat bisa ditindaklanjuti.

---

## 6. Batas keamanan yang tetap menyala di full control

`/controlmode full_control` menghapus kartu approval untuk **tulisan pihak ketiga yang bisa
dibalik**. Ia tidak menghapus lantainya.

| Kategori | Perilaku di `full_control` |
|---|---|
| Aksi kredensial | Tetap butuh approval |
| Pembayaran | Tetap butuh approval |
| Pembuatan managed bot | Tetap butuh approval |
| Metode deployment-global | **Ditolak** untuk setiap client yang dilayani, terlepas dari paket, karena ia mengubah seluruh token bot |
| Tool read-only | Selalu auto, di kedua mode |
| Eksekusi shell dan berkas | **Auto, tanpa kartu.** `execution_run_bash`, `execution_write_file`, dan `execution_pty` absen dari set write, cross-chat, dan elevated di `guardrails/control_gate.py`, sehingga terklasifikasi auto di kedua mode. Ini celah yang diketahui, bukan pilihan desain |

Setiap aksi yang berjalan tanpa kartu ditulis ke `full_control_log`, jadi "tanpa kartu" berarti
"tanpa interupsi" dan tetap meninggalkan catatan.

---

## 7. Yang dihapus, dan tidak akan kembali

| Yang dihapus | Kapan / mengapa |
|---|---|
| Penyimpanan sesi Telethon per-client | Keputusan owner. Tidak ada tool yang menerima session string; tidak ada sesi yang disimpan |
| Mode `uncensored` | Dilipat ke kontrak persona default. Attempt-first adalah sikap default, bukan mode |
| Selektor kedalaman `quick` / `deep` | Ditarik. Setiap giliran menjalankan direktif yang sama |
| Trial 3 hari | Diganti free pass 24 jam, sekali per tenant |
| Selektor `CIRREL_BACKEND` | Pensiun. PostgreSQL satu-satunya backend; boot yang menyebut backend lain ditolak |
| Launcher `.bat` Windows | Dihapus 2026-11-22. Deployment ada di VPS, bukan lokal |
| Qdrant sebagai rencana layanan vektor | Dinilai over-engineering untuk VPS 1 GB. PostgreSQL dengan pgvector cukup untuk kebutuhan terukur |

Dokumen, tulisan blog, atau pesan chat yang menggambarkan salah satu dari ini sebagai keadaan
sekarang adalah basi.

---

## 8. Kenyataan operasional

| Properti | Nilai |
|---|---|
| Deployment | Dua service systemd di satu VPS di belakang Caddy |
| Redundansi | Tidak ada. Satu host, satu database, tanpa replika |
| Backup | Dump PostgreSQL; root rantai audit dikirim ke luar database |
| Downtime saat deploy | Ya. Service bot restart; long poll menyambung ulang |
| Monitoring | Ops console di `127.0.0.1:8787`, tidak terjangkau dari luar |
| Alerting | Tidak ada yang otomatis. Dead-man switch mencatat; ia tidak memanggil siapa pun |

Ini deployment beta dengan satu operator. Ia tidak dijual dengan jaminan ketersediaan.

---

## 9. Di luar cakupan halaman ini

- **Runbook deployment**: repo produk, `deploy/DEPLOY.md`
- **Rencana arsitektur internal**: repo produk, `docs/plans/`
- **Backlog dan keadaan sprint**: repo produk, `docs/backlog.md` (diringkas di atas, tidak dicerminkan)
- **Source code**: repo ini tidak punya. Mengubah perilaku berarti mengubah repo produk

---

Lanjut: [Arsitektur](07-arsitektur.md).
