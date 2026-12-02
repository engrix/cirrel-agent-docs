# Fitur

Tiap baris punya status, karena "kami mendukung itu" dan "itu jalan hari ini" adalah dua pernyataan
berbeda.

| Status | Artinya |
|---|---|
| **live** | Tersambung ujung ke ujung, bisa dijangkau pengguna, diuji oleh test |
| **live, gated** | Jalan, tapi hanya di paket yang memuatnya, atau hanya untuk owner/admin |
| **built, dormant** | Kodenya lengkap dan teruji, tapi prasyarat eksternalnya belum ada |
| **partial** | Jalan dengan keterbatasan terdokumentasi yang tidak akan hilang dalam waktu dekat |
| **absent** | Belum dibangun. Dicantumkan supaya tidak ada yang perlu menebak |

---

## 1. Percakapan

| Fitur | Status | Catatan |
|---|---|---|
| Chat multi-giliran dengan riwayat | **live** | 32 giliran per chat (`DEFAULT_HISTORY_CAP`) plus jurnal aksi 40 entri yang disuntikkan ulang tiap giliran |
| Draft streaming langsung dengan tombol Stop | **live** | Edit draft dibatasi 1,5 detik dan ≥24 karakter tambahan, jadi pembaca melihat progres, bukan kedipan. Stop mengirim pesan stopped eksplisit |
| Compaction konteks otomatis | **live** | Menyala di 0,7 jendela paket, atau saat jendela giliran mencapai 0,5 cap riwayat — bukan "tiap N putaran" |
| Jendela konteks per paket | **live** | Free 200k token, Guard/Pro/Bundle 750k (`config/tier_config.py`). Nilainya bisa ditimpa per tier lewat DB |
| Rendering pesan kaya | **live** | Markdown → Telegram Rich Message: tabel, perataan, task list, emoji callout, spoiler, footnote, LaTeX, blok kode berlabel. Diukur langsung ke @cirrelbot dalam 4 putaran probe / 119 panggilan |
| UI sembilan bahasa | **live** | en, id, zh, ja, ko, es, de, fr, other. Model bekerja dalam bahasa Inggris dan mengikuti bahasa lo |
| Pemahaman foto / voice / PDF | **live** | Cap 6 MB foto, 12 MB audio, 20 MB PDF; file melebihi batas ditolak, bukan dipotong |
| Penanganan album | **live** | Sampai 10 foto, debounce 1,2 detik supaya satu album menghasilkan satu jawaban |
| Mode inline | **live** | Jawabannya muncul di tempat pengguna menempelkannya, tidak pernah di chat yang bertanya |

---

## 2. Memori

| Fitur | Status | Catatan |
|---|---|---|
| Klaim memori durable | **live** | `memory_write_claim` mewajibkan **kutipan verbatim** dari sumbernya. Klaim tanpa kutipan ditolak secara mekanis |
| Lineage klaim | **live** | `memory_explain` menunjukkan dari mana fakta yang diingat berasal: kutipan, bukti, first-seen, dan apa yang menggantikannya |
| Supersession klaim | **live** | Fakta yang berubah menggantikan klaim lama di tempatnya alih-alih menambah kontradiksi. Jejak bertanggalnya tetap disimpan |
| Perawatan memori otomatis | **live** | Klaim kedaluwarsa **ditandai**, tidak dihapus; kembaran digabung alih-alih menumpuk; banknya dibangun ulang; orphan disapu. Hanya jalan kalau memang ada perubahan |
| Riwayat per chat | **live** | Disimpan di `data/tenants/<tenant>/memory.json`, satu folder per klien |
| Hapus memori gue | **live** | Tersedia dari Mini App (`/api/webapp/memory/purge`), teraudit |
| Memori semantik per profil (Qdrant) | **absent** | Ditunda. PostgreSQL + pgvector sudah menutup kebutuhan terukur; layanan vektor terpisah dinilai over-engineering untuk VPS 1 GB |

---

## 3. Tool dan automation

