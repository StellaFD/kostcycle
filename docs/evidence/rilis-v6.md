# Verifikasi KostCycle v6

Katalog dan reservasi berjalan pada dua container Docker di EC2, dengan image ECR `v6` dan data di RDS MySQL privat. Nama dan email kedua akun contoh diperbarui pada akun yang sama sehingga kepemilikan barang dan riwayat reservasi tetap terhubung.

- 24 tes lokal lulus setelah pembaruan dependensi.
- 17 pemeriksaan HTTP pada EC2 dan MySQL lulus, termasuk login Stella dan Florencia, CRUD, dan reservasi dua akun.
- Barang uji `17` tetap sama setelah katalog direstart. Endpoint reservasi mengembalikan `200 → 503 → 200`. Katalog tetap merespons `200` selama reservasi berhenti. Pengujian selesai pada 2 Desember 2026 pukul 19.06 WIB.
- Nama Stella dan Florencia muncul pada katalog dan tombol akun demo di preview Cloud9.

[Output uji restart dan pemulihan v6](outputs/week14-verification-v6.json) mencatat versi container, waktu restart, dan status HTTP selama pengujian.
