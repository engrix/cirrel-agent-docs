# Arsitektur

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `docs/architecture.md`, `backend/src/cirrel/STRUCTURE.md`, `agent/ports.py`,
> `transport/telegram/surface.py`, `providers/chain_config.py`, `deploy/DEPLOY.md`,
> `deploy/Caddyfile.cirrel`, `ops/http_handler.py`, `tests/unit/repo/test_import_boundaries.py`

Halaman ini menjelaskan **cara benda ini dibangun**, bukan cara memakainya. Ditulis untuk pembaca yang
ingin tahu kenapa sebuah perilaku jadi seperti itu, atau yang sedang menilai apakah klaimnya berdasar.

---

## 1. Dua jalur, sengaja berbeda

```
jalur bot      transport/telegram/bridge.py → agent/loop.py → agent/dispatch.py
jalur non-bot  runtime.py → pipeline/message.py → turn.py → actions.py → recovery.py
```

Keduanya berbagi `contracts/`, `policy/`, `guardrails/`, `audit/`, `storage/` dan `providers/`. Jalur bot
melayani Telegram; jalur non-bot melayani demo, CLI, dan ops console.

Keduanya dijaga terpisah dengan sengaja. `pipeline/` tidak boleh mengimpor `agent/`, dan `agent/` tidak
boleh mengimpor `transport/`. Itu bukan kerapian demi kerapian — itulah yang membuat intinya bisa diuji
tanpa koneksi Telegram, dan yang membuat adapter Discord atau web jadi folder baru alih-alih penulisan
ulang.

---

## 2. Arah dependensi ditegakkan oleh tes

```
contracts, config, text, paths.py          ← daun, tidak mengimpor ke atas
        ↑
policy, guardrails, audit, storage, credentials, logs
        ↑
providers, render
        ↑
tools
        ↑
agent   ──✗──>  transport     (inti TIDAK BOLEH mengimpor adapter)
        ↑
transport
```

`tests/unit/repo/test_import_boundaries.py` menolak `agent → transport` dan `tools → transport`. Kalau
sebuah platform baru butuh perubahan di dalam `agent/`, berarti lapisannya bocor dan itu diperlakukan
sebagai defect, bukan sebagai refactor.

Gerbang kedua, `test_repo_structure_gates.py`, menegakkan ukuran modul: ≤700 baris bersih, 700–1000
peringatan, 1000–1300 butuh alasan tercatat, >1300 ditolak. Itulah kenapa codebase-nya punya banyak modul
kecil alih-alih beberapa modul besar — itu aturan, bukan preferensi.

---

## 3. Pipeline sembilan tahap

Setiap pesan di jalur non-bot melewati tahap-tahap ini. Jalur bot menjalankan gagasan yang sama lewat
`AgentLoop` plus gerbang aksi, dengan tahap-tahapnya diekspresikan sebagai langkah tool call.

| # | Tahap | Artefak | Siapa yang memutuskan |
|---|---|---|---|
| 1 | Terima | `message` (ter-dedupe) | kode |
| 2 | Pahami | `intent` | model |
| 3 | **Pre-gate** | blocklist, rate limit, preset, cek kirim ke diri sendiri | **kode** |
| 4 | Kumpulkan bukti | `evidence` | model + tool |
| 5 | Rencana | `plan` | model |
| 6 | **Gerbang aksi** | `auto` / `approval` / `deny` | **kode** |
| 7 | Bertindak | kartu persetujuan, rehearsal, atau outbox intent | kode |
| 8 | Verifikasi | `receipt` (`message_id`, `verified`) | kode |
| 9 | Lapor | state thread, komitmen terbuka, audit `run_complete` | kode |

Dua tahap yang ditebalkan adalah yang penting. Tahap 3 adalah pre-gate murah sebelum panggilan model apa
pun — menghentikan noise jelas tanpa membayar satu giliran LLM. Tahap 6 adalah gerbang sungguhan, dan
itulah **satu-satunya** tempat keputusan `auto` / `approval` / `deny` lahir. Tidak ada jalur kode kedua
yang juga bisa memutuskan mengirim sesuatu.

