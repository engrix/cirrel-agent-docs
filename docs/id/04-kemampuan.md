# Kemampuan

> **Status:** current
> **Diverifikasi terhadap:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sumber:** `backend/src/cirrel/tools/_registry.py`, `tools/groups.py`,
> `tools/drawer_copy.py`, `tools/_spec.py`, `tools/telegram/*`, `tools/web/`, `tools/retrieval/`,
> `tools/generation/`, `tools/memory/`, `tools/execution/`, `tools/profile/`
> **Angka live:** dibaca dengan mengimpor registry — 96 tool registry + 4 route-only = **100 aksi yang
> bisa dipanggil**, 8 domain, 30 laci, 11 selalu aktif.

---

## Angkanya, dan apa yang bukan artinya

Cirrel punya **100 aksi yang bisa dipanggil**. Angka itu nyata dan dijaga mekanis: ada tes yang
memastikan setiap tool terdaftar punya baris di tabel tier, dan selisih hitungan menggagalkan suite.

Tapi itu **bukan** berarti model melihat 100 tool di setiap request. Dia melihat **11**, dan membuka
sisanya sesuai kebutuhan. Perbedaan itulah inti desainnya, dan layak dipahami sebelum membaca
inventarisnya.

---

## Kenapa laci ada

Menumpuk 96 schema tool ke setiap request menimbulkan masalah yang terukur: model memilih tool yang
lebih buruk. Bukan karena dia bingung, tapi karena 96 nama yang mirip berebut perhatian dan model mulai
mencocokkan kata alih-alih operasi yang dia butuhkan.

Jadi registry-nya disusun dalam **tiga lapis**:

```
DOMAIN      sekelompok pekerjaan serumpun     "ubah chat ini"
  CATEGORY    satu laci di dalam domain        "message_write"
    CHILD       satu aksi yang bisa dipanggil   "telegram_pin_message"
```

- Model selalu melihat 8 domain, masing-masing dengan petunjuk satu baris *kapan memakainya*.
- Dia memanggil `tool_open_group` dengan sebuah domain → dapat kategori-kategorinya beserta petunjuknya.
- Dia memanggil `tool_open_group` lagi dengan sebuah kategori → sampai 5 tool konkret terlihat **di
  panggilan berikutnya di giliran yang sama**.
- Laci menua: laci yang dibuka tapi tidak dipakai menutup otomatis setelah beberapa ronde, dan hasilnya
  membawa hitung mundur supaya model bisa merencanakan sekitarnya alih-alih terkejut.

`assert_registry_is_complete()` jalan saat import dan gagal keras kalau ada tool registry yang tidak
masuk laci mana pun dan bukan core. Taksonominya tidak bisa melenceng diam-diam dari registry.

### 11 tool yang selalu aktif

Ini tersedia di setiap request tanpa laci:

| Tool | Kenapa core |
|---|---|
| `web_search` | Fakta terkini adalah kebutuhan paling umum; menyembunyikannya di laci mengulang bug "tidak bisa mencari apa pun" |
| `web_fetch` | Tindak lanjut alami dari pencarian |
| `media_recall` | Membaca ulang foto lama adalah kemampuan dasar, bukan isi laci |
| `media_generate_image` | Route-only, tapi core: pembuatan media adalah aksi tingkat atas |
| `media_speak_aloud` | Route-only, alasan sama |
| `interaction_ask_user` | Route-only. Menanyakan satu hal dengan tombol tidak boleh menuntut membuka laci |
| `reminder_schedule` / `reminder_list` / `reminder_cancel` | Dipakai terus-menerus dan generik lintas domain |
| `skill_load` | Playbook adalah data. Loader-nya harus terjangkau atau model akan mengklaim prosedur terdokumentasi tidak ada |
| `memory_write_claim` | **Sengaja core.** Akar defect "catatan kosong" dulu adalah tidak ada penulis yang bisa dipanggil sama sekali |

`memory_explain` dan `memory_get` adalah saudara read-only, jadi mereka tinggal di laci `memory_claims`
alih-alih memakan slot core.

---

## 8 domain

