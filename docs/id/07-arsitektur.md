# Arsitektur

Cirrel menjalankan satu inti agent di belakang adapter Telegram, di satu VPS, terhadap satu database
PostgreSQL.

---

## 1. Dua jalur yang sengaja dibedakan

```
jalur bot      transport/telegram/bridge.py → agent/loop.py → agent/dispatch.py
jalur non-bot  runtime.py → pipeline/message.py → turn.py → actions.py → recovery.py
```

Jalur bot melayani Telegram. Jalur non-bot melayani demo, CLI, dan ops console. Keduanya berbagi
`contracts/`, `policy/`, `guardrails/`, `audit/`, `storage/`, dan `providers/`, dan keduanya tidak
berbagi kode tahapan satu sama lain.

Pemisahan itu ditegakkan, bukan diasumsikan: `pipeline/` tidak boleh mengimpor `agent/`, dan `agent/`
tidak boleh mengimpor `transport/`. Intinya karena itu bisa diuji tanpa koneksi Telegram, dan
platform kedua akan menjadi folder baru alih-alih penulisan ulang.

**Dua gerbang itu bukan fungsi yang sama.** Jalur bot memanggil
`guardrails/control_gate.py::classify_tool_call`, yang tidak menerima masukan LLM sama sekali: ia
mengklasifikasikan nama tool dan argumennya terhadap fakta mesin. Jalur CLI memanggil
`policy/delegation.py::decide`, yang menggabungkan saran risiko model dengan `worst()`. Dokumentasi
lama yang menggambarkan satu gerbang bersama itu keliru.

---

## 2. Jalur bot, dihitung

Dua belas tahap, satu per titik di mana pesan bisa dijatuhkan, diubah, atau diteruskan.

| # | Tahap | Pemilik |
|---|---|---|
| 1 | Ambil long-poll | `transport/telegram/polling.py::poll_forever` → `bot_api.py::get_updates` |
| 2 | Routing, scope tenant, dedupe update-id | `updates.py::handle_update` → `inbound_guard.py::claim_update_id` |
| 3 | Dedupe self-echo dan lintas jalur, allowlist, jurnal | `own_output.py::_admit` → `bridge.py::handle_message` |
| 4 | Ingest lampiran | `attachment_ingest.py::_absorb_attachment` |
| 5 | Fakta giliran, admission, spawn worker | `bridge.py::begin_tool_turn` → `turn_admission.py::admit_turn` |
| 6 | Resolve surface dan tenant, serialisasi per chat | `generation_workers.py::process_generation` → `tenancy.py::resolve_turn` |
| 7 | Kuota per giliran dan killswitch | `turn_admission.py::admit_turn` |
| 8 | Penyemaian pesan | `loop.py::seed_messages` |
| 9 | Admission per panggilan model | `loop.py::_claim_model_call` → `credit_quota.py::chat_turn_admission` |
| 10 | Panggilan model, failover, gerbang delta | `providers/chain.py::complete_with_tools` |
| 11 | Gerbang tool, lalu dispatch atau jeda | `guardrails/dispatcher.py::execute` → `classify_tool_call` → `agent/dispatch.py` |
| 12 | Finalisasi, transkrip, echo, ledger | `reply.py::TelegramReplySurface.finalize` → `own_output.py::_remember_outbound` |

Jalur CLI mendeklarasikan sembilan nama tahap dan membuat enam panggilan pemilik. Keduanya deskripsi
yang benar untuk jalur yang berbeda.

---

## 3. Gerbangnya

Gerbang menjawab satu pertanyaan: apakah panggilan tool ini berjalan sekarang, atau menunggu manusia?

```
auto       read-only, atau bisa dibalik dan sempit
approval   tidak bisa dibalik, atau menjangkau chat lain
deny       elevated, dan pemanggil bukan privileged
```

Tiga sifat membuatnya bisa dipercaya.

**Ia mengklasifikasikan panggilan, bukan prosanya.** Masukannya adalah nama tool dan argumennya.
Prompt injection bisa memengaruhi apa yang ingin dilakukan model; ia tidak bisa mengubah nama tool
mana yang tiba di gerbang.

**Tidak dikenal berarti jeda.** Nama tool yang tidak bisa diklasifikasikan tidak dianggap aman:

```python
["unknown tool: not classifiable, pausing"]
```

**Di mana model dilibatkan, ia hanya bisa menaikkan.** Di jalur CLI:

```python
merged = worst(rule_based_decision, llm_suggested_decision)
```

`worst()` mengembalikan yang lebih ketat dari keduanya. Tidak ada penugasan di mana pun yang
menurunkan keputusan dari saran model, dan itulah sebabnya policy engine bisa diuji sebagai tabel
kebenaran tanpa melibatkan model.

---

## 4. Rantai audit

Propertinya: tidak ada aksi tanpa jejak, dan tidak ada jejak yang bisa diedit.

