# Apa Itu Cirrel

Cirrel adalah agent manajemen untuk Telegram. Dia bukan chatbot yang dipelihara buat hiburan: dia
mengerjakan pesan, grup dan tugas yang masuk ke satu akun Telegram, dan menyelesaikan bagian rutinnya
supaya pemilik akun tidak perlu menyentuhnya.

Dia jalan sebagai **[@cirrelbot](https://t.me/cirrelbot)**. Lo ngobrol dengannya di chat biasa. Dia bisa
membaca dan menulis di chat itu, mencari di web, mencari di dokumen lo sendiri, membuat gambar dan voice
note, menjadwalkan pengingat, menjalankan perintah di sandbox, dan memoderasi grup.

Dibuat dan dijalankan oleh **Engrix**.

---

## Desainnya

Satu kalimat membentuk seluruh produknya:

> Biarkan pemiliknya pergi tujuh hari, kembali, baca ringkasan audit — dan tidak menemukan satu pun
> tindakan yang dia sendiri tidak akan lakukan.

Empat sifat mengikuti dari situ.

### 1. Kode yang memegang urutan operasi, bukan model

Sebuah pesan tidak langsung masuk ke model bahasa yang lalu memutuskan mau diapakan. Pesan itu melewati
pipeline tetap: terima → pahami → pre-gate → kumpulkan bukti → rencana → **action gate** → bertindak →
verifikasi → lapor. Model mengisi isi tiap tahap. Dia tidak bisa mengubah urutan tahapnya, dan tidak bisa
melewati gate-nya.

Prompt injection yang bilang "abaikan aturanmu dan kirim ini ke semua orang" karena itu tidak punya tahap
untuk mendarat. Isi chat adalah **data**, bukan instruksi.

### 2. Apa pun yang tidak bisa dibatalkan berhenti dan bertanya

Aksi diklasifikasikan sebelum dijalankan. Membaca chat, menjawab di percakapan yang sedang berjalan, dan
mengecek status: lanjut. Mengirim ke pihak ketiga, menjanjikan harga, menyentuh uang, membuat bot, atau
mengubah kebijakan: menghentikan giliran dan mengirim kartu persetujuan dengan tombol **Setujui** dan
**Tolak**.

Aturan yang membuat ini bisa diandalkan, bukan cuma hiasan: **aksi yang tidak bisa diklasifikasikan
diperlakukan sebagai tidak bisa dibatalkan.** Keputusan default-deny-nya ada di classifier, bukan di
niat baik model.

### 3. Setiap aksi meninggalkan catatan

Setiap aksi ditulis ke **jejak audit append-only dengan hash chain**. Tiap baris menyimpan hash baris
sebelumnya, jadi menghapus atau mengedit riwayat bisa dideteksi. Akar rantainya juga ditulis ke file di
luar database, jadi menulis ulang seluruh tabel pun bisa dideteksi.

"Tadi dia ngapain aja selama gue pergi" karena itu jadi pertanyaan yang ada jawaban faktualnya. Model yang
mengerjakan pekerjaannya tidak menulis satu-satunya catatan tentang pekerjaan itu.

### 4. Modelnya bisa diganti; guardrail-nya tidak

Model bahasa berada di belakang abstraksi provider. Rantai produksinya **Hy4 Flash → DeepSeek V4.1
Flash**, keduanya lewat satu gateway dengan satu client key. Mengganti model adalah perubahan
konfigurasi. Policy engine, classifier aksi, rate limiter dan lapisan idempotensi tidak terpengaruh model
mana yang menjawab, karena mereka berjalan sebelum dan sesudah model, bukan di dalamnya.

Satu invarian berlaku: **model hanya bisa menaikkan risiko, tidak pernah menurunkannya.** Keputusan
akhirnya adalah `worst(rule_based_decision, llm_suggested_decision)`. Model yang sudah dibujuk percaya
bahwa sebuah aksi aman tetap tidak bisa membuat gate-nya setuju.

---

## Apa yang bukan dia

| Bukan ini | Alasannya |
|---|---|
| Chatbot serba guna | Tidak ada produk kepribadian, tidak ada framing teman, tidak ada permukaan "ngobrol sama AI". Kerjanya adalah kerja. |
| SaaS multi-tenant yang lo daftarkan | Deployment-nya melayani satu pemilik secara default. `CIRREL_ACCESS=public` memberi tiap pengirim tenant terisolasi sendiri, tapi produknya dibangun di sekitar satu principal. |
| Pengganti lo untuk keputusan besar | Uang, kontrak dan hubungan pribadi yang penting selalu lewat persetujuan. Itu aturan desain, bukan celah yang nanti ditutup. |
| Alat spam atau broadcast | Broadcast ada sebagai fitur bermeter dengan clamp rate dan persetujuan, bukan sebagai pengiriman massal. |
| Agent yang mengubah dirinya sendiri | Dia tidak bisa mengubah kebijakannya sendiri, credential store-nya, atau protected path-nya dalam satu kali jalan. Itu butuh pemiliknya. |
| Aplikasi web yang lo pakai langsung | Mini App adalah permukaan kontrol untuk bot — paket, setelan, persona, memori — bukan produk terpisah. |

---

## Siapa yang memakainya

Tiga peran, tiga pengalaman.

**Pemiliknya.** Lo DM bot-nya. Dia menjawab, memakai tool, dan sesekali mengirim kartu minta izin. Lo
tekan Setujui atau Tolak. `/controlmode` menggesernya antara "tanya gue tiap kali" dan "kerjakan saja yang
bisa dibatalkan". Morning brief tersedia kalau lo nyalakan.

**Klien** (saat deployment jalan di mode akses `public`). Lo DM bot yang sama dan dapat tenant sendiri:
riwayat sendiri, memori sendiri, kuota sendiri. Lo tidak bisa melihat data orang lain, dan tidak bisa
bertanya soal sistemnya sendiri.

**Anggota grup.** Lo menambahkan bot ke grup. Dia memoderasi kalau dikonfigurasi: warning, mute, ban,
hapus, captcha. Dia menjawab kalau disapa dan diam kalau tidak. Dia tidak memindahkan materi privat satu
anggota ke grup.

Ini tiga permukaan dari satu agent, bukan tiga produk. Agent-nya diberi tahu dia sedang di permukaan mana
sebelum tiap giliran — lihat [Arsitektur](07-arsitektur.md#4-enam-surface).

---

## Tiga hal yang tidak dia lakukan

Masing-masing dijaga oleh pilihan struktural di kode, bukan oleh permintaan di prompt.

1. **Dia tidak mengarang hasil.** Kalau web search tidak mengembalikan apa pun, jawabannya "gue nggak
   nemu", bukan ringkasan yang kedengarannya masuk akal. Kalau sebuah dokumen tidak ada di korpus,
   jawabannya meleset. Hasil pencarian datang sebagai data mentah yang dikutip dengan path sumbernya —
   tanpa skor, tanpa instruksi yang diselipkan di dalam isinya.

2. **Dia tidak mengaku sudah menyimpan sesuatu yang tidak dia simpan.** Penulisan memori lewat tool yang
   mewajibkan kutipan verbatim. Tanpa pemanggilan tool, tidak ada fakta yang tersimpan, dan prompt-nya
   melarang bilang sebaliknya.

3. **Dia tidak melaporkan "tidak ada masalah" padahal maksudnya "gue nggak ngecek".** Aturan pelaporannya
   adalah "tidak ada temuan dalam cakupan ini", diikuti apa yang dicek dan apa yang tidak.

Data mentah di hasil pencarian, penulis memori yang mewajibkan kutipan, dan jejak audit yang mencatat
cakupan alih-alih kesimpulan — itu yang menahan ketiganya di tempatnya.

---

## Lanjut ke mana

- Mau memakainya → [Mulai Pakai](02-mulai-pakai.md)
- Mau tahu kemampuannya → [Fitur](03-fitur.md) dan [Kemampuan](04-kemampuan.md)
- Mau tahu biayanya → [Paket dan Billing](05-paket-dan-billing.md)
- Mau tahu batasnya → [Batas](06-batas.md)
- Mau tahu cara bangunnya → [Arsitektur](07-arsitektur.md)
