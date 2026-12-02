# Arsitektur

Cara Cirrel dibangun, dan kenapa sebuah perilakunya jadi seperti itu.

---

## 1. Dua jalur, sengaja dibedakan

```
jalur bot       transport/telegram/bridge.py → agent/loop.py → agent/dispatch.py
jalur non-bot   runtime.py → pipeline/message.py → turn.py → actions.py → recovery.py
```

Keduanya berbagi `contracts/`, `policy/`, `guardrails/`, `audit/`, `storage/` dan `providers/`. Jalur bot
melayani Telegram; jalur non-bot melayani demo, CLI dan konsol ops.

Keduanya dipisahkan dengan sengaja. `pipeline/` tidak boleh mengimpor `agent/`, dan `agent/` tidak boleh
mengimpor `transport/`. Itu yang membuat core-nya bisa diuji tanpa koneksi Telegram, dan yang akan membuat
adapter Discord atau web jadi satu folder baru alih-alih satu penulisan ulang.

---

## 2. Arah dependensi ditegakkan oleh test

```
contracts, config, text, paths.py          ← daun, tidak mengimpor ke atas
        ↑
policy, guardrails, audit, storage, credentials, logs
        ↑
providers, render
        ↑
tools
        ↑
agent   ──✗──>  transport     (core TIDAK BOLEH mengimpor adapter)
        ↑
transport
```

`tests/unit/repo/test_import_boundaries.py` menolak `agent → transport` dan `tools → transport`. Kalau
sebuah platform baru menuntut perubahan di dalam `agent/`, berarti layering-nya bocor dan itu diperlakukan
sebagai defect, bukan sebagai refactor.

Gate kedua, `test_repo_structure_gates.py`, menegakkan ukuran modul: ≤700 baris bersih, 700–1000 peringatan,
1000–1300 butuh alasan tercatat, >1300 ditolak. Itu sebabnya codebase-nya punya banyak modul kecil alih-alih
beberapa modul besar — itu aturan, bukan preferensi.

---

## 3. Pipeline sembilan tahap

Setiap pesan di jalur non-bot melewati tahap-tahap ini. Jalur bot menjalankan gagasan yang sama lewat
`AgentLoop` plus action gate, dengan tahapnya diekspresikan sebagai langkah tool call.

| # | Tahap | Artefak | Siapa yang memutuskan |
|---|---|---|---|
| 1 | Terima | `message` (diduplikasi) | kode |
| 2 | Pahami | `intent` | model |
| 3 | **Pre-gate** | blocklist, rate limit, preset, cek kirim-ke-diri-sendiri | **kode** |
| 4 | Kumpulkan bukti | `evidence` | model + tool |
| 5 | Rencana | `plan` | model |
| 6 | **Action gate** | `auto` / `approval` / `deny` | **kode** |
| 7 | Bertindak | kartu persetujuan, rehearsal, atau niat outbox | kode |
| 8 | Verifikasi | `receipt` (`message_id`, `verified`) | kode |
| 9 | Lapor | state thread, komitmen terbuka, audit `run_complete` | kode |

Tahap 3 adalah pre-gate murah sebelum panggilan model mana pun: dia menghentikan noise yang jelas tanpa
membayar satu giliran model. Tahap 6 adalah gate sesungguhnya, dan dia **satu-satunya** tempat keputusan
`auto` / `approval` / `deny` lahir. Tidak ada jalur kode kedua yang juga bisa memutuskan mengirim sesuatu.

### Kenapa gate-nya kode, bukan prompt

Karena prompt bisa didebat. Prompt injection justru, tepatnya, adalah upaya mendebatnya.

Gate-nya mengklasifikasikan **tool call-nya sendiri** — fakta mesin — memakai enum yang sama dengan bagian
lain sistemnya (`ControlMode`, `Decision`, `ActionClass`). Dan opini model hanya bisa membuatnya lebih ketat:

