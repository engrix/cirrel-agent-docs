# Kemampuan

Cirrel punya **100 aksi yang bisa dipanggil**: 96 tool registry plus 4 tawaran route-only, di 8 domain dan
30 laci, dengan 11 tersedia di setiap permintaan.

Angka itu dijaga secara mekanis. Ada test yang memastikan setiap tool terdaftar punya baris di tabel tier,
dan ketidakcocokan hitungan menggagalkan suite-nya.

Itu **tidak** berarti model melihat 100 tool di tiap permintaan. Dia melihat **11**, dan membuka sisanya
sesuai kebutuhan.

---

## Kenapa laci ada

Menumpahkan 96 skema tool ke setiap permintaan menimbulkan masalah yang terukur: model memilih tool yang
lebih buruk. Bukan karena dia bingung, tapi karena 96 nama yang mirip bersaing untuk perhatian dan dia mulai
mencocokkan kata alih-alih operasi yang dia butuhkan.

Jadi registry-nya disusun dalam **tiga lapis**:

```
DOMAIN      sekumpulan pekerjaan terkait    "ubah chat ini"
  CATEGORY    satu laci di dalam domain      "message_write"
    CHILD       satu aksi yang bisa dipanggil "telegram_pin_message"
```

- Model selalu melihat 8 domain, masing-masing dengan petunjuk satu baris *kapan memakainya*.
- Dia memanggil `tool_open_group` dengan sebuah domain → dapat kategori-kategorinya beserta petunjuknya.
- Dia memanggil `tool_open_group` lagi dengan sebuah kategori → sampai 5 tool konkret jadi terlihat **di
  panggilan berikutnya di giliran yang sama**.
- Lacinya meluruh: laci yang dibuka tapi tidak dipakai menutup otomatis setelah beberapa putaran, dan
  hasilnya membawa hitungan mundur supaya model bisa merencanakan sekitarnya.

`assert_registry_is_complete()` jalan saat import dan gagal keras kalau ada tool registry yang tidak masuk
laci mana pun dan bukan core, jadi taksonominya tidak bisa melenceng dari registry.

### 11 tool always-on

Tersedia di setiap permintaan tanpa laci:

| Tool | Kenapa core |
|---|---|
| `web_search` | Fakta terkini adalah kebutuhan paling umum; menyembunyikannya di balik laci menghidupkan lagi bug "tidak bisa mencari apa pun" |
| `web_fetch` | Tindak lanjut alami dari pencarian |
| `media_recall` | Membaca ulang foto sebelumnya adalah kemampuan core, bukan laci |
| `media_generate_image` | Route-only, tapi core: generasi adalah aksi tingkat atas |
| `media_speak_aloud` | Route-only, alasan sama |
| `interaction_ask_user` | Route-only. Menanyakan satu pertanyaan dengan tombol tidak boleh menuntut membuka laci |
| `reminder_schedule` / `reminder_list` / `reminder_cancel` | Dipakai terus-menerus dan generik lintas domain |
| `skill_load` | Playbook adalah data. Loader-nya harus terjangkau atau model mengaku prosedur terdokumentasi tidak ada |
| `memory_write_claim` | Sengaja core. Akar masalah defect "catatan kosong" dulu adalah tidak ada penulis yang terjangkau sama sekali |

`memory_explain` dan `memory_get` adalah saudara read-only, jadi mereka tinggal di laci `memory_claims`
alih-alih memakan slot core.

---

## 8 domain

| Domain | Kapan ini tempat yang tepat | Laci |
|---|---|---|
| **telegram** | Klien minta lo mengubah percakapan yang sedang lo jalani: pin harganya, react, betulkan typo lo sendiri, cek siapa yang mengurus grup ini. Membuat bot milik klien di bawah bot manajer ini juga di sini. Dibatasi ke chat ini dan akun bot itu sendiri | 20 |
| **generation** | Jawabannya butuh gambar atau voice note yang belum ada, dibuat dari deskripsi di giliran ini. Byte baru, bukan mengedit foto yang sudah dikirim klien | 1 |
| **web** | Sebuah fakta mungkin berubah sejak terakhir lo lihat. Saat memori saja akan jadi tebakan, keluar dan kembali dengan sumber | 2 |
| **retrieval** | Pertanyaannya soal sesuatu yang klien ini berikan atau konfirmasi: daftar harga mereka, catatan yang ditandatangani, keputusan dari rapat sebelumnya. Korpus tertutup dan tepercaya — meleset berarti meleset, bukan ditebak lewat web | 1 |
| **interaction** | Lo kurang satu detail dan hanya klien yang bisa memberikannya, atau sebuah pilihan memang miliknya | 1 |
| **memory** | Klien ingin lo kembali lagi nanti, pada tanggal tertentu atau setelah jeda, tanpa diminta lagi | 2 |
| **account** | Data profil klien sendiri: timezone, nama tampilan, jam yang membuat "hari ini" jadi nyata | 1 |
| **execution** | Sebuah klaim butuh perintah nyata untuk membuktikannya: periksa file, jalankan skrip pendek, cek paket, ambil halaman dengan internet keluar | 2 |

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

