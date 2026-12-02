# Apa Itu Cirrel

Cirrel adalah agent manajemen multi-tenant yang berjalan di Telegram. Ia menjawab pesan,
memoderasi grup, menjalankan pekerjaan terjadwal, dan meminta persetujuan sebelum melakukan apa pun
yang tidak bisa dibatalkan.

Dibangun untuk satu operator yang melayani banyak akun dari satu deployment. Ini produk dengan
batas yang jelas: framework chatbot, aplikasi pendamping, dan asisten serba-bisa adalah tiga hal
berbeda, dan tidak satu pun dari ketiganya adalah Cirrel.

---

## 1. Satu deployment, banyak akun

Setiap akun adalah **tenant**. Satu tenant memiliki store, memori, preferensi bahasa, kuota, kredit,
dan baris auditnya sendiri. Deployment melayani semuanya dari satu database PostgreSQL dan satu
pasang proses.

Ada tiga jenis principal, dan perbedaannya penting karena menentukan apa yang bisa dijangkau oleh
sebuah pesan:

| Principal | Siapa | Jangkauan |
|---|---|---|
| Owner | Operator deployment, ditunjuk `CIRREL_OWNER_ID` | Tenant-nya sendiri, plus operasi deployment-global yang tidak bisa dipanggil tenant lain |
| Admin | Ditunjuk di `CIRREL_ADMIN_IDS` | Tenant-nya sendiri, di kedua mode akses |
| Client | Semua pengirim lain | Hanya tenant-nya sendiri |

Owner adalah **salah satu pengguna produk**, bukan subjek produk. Persona, bahasa, dan batas
berasal dari konfigurasi tenant itu sendiri, tidak pernah dari fakta bahwa seseorang memiliki
server.

Mode akses dipilih sekali saat boot lewat `CIRREL_ACCESS`:

| Mode | Perilaku |
|---|---|
| `owner` (default) | Hanya owner yang dilayani. Deployment privat berperilaku persis seperti sebelumnya |
| `public` | Setiap pengirim dilayani sebagai client-nya sendiri |

Admin dilayani di kedua mode dan tetap merupakan client: ia tidak punya jalan ke data owner.

---

## 2. Yang bisa dilakukannya

| Kemampuan | Rincian |
|---|---|
| Bercakap | Multi-giliran, 32 giliran riwayat pada commit `173fff3`, draft streaming langsung, rendering kaya dengan tabel, task list, LaTeX, dan blok kode |
| Menangani media | Membaca foto sampai 6 MB, voice note sampai 12 MB, PDF sampai 20 MB; menghasilkan gambar dan voice note dalam batas harian |
| Mengoperasikan Telegram | Kirim, edit, hapus, pin, reaksi, forward, poll, media group, venue, kontak, dadu, widget, managed bot, pembayaran Stars |
| Memoderasi | Ban, mute, warn, hapus, captcha, join request — pada Guard ke atas |
| Mencari di web | Empat tool dengan fallback berlapis: search, fetch, map, crawl |
| Mencari di korpus Anda | Retrieval hibrida leksikal dan semantik atas dokumen yang Anda kendalikan, dengan empat status hasil eksplisit |
| Mengingat | Klaim durable, masing-masing bersandar pada kutipan verbatim, dengan lineage dan supersession |
| Menjadwalkan | Pengingat, ringkasan pagi, aturan broadcast, aturan automation, ekspor riwayat |
| Menjalankan kode | Eksekusi ter-sandbox: Daytona tanpa jaringan pada Free dan Guard, E2B dengan jaringan pada Pro dan Bundle |
| Menampilkan keadaannya | Mini App Telegram untuk paket, penggunaan, persona, memori, dan workflow; ops console di localhost untuk approval dan audit |

Inventaris lengkapnya ada di [Kemampuan](04-kemampuan.md).

---

## 3. Tiga hal yang ditolaknya

Ini ditegakkan di kode.

### Mengarang hasil pencarian

Retrieval mengembalikan salah satu dari empat status, dan dua di antaranya adalah kegagalan:

| Status | Arti |
|---|---|
| `FAILED` | Mesin bukti itu sendiri rusak |
| `KB_MISS` | Korpus tidak punya kecocokan |
| `HIT_WEAK` | Hanya bukti leksikal, tanpa konfirmasi semantik |
| `HIT` | Di-rerank, dengan sitasi `[K1]…[KN]` |

`FAILED` bukan `KB_MISS`. Tidak satu pun berubah menjadi jawaban. Hasil web tidak pernah dimasukkan
ke korpus, sehingga halaman basi tidak bisa diam-diam menjadi "dokumen Anda sendiri".

### Mengklaim memori yang tidak ditulisnya

`memory_write_claim` menuntut **kutipan verbatim** dari sumbernya. Store menolak secara mekanis
kutipan yang bukan substring persis. Mengatakan "saya akan ingat itu" tanpa memanggil tool adalah
klaim yang arsitekturnya dibuat sulit untuk dibuat.

Saat sebuah fakta berubah, klaim baru **menggantikan** klaim lama di tempatnya, bukan menambahkan
kembaran yang bertentangan. `memory_explain` menunjukkan asalnya: kutipan, handle bukti, kapan
pertama terlihat, dan apa yang menggantikannya.

### Menaksir berapa lama pekerjaan akan selesai

Tidak ada tool di sistem ini yang mengukur durasi. Taksiran waktu apa pun akan dikarang, jadi agent
menyatakan apa yang sedang dikerjakannya sekarang alih-alih menebak kapan selesai.

---

## 4. Yang secara sengaja bukan dirinya

| Bukan ini | Alasannya |
|---|---|
| Produk pendamping atau persona | Tidak ada lapisan kepribadian, tidak ada karakter, tidak ada permukaan "ngobrol dengan AI". Prompt mendefinisikan sikap dan membiarkan karakter tidak didefinisikan |
| Agent otonom yang langsung bertindak | Mode default berhenti pada apa pun yang tidak bisa dibatalkan. Otonomi adalah setelan yang dinyalakan operator dengan sengaja |
| Platform | Tidak ada adapter web, tidak ada adapter Discord, tidak ada adapter WhatsApp. Kontraknya ada; implementasinya tidak |
| Framework untuk developer lain | Ini satu produk dengan satu operator. Tidak ada plugin API dan tidak ada SDK |
| Pengganti moderator manusia | Ia menangani moderasi rutin dan mengeskalasi sisanya. Ia tidak memutus sengketa |

---

## 5. Keadaan sekarang

Versi 0.1.0, dalam beta.

Basis kodenya 350 modul Python dan 65.780 baris di backend, 69 berkas frontend yang dilacak dan
37.113 baris, serta 240 berkas test dan 56.025 baris. Suite berjalan 3146 test lulus dan 12 gagal.
Nol dependency runtime wajib: VPS 1 GB menjalankan `python run.py` tanpa `pip install`.

Apa yang sudah selesai dan apa yang belum dinyatakan per fitur di [Fitur](03-fitur.md), dan
defectnya disebutkan di [Batas](06-batas.md).

---

Lanjut: [Mulai Pakai](02-mulai-pakai.md).
