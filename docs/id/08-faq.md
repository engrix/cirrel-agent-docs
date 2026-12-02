# FAQ

Jawaban yang singkat karena jawaban jujurnya memang singkat. Di mana jawabannya "tidak" atau "belum",
itu dikatakan di kalimat pertama.

---

**Apa itu Cirrel?**

Agent manajemen untuk Telegram. Satu deployment melayani banyak akun, masing-masing dengan store,
memori, kuota, dan kreditnya sendiri. Ia menjawab pesan, memoderasi grup, menjalankan pekerjaan
terjadwal, dan meminta persetujuan sebelum melakukan apa pun yang tidak bisa dibatalkan.

---

**Sudah selesai?**

Belum. Versi 0.1.0, dalam beta, berjalan terhadap lalu lintas nyata di satu VPS. Defectnya
didaftarkan di [Batas](06-batas.md), termasuk dua belas test yang gagal.

---

**Bisa saya pakai sekarang?**

Buka [@cirrelbot](https://t.me/cirrelbot). Apakah Anda dilayani tergantung mode `CIRREL_ACCESS`
deployment. Pada mode `owner`, hanya operator dan admin yang disebut yang dilayani, dan selain itu
menerima satu penolakan.

---

**Berapa biayanya?**

Empat paket dalam Telegram Stars, mingguan: Free 0, Guard 100, Pro 250, Bundle 300. Satu kredit adalah
satu panggilan model. Rincian, dan tiga kuota yang ditampilkan tapi tidak pernah dimeter, ada di
[Paket dan Billing](05-paket-dan-billing.md).

---

**Apakah diperpanjang otomatis?**

Tidak. Satu pembayaran langganan membeli tujuh hari. Saat minggu berakhir tenant kembali ke Free.
Tidak ada metode pembayaran tersimpan dan tidak ada tagihan berulang.

---

**Apa yang terjadi bila kredit habis?**

Giliran berhenti dengan pesan yang menyebut waktu reset. Tidak ada yang menurun diam-diam dan tidak
ada yang dipotong. Kredit reset harian.

---

**Bisakah ia membaca chat saya yang lain?**

Hanya chat yang sudah dimasuki bot, dan hanya lewat Bot API. Ia tidak bisa membaca chat yang belum
pernah dimasukinya, dan tidak bisa bertindak sebagai akun pengguna Anda. Sebelum setiap giliran agent
diberi tahu di surface mana ia berada dan apa yang sebenarnya bisa dijangkau surface itu, karena build
sebelumnya memberi tahu seorang client bahwa ia tidak bisa melihat chat lain padahal tool-nya tersedia.

---

**Bisakah ia mengirim pesan sebagai saya?**

Tidak. Sesi Telethon per-client dihapus atas keputusan owner. Tidak ada tool yang menerima session
string dan tidak ada sesi yang disimpan.

---

**Apa yang terjadi bila ia tidak yakin?**

Retrieval mengembalikan salah satu dari empat status dan dua di antaranya kegagalan. `FAILED` berarti
mesin buktinya rusak; `KB_MISS` berarti korpus tidak punya kecocokan. Tidak satu pun berubah menjadi
jawaban. Bila sebuah angka tidak bisa dibaca dari tool, berkas, atau query, jawabannya adalah bahwa
nilai itu tidak bisa ditentukan.

---

**Bisakah ia berbohong tentang apa yang dilakukannya?**

Bisa, dalam arti bahwa model bahasa mana pun bisa menghasilkan kalimat yang salah. Yang dilakukan
arsitektur ini adalah membuat kebohongan tertentu menjadi mahal. Sebuah tulisan harus dibaca ulang
sebelum dilaporkan. Klaim memori menuntut kutipan verbatim yang diperiksa secara mekanis oleh store.
Rantai audit mencatat panggilan tool, bukan deskripsi model tentangnya.

---

**Untuk apa rantai auditnya?**

Untuk menjawab "apa yang dilakukannya selama saya pergi" dengan fakta alih-alih ringkasan yang
ditulis model yang sama yang bertindak. Trigger menolak `UPDATE` dan `DELETE`, setiap baris menyimpan
hash baris sebelumnya, dan append memegang advisory lock sehingga dua proses tidak bisa bercabang
rantai.

Satu catatan: lapisan yang menulis root rantai ke luar database hanya berjalan ketika operator
memanggilnya. Tidak ada timer. Itu dinyatakan di [Fitur](03-fitur.md).

---

**Berfungsi di grup?**

Ya. Aksi moderasi menuntut paket Guard. Di grup agent tahu ia berada di surface grup, yang mengubah apa
yang dianggapnya terjangkau.

---

**Bahasa apa saja?**

Sembilan: Inggris, Indonesia, Tionghoa, Jepang, Korea, Spanyol, Jerman, Prancis, dan Other. Secara
internal model bekerja dalam bahasa Inggris dan memirror bahasa Anda di jawaban. Setelan bahasa
disimpan per tenant.

---

**Bisakah saya menjalankan deployment sendiri?**

Produknya closed source. Repo ini adalah dokumentasi. Bentuk deployment-nya dua service systemd dan
satu database PostgreSQL di satu VPS, dijelaskan di [Arsitektur](07-arsitektur.md).

---

**Ada API-nya?**

Tidak ada API publik. Ada Mini App yang dilayani proses ops dan ops console di localhost, keduanya
internal bagi deployment.

---

**Bagaimana dengan versi web atau Discord?**

Belum dibangun. Kontraknya ada di `agent/ports.py` dan namespace tool `discord_` direservasi, tapi
tidak ada implementasi. Apa pun yang menggambarkannya sebagai tersedia itu keliru.

---

**Bagaimana pengujiannya?**

251 berkas test, dijalankan terhadap instance PostgreSQL 16 sungguhan dengan pgvector. Eksekusi penuh
terakhir: 3146 lulus, 12 gagal, 4 di-skip, 1 xfailed, 735 subtest, dalam 25 menit 37 detik. GitHub
Actions menjalankan suite yang sama pada setiap push. Tidak ada line coverage yang dikonfigurasi, jadi
tidak ada persentase coverage yang dikutip di mana pun.

---

**Mengapa ada test yang gagal di produk yang Anda pamerkan?**

Karena alternatifnya adalah menyembunyikannya. Ke-12-nya adalah gate test yang menangkap drift nyata:
hitungan tool yang basi di dokumen tier produk sendiri, seksi prompt yang tumbuh melewati baseline, dan
modul di zona bahaya ukuran tanpa alasan tercatat. Semuanya didaftarkan dengan nama di
[Batas](06-batas.md).

---

**Apa bagian tersulit dari sistem ini?**

Gerbangnya. Memutuskan apakah sebuah aksi bisa dibalik adalah masalah klasifikasi atas nama tool dan
argumennya, dan salah di satu arah berarti pengguna kehilangan data sementara salah di arah lain
berarti produknya tidak bisa dipakai. Itulah sebabnya classifier di jalur bot tidak menerima masukan
model sama sekali, dan mengapa jalur CLI menggabungkan opini model dengan `worst()` alih-alih
mempercayainya.

---

**Di mana saya melaporkan bug?**

Kesalahan dokumentasi: buka issue di repo ini. Dukungan produk: [@engrix](https://t.me/engrix).
Pertanyaan pembayaran: `/paysupport` di dalam bot.

---

Kembali ke: [README](../../README.id.md) · [Arsitektur](07-arsitektur.md)
