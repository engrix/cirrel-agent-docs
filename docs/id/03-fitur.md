# Fitur

Setiap baris membawa status. "Didukung" dan "berfungsi hari ini" adalah dua pernyataan berbeda, dan
perbedaannya adalah inti halaman ini.

| Status | Arti |
|---|---|
| **live** | Berjalan di produksi dan diuji lalu lintas nyata |
| **gated** | Terimplementasi dan teruji, tapi prasyaratnya belum ada |
| **partial** | Berfungsi, dengan batasan yang disebutkan |
| **dormant** | Kodenya ada dan tidak terjangkau di bot yang berjalan |
| **absent** | Tidak diimplementasikan |

---

## Percakapan

| Fitur | Status | Catatan |
|---|---|---|
| Percakapan multi-giliran | live | 32 giliran riwayat di `173fff3`, dikompaksi setelahnya |
| Draft streaming | live | Edit dibatasi ≥1,5 detik dan ≥24 karakter |
| Rendering kaya | live | Tabel, task list, LaTeX, blok kode, spoiler, blockquote |
| Sembilan bahasa | live | `en, id, zh, ja, ko, es, de, fr, other`. Model selalu membaca Inggris dan memirror bahasa pengguna |
| Tombol untuk pertanyaan | live | `interaction_ask_user`, timeout 90 detik, lanjut bila kedaluwarsa |
| Mode respons | live | `/mode` memilih register, bukan kemampuan |
| Mode kontrol | live | `/controlmode` memilih `approval` atau `full_control` |

## Media

| Fitur | Status | Catatan |
|---|---|---|
| Membaca foto | live | Plafon 6 MB |
| Membaca voice note | live | Plafon 12 MB, ditranskripsi lewat gateway |
| Membaca PDF | live | Plafon 20 MB, cap unduhan sisi bot Telegram |
| Menghasilkan gambar | live | 1 kredit per panggilan, dimeter terhadap anggaran kredit harian |
| Menghasilkan voice note | live | 1 kredit per panggilan |
| Penanganan album | live | 10 foto, debounce 1,2 detik, satu jawaban untuk grupnya |
| Pengiriman dokumen | live | Lewat locker per tenant dengan kuota keras di jalur tulis |

## Operasi Telegram

| Fitur | Status | Catatan |
|---|---|---|
| Kirim, edit, hapus | live | |
| Pin, unpin | live | |
| Reaksi | live | Tool always-on |
| Forward, copy | live | |
| Poll | live | |
| Media group | live | |
| Venue, kontak, dadu | live | |
| Widget, shared widget, pesan ephemeral | live | Permukaan Bot API 10.4 |
| Managed bot | partial | Tool lifecycle ada; butuh flag managed-bot pada bot induk |
| Pembayaran Stars | live | Langganan mingguan dan paket kredit |
| Business connection | gated | Jalur kodenya ada; Secretary Mode belum dibuka untuk @cirrelbot |
| Chat Automation | gated | Ketergantungan rollout yang sama |
| Pesan bot-ke-bot | gated | Butuh flag BotFather |
| Guest mode | gated | Butuh flag BotFather |

## Moderasi

| Fitur | Status | Catatan |
|---|---|---|
| Ban, unban, mute, unmute, warn | live | Paket Guard ke atas |
| Hapus pesan | live | Paket Guard ke atas |
| Captcha bergabung | live | Paket Guard ke atas, dengan tabel cooldown |
| Persetujuan join request | live | Ditangani pada update masuk |
| Log moderasi lengkap | live | Ditulis ke `moderation_log`, tenant-scoped |

## Memori

| Fitur | Status | Catatan |
|---|---|---|
| Klaim durable | live | Menuntut kutipan verbatim, ditolak secara mekanis bila bukan |
| Lineage klaim | live | `memory_explain` menunjukkan kutipan, handle, kapan pertama terlihat, apa yang menggantikannya |
| Supersession | live | Fakta yang berubah menggantikan klaim lama di tempatnya |
| Memori percakapan | live | Per chat, diredaksi sebelum mencapai prompt |
| Recall episode | live | `media_recall` dan jalur episode RAG |
| Kompaksi menjadi klaim | dormant | Kompaksi menulis catatan dan satu episode, tidak pernah klaim. B-011 |

## Retrieval

| Fitur | Status | Catatan |
|---|---|---|
| Pencarian korpus | live | Hibrida leksikal (`tsvector` + GIN) dan semantik (pgvector + HNSW) |
| Empat status hasil eksplisit | live | `FAILED`, `KB_MISS`, `HIT_WEAK`, `HIT` |
| Sitasi | live | `[K1]…[KN]` |
| Ingest dan forget dokumen | live | Setiap perubahan diaudit |
| Pencarian web | live | Tavily, lalu Firecrawl, lalu fallback HTML |
| Fetch, map, crawl web | live | Dijaga SSRF di lapisan URL |
| Percepatan HNSW | partial | Index ada dan sehat; planner tidak memilihnya pada ukuran korpus sekarang. B-012 |