| Domain | Kapan ini tempat yang benar | Laci |
|---|---|---|
| **telegram** | Client minta lo mengubah percakapan yang sedang lo jalani: pin harganya, react balasannya, perbaiki typo lo sendiri, cek siapa yang mengurus grup ini. Membuat bot milik client di bawah bot manajer ini juga di sini. Cakupannya chat ini dan akun bot sendiri | 20 |
| **generation** | Jawabannya butuh gambar atau voice note yang belum ada, dibuat dari deskripsi di giliran ini. Byte baru, bukan mengedit foto yang client sudah kirim | 1 |
| **web** | Sebuah fakta mungkin sudah berubah sejak terakhir lo lihat. Saat memori saja akan jadi tebakan, keluar dan kembali dengan sumber | 2 |
| **retrieval** | Pertanyaannya soal sesuatu yang client ini berikan atau konfirmasi: daftar harganya, catatan yang ditandatangani, keputusan dari rapat sebelumnya. Korpus tertutup yang dipercaya — meleset ya meleset, bukan tebakan web | 1 |
| **interaction** | Lo kurang satu detail dan hanya client yang bisa memberikannya, atau pilihannya memang milik dia | 1 |
| **memory** | Client ingin lo kembali lagi nanti, di tanggal tertentu atau setelah jeda, tanpa diminta lagi | 2 |
| **account** | Data profil client sendiri: timezone, nama tampilan, jam yang membuat "hari ini" jadi nyata | 1 |
| **execution** | Sebuah klaim butuh command nyata untuk membuktikannya: periksa file, jalankan skrip pendek, cek paket, ambil halaman dengan internet keluar | 2 |

---

## Inventaris: telegram (75 aksi, 20 laci)

### Pesan yang lo tulis
`telegram_pin_message` · `telegram_react_to_message` · `telegram_edit_bot_message` ·
`telegram_delete_bot_message` · `telegram_send_rich_text` · `telegram_send_effect` ·
`telegram_edit_bot_message_rich` · `telegram_send_ephemeral`

### Pengiriman media
`telegram_send_media` · `telegram_send_media_group` · `telegram_edit_media` ·
`telegram_send_venue` · `telegram_send_location` · `telegram_send_contact` ·
`telegram_send_dice` · `telegram_send_document`

### Copy dan hapus
`telegram_forward_message` · `telegram_copy_message` · `telegram_forward_messages` ·
`telegram_copy_messages` · `telegram_delete_messages` · `telegram_delete_reaction` ·
`telegram_unpin_all`

### Poll
`telegram_send_poll` · `telegram_stop_poll`

### File dan konteks media
`telegram_get_file` · `telegram_user_profile_photos` · `telegram_user_profile_audios`

### Moderasi *(Guard ke atas)*
`guard_ban` · `guard_unban` · `guard_mute` · `guard_unmute` · `guard_warn` · `guard_delete` ·
`guard_captcha_toggle`

### Dump *(Guard ke atas)*
`telegram_dump_history` · `telegram_dump_job_status`

### Widget
`telegram_send_widget` · `telegram_send_shared_widget` · `telegram_edit_widget_data` ·
`telegram_edit_shared_widget_data`

### Identitas bot
`telegram_bot_info` · `telegram_chat_info` · `telegram_menu_button` · `telegram_get_unique_gift` ·
`telegram_get_chat_share_theme_backdrops` · `telegram_set_bot_commands` *(khusus pemilik)* ·
`telegram_set_bot_name` *(khusus pemilik)* · `telegram_set_bot_description` *(khusus pemilik)*

### Fakta Bot API (read-only)
`telegram_get_me` · `telegram_get_my_star_balance` · `telegram_get_star_transactions` ·
`telegram_get_available_gifts` · `telegram_get_my_default_administrator_rights` ·
`telegram_get_chat_menu_button` · `telegram_get_chat_administrators` ·
`telegram_get_chat_member_count` · `telegram_get_chat_member` ·
`telegram_get_user_profile_photos` · `telegram_get_user_profile_audios` ·
`telegram_get_forum_topic_icon_stickers` · `telegram_get_user_gifts` · `telegram_get_chat_gifts` ·
`telegram_get_user_chat_boosts` · `telegram_get_business_connection` ·
`telegram_business_connection_status` · `telegram_bot_capabilities` · `telegram_send_bot_message`

### Managed bot *(Guard ke atas)*
`telegram_manage_bot_status` · `telegram_manage_bot_link`

### Pembayaran
`telegram_create_invoice_link` · `telegram_send_invoice` · `telegram_star_balance` ·
`telegram_star_transactions` · `telegram_available_gifts`

---

## Inventaris: sisanya (21 tool registry + 4 route-only)

Hitungan registry per domain, diukur dengan mengimpor registry (`tools/_registry.py` + `tools/groups.py`):

| Domain | Tool registry | Laci |
|---|---|---|
| telegram | 75 | 20 |
| memory | 5 | 2 (`memory_claims`, `memory_reminders`) |
| web | 4 | 2 (`web_search_fetch`, `web_map_crawl`) |
| retrieval | 4 | 1 (`retrieval_corpus`) |
| account | 3 | 1 (`account_profile`) |
| execution | 2 | 2 (`execution_bash`, `execution_workspace`) |
| generation | 1 | 1 (`generation_visual`) |
| core (tanpa laci) | 2 | — |
| **total** | **96** | **30** |

### Web (4)
`web_search` · `web_fetch` · `web_map` · `web_crawl`