```
final = worst(rule_based_decision, llm_suggested_decision)
```

Model yang sudah diyakinkan bahwa sebuah aksi aman tidak bisa menurunkan keputusan gate-nya. Dia hanya bisa
menaikkannya. Sifat itu bisa diuji sebagai tabel kebenaran tanpa memanggil model sama sekali, itu sebabnya
policy engine-nya punya test tabel kebenaran alih-alih test integrasi.

---

## 4. Enam surface

Sebelum tiap giliran, agent-nya diberi tahu **dia sedang di surface mana**. Ini ada karena build sebelumnya
memberi tahu klien "gue nggak bisa lihat chat lain" di Secretary Mode, padahal tool-nya nyatanya tersedia —
penolakan palsu yang disebabkan prompt-nya tidak tahu konteksnya sendiri.

Pemiliknya: `transport/telegram/surface.py`. Ditegakkan oleh
`prompt/invariants.py::validate_surface_directive()` plus test.

| Surface | Kapan | Balasan ditulis sebagai | Riwayat lain terjangkau |
|---|---|---|---|
| `owner_dm` | DM dengan `CIRREL_OWNER_ID` | bot | hanya kalau ada session akun pengguna |
| `client_dm` | DM dengan siapa pun selain itu | bot | hanya kalau ada session akun pengguna |
| `secretary` | Chat Automation / lane business | **akun yang terhubung** | ya, saat ada session |
| `group` | grup atau supergrup | bot | tidak |
| `channel` | channel tempat bot jadi admin | bot | tidak |
| `inline` | inline query | bot, hasilnya ditempel di tempat lain | tidak |

Prioritas resolusinya: `inline` > `secretary` > tipe chat > owner/client. Inline menang karena jawabannya
*tidak* ditulis ke chat yang bertanya. Secretary menang karena pengirimnya akun yang terhubung, bukan bot.

Blok `[SURFACE]` diletakkan **sebelum** skill dan pin bahasa di system prompt, jadi pin bahasanya tetap jadi
instruksi terakhir (recency). Surface adalah fakta, bukan aturan yang bisa dibatalkan pesan pengguna
berikutnya.

Tiga bug yang jejaknya kembali ke tidak adanya model ini: penolakan palsu, gelembung bersarang (pesan Chat
Automation dijawab dua kali — sekali sebagai bot, sekali sebagai akun yang terhubung), dan kebocoran lintas
surface (materi grup muncul di tempat yang seharusnya tidak).

---

## 5. Storage: PostgreSQL, satu backend

**PostgreSQL satu-satunya backend.** Tidak ada pemilihnya.

- `store_conn.require_postgres_environment()` **menolak boot** deployment yang environment-nya masih menyebut
  backend lain. Dia tidak menurunkan diam-diam.
- Tiap store membuka schema PostgreSQL-nya sendiri lewat `store_conn.open_store()`.
- Nama file `*.sqlite3` yang masih ada di kodenya adalah **kunci schema historis**, bukan file di disk.
  Mengganti namanya akan membuka schema baru yang kosong dan membuat data lama jadi yatim, jadi mereka
  dibiarkan.

| Domain | Tabel |
|---|---|
| Multi-tenant | `tenants`, `tenant_binds`, `entitlement_state`, `credit_ledger`, `credit_balance`, `usage_daily`, `guard_state`, `captcha_pending`, `moderation_log`, `tenant_prompt_overrides` |
| Pipeline | `profiles`, `actions`, `approvals`, `runs`, `rate_events` |
| Audit | rantai append-only dengan `prev_hash` per baris |
| Korpus RAG | `documents`, `document_chunks`, `ingest_jobs`, `rag_queries`, `document_chunks_fts` |
| Operasional kecil | `delivery_outbox`, `runtime_events`, `turn_checkpoints`, `webhook_queue`, `stars_payments`, `grant_outbox`, `webapp_replay` |
| Fitur | `dump_pool`, `dump_jobs`, `broadcast_rules`, `automation_rules`, `automation_runs`, `free_pass_claims`, `tenant_settings`, `full_control_log` |

