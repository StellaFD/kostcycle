# Bukti AWS KostCycle

[Bukti AWS Week 14](../Bukti_AWS_KostCycle_Week14.pdf) memuat arsitektur aktual, hasil uji v6, grafik CloudWatch, dan log Docker Catalog dan Reservation. [Verifikasi rilis v6](rilis-v6.md) memuat hasil pengujian deployment dengan akun demo Stella dan Florencia.

## Bukti pengujian awal

Pemeriksaan dan pengambilan screenshot: 25 November 2026, sekitar 01.38-01.43 WIB. Semua resource berada di AWS Academy Learner Lab, region us-east-1. Pengambilan screenshot hanya membaca status dan hasil tes tersimpan.

| Berkas | Bukti |
|---|---|
| [01-ec2-kostcycle.jpg](01-ec2-kostcycle.jpg) | EC2 KostCycleIDE running, t3.small, LabVPC |
| [02-docker-health.jpg](02-docker-health.jpg) | Dua container sehat, image v4, published port catalog, reservation internal, health MySQL |
| [03-rds-network.jpg](03-rds-network.jpg) | RDS available, MySQL, tidak publik; inbound 3306 hanya dari SG proyek |
| [04-ecr-iam.jpg](04-ecr-iam.jpg) | Dua image ECR v4 dengan digest berbeda, EC2 tanpa instance profile, sesi voclabs |
| [05-test-results.jpg](05-test-results.jpg) | Ringkasan 17 pemeriksaan HTTP MySQL dan uji gangguan yang tersimpan |
| [06-week14-verification.jpg](06-week14-verification.jpg) | Barang uji tetap tersimpan setelah restart Catalog dan endpoint Reservation kembali `200` setelah gangguan |

[Outputs](outputs/) memuat metadata dan hasil tes yang dapat dibaca langsung. Tag kepemilikan dihilangkan dari salinan JSON. Timestamp terminal menggunakan UTC, tujuh jam lebih lambat dari WIB.

Alamat base_url pada smoke-v4.json adalah alamat loopback container tempat tes dijalankan; port host catalog adalah 8080. Hasil outage menunjukkan kondisi saat reservation sengaja dihentikan pada pengujian sebelumnya. Screenshot Docker terbaru menunjukkan kedua layanan telah kembali sehat.

Uji lanjutan pada 2 Desember 2026 mencatat perubahan waktu mulai container Catalog dan mendapati data barang uji yang sama sebelum dan sesudah restart. Saat Reservation dihentikan, pembacaan barang tetap `200` dan endpoint reservasi mengembalikan `503`. Endpoint reservasi kembali `200` sesudah layanan dinyalakan. [Output uji Week 14](outputs/week14-verification.json) memuat status dan waktu verifikasi.

Demo dibatasi sesi AWS melalui preview Cloud9. Tidak ada port 8080 yang dibuka ke internet. RDS demo belum memakai enkripsi penyimpanan, backup otomatis, atau kewajiban TLS; data yang digunakan hanya contoh. Kredensial dan dump SQL tidak termasuk bukti.

[Verifikasi rilis v5](rilis-v5.md) mencatat pengujian sebelum `v6`, termasuk uji kelayakan ECS dan CloudWatch.
