# Fitur

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `backend/src/cirrel/tools/_registry.py`, `tools/groups.py`, `config/limits.py`,
> `billing/entitlements.py`, `conversation/`, `automation/`, `guard/`, `dump/`,
> `ops/webapp_*.py`, `frontend/src/nests/`, `docs/backlog.md`

Tiap baris punya **status**. Baca kolom status sebelum nama fiturnya — itu bagian yang jujur.

| Status | Artinya |
|---|---|
| **live** | Tersambung end to end, terjangkau user, diuji |
| **live, gated** | Jalan, tapi hanya di paket yang memuatnya, atau hanya untuk pemilik/admin |
| **built, dormant** | Kodenya lengkap dan teruji, tapi prasyarat eksternalnya belum ada — tidak ada yang berpura-pura sebaliknya |
| **partial** | Jalan dengan keterbatasan terdokumentasi yang tidak akan hilang dalam waktu dekat |
| **absent** | Tidak dibangun. Dicantumkan supaya tidak ada yang perlu menebak |

---

## 1. Percakapan

| Fitur | Status | Catatan |
|---|---|---|
| Chat multi-giliran dengan riwayat | **live** | 32 giliran per chat (`DEFAULT_HISTORY_CAP`) plus jurnal aksi 40 entri yang disuntik ulang tiap giliran |
| Draft streaming live dengan tombol Stop | **live** | Edit draft dibatasi 1,5 detik dan minimal 24 karakter tambahan, jadi pembaca melihat progres bukan kedipan. Stop mengirim pesan stopped eksplisit |
| Pemampatan konteks otomatis | **live** | Jalan di 0,7 dari jendela tier, atau saat jendela giliran mencapai 0,5 dari cap riwayat — tidak pernah "tiap N ronde" |
| Jendela konteks per paket | **live** | Free 200k token, Guard/Pro/Bundle 750k (`config/tier_config.py`). Nilainya bisa ditimpa per tier dari DB |
| Rendering rich message | **live** | Markdown → Telegram Rich Message: tabel, perataan, task list, callout emoji, spoiler, footnote, LaTeX, code block berlabel. Diukur langsung terhadap @cirrelbot dalam 4 ronde probe / 119 panggilan |
| UI sembilan bahasa | **live** | en, id, zh, ja, ko, es, de, fr, other. Model bekerja dalam Inggris, meniru bahasa lo |
| Pemahaman foto / voice / PDF | **live** | Cap 6 MB foto, 12 MB audio, 20 MB PDF; file di atas batas ditolak, bukan dipotong |
| Penanganan album | **live** | Sampai 10 foto, debounce 1,2 detik supaya satu album menghasilkan satu jawaban |
| Mode inline | **live** | Jawaban muncul di tempat user menempelkannya, tidak pernah di chat yang bertanya |

---

## 2. Memori

| Fitur | Status | Catatan |
|---|---|---|
| Klaim memori durable | **live** | `memory_write_claim` mewajibkan **kutipan verbatim** dari sumbernya. Klaim tanpa kutipan ditolak secara mekanis |
| Lineage klaim | **live** | `memory_explain` menunjukkan dari mana fakta yang diingat berasal: kutipan, bukti, kapan pertama terlihat, dan apa yang menggantikannya |
| Supersesi klaim | **live** | Fakta yang berubah menggantikan klaim lama di tempatnya, bukan menambah kontradiksi. Jejak bertanggal tetap disimpan |
| Perawatan memori otomatis | **live** | Klaim kedaluwarsa **ditandai**, tidak dihapus; klaim kembar digabung alih-alih menumpuk; bank dibangun ulang; data yatim disapu. Hanya jalan kalau memang ada perubahan |
| Riwayat per chat | **live** | Disimpan di `data/tenants/<tenant>/memory.json`, satu folder per client |
| Hapus memori gue | **live** | Tersedia dari Mini App (`/api/webapp/memory/purge`), masuk audit |
| Memori semantik per profil (Qdrant) | **absent** | Sengaja ditunda. PostgreSQL + pgvector cukup untuk kebutuhan terukur; service vektor terpisah dinilai over-engineering untuk VPS 1 GB |