| Lapisan | Mekanisme |
|---|---|
| Tabel append-only | Trigger PostgreSQL menolak `UPDATE` dan `DELETE` dan melempar pada keduanya |
| Rantai hash | Setiap baris menyimpan `prev_hash`; digest-nya `sha256(prev_hash + canonical(body))` |
| Root di luar database | Root rantai ditulis ke berkas, sehingga penulisan ulang seluruh tabel tetap terdeteksi |
| Append atomik | `BEGIN IMMEDIATE` ditulis ulang menjadi `pg_advisory_xact_lock` per schema, sehingga dua proses tidak bisa bercabang rantai |

Lapisan keempat adalah yang paling mudah salah. Membaca `prev_hash` dan menyisipkan baris baru terjadi
di dalam satu transaksi yang memegang advisory lock, sehingga penulis bersamaan menunggu alih-alih
membaca kepala yang basi.

**Lapisan pengiriman root bersifat manual.** `ship_root` dan `verify_shipped_roots` tidak punya
pemanggil produksi; keduanya berjalan dari `run.py audit` dan dari demo. Tidak ada timer systemd yang
mengirim root sesuai jadwal. Mekanismenya ada dan teruji; otomatisasinya tidak.

---

## 5. Penyimpanan

PostgreSQL adalah satu-satunya backend, dan tidak ada selektor.
`store_conn.require_postgres_environment()` menolak boot deployment yang environment-nya masih
menyebut backend lain.

47 tabel dibuat oleh kode produk, dalam tiga kelompok:

| Kelompok | Tabel |
|---|---|
| Tenant-scoped, berpagar RLS | `entitlement_state`, `credit_ledger`, `credit_balance`, `usage_daily`, `guard_state`, `captcha_pending`, `moderation_log`, `dump_jobs`, `broadcast_rules`, `automation_rules`, `automation_runs`, `tenant_prompt_overrides`, `memory_claims`, `memory_banks`, `proactive_handoffs`, `free_pass_claims` |
| Korpus RAG, berpagar saat runtime | `documents`, `document_chunks`, `ingest_jobs`, `rag_queries`, `document_chunks_fts` |
| Inti berbasis profile | `profiles`, `actions`, `approvals`, `messages`, `contacts`, `blocklist`, `thread_state`, `open_commitments`, `runs`, `rate_events` |
| Operasional | `turn_checkpoints`, `delivery_outbox`, `runtime_events`, `tenant_settings`, `full_control_log`, `captcha_cooldown`, `dump_pool`, `audit`, `webhook_queue`, `stars_payments`, `grant_outbox`, `chat_assets`, `locker_files`, `locker_links`, `settings`, `tenants`, `tenant_binds` |

### Row-level security

Dua pagar, keduanya dipasang otomatis saat boot:

- **Tabel tenant:** `storage/tenant_rls.py::ensure_tenant_rls` menjalankan `ENABLE` + `FORCE` + satu
  policy per tabel, idempoten. `storage/pg_backend.py::sync_scope_tenant` mengikat GUC
  `cirrel.tenant_id` dari scope giliran pada setiap statement.
- **Tabel RAG:** `storage/rag_rls.py::ensure_rag_rls`, bentuk yang sama, dipanggil saat store dibuka.

GUC yang tidak tersetel mengembalikan `NULL`, yang cocok dengan nol baris. Itu fail-closed secara
konstruksi.

`tenants` dan `tenant_binds` sengaja berada di luar pagar: routing tenant harus terbaca sebelum tenant
diketahui. Setiap tabel tak berpagar lainnya di atas dilindungi oleh klausa `WHERE` di kode aplikasi,
bukan oleh database. Itu perbedaan nyata dan dinyatakan, bukan disiratkan.

Secret tidak ada di database. Ia hidup di `.env` atau environment proses dan dirujuk berdasarkan nama.

---

## 6. Rantai model

```
langkah 1  codebuddy/hy4flash-free          reasoning_effort=high
langkah 2  codebuddy/deepseek-v4.1-flash    reasoning_effort=low
```

Pemilik: `providers/chain_config.py`. Kedua langkah memakai base URL gateway dan client key yang
sama; gateway yang menyelesaikan prefix vendor. Tidak ada endpoint vendor dan tidak ada kredensial
vendor di dalam Cirrel.

Failover hanya menyala pada kegagalan transien: HTTP 408, 409, 425, 429, 5xx, timeout, koneksi
terputus. 400, 401, 403, atau 404 tidak pernah berganti model, karena request atau kredensial yang
salah akan ditolak sama oleh model mana pun, dan berganti model hanya akan menyembunyikan penyebabnya.

Dua penjaga tambahan: circuit breaker melewati langkah yang tidak menerima request, dan setelah satu
delta terkirim ke pengguna, rantai tidak failover sama sekali. Melanjutkan di model lain di tengah
stream akan menghasilkan dua suara dalam satu jawaban.

Tanpa kredensial, sistem jatuh ke `LocalBrain`, yang deterministik dan tidak melakukan panggilan
jaringan, dan mencatat pilihan itu di rantai audit. Tidak ada jalur diam-diam ke model lain.