### Kenapa gerbangnya kode dan bukan prompt

Karena prompt bisa dibantah. Prompt injection, tepatnya, adalah upaya membantahnya.

Gerbangnya mengklasifikasi **tool call itu sendiri** — fakta mesin — memakai enum yang sama dengan bagian
lain sistem (`ControlMode`, `Decision`, `ActionClass`). Dan opini LLM hanya bisa membuatnya lebih ketat:

```
final = worst(keputusan_berbasis_aturan, keputusan_saran_llm)
```

Model yang sudah diyakinkan bahwa sebuah aksi aman tidak bisa menurunkan keputusan gerbangnya. Dia hanya
bisa menaikkannya. Properti itu bisa diuji sebagai tabel kebenaran tanpa memanggil model sama sekali,
itulah sebabnya policy engine-nya punya tes tabel kebenaran, bukan tes integrasi.

---

## 4. Enam permukaan

Sebelum tiap giliran, agent diberi tahu **dia sedang di permukaan mana**. Ini ada karena build sebelumnya
memberi tahu client "gue tidak bisa melihat chat lain" di Secretary Mode, padahal tool-nya nyatanya
tersedia — penolakan palsu yang disebabkan prompt-nya tidak tahu konteksnya sendiri.

Pemilik: `transport/telegram/surface.py`. Ditegakkan oleh
`prompt/invariants.py::validate_surface_directive()` plus tes.

| Permukaan | Kapan | Balasan ditulis sebagai | Riwayat lain terjangkau |
|---|---|---|---|
| `owner_dm` | DM dengan `CIRREL_OWNER_ID` | bot | hanya bila session akun user ada |
| `client_dm` | DM dengan orang lain | bot | hanya bila session akun user ada |
| `secretary` | Chat Automation / lane business | **akun terhubung** | ya, bila session ada |
| `group` | grup atau supergrup | bot | tidak |
| `channel` | channel tempat bot jadi admin | bot | tidak |
| `inline` | inline query | bot, hasilnya ditempel di tempat lain | tidak |

Prioritas resolusi: `inline` > `secretary` > tipe chat > owner/client. Inline menang karena jawabannya
*tidak* ditulis ke chat yang bertanya. Secretary menang karena pengirimnya akun terhubung, bukan bot.

Blok `[SURFACE]` diletakkan **sebelum** skill dan language pin di system prompt, supaya pin bahasa tetap
jadi instruksi terakhir (recency). Surface adalah fakta, bukan aturan yang bisa dikalahkan pesan user
berikutnya.

Tiga bug nyata berakar pada ketiadaan model ini: penolakan palsu, nested bubble (pesan Chat Automation
dijawab dua kali — sekali sebagai bot, sekali sebagai akun terhubung), dan kebocoran antar-permukaan
(materi grup muncul di tempat yang seharusnya tidak).

---

## 5. Storage: PostgreSQL, satu backend

**PostgreSQL adalah satu-satunya backend.** Tidak ada pemilih lagi.

- `store_conn.require_postgres_environment()` **menolak boot** deployment yang environment-nya masih
  menyebut backend lain. Dia tidak turun diam-diam.
- Setiap store membuka schema PostgreSQL-nya sendiri lewat `store_conn.open_store()`.
- Nama file `*.sqlite3` yang masih ada di kodenya adalah **kunci schema historis**, bukan file di disk.
  Mengganti namanya akan membuka schema baru yang kosong dan meninggalkan data lama yatim — jadi
  dibiarkan.