---

## 3. Tool dan otomasi

| Fitur | Status | Catatan |
|---|---|---|
| 100 aksi yang bisa dipanggil | **live** | 96 tool registry + 4 penawaran route-only. Lihat [Kemampuan](04-kemampuan.md) |
| Laci tool (8 domain, 30 kategori) | **live** | Model selalu melihat 11 tool core; sisanya dibuka sesuai kebutuhan, maksimal 5 per laci. Mengurangi bias pemilihan dari 74 schema yang berebut perhatian jadi menu pendek |
| Pengingat | **live** | `reminder_schedule`, `reminder_list`, `reminder_cancel`. Dikirim worker yang menyusuri setiap tenant terbuka, jadi pengingat satu client menyala di scope client itu |
| Morning brief | **live, default mati** | Composer deterministik, bukan panggilan model. Hanya terkirim kalau lo nyalakan eksplisit. Prompt kosong = skip dengan satu baris log. Timezone tidak ada jatuh ke `Asia/Jakarta` dan **dibilang** |
| Proactive handoff | **live, default mati** | Pekerjaan latar menulis tawaran; tawaran itu muncul di giliran berikutnya sebagai sesuatu yang bisa lo kirim, batalkan, atau diamkan. Mendiamkan adalah hasil yang sah, bukan pekerjaan tertunda |
| Aturan broadcast | **live, gated** | Guard ke atas. Clamp agregat 20 kirim/detik, deadline baris tertahan, bermeter harian |
| Aturan otomasi (trigger → aksi) | **live, gated** | Guard ke atas. Backend v1 hanya mendukung trigger jadwal harian/mingguan — trigger per-pesan tampil nonaktif dengan catatan, bukan berpura-pura |
| Dump job (ekspor riwayat) | **live, gated** | Guard ke atas. Job berhalaman dengan escrow Stars dan refund |
| Skill (playbook sesuai permintaan) | **live** | 13 skill terkirim, dibuka dengan `skill_load`. Isinya **data**, bukan hukum prompt — loader-nya ada supaya model bisa membaca prosedur sebelum mengaku tidak tahu |
| Eksekusi command di sandbox | **live, opsional** | Berbasis E2B, sandbox sekali pakai per call, atau workspace persisten dengan TTL 30 menit. Butuh `E2B_API_KEYS`; tanpa itu fiturnya degradasi dengan jujur |

---

## 4. Operasi Telegram

| Fitur | Status | Catatan |
|---|---|---|
| Kirim / edit / hapus / pin / react | **live** | Termasuk rich text, effect, pesan ephemeral, media group, venue, lokasi, kontak, dadu, dokumen, poll |
| Forward / copy / hapus massal | **live** | Varian tunggal dan batch |
| Baca info chat dan anggota | **live** | Info chat, administrator, jumlah anggota, detail anggota, foto profil, gift, boost |
| Moderasi grup | **live, gated** | Guard ke atas: ban, unban, mute, unmute, warn, delete, toggle captcha. State captcha dipersist, dan event moderasi dicatat |
| Manajemen identitas bot | **live, khusus pemilik** | `telegram_set_bot_commands`, `set_bot_name`, `set_bot_description` bersifat deployment-global — mereka mengubah bot semua client yang dilayani, jadi ditolak untuk siapa pun selain pemilik deployment |
| Managed bot (membuat bot milik client) | **live, gated** | Guard ke atas. Metadata non-rahasia saja: bot id, username, timestamp. Token tidak pernah |
| Pembayaran (invoice Stars, tanpa refund di chat) | **live** | Invoice dibuat server-side, harga SKU dikunci di server, nominal divalidasi saat `successful_payment`. Payload palsu atau nominal salah ditolak, bukan dihormati |
| Widget Bot API | **live** | Rich widget, shared widget, edit data widget |
| Business connection / Secretary Mode | **built, dormant** | Lihat bagian khusus di bawah — yang ini butuh jawaban terus terang |
| Session Telethon akun user | **dihapus** | Dihapus atas keputusan pemilik. Tidak ada tool yang menerima session string, tidak ada session yang disimpan di DB. Tidak akan kembali dalam bentuk itu |