### Salin dan hapus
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
`telegram_get_chat_share_theme_backdrops` · `telegram_set_bot_commands` *(owner-only)* ·
`telegram_set_bot_name` *(owner-only)* · `telegram_set_bot_description` *(owner-only)*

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

Jumlah registry per domain, diukur dengan mengimpor registry (`tools/_registry.py` + `tools/groups.py`):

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
`interaction_ask_user` — yang route-only, jadi dia menyumbang nol tool registry meski tetap tawaran nyata.

---

## Tier: siapa boleh memanggil apa

Dua sumbu yang independen:

**Access tier** — paket mana yang boleh memakai tool-nya. Dibaca langsung dari `ToolSpec.min_plan`. Dalam
praktik hanya dua nilai yang dipakai: `free` dan `guard`. Tidak ada tool khusus `pro` atau `bundle`. Tool
bertanda `admin-owner` ditolak untuk setiap klien yang dilayani, terlepas dari paketnya, karena mutasinya
mempengaruhi token bot seluruhnya:

```
telegram_set_bot_commands · telegram_set_bot_name · telegram_set_bot_description
```

**Exposure tier** — kapan skemanya mencapai model: `ALWAYS_ON` (11), anak laci (94 tool registry + 3 nama
route-only), `ROUTE_ONLY` (4), atau `CONDITIONAL_TOOLS` (1: `proactive_resolve`, hanya ditawarkan di giliran
yang memang punya handoff untuk diselesaikan).

Tool `free` tetap bisa tidur di dalam laci. Tool `admin-owner` tetap punya exposure tier. Dua sumbu itu
tidak saling menyiratkan.

---

## Yang tidak bisa dilakukan tool-nya

| Tidak bisa | Kenapa |
|---|---|
| Menerima argumen `profile_id` | Transport yang menempelkan `ProfileContext`. Tool yang menerima profile id bisa mengirim sebagai identitas yang salah — kelas bug terburuk di agent multi-identitas |
| Menyimpan session Telethon dari klien | Dihapus atas keputusan pemilik. Tidak ada tool yang menerima session string, tidak ada yang disimpan |
| Membaca data tenant lain | Store-nya resolve lewat tenant giliran yang sedang berjalan. Korpus RAG-nya tambahan punya row-level security dengan tenant GUC |
| Mengirim broadcast di luar kuotanya | Broadcast bermeter per paket dengan clamp rate agregat |
| Mengubah kebijakan atau kredensialnya sendiri | Protected path butuh pemilik, dan method internal-harm ditolak deployment-wide |
| Menjangkau chat yang bot-nya belum pernah ditambahkan | Fakta platform, bukan keterbatasan untuk diakali. Blok `[SURFACE]` memberi tahu model jangkauan sebenarnya tiap giliran, termasuk celahnya |

---

## Tawaran route-only

Empat tool dirakit di luar registry `ToolSpec` tapi tetap tawaran nyata untuk model:

| Tool | Fungsinya |
|---|---|
| `tool_open_group` | Pembukaan laci dua tahap. Enum-nya gabungan nama domain dan kategori |
| `interaction_ask_user` | Mengirim pertanyaan dengan tombol. Timeout 90 detik |
| `media_generate_image` | Menghasilkan byte gambar lewat provider media, lalu mengirimnya |
| `media_speak_aloud` | Sama untuk voice note |

Mereka tidak membawa `min_plan`, jadi keempatnya gratis.

---

## Memverifikasi angka ini sendiri

Dari repo produk:

```bash
python -c "import sys; sys.path.insert(0,'backend/src')
from cirrel.tools import _registry as R, groups as G
print(len(R.BY_NAME), len(G.GROUPS), len(G.DOMAINS), len(G.ALWAYS_ON))"
```

Hasilnya `96 30 8 11`. Kalau yang keluar angka lain, halaman ini sudah basi.

---

Lanjut: [Paket dan Billing](05-paket-dan-billing.md).