| Fitur | Status | Catatan |
|---|---|---|
| 100 aksi yang bisa dipanggil | **live** | 96 tool registry + 4 tawaran route-only. Lihat [Kemampuan](04-kemampuan.md) |
| Laci tool (8 domain, 30 kategori) | **live** | Model melihat 11 tool core selalu; sisanya terbuka sesuai kebutuhan, maksimal 5 per laci. Mengurangi bias pemilihan dari 74 skema yang bersaing jadi menu pendek |
| Pengingat | **live** | `reminder_schedule`, `reminder_list`, `reminder_cancel`. Dikirim worker yang menyusuri tiap tenant yang terbuka, jadi pengingat satu klien menyala di scope klien itu |
| Morning brief | **live, default mati** | Composer deterministik, bukan panggilan model. Hanya terkirim kalau lo nyalakan. Prompt kosong = dilewati dengan satu baris log. Timezone yang tidak ada jatuh ke `Asia/Jakarta` dan mengatakan itu |
| Handoff proaktif | **live, default mati** | Kerja latar menulis tawaran; tawaran itu muncul di giliran berikutnya sebagai sesuatu yang bisa lo kirim, batalkan, atau abaikan. Mengabaikan adalah hasil yang sah, bukan pekerjaan tertunda |
| Aturan broadcast | **live, gated** | Guard ke atas. Clamp agregat 20 kirim/detik, deadline baris tertahan, bermeter harian |
| Aturan automation (trigger → aksi) | **live, gated** | Guard ke atas. Backend v1 hanya mendukung trigger jadwal harian/mingguan — trigger per pesan tampil nonaktif dengan catatan |
| Dump job (ekspor riwayat) | **live, gated** | Guard ke atas. Job bertahap dengan escrow Stars dan refund |
| Skill (playbook sesuai permintaan) | **live** | 13 skill terkirim, dimuat dengan `skill_load`. Itu **data**, bukan hukum prompt — loader-nya ada supaya model bisa membaca prosedur sebelum mengaku tidak tahu |
| Eksekusi perintah di sandbox | **live, opsional** | Berbasis E2B, sandbox sekali pakai per panggilan, atau workspace persisten dengan TTL 30 menit. Butuh `E2B_API_KEYS`; tanpa itu fiturnya tidak tersedia, bukan menurun diam-diam |

---

## 4. Operasi Telegram

| Fitur | Status | Catatan |
|---|---|---|
| Kirim / edit / hapus / pin / react | **live** | Termasuk rich text, effect, pesan ephemeral, media group, venue, lokasi, kontak, dadu, dokumen, poll |
| Forward / copy / hapus massal | **live** | Varian tunggal dan batch |
| Baca info chat dan anggota | **live** | Info chat, administrator, jumlah anggota, detail anggota, foto profil, gift, boost |
| Moderasi grup | **live, gated** | Guard ke atas: ban, unban, mute, unmute, warn, hapus, toggle captcha. Status captcha dipersist, dan event moderasi dicatat |
| Manajemen identitas bot | **live, owner-only** | `telegram_set_bot_commands`, `set_bot_name`, `set_bot_description` bersifat deployment-global — mereka mengubah bot semua klien yang dilayani, jadi ditolak untuk siapa pun selain pemilik deployment |
| Managed bot (membuat bot milik klien) | **live, gated** | Guard ke atas. Hanya metadata non-rahasia: bot id, username, timestamp. Tidak pernah tokennya |
| Pembayaran (invoice Stars) | **live** | Invoice dicetak server-side, harga SKU dikunci di server, nominal divalidasi saat `successful_payment`. Payload palsu atau nominal salah ditolak, bukan dihormati |
| Widget Bot API | **live** | Rich widget, shared widget, edit data widget |
| Business connection / Secretary Mode | **built, dormant** | Lihat bagian di bawah |
| Session Telethon akun pengguna | **dihapus** | Dihapus atas keputusan pemilik. Tidak ada tool yang menerima session string, tidak ada session yang disimpan di DB |

### Secretary Mode

Kode untuk menjawab **sebagai akun lo sendiri** di lane Chat Automation Telegram sudah ada dan teruji:
resolusi surface, status business connection, penanganan pesan business, jalur balasan lewat
`business_connection_id`.

**Chat Automation belum dibuka untuk @cirrelbot.** Itu rollout di sisi Telegram, bukan saklar yang bisa
dinyalakan produknya. Jadi:

- Halaman Mini App-nya menjelaskan tiga ketukan dengan video panduan dari Telegram sendiri, dan menawarkan
  satu aksi yang ada hari ini: membuka @cirrelbot di Telegram.
- Tidak ada spinner, tidak ada waitlist, tidak ada status "terhubung".
- Status internalnya **dormant**, dan teks UI-nya mengatakan itu.

Saat Telegram membuka lane-nya, jalur kodenya sudah ada di tempatnya.

---

## 5. Web dan dokumen

| Fitur | Status | Catatan |
|---|---|---|
| Web search | **live** | Berlapis: Tavily → Firecrawl → DuckDuckGo HTML → HTTP langsung. Lapis terakhir tidak butuh key |
| Ambil satu URL persis | **live** | — |
| Map situs (enumerasi URL) | **live** | Murah: mendaftar URL tanpa mengambil isinya |
| Crawl situs | **live** | Berbasis job; dimaksudkan jalan setelah map memberi tahu halaman mana yang penting |
| Pencarian dokumen di korpus lo sendiri | **live** | Hibrida: `tsvector` + GIN PostgreSQL untuk leksikal, `vector(1024)` + HNSW untuk semantik, digabung dengan reciprocal rank fusion. Satu dokumen menyumbang maksimal satu kutipan, jadi file panjang tidak bisa membanjiri hasil |
| Empat status retrieval | **live** | `FAILED` (mesinnya rusak) / `KB_MISS` (tidak ada yang cocok) / `HIT_WEAK` (hanya leksikal) / `HIT` (di-rerank dengan sitasi). `FAILED` bukan `KB_MISS`, dan keduanya tidak menjadi jawaban karangan |
| Ingest / lupakan dokumen | **live** | Perubahannya masuk audit. Hasil web **tidak pernah** di-ingest ke korpus |
| Embedding/rerank netral provider | **live** | Knob-nya `CIRREL_EMBED_MODEL` / `CIRREL_RERANK_MODEL` / `CIRREL_EMBED_DIM`. Ganti provider adalah perubahan env, bukan perubahan kode |