| Domain | Tabel |
|---|---|
| Multi-tenant | `tenants`, `tenant_binds`, `entitlement_state`, `credit_ledger`, `credit_balance`, `usage_daily`, `guard_state`, `captcha_pending`, `moderation_log`, `tenant_prompt_overrides` |
| Pipeline | `profiles`, `actions`, `approvals`, `runs`, `rate_events` |
| Audit | chain append-only dengan `prev_hash` per baris |
| Korpus RAG | `documents`, `document_chunks`, `ingest_jobs`, `rag_queries`, `document_chunks_fts` |
| Operasional kecil | `delivery_outbox`, `runtime_events`, `turn_checkpoints`, `webhook_queue`, `stars_payments`, `grant_outbox`, `webapp_replay` |
| Fitur | `dump_pool`, `dump_jobs`, `broadcast_rules`, `automation_rules`, `automation_runs`, `free_pass_claims`, `tenant_settings`, `full_control_log` |

Secret **tidak** ada di database. Mereka hidup di `.env` / environment proses di VPS dan direferensikan
lewat nama.

### Row-level security: diterapkan sebagian, dan dokumennya bilang begitu

- **Korpus RAG sudah berpagar**: `storage/rag_rls.py::ensure_rag_rls` jalan di setiap boot, idempoten,
  ENABLE + FORCE RLS dengan policy `tenant_id = current_setting('cirrel.tenant_id', true)`. GUC yang
  tidak diset mengembalikan NULL, yang cocok dengan nol baris — fail closed.
- **18 tabel tenant lainnya belum berpagar di produksi.** `storage/pg_rls.py` dan `deploy/pg/rls.sql`
  sudah digenerate dan siap; yang kurang adalah mengikat GUC per transaksi di `tenant_conn`. Menerapkan
  policy-nya sebelum wiring itu akan menyebabkan outage.

Itu item terbuka **B-009** di backlog produk. Diulang di sini karena situs dokumentasi yang diam-diam
menghilangkannya justru melakukan hal yang repo ini ada untuk menghindari.

---

## 6. Otaknya

```
CIRREL_PROVIDER=fallback-chain
  langkah 1  codebuddy/hy4flash-free          reasoning_effort=high    output 64k
  langkah 2  codebuddy/deepseek-v4.1-flash    reasoning_effort=low    output 128k
```

Pemilik rantainya: `providers/chain_config.py`. Kedua langkah memakai base URL gateway yang **sama** dan
client key yang **sama**; router yang menyelesaikan prefix vendor-nya. Tidak ada endpoint vendor dan
tidak ada kredensial vendor di dalam Cirrel.

Failover hanya terjadi pada kegagalan **transient**: 408, 409, 425, 429, 5xx, timeout, koneksi putus.
400/401/403/404 tidak pernah memicu ganti model, karena request atau kredensial yang salah akan ditolak
sama oleh model mana pun — berganti model hanya akan menyembunyikan penyebabnya.

Kenapa Hy4 Flash di depan: dia menjawab tool call dengan nama tool yang persis dan objek argumen yang
terbentuk baik, terukur lewat gateway. DeepSeek V4.1 Flash lebih cepat tapi teramati, di bawah schema dua
tool, menggabungkan nama tool di 3 dari 4 probe. Dengan schema selalu-aktif Cirrel yang asli dia
berperilaku benar di 2 dari 2 probe — tapi risikonya nyata, jadi dia di posisi kedua. Sebagai fallback,
call yang cacat memakan satu langkah yang ditolak; sebagai kepala, dia akan memakan jalur yang paling
umum.

Tanpa kredensial, sistem jatuh ke `LocalBrain` — deterministik, tanpa jaringan — dan mencatat fakta itu di
audit trail. Tidak ada jalur diam-diam ke model lain.

Semua capability (image, image-edit, TTS, ASR, OCR, embedding, rerank) lewat gateway yang sama dengan key
yang sama. Knob embedding dan rerank sengaja netral-provider: hanya *nilainya* yang menyebut vendor, jadi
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
    │ HTTP 127.0.0.1:8787│   │  long-poll Telegram │
    │ Mini App + console │    │  agent loop         │
    └─────────┬─────────┘    └──────────┬──────────┘
              └────────────┬────────────┘
                    ┌──────▼──────┐
                    │ PostgreSQL  │  baris yang sama, dua proses
                    └─────────────┘