Secret **tidak** ada di database. Mereka tinggal di `.env` / environment proses di VPS dan dirujuk lewat
namanya.

### Row-level security: baru sebagian

- **Korpus RAG sudah dipagari**: `storage/rag_rls.py::ensure_rag_rls` jalan di tiap boot, idempoten, ENABLE +
  FORCE RLS dengan policy `tenant_id = current_setting('cirrel.tenant_id', true)`. GUC yang tidak diset
  mengembalikan NULL, yang cocok dengan nol baris — fail closed.
- **18 tabel tenant lainnya belum dipagari di produksi.** `storage/pg_rls.py` dan `deploy/pg/rls.sql` sudah
  digenerate dan siap; yang kurang adalah mengikat GUC per transaksi di `tenant_conn`. Menerapkan policy-nya
  sebelum wiring itu akan menyebabkan outage.

Itu item terbuka **B-009** di backlog produk.

---

## 6. Rantai model

```
CIRREL_PROVIDER=fallback-chain
  step 1  codebuddy/hy4flash-free          reasoning_effort=high   64k output
  step 2  codebuddy/deepseek-v4.1-flash    reasoning_effort=low   128k output
```

Pemilik rantainya: `providers/chain_config.py`. Kedua langkah memakai base URL gateway yang **sama** dan
client key yang **sama**; router yang me-resolve prefix vendor-nya. Tidak ada endpoint vendor dan tidak ada
kredensial vendor di dalam Cirrel.

Failover hanya terjadi pada kegagalan **transien**: 408, 409, 425, 429, 5xx, timeout, connection reset.
400/401/403/404 tidak pernah memicu ganti model, karena request buruk atau kredensial buruk akan ditolak
sama oleh semua model — berganti hanya akan menyembunyikan penyebabnya.

Kenapa Hy4 Flash di depan: dia menjawab tool call dengan nama tool yang persis dan objek argumen yang
terbentuk rapi, diukur lewat gateway. DeepSeek V4.1 Flash lebih cepat tapi teramati, di bawah skema dua
tool, menggabungkan nama tool di 3 dari 4 probe. Dengan skema always-on Cirrel yang sebenarnya dia berperilaku
benar di 2 dari 2 probe, tapi risikonya nyata, jadi dia di posisi kedua. Sebagai fallback, panggilan cacat
berbiaya satu langkah yang ditolak; sebagai kepala dia akan membebani jalur yang paling sering dilewati.

Tanpa kredensial, sistemnya jatuh ke `LocalBrain` — deterministik, tanpa jaringan — dan mencatat fakta itu di
jejak audit. Tidak ada jalur diam-diam ke model lain.

Semua kapabilitas (gambar, edit gambar, TTS, ASR, OCR, embedding, rerank) lewat gateway yang sama dengan key
yang sama. Knob embedding dan rerank sengaja netral provider: hanya *nilainya* yang menyebut vendor, jadi
ganti provider adalah perubahan env.

---

## 7. Apa yang jalan di mana

```
                        internet
                           │
                     ┌─────▼─────┐
                     │   Caddy   │  TLS, hanya /miniapp, /miniapp.html,
                     └─────┬─────┘  /api/webapp/*, webhook + health opsional
              ┌────────────┴────────────┐
              │                         │
    ┌─────────▼─────────┐    ┌──────────▼──────────┐
    │ cirrel-ops.service│    │  cirrel-bot.service │
    │ HTTP 127.0.0.1:8787│    │  long-poll Telegram │
    │ Mini App + konsol │    │  agent loop         │
    └─────────┬─────────┘    └──────────┬──────────┘
              └────────────┬────────────┘
                    ┌──────▼──────┐
                    │ PostgreSQL  │  baris sama, dua proses
                    └─────────────┘
```