---

## 6. Generasi media

| Fitur | Status | Catatan |
|---|---|---|
| Membuat gambar | **live, bermeter** | Free 2 / Guard 5 / Pro 25 / Bundle 25 per hari |
| Text to speech (voice note) | **live, bermeter** | Free 10 / Guard 20 / Pro 100 / Bundle 100 per hari |
| Membaca ulang foto sebelumnya | **live** | `media_recall` adalah tool core, selalu tersedia |

Ini satu-satunya dua tool media bermeter, dan cap-nya ditegakkan per paket. Generasi tidak tanpa batas di
paket mana pun.

---

## 7. Permukaan kontrol

### Mini App Telegram

Aplikasi web yang disajikan di `/miniapp`, dibuka dari menu button bot. Ini **permukaan kontrol**, bukan
produk kedua.

| Area | Yang bisa lo lakukan |
|---|---|
| Paket | Lihat paket lo, beli dengan Stars, top up kredit, klaim free pass 24 jam |
| Pemakaian | Kredit terpakai/batas dengan waktu reset, pemakaian per tool |
| Setelan | Timezone, nama tampilan, bahasa, persona, preferensi respons |
| Persona | Edit blok persona yang disisipkan di bawah blok identitas |
| Memori | Lihat jumlah klaim, hapus memori lo |
| Mode kontrol | Ganti `approval` / `full_control` — perubahannya sampai ke bot, bukan cuma di UI |
| Workflow | Aturan broadcast, aturan automation, dump job — satu halaman, tiga tab |
| Proaktif | Nyalakan/matikan tawaran dan atur jam tenang. **Default mati** |
| Update | Catatan rilis, pelacakan sudah/belum dibaca |
| Koneksi | Daftar koneksi dengan hasil revoke |

Pembayaran setelah checkout ter-update tanpa reload; selagi diproses, layarnya bilang "Confirming your
payment…". Daftar paket yang gagal dimuat menonaktifkan tombol beli alih-alih menebak harga.

### Konsol ops

`127.0.0.1:8787`, tujuh tab: overview, approvals, actions, audit, profiles, logs, billing. Terikat ke
localhost dan Caddy tidak mengekspos satu pun, jadi konsolnya tidak pernah terjangkau dari internet.

Dia menampilkan jumlah klaim memori per akun.

---

## 8. Keamanan dan integritas

| Properti | Status | Cara ditegakkannya |
|---|---|---|
| Gate persetujuan untuk aksi tak bisa dibatalkan | **live** | `guardrails/control_gate.py` mengklasifikasikan tool call-nya sendiri, bukan prosa |
| Resume panggilan persis | **live** | Panggilan yang ditahan dipersist sebelum kartu dikirim dan dieksekusi apa adanya saat disetujui |
| Keputusan sekali pakai | **live** | `CheckpointStore.decide()` hanya bertindak pada PENDING |
| Audit append-only dengan hash chain | **live** | Trigger DB menolak UPDATE/DELETE; tiap baris menyimpan `prev_hash`; akarnya ditulis di luar DB; append memakai advisory lock per transaksi supaya dua proses tidak bisa memecah rantainya |
| Tidak ada kirim ganda | **live** | Idempotency key di level **aksi**, bukan `update_id` koneksi. `execute()` menolak kirim kedua untuk key yang sama; outbox mengklaim `due → sending` dalam satu transaksi |
| Tidak mengirim sebagai identitas yang salah | **live** | `ProfileContext` ditempelkan oleh transport; tidak ada tool yang menerima `profile_id` sebagai argumen |
| Rate limit | **live** | 20 giliran/menit/tenant dan 240 panggilan model/60 detik/tenant. Lonjakan satu tenant tidak bisa membuat tenant lain kelaparan |
| Guard URL keluar (SSRF) | **live** | Fail-closed untuk URL keluar |
| Redaksi secret | **live** | Secret diredaksi sebelum mencapai log atau laporan |
| Row-level security di korpus RAG | **live** | Lima tabel korpus ENABLE + FORCE RLS dengan tenant GUC; GUC yang tidak diset membaca nol baris (fail-closed) |
| Row-level security di 18 tabel tenant lainnya | **partial** | Policy-nya sudah digenerate dan siap, tapi menerapkannya hari ini akan menyebabkan outage karena tenant GUC belum diikat per transaksi. Tercatat sebagai item terbuka B-009 di backlog produk |

Baris terakhir itu keadaan deployment-nya, bukan janji untuk nanti.

---

Lanjut: [Kemampuan](04-kemampuan.md) — inventaris tool-nya.