### Secretary Mode — status yang jujur

Kode untuk menjawab **sebagai akun lo sendiri** di lane Chat Automation Telegram sudah ada dan teruji:
resolusi surface, state business connection, penanganan business message, jalur balasan lewat
`business_connection_id`.

Tapi **Chat Automation belum dibuka untuk @cirrelbot** — itu rollout dari sisi Telegram, bukan sesuatu
yang bisa dinyalakan produk. Jadi:

- Halaman Mini App menjelaskan tiga tap-nya dengan video walkthrough resmi Telegram dan menawarkan satu
  aksi yang memang ada hari ini: membuka @cirrelbot di Telegram.
- Tidak ada spinner, tidak ada waitlist, tidak ada status "terhubung" palsu.
- Status internalnya **dormant**, dan produknya bilang begitu di teks UI-nya.

Saat Telegram membuka lane-nya, jalur kodenya sudah ada. Sampai saat itu, mengklaim fitur ini jalan
adalah bohong, jadi dicantumkan di sini sebagai dormant.

---

## 5. Web dan dokumen

| Fitur | Status | Catatan |
|---|---|---|
| Pencarian web | **live** | Berlapis: Tavily → Firecrawl → DuckDuckGo HTML → HTTP langsung. Tanpa key pun jalur terakhir tetap ada |
| Ambil satu URL persis | **live** | |
| Peta situs (enumerasi URL) | **live** | Murah: mendaftar URL tanpa mengambil isinya |
| Crawl situs | **live** | Berbasis job; dimaksudkan setelah peta memberi tahu halaman mana yang penting |
| Pencarian dokumen di korpus lo sendiri | **live** | Hibrida: PostgreSQL `tsvector` + GIN untuk leksikal, `vector(1024)` + HNSW untuk semantik, digabung dengan reciprocal rank fusion. Satu dokumen menyumbang paling banyak satu kutipan, jadi file panjang tidak bisa membanjiri hasil |
| Empat state retrieval yang jujur | **live** | `FAILED` (mesin bukti rusak) / `KB_MISS` (tidak cocok) / `HIT_WEAK` (hanya leksikal) / `HIT` (rerank dengan sitasi). `FAILED` bukan `KB_MISS`, dan keduanya tidak boleh jadi karangan |
| Ingest / lupakan dokumen | **live** | Perubahannya masuk audit. Hasil web **tidak pernah** di-ingest ke korpus |
| Embedding/rerank netral-provider | **live** | Knob-nya `CIRREL_EMBED_MODEL` / `CIRREL_RERANK_MODEL` / `CIRREL_EMBED_DIM`. Ganti provider = ganti env, bukan ganti kode |

---

## 6. Pembuatan media

| Fitur | Status | Catatan |
|---|---|---|
| Membuat gambar | **live, bermeter** | Free 2 / Guard 5 / Pro 25 / Bundle 25 per hari |
| Text to speech (voice note) | **live, bermeter** | Free 10 / Guard 20 / Pro 100 / Bundle 100 per hari |
| Membaca ulang foto lama | **live** | `media_recall` adalah tool core, selalu tersedia |

Ini satu-satunya dua tool media bermeter, dan cap-nya ditegakkan per paket. Tidak ada klaim "generasi
tanpa batas" di mana pun.

---

## 7. Permukaan kontrol

### Telegram Mini App

Web app sungguhan yang disajikan di `/miniapp`, dibuka dari menu button bot. Ini **permukaan kontrol**,
bukan produk kedua.

