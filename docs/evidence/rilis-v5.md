# Verifikasi rilis KostCycle v5

Rilis `v5` diuji di EC2 AWS Academy Learner Lab `us-east-1`, dengan dua image ECR dan RDS MySQL privat. Preview Cloud9 menampilkan foto beranda, enam foto barang demo, dan pilihan filter barang gratis.

## Pemeriksaan HTTP

| Pemeriksaan | Hasil |
|---|---|
| Health katalog dan koneksi MySQL | `200` |
| Login Alya | `200` |
| Login Bima | `200` |
| Buat barang | `201` |
| Perubahan oleh pengguna selain pemilik ditolak | `403` |
| Edit barang | `200` |
| Baca barang | `200` |
| Hapus barang | `200` |
| Baca barang yang dihapus | `404` |
| Buat barang untuk uji reservasi | `201` |
| Dua reservasi serentak menghasilkan satu pemenang | `201` dan `409` |
| Pemesan tidak dapat mengonfirmasi serah terima | `403` |
| Batalkan reservasi | `200` |
| Reservasi ulang | `201` |
| Pemilik mengonfirmasi serah terima | `200` |
| Baca barang dengan status `completed` | `200` |
| Barang yang sudah diserahterimakan tidak bisa dipesan lagi | `409` |

## Restart dan pemulihan

Barang uji `15` memiliki data yang sama sebelum dan sesudah katalog direstart. Waktu mulai container berubah dari `11:45:04 UTC` ke `11:45:21 UTC` pada 2 Desember 2026. Saat layanan reservasi dihentikan, katalog tetap merespons `200` dan endpoint reservasi mengembalikan `503`. Endpoint reservasi kembali `200` setelah container dinyalakan. Kedua container dilaporkan `healthy` setelah pengujian.

## Uji kelayakan ECS

Pada uji awal, satu task Fargate melalui ECS Service berhasil menjalankan kedua image `v4` dan menjangkau port MySQL privat. Deployment aplikasi `v5` tertahan pada izin konfigurasi runtime. Akun lab menolak `ssm:PutParameter`, `secretsmanager:CreateSecret`, dan `s3:PutObject` pada bucket privat khusus KostCycle. Bucket kosong, cluster sementara, dan aturan jaringan yang ditambahkan untuk uji ECS sudah dibersihkan.

CloudWatch mengembalikan 12 titik data `DatabaseConnections` untuk RDS KostCycle dalam satu jam saat pemeriksaan. Akun lab menolak `logs:CreateLogGroup` untuk grup khusus proyek. Log aplikasi tersedia melalui Docker.