```

Dua service systemd di satu VPS:

| Unit | Peran |
|---|---|
| `cirrel-bot.service` | Long-poll Telegram, agent loop, eksekusi tool |
| `cirrel-ops.service` | HTTP server Mini App + ops console, terikat ke `127.0.0.1:8787` |

Caddy hanya mengekspos `/miniapp`, `/miniapp.html`, `/api/webapp/*`, dan opsional
`/api/telegram/webhook` serta `/api/health`. Setiap path lain mengembalikan 404, jadi ops console tidak
pernah terjangkau dari luar.

Mode pengiriman default-nya **long polling**, yang berarti tidak ada port masuk sama sekali. Mode webhook
ada dan **fail-closed**: `mode=webhook` tanpa `CIRREL_WEBHOOK_SECRET` tetap long-poll, dan route ingest
menjawab 401 untuk setiap POST.

Kedua proses membaca dan menulis **baris PostgreSQL yang sama**. Itulah kenapa paket yang dibeli di Mini
App langsung muncul di bot — sebelum konsolidasi keduanya membaca database berbeda, yang merupakan bug
nyata dan terlihat user.

---

## 8. Audit trail

Properti yang dilindungi: **tidak ada aksi tanpa jejak, dan tidak ada jejak yang bisa diedit.**

| Mekanisme | Efeknya |
|---|---|
| Tabel append-only | Trigger database menolak UPDATE dan DELETE |
| Hash chain | Tiap baris menyimpan `prev_hash`; mengedit baris mana pun memutus chain-nya |
| Root dikirim ke luar DB | Menulis ulang seluruh tabel pun tetap terdeteksi |
| Advisory lock per transaksi | Dua proses tidak bisa mem-fork chain diam-diam |

Audit inilah yang membuat brief desain aslinya — "pergi tujuh hari, pulang, baca ringkasannya" — jadi
proposisi yang jujur. Ringkasannya diturunkan dari catatan yang tidak bisa ditulis ulang oleh model yang
mengerjakannya.

---

## 9. Keputusan desain yang layak diketahui

| Keputusan | Alasan |
|---|---|
| Paketnya bernama `agent/`, adapter di `transport/` | Namanya menyatakan peran, bukan satu platform |
| Klien LLM bernama `providers/` | Isinya router, klien HTTP, dan registry — bukan "otak" abstrak |
| `render/` di akar paket | Pustaka format murni, bukan milik Telegram |
| Satu sink log | `app.log` berotasi + stream mesin `events.jsonl`. Tanpa file log ad-hoc |
| Nol dependency wajib | VPS 1 GB menjalankan `python run.py` tanpa pip install sama sekali. Paket pihak ketiga opsional dan diimpor lazy oleh tool yang membutuhkannya |
| Nama tool `<namespace>_<action>` | `telegram_forward_message`, `web_fetch`. Namespace-nya direservasi sebelum adapter ada, jadi `discord_*` tidak akan tabrakan |
| String runtime dan identifier berbahasa Inggris | Ditegakkan `tests/unit/repo/test_language_policy.py`. Dokumen untuk pemilik boleh bahasa Indonesia |

---

## 10. Yang belum dibangun

| Komponen | Status |
|---|---|
| Adapter web | Kontraknya siap di `agent/ports.py`, implementasinya belum ditulis |
| Adapter Discord | Namespace `discord_` direservasi di `tools/_names.py`, belum diimplementasi |
| WhatsApp / Instagram | Belum diputuskan antara API resmi dan tidak resmi. Riset ditunda per platform |
| Service vektor terpisah | Sengaja tidak dibangun. pgvector cukup untuk kebutuhan terukur |
| Sidecar Telethon | Butuh proses terpisah dan socket sempit. Bukan satu proses dengan pemanggil LLM |
| Billing bulanan | Fase 2. Tidak ada SKU-nya |

---

Lanjut: [FAQ](08-faq.md).