Dua service systemd di satu VPS:

| Unit | Perannya |
|---|---|
| `cirrel-bot.service` | Long-poll Telegram, agent loop, eksekusi tool |
| `cirrel-ops.service` | Server HTTP Mini App + konsol ops, terikat ke `127.0.0.1:8787` |

Caddy hanya mengekspos `/miniapp`, `/miniapp.html`, `/api/webapp/*`, dan opsional `/api/telegram/webhook`
dan `/api/health`. Path lain mengembalikan 404, jadi konsol ops tidak pernah terjangkau dari luar.

Mode pengiriman default-nya **long polling**, yang berarti tidak ada port masuk sama sekali. Mode webhook ada
dan **fail-closed**: `mode=webhook` tanpa `CIRREL_WEBHOOK_SECRET` tetap long-poll, dan route ingest-nya
menjawab 401 untuk setiap POST.

Kedua proses membaca dan menulis baris PostgreSQL yang **sama**, itu sebabnya paket yang dibeli di Mini App
langsung muncul di bot. Sebelum konsolidasi keduanya membaca database berbeda, dan itu bug yang kelihatan
pengguna.

---

## 8. Jejak audit

Properti yang dijaga: **tidak ada aksi tanpa jejak, dan tidak ada jejak yang bisa diedit.**

| Mekanisme | Efeknya |
|---|---|
| Tabel append-only | Trigger database menolak UPDATE dan DELETE |
| Hash chain | Tiap baris menyimpan `prev_hash`; mengedit baris mana pun memutus rantainya |
| Akar ditulis di luar DB | Menulis ulang seluruh tabel pun tetap bisa dideteksi |
| Advisory lock per transaksi | Dua proses tidak bisa memecah rantainya diam-diam |

Ringkasan yang dibaca pemiliknya setelah seminggu pergi diturunkan dari catatan yang tidak bisa ditulis ulang
oleh model yang bertindak.

---

## 9. Keputusan desain

| Keputusan | Alasannya |
|---|---|
| Paketnya bernama `agent/`, adapter di `transport/` | Namanya menyatakan perannya, bukan satu platform |
| Client LLM bernama `providers/` | Isinya router, client HTTP dan registry — bukan "otak" abstrak |
| `render/` di akar paket | Pustaka format murni, bukan milik Telegram |
| Satu sink log | `app.log` dirotasi + stream mesin `events.jsonl`. Tidak ada file log ad-hoc |
| Nol dependensi wajib | VPS 1 GB menjalankan `python run.py` tanpa pip install. Paket pihak ketiga opsional dan diimpor lazy oleh tool yang membutuhkannya |
| Nama tool `<namespace>_<action>` | `telegram_forward_message`, `web_fetch`. Namespace-nya dipesan sebelum adapter-nya ada, jadi `discord_*` tidak akan bertabrakan |
| String runtime dan identifier berbahasa Inggris | Ditegakkan oleh `tests/unit/repo/test_language_policy.py`. Dokumen untuk pemilik boleh berbahasa Indonesia |

---

## 10. Yang belum dibangun

| Komponen | Status |
|---|---|
| Adapter web | Kontraknya siap di `agent/ports.py`, implementasinya belum ditulis |
| Adapter Discord | Namespace `discord_` dipesan di `tools/_names.py`, belum diimplementasikan |
| WhatsApp / Instagram | Belum diputuskan antara API resmi dan tidak resmi. Risetnya ditunda per platform |
| Layanan vektor terpisah | Sengaja tidak dibangun. pgvector menutup kebutuhan terukur |
| Sidecar Telethon | Butuh proses terpisah dan socket sempit, bukan satu proses dengan pemanggil model |
| Billing bulanan | Fase 2. Belum ada SKU |

---

Lanjut: [FAQ](08-faq.md).