| Area | Yang bisa lo lakukan |
|---|---|
| Paket | Lihat paket lo, beli dengan Stars, top-up kredit, klaim free pass 24 jam |
| Pemakaian | Kredit terpakai/batas dengan waktu reset, pemakaian per tool |
| Setelan | Timezone, nama tampilan, bahasa, persona, preferensi respons |
| Persona | Edit blok persona yang disisipkan di bawah blok identitas |
| Memori | Lihat jumlah klaim, hapus memori lo |
| Mode kontrol | Ganti `approval` / `full_control` — perubahannya sampai ke bot, bukan cuma di UI |
| Workflow | Aturan broadcast, aturan otomasi, dump job — satu halaman, tiga tab |
| Proaktif | Nyalakan/matikan tawaran dan atur jam tenang. **Default mati** |
| Update | Catatan rilis, penanda sudah dibaca/belum |
| Koneksi | Daftar koneksi dengan hasil revoke yang jujur |

Pembayaran setelah checkout ter-update tanpa reload; selama diproses, layarnya bilang
"Confirming your payment…". Daftar paket yang gagal dimuat menonaktifkan tombol beli alih-alih menebak
harga.

### Ops console

`127.0.0.1:8787`, tujuh tab: overview, approvals, actions, audit, profiles, logs, billing. Dia terikat
ke localhost dan Caddy tidak mengekspos satu pun darinya — console tidak pernah terjangkau dari
internet.

Dia menampilkan jumlah klaim memori per akun, yang membuat "memori kosong" berhenti jadi tidak
terlihat.

---

## 8. Keamanan dan integritas

| Properti | Status | Cara ditegakkan |
|---|---|---|
| Gerbang persetujuan untuk aksi tak bisa dibatalkan | **live** | `guardrails/control_gate.py` mengklasifikasi tool call-nya sendiri, bukan prosa |
| Resume call yang persis | **live** | Call yang ditahan dipersist sebelum kartu dikirim dan dieksekusi apa adanya saat disetujui |
| Keputusan sekali pakai | **live** | `CheckpointStore.decide()` hanya bekerja pada status PENDING |
| Audit append-only dengan hash chain | **live** | Trigger DB menolak UPDATE/DELETE; tiap baris menyimpan `prev_hash`; root dikirim ke luar DB; append memakai advisory lock per transaksi sehingga dua proses tidak bisa mem-fork chain |
| Tidak ada kirim ganda | **live** | Kunci idempotency di level **aksi**, bukan `update_id` koneksi. `execute()` menolak kirim kedua untuk key yang sama; outbox mengklaim `due → sending` dalam satu transaksi |
| Tidak ada kirim sebagai identitas salah | **live** | `ProfileContext` ditempel oleh transport; tidak ada tool yang menerima `profile_id` sebagai argumen |
| Rate limit | **live** | 20 giliran/menit/tenant dan 240 panggilan model/60 detik/tenant. Ledakan dari satu tenant tidak bisa membuat tenant lain kelaparan |
| Guard URL keluar (SSRF) | **live** | Fail-closed untuk URL keluar |
| Redaksi secret | **live** | Secret diredaksi sebelum mencapai log atau laporan |
| Row-level security pada korpus RAG | **live** | Lima tabel korpus ENABLE + FORCE RLS dengan GUC tenant; GUC tidak diset membaca nol baris (fail-closed) |
| Row-level security pada 18 tabel tenant lainnya | **partial** | Policy-nya sudah digenerate dan siap, tapi menerapkannya hari ini akan menyebabkan outage karena GUC tenant belum diikat per transaksi. Tercatat sebagai item terbuka B-009 di backlog produk. Tidak diklaim selesai |

Baris terakhir itu jenis hal yang biasanya dihilangkan dokumentasi lain. Dia ada di sini karena seluruh
alasan repo ini ada adalah supaya lo bisa mempercayai sisanya.

---

Lanjut: [Kemampuan](04-kemampuan.md) — inventaris tool yang sebenarnya.
