# Kemampuan

Cirrel mengekspos **96 tool terdaftar** dan **4 tawaran route-only**, dikelompokkan ke **28 laci**
di **6 domain**. Dua belas tool tersedia pada setiap permintaan.

Dibaca dari `tools/_registry.py::BY_NAME` dan `tools/groups.py` pada commit `173fff3`.

---

## 1. Bagaimana tool sampai ke model

Model tidak melihat 96 tool. Ia melihat dua belas, plus satu pembuka.

```
12 tool always-on
        │
        ▼
tool_open_group(domain)      mendaftar laci di domain itu
        │
        ▼
tool_open_group(category)    mengaktifkan paling banyak 5 tool konkret
        │
        ▼
tool yang aktif muncul pada panggilan tool BERIKUTNYA di giliran yang sama
```

Itulah sebabnya laci yang semua anaknya tidak tersedia di proses tertentu tidak ditawarkan sama
sekali: membukanya akan menjadi janji yang tidak bisa ditepati proses itu.

### Dua belas tool always-on

| Tool | Fungsinya |
|---|---|
| `web_search` | Mencari di web lewat penyedia berlapis |
| `web_fetch` | Mengambil satu URL dan mengembalikan isinya |
| `memory_write_claim` | Menyimpan klaim durable, menuntut kutipan verbatim |
| `media_recall` | Mengambil artefak yang pernah dihasilkan |
| `reminder_schedule` | Membuat pengingat |
| `reminder_list` | Mendaftar pengingat |
| `reminder_cancel` | Membatalkan pengingat |
| `skill_load` | Memuat salah satu dari 19 skill bawaan |
| `telegram_react_to_message` | Menambah atau menghapus reaksi |
| `interaction_ask_user` | Bertanya dengan tombol, menunggu 90 detik |
| `media_generate_image` | Menghasilkan gambar |
| `media_speak_aloud` | Menghasilkan voice note |

Tiga yang terakhir juga route-only: ia ditawarkan sebagai route tanpa schema registry, sehingga tidak
melewati gate registry yang akan menegakkan cap per-tool.

---

## 2. Domain dan laci

| Domain | Laci | Tool terjangkau |
|---|---|---|
| `telegram` | 19 | 62 |
| `execution` | 4 | 6 |
| `retrieval` | 1 | 4 |
| `account` | 1 | 3 |
| `memory` | 1 | 2 |
| `web` | 1 | 2 |

### `telegram`: 19 laci

| Laci | Tool |
|---|---|
| `telegram_message_write` | send, edit, edit rich, delete, send rich text |
| `telegram_message_copy` | copy satu, copy banyak, forward satu, forward banyak, pin |
| `telegram_message_react` | react, delete reaction, send effect, stop poll |
| `telegram_media_send` | send media, media group, document, contact, location |
| `telegram_file_delivery` | get file |
| `telegram_media_context` | edit media, get chat photo, user profile photos, audios |
| `telegram_poll` | send poll, unpin all |
| `telegram_moderation` | chat info, administrators, member, member count |
| `telegram_guard_actions` | ban, mute, warn |
| `telegram_dump` | dump history, dump job status |
| `telegram_widgets` | send widget, shared widget, ephemeral, menu button |
| `telegram_bot_identity` | get me, bot info, bot capabilities, set commands |
| `telegram_bot_profile` | set name, set description, default admin rights, manage link |
| `telegram_read_chat` | gifts, star transactions, unique gift, share theme backdrops, forum icons |
| `telegram_read_profile` | user gifts, chat boosts, star balance, gift catalogue |
| `telegram_read_boosts` | user chat boosts, available gifts |
| `telegram_business` | business connection, invoice link, send invoice, edit widget data |
| `telegram_managed_bots` | manage bot status, edit shared widget data |
| `telegram_payments` | send invoice, create invoice link, star balance, star transactions |
| `telegram_payments_read` | get star transactions, available gifts, get unique gift |

### `execution`: 4 laci

| Laci | Tool |
|---|---|
| `execution_bash` | `execution_run_bash` |
| `execution_files` | read file, write file, list directory |
| `execution_terminal` | `execution_run_pty` |
| `execution_workspace` | `execution_workspace` |

### `retrieval`, `account`, `memory`, `web`

| Laci | Tool |
|---|---|
| `retrieval_corpus` | search, get chunk, ingest document, forget document |
| `account_profile` | get, set name, set timezone |
| `memory_claims` | get, explain |
| `web_map_crawl` | map site, crawl site |

---

## 3. Moderasi, bergerbang di Guard

Sebelas tool menuntut paket Guard ke atas. Semuanya mengubah sebuah chat atas nama operator.