### Retrieval (4)
`rag_search` · `rag_get_chunk` · `rag_ingest_document` · `rag_forget_document`

### Memori dan pengingat (5)
`memory_explain` · `memory_get` (read-only, laci `memory_claims`) ·
`reminder_schedule` · `reminder_list` · `reminder_cancel` (laci `memory_reminders`)

### Generation (1 registry + 2 route-only)
`media_recall` (registry) · `media_generate_image` · `media_speak_aloud` (route-only)

### Execution (2)
`execution_run_bash` · `execution_workspace`

### Account (3)
`profile_get` · `profile_set_timezone` · `profile_set_name`

### Core tanpa laci (2)
`memory_write_claim` · `skill_load`

### Route-only (4)
`interaction_ask_user` · `media_generate_image` · `media_speak_aloud` · `tool_open_group`

Domain `interaction` punya satu laci (`interaction_decision`) yang anak satu-satunya adalah
`interaction_ask_user` — yang route-only, jadi dia menyumbang nol tool registry meski tetap merupakan
penawaran nyata.

---

## Tier: siapa boleh memanggil apa

Dua sumbu independen, sering tertukar:

**Tier akses** — paket mana yang boleh memakai tool itu. Dibaca live dari `ToolSpec.min_plan`. Dalam
praktik hanya dua nilai yang dipakai: `free` dan `guard`. Tidak ada tool khusus `pro` atau `bundle`.
Tool bertanda `admin-owner` ditolak untuk setiap client yang dilayani, terlepas dari paketnya, karena
mutasinya berdampak ke seluruh token bot:

```
telegram_set_bot_commands · telegram_set_bot_name · telegram_set_bot_description
```

**Tier eksposur** — kapan schema-nya mencapai model: `ALWAYS_ON` (11), anak laci (94 tool registry + 3
nama route-only), `ROUTE_ONLY` (4), atau `CONDITIONAL_TOOLS` (1: `proactive_resolve`, hanya ditawarkan
di giliran yang memang punya handoff untuk diselesaikan).

Tool `free` tetap bisa tidur di laci. Tool `admin-owner` tetap punya tier eksposur. Dua sumbu itu tidak
saling menyiratkan.

---

## Yang sengaja tidak bisa dilakukan tool-nya

Layak dinyatakan, karena "100 tool" mengundang asumsi yang salah:

| Tidak bisa | Kenapa |
|---|---|
| Menerima argumen `profile_id` | Transport yang menempelkan `ProfileContext`. Tool yang menerima profile id bisa mengirim sebagai identitas yang salah — kelas bug terburuk di agent multi-identitas |
| Menyimpan session Telethon dari client | Dihapus atas keputusan pemilik. Tidak ada tool yang menerima session string, tidak ada yang disimpan |
| Membaca data tenant lain | Store diselesaikan lewat tenant giliran yang sedang berjalan. Korpus RAG tambahan punya row-level security dengan GUC tenant |
| Mengirim broadcast di luar kuotanya | Broadcast bermeter per paket dengan clamp rate agregat |
| Mengubah policy atau kredensialnya sendiri | Protected path butuh pemilik, dan method internal-harm ditolak deployment-wide |
| Menjangkau chat yang bot-nya tidak pernah ditambahkan | Itu fakta platform, bukan keterbatasan untuk diakali. Blok `[SURFACE]` memberi tahu model jangkauan sebenarnya tiap giliran, termasuk celahnya |

---

## Penawaran route-only

Empat tool dirakit di luar registry `ToolSpec` tapi tetap penawaran nyata ke model:

| Tool | Fungsinya |
|---|---|
| `tool_open_group` | Pembukaan laci dua tahap. Enum-nya gabungan nama domain dan kategori |
| `interaction_ask_user` | Mengirim pertanyaan bertombol. Timeout 90 detik, karena tombol yang memblokir worker selama empat menit lebih buruk daripada yang kedaluwarsa |
| `media_generate_image` | Menghasilkan byte gambar lewat provider media, lalu mengirimnya |
| `media_speak_aloud` | Sama, untuk voice note |

Mereka tidak membawa `min_plan`, jadi keempatnya free.

---

## Cara memverifikasi angka-angka ini sendiri

Dari repo produk:

```bash
python -c "import sys; sys.path.insert(0,'backend/src')
from cirrel.tools import _registry as R, groups as G
print(len(R.BY_NAME), len(G.GROUPS), len(G.DOMAINS), len(G.ALWAYS_ON))"
```

Kalau hasilnya bukan `96 30 8 11`, dokumen ini basi dan harus diperbarui — dan itulah jenis klaim yang
memang seharusnya bisa diperiksa.

---

Lanjut: [Paket dan billing](05-paket-dan-billing.md).