## Penjadwalan dan otomasi

| Fitur | Status | Catatan |
|---|---|---|
| Pengingat | live | Buat, daftar, batalkan |
| Ringkasan pagi | live | Digest terjadwal |
| Aturan broadcast | live | Bergerbang kuota per paket |
| Aturan automation | live | Bergerbang kuota, dengan hook eksekusi |
| Ekspor riwayat | live | Dump job, bergerbang kuota per paket |

## Eksekusi

| Fitur | Status | Catatan |
|---|---|---|
| Bash ter-sandbox | live | Daytona pada Free dan Guard tanpa jaringan; E2B pada Pro dan Bundle |
| Workspace persisten | live | 30 menit pada Free dan Guard, 60 menit pada Pro dan Bundle |
| Baca, tulis, daftar berkas | live | Hanya di dalam sandbox |
| Sesi PTY | live | Batas isolasi yang sama dengan bash |
| Internet di dalam sandbox | partial | Tersedia pada Pro dan Bundle. Kedua jalur pembuatan E2B mengirim `allow_public_traffic: False`, dan flag itu terbaca sebagai eksposur masuk, bukan keluar. **Belum terkonfirmasi** |

## Permukaan

| Fitur | Status | Catatan |
|---|---|---|
| Bot Telegram | live | Long polling secara default |
| Mode webhook | live | Fail-closed: tanpa `CIRREL_WEBHOOK_SECRET` ia tetap di long polling |
| Mini App | live | Paket, penggunaan, persona, memori, workflow |
| Ops console | live | `127.0.0.1:8787`, tidak pernah diekspos lewat Caddy |
| Adapter web | absent | Kontrak di `agent/ports.py` |
| Adapter Discord | absent | Namespace direservasi |
| WhatsApp, Instagram | absent | Belum diputuskan |

## Keamanan

| Fitur | Status | Catatan |
|---|---|---|
| Kartu approval pada aksi tak bisa dibalik | live | Mode default |
| Penggabungan risiko monoton | live | `worst(rule_based, llm_suggested)` di jalur CLI |
| Gerbang mesin-saja di jalur bot | live | `classify_tool_call` tidak menerima masukan LLM |
| Audit append-only dengan rantai hash | live | Trigger plus SHA-256 plus advisory lock |
| Pengiriman root audit | **dormant** | `ship_root` tidak punya pemanggil produksi dan tidak ada timer. Manual lewat `run.py audit` |
| Lanjut approval setelah restart | **dormant** | `resume_abandoned_approvals` hanya dipanggil test |
| Log aksi full-control | live | Setiap aksi tanpa kartu dicatat |
| Idempotensi keluar untuk balasan chat | **absent** | `finalize` mengirim langsung tanpa key. Penekanan duplikat hanya sisi masuk |
| Ops console melanjutkan jeda bot | **absent** | Kedua proses memakai store approval berbeda |

## Yang dihapus

| Fitur | Dihapus karena |
|---|---|
| Sesi Telethon per-client | Keputusan owner. Tidak ada sesi yang disimpan |
| Mode `uncensored` | Dilipat ke kontrak sikap default |
| Selektor kedalaman `quick` / `deep` | Ditarik; setiap giliran menjalankan direktif yang sama |
| Trial 3 hari | Diganti free pass 24 jam |
| Selektor `CIRREL_BACKEND` | PostgreSQL satu-satunya backend |
| Launcher `.bat` Windows | Deployment pindah ke VPS |

---

## Membaca baris dormant

Baris dormant bukan laporan bug. Ia komponen yang ada, teruji, dan tidak terjangkau bot yang berjalan.
Tiga di antaranya cukup penting untuk disebut:

**Pengiriman root audit.** Rantai hash bersifat append-only dan atomik. Lapisan keempat, menulis root
rantai ke luar database sehingga penulisan ulang seluruh tabel terdeteksi, hanya berjalan ketika
operator memanggilnya. Tanpa timer, penulisan ulang tabel penuh di antara dua pemanggilan manual tidak
akan tertangkap.

**Lanjut approval.** Jeda yang disetujui setelah proses restart tidak pernah dilanjutkan otomatis.
Fungsi pemulihannya ada dan test-nya lulus; tidak ada yang memanggilnya di produksi.

**Approval di ops console.** Console membaca tabel `approvals`; bot menulis `turn_checkpoints`.
Operator yang menjeda sebuah giliran melihat kartunya di Telegram dan tidak di console, dan
`/api/approve` terhadap checkpoint bot melempar `KeyError`.

---

Lanjut: [Kemampuan](04-kemampuan.md).