| Tool | Efek |
|---|---|
| `guard_ban` | Mengeluarkan anggota dan mencegah kembali |
| `guard_mute` | Membatasi anggota dari mengirim |
| `guard_unmute` | Memulihkan kemampuan anggota mengirim |
| `guard_unban` | Mencabut ban |
| `guard_warn` | Mencatat peringatan |
| `guard_delete` | Menghapus pesan |
| `guard_captcha_toggle` | Menyalakan atau mematikan captcha bergabung |
| `telegram_dump_history` | Mengekspor riwayat chat |
| `telegram_dump_job_status` | Membaca job dump |
| `telegram_manage_bot_link` | Mengubah link managed bot |
| `telegram_manage_bot_status` | Mengaktifkan atau menonaktifkan managed bot |

Gerbangnya `tools/_registry.py::plan_denial`, dipanggil sebelum executor. Penolakan dikembalikan
sebagai hasil tool dan executor tidak pernah berjalan.

---

## 4. Skill

Sembilan belas skill dikirim bersama produk, dimuat sesuai permintaan lewat `skill_load`.

| Skill | Tujuan |
|---|---|
| `approval-decision-brief` | Menulis ringkasan keputusan untuk sebuah approval |
| `bot-to-bot-coordination` | Berkoordinasi dengan bot lain |
| `command-workflow` | Menyusun tugas multi-perintah |
| `conversation-reply-craft` | Membentuk balasan sebuah percakapan |
| `corpus-evidence-answer` | Menjawab dari korpus dengan sitasi |
| `data-backed-report` | Membangun laporan dari data terukur |
| `deliver-files-as-attachments` | Mengirim berkas yang dihasilkan |
| `frontend-design` | Membangun permukaan Mini App |
| `image-prompt-craft` | Menulis prompt gambar |
| `managed-bot-lifecycle` | Mengoperasikan managed bot |
| `professional-docx` | Menghasilkan dokumen Word |
| `professional-pdf` | Menghasilkan PDF |
| `professional-slides` | Menghasilkan slide |
| `professional-xlsx` | Menghasilkan spreadsheet |
| `shell-command-craft` | Menulis perintah shell untuk sandbox |
| `tenant-isolation-handoff` | Menyerahkan tugas antar tenant |
| `verified-delivery` | Memverifikasi pengiriman sebelum mengklaimnya |
| `web-research-triangulation` | Memeriksa silang sebuah klaim antar sumber |
| `widget-ui-design` | Merancang widget Telegram |

Skill adalah kumpulan instruksi. Memuatnya mengubah apa yang diketahui model, bukan apa yang boleh
dilakukannya.

---

## 5. Yang tidak diceritakan angka tool

Empat angka yang muncul di tempat lain dan cara membacanya:

**96 tool registry + 4 route-only = 100 tawaran.** Kedua angka benar; keduanya menghitung hal
berbeda. Tawaran route-only tidak punya schema JSON di registry, sehingga tidak bisa didaftarkan di
payload tool call.

**28 laci, bukan 32.** `tools/drawer_copy.py` mendefinisikan 32 blok laci; `set_offered` membuang
yang semua anaknya absen di proses ini. Pada commit `173fff3` ke-28-nya bertahan. Jumlah laci yang
dilihat pengguna karena itu adalah fungsi dari paket opsional mana yang terpasang.

**19 laci di bawah `telegram` bukan 19 tool.** Beberapa laci memuat tool yang sama ketika tool itu
milik dua kemampuan; registry menjamin sebuah tool menjadi milik tepat satu laci.

**Dokumen tier di repo produk sudah basi.** Ia menyebut 92 tool registry. Registry berisi 96. Dua
gate test gagal karena celah itu, dan keduanya didaftarkan di [Batas](06-batas.md) alih-alih
diperbaiki dengan mengedit dokumen agar cocok dengan kode.

---

## 6. Yang tidak punya tool

Kemampuan yang tidak diekspos produk, sehingga model tidak bisa mengklaimnya:

| Tidak tersedia | Catatan |
|---|---|
| Membaca riwayat chat lain lewat Bot API | Tidak mungkin tanpa sesi akun pengguna. Blok surface memberi tahu model jangkauan sebenarnya |
| Mengirim pesan sebagai akun pengguna | Tidak ada tool yang menerima session string; sesi per-client dihapus |
| Menjadwalkan pesan sekali jalan pada waktu tertentu | Pengingat ada; pengiriman terjadwal tidak |
| Membuat grup atau channel | Telegram tidak mengizinkan bot melakukan ini |
| Membaca riwayat sebuah channel | Batas Bot API yang sama |
| Mengakses internet dari sandbox Free atau Guard | Daytona berjalan dengan jaringan diblokir |
| Melewati 20 MB per unduhan berkas | Cap sisi bot Telegram |

---

Lanjut: [Paket dan Billing](05-paket-dan-billing.md).