Semua kemampuan — gambar, edit gambar, TTS, ASR, OCR, embeddings, rerank — lewat gateway yang sama
dengan key yang sama. Knob embedding dan rerank sengaja provider-netral: hanya nilainya yang menyebut
vendor, sehingga berganti provider adalah perubahan environment, bukan perubahan kode.

---

## 7. Deployment

```
                        internet
                           │
                     ┌─────▼─────┐
                     │   Caddy   │  TLS, hanya /miniapp, /miniapp.html,
                     └─────┬─────┘  /api/webapp/*, /api/skills/*, health
              ┌────────────┴────────────┐
              │                         │
    ┌─────────▼─────────┐    ┌──────────▼──────────┐
    │ cirrel-ops.service│    │  cirrel-bot.service │
    │ HTTP 127.0.0.1:8787│    │  Telegram long-poll │
    │ Mini App + console │    │  agent loop         │
    └─────────┬─────────┘    └──────────┬──────────┘
              └────────────┬────────────┘
                    ┌──────▼──────┐
                    │ PostgreSQL  │  baris sama, dua proses
                    └─────────────┘
```

| Unit | Peran |
|---|---|
| `cirrel-bot.service` | Telegram long-poll, agent loop, eksekusi tool |
| `cirrel-ops.service` | Mini App dan ops console, terikat ke `127.0.0.1:8787` |

Mode pengiriman default adalah long polling, yang berarti tidak ada port masuk sama sekali. Mode
webhook ada dan fail-closed: `mode=webhook` tanpa `CIRREL_WEBHOOK_SECRET` tetap memakai long polling,
dan route ingest menjawab 401 untuk setiap POST.

Kedua proses membaca dan menulis baris yang sama, itulah sebabnya paket yang dibeli di Mini App
langsung terlihat di bot. Sebelum konsolidasi keduanya membaca database berbeda, yang merupakan bug
terlihat pengguna.

Ada satu host dan tanpa replika. Deploy me-restart service bot; long poll menyambung ulang.

---

## 8. Sistem tool

96 tool terdaftar. Empat lagi ditawarkan sebagai route tanpa schema registry:
`interaction_ask_user`, `media_generate_image`, `media_speak_aloud`, `tool_open_group`.

Tool dikelompokkan ke **28 laci** di **6 domain** — `telegram`, `web`, `retrieval`, `memory`,
`account`, `execution`. Dua belas tool selalu tersedia; sisanya dijangkau dengan membuka laci, yang
mengaktifkan paling banyak lima tool konkret untuk panggilan berikutnya.

Taksonomi laci didefinisikan di `tools/drawer_copy.py` dan dibangun ulang saat import oleh
`tools/groups.py::set_offered`, yang membuang laci yang semua anaknya tidak tersedia di proses ini.
Laci yang tidak akan menawarkan apa pun tidak ditawarkan sama sekali.

Dua properti diasersikan saat import: setiap tool terdaftar menjadi milik tepat satu laci atau set
always-on (`assert_registry_is_complete`), dan dokumen tier di repo produk punya baris untuk setiap
tool terdaftar. Asersi kedua saat ini gagal, karena dokumen itu menyebut 92 tool dan registry berisi
96 — lihat [Batas](06-batas.md).

---

## 9. Keputusan desain

| Keputusan | Alasan |
|---|---|
| Paket bernama `agent/`, adapter di `transport/` | Nama menyatakan peran, bukan satu platform |
| Client LLM bernama `providers/` | Isinya router, client HTTP, dan registry, bukan "brain" abstrak |
| `render/` di akar paket | Pustaka format murni, bukan milik Telegram |
| Satu sink log | `app.log` berotasi plus stream mesin `events.jsonl`. Tidak ada berkas log ad-hoc |
| Nol dependency wajib | VPS 1 GB menjalankan `python run.py` tanpa `pip install`. Paket pihak ketiga opsional dan diimpor lazy |
| Nama tool `<namespace>_<action>` | `telegram_forward_message`, `web_fetch`. Namespace direservasi sebelum adapter ada, sehingga `discord_*` tidak akan bertabrakan |
| String runtime dan identifier berbahasa Inggris | Ditegakkan `tests/unit/repo/test_language_policy.py` |

---

## 10. Yang belum dibangun

| Komponen | Status |
|---|---|
| Adapter web | Kontrak siap di `agent/ports.py`, belum diimplementasikan |
| Adapter Discord | Namespace `discord_` direservasi, belum diimplementasikan |
| WhatsApp, Instagram | Belum diputuskan antara API resmi dan tidak resmi. Ditunda per platform |
| Layanan vektor terpisah | Sengaja tidak dibangun. pgvector cukup untuk kebutuhan terukur |
| Telethon sidecar | Butuh proses terpisah dan socket sempit, bukan satu proses dengan pemanggil model |
| Billing bulanan | Fase 2. Tidak ada SKU |

---

Lanjut: [FAQ](08-faq.md).
