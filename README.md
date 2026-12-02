# KostCycle

Platform jual dan berbagi barang antarpenghuni kos. Barang lama, cerita baru.

**Penyusun:** Stella Florencia Doulim

**NIM:** 24/542739/TK/60285
**Jalur:** Track B (EC2 + Docker + ECR), ditambah RDS MySQL dari Track A.

[Demo KostCycle melalui Cloud9](https://53d11ecee3fb4bd1b939f5dd1612dd54.vfs.cloud9.us-east-1.amazonaws.com/) memerlukan sesi AWS pemilik lingkungan. Buka sebagai tab sendiri, karena proteksi frame mencegah tampilan di dalam iframe IDE. EC2 berhenti otomatis setelah 30 menit Cloud9 tidak aktif.

Hasil tes aplikasi dan build kedua image tersedia di [GitHub Actions](https://github.com/StellaFD/kostcycle/actions).

## Membuka demo AWS

1. Masuk ke AWS Academy Learner Lab dan buka AWS Console dari sesi lab yang aktif.
2. Buka lingkungan Cloud9 `KostCycleIDE` dan biarkan tab IDE terbuka selama demo. Jika preview menampilkan `VFS connection does not exist` atau gagal memuat respons, buka kembali IDE dari sesi lab aktif lalu muat ulang preview.
3. Buka [KostCycle](https://53d11ecee3fb4bd1b939f5dd1612dd54.vfs.cloud9.us-east-1.amazonaws.com/) pada tab tersendiri. Gunakan tombol akun demo Stella atau Florencia untuk mencoba aplikasi dengan data contoh.

Browser memakai HTTPS melalui preview Cloud9. Preview meneruskan koneksi ke port `8080` pada EC2, lalu Docker memetakannya ke port `8000` milik catalog. Alamat IP publik EC2 dengan port 8080 tidak dapat digunakan untuk akses langsung karena port tersebut tidak dibuka dari internet.

## Dokumentasi

- [Design brief PDF](docs/542739_Stella%20Florencia%20Doulim_CC.pdf)
- [Unduh design brief Word](https://raw.githubusercontent.com/StellaFD/kostcycle/main/docs/542739_Stella%20Florencia%20Doulim_CC.docx)
- [Diagram arsitektur](docs/arsitektur-kostcycle.png)
- [Bukti AWS Week 14](docs/Bukti_AWS_KostCycle_Week14.pdf) dan [screenshot serta hasil tes](docs/evidence/README.md)

## Fitur

- Katalog barang gratis/dijual; pencarian, kategori, kondisi, urutan harga.
- Akun, autentikasi sesi, kata sandi di-hash, otorisasi pemilik dan proteksi CSRF.
- CRUD barang, dengan validasi harga gratis/dijual.
- Reservasi, pembatalan, dan konfirmasi pengambilan oleh pemilik.
- Pencegahan reservasi ganda memakai transaksi dan unique active_item_id.
- Halaman Barang Saya dan Reservasi; data contoh untuk demonstrasi.
- Katalog responsif dengan foto contoh pada kartu dan detail barang demo.

## Dua layanan

| Layanan | Tanggung jawab | Akses |
|---|---|---|
| catalog | UI, akun, CRUD barang, proxy ke reservation | Host port 8080 melalui preview Cloud9 |
| reservation | Reservasi dan transaksi status barang | Jaringan internal Docker, tanpa published port |

Versi `v4` memisahkan kode layanan ke `app/catalog.py` dan `app/reservation.py`. Setiap layanan mempunyai entrypoint dan target Docker sendiri. Image reservation tidak membawa kode katalog atau tampilan web. Keduanya dapat dibangun dan diperbarui secara terpisah melalui Compose.

Deployment EC2 saat ini memakai `v6`, termasuk tampilan dan foto katalog terbaru. Kedua image memakai tag versi yang sama dan memiliki digest masing-masing. Versi `v5` tersedia untuk rollback image. Tag bersifat immutable di ECR, sehingga setiap build berikutnya menggunakan tag baru.

Kedua image `v6` tersedia di ECR private.

| Repository ECR | Tag |
|---|---|
| kostcycle-catalog | `v6` |
| kostcycle-reservation | `v6` |

Rancangan ini memakai dua layanan yang berkomunikasi melalui HTTP, dengan satu RDS MySQL bersama. Database bersama dipilih agar perubahan status barang dan reservasi tetap dalam satu transaksi. Konsekuensinya, pemisahan data belum penuh: kedua layanan masih bergantung pada skema yang sama, dan gangguan RDS memengaruhi keduanya. Satu EC2 juga masih menjadi titik kegagalan bersama.

Komunikasi dan pemantauan layanan:

- Identitas internal ditandatangani, berlaku 30 detik, dan terikat pada metode, path, serta isi JSON. Cookie pengguna tidak diteruskan ke reservation.
- `X-Request-ID` menghubungkan log kedua layanan; log mencatat layanan, metode, path, status, dan durasi tanpa isi request atau token.
- `/live` memeriksa proses; `/health` memeriksa koneksi database.
- Timeout HTTP internal dan uji gangguan menunjukkan katalog tetap dapat digunakan saat reservation terputus, selama database tersedia.
- Workflow GitHub Actions menguji kode dan membangun dua target image. Deployment AWS dijalankan secara manual setelah pengujian berhasil.

## Layanan AWS yang dipakai

Deployment menggunakan akun AWS Academy pada region `us-east-1`. EC2 dibuat melalui lingkungan Cloud9 `KostCycleIDE`; database berada pada RDS `kostcycle-db`. Keduanya berada di akun lab yang sama.

| Layanan AWS | Peran di KostCycle |
|---|---|
| Amazon EC2 | Menjalankan dua container Docker, katalog dan reservasi. |
| Amazon ECR | Menyimpan kedua image privat dengan tag `v6`. |
| Amazon RDS for MySQL | Menyimpan pengguna, barang, dan reservasi pada instance privat. |
| AWS Cloud9 | Menyediakan lingkungan kerja dan preview HTTPS dengan sesi AWS aktif. |
| Amazon VPC dan security groups | Membatasi jalur jaringan ke EC2 dan koneksi MySQL ke RDS. |
| AWS IAM | Sesi sementara Learner Lab dipakai untuk akses AWS dan pengelolaan image ECR. |
| Amazon CloudWatch | Menampilkan metrik `DatabaseConnections` dari RDS. Log aplikasi tersedia melalui Docker. |

### Komponen aplikasi

| Bagian | Teknologi | Lokasi |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Berkas disajikan oleh catalog di EC2; JavaScript berjalan di browser |
| Backend katalog | Python, Flask, Gunicorn | Container catalog di EC2 lab |
| Backend reservasi | Python, Flask, Gunicorn | Container reservation di EC2 lab |
| Data | MySQL 8.4.11 | RDS private di lab |
| Image | Dua image Docker versi v6 | Dua repository ECR private di lab |
| Monitoring | CloudWatch Metrics dan log Docker | Metrik koneksi RDS dan log permintaan dari kedua container |
| Source dan pemeriksaan kode | Git, GitHub Actions | Repository GitHub |

Koneksi aplikasi dan data pada deployment menggunakan AWS lab. SQLite serta proses lokal hanya digunakan untuk pengembangan dan pengujian.

### Port container

Catalog menggunakan pemetaan host `8080` ke port `8000` di dalam container. Reservation mendengarkan pada port `8000` di jaringan Docker tanpa pemetaan ke port host. Catalog mengaksesnya melalui alamat `http://kostcycle-reservation:8000` pada deployment ECR, atau `http://reservation:8000` pada Compose.

Tidak adanya published port pada reservation tidak menghalangi komunikasi antarlayanan. Akses browser masuk melalui catalog, lalu permintaan reservasi diteruskan melalui jaringan Docker. Perintah `EXPOSE 8000` pada Dockerfile mencatat port aplikasi; pemetaan ke host ditentukan saat container dijalankan.

## Menjalankan lokal tanpa Docker

Python 3.12 diperlukan. Dari direktori proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_local.py
```

Buka http://127.0.0.1:8001. Dua proses berjalan di port 8001 (catalog) dan 8002 (reservation). SQLite lokal digunakan hanya untuk pengembangan/pengujian. Tekan Ctrl+C untuk menghentikan keduanya.

Data contoh lokal dibuat jika `SEED_DEMO=1` (default mode lokal). Akun Stella dan Florencia tersedia melalui tombol akun demo. Email: `stella@demo.kostcycle` / `florencia@demo.kostcycle`, kata sandi contoh: `KostCycleDemo!`. Jangan gunakan kredensial contoh atau data pribadi untuk deployment produksi.

## Pengujian

Sebanyak 24 tes lokal lulus, termasuk satu tes integrasi yang menjalankan 17 pemeriksaan HTTP antara dua server dengan SQLite. Versi v4 juga melewati 17 pemeriksaan HTTP pada MySQL RDS. Pada uji gangguan, container reservation dihentikan: katalog dan health tetap 200, endpoint reservasi 503. Setelah container dinyalakan lagi, endpoint reservasi kembali 200. Log kedua layanan memiliki request ID `aws-microservices-v4` yang sama.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --check app/static/app.js
```

Pengujian mencakup CRUD, otorisasi, CSRF, validasi, reservasi sendiri/ganda, pembatalan, penyelesaian, riwayat, dan persaingan dua pemesan. Pengujian SQLite tidak menggantikan verifikasi koneksi dan transaksi MySQL di AWS.

### Persistensi dan pemulihan di AWS

- Barang uji dengan ID `13` tetap memiliki data yang sama setelah container Catalog direstart. Endpoint `/health` kembali menunjukkan MySQL aktif.
- Endpoint reservasi mengembalikan `200` sebelum gangguan, `503` saat Reservation berhenti, dan `200` setelah layanan dinyalakan kembali. Selama gangguan, Catalog tetap mengembalikan `200`.
- Setelah pengujian, kedua container `v4` kembali sehat dan katalog dapat dibuka melalui preview Cloud9.

[Output v4](docs/evidence/outputs/week14-verification.json) dan [screenshot terminal](docs/evidence/06-week14-verification.jpg) mencatat uji awal. [Hasil deployment v6](docs/evidence/rilis-v6.md) mencatat pengujian ulang pada rilis terbaru, termasuk 17 pemeriksaan HTTP, persistensi setelah restart, dan pemulihan reservasi. Pengujian dapat diulang dengan `python3 scripts/verify-week14.py` di EC2 proyek dengan kedua container aktif dan satu barang contoh berawalan `[UJI]`. Script me-restart Catalog dan menghentikan Reservation sebentar, lalu menyalakannya kembali. Jalankan ketika aplikasi sedang tidak digunakan.

## Docker dan MySQL/RDS

1. Salin `.env.example` ke `.env` dan isi endpoint MySQL, akun database khusus aplikasi, serta dua secret acak.
2. Siapkan database `kostcycle` pada RDS MySQL dengan akun khusus aplikasi.
3. Bangun dengan `docker compose build`, lakukan inisialisasi database sekali, lalu `docker compose up -d`.
4. Periksa `docker compose ps` dan `/health`; hasil harus menyebut `mysql` pada AWS.

`compose.yaml` menggunakan `127.0.0.1:8080` secara default. Siapkan `.env`, lalu jalankan inisialisasi sekali memakai `docker compose run --rm catalog python -m app.bootstrap` sebelum `docker compose up -d`. Pada database baru, akun inisialisasi perlu hak pembuatan tabel; akun runtime cukup SELECT, INSERT, UPDATE, DELETE.

Untuk EC2 khusus project, script deployment memeriksa marker `/etc/kostcycle-project`. Buat marker hanya setelah identitas instance diverifikasi. Akses internet langsung memerlukan pengaturan bind dan security group terpisah; marker tidak memberikan izin jaringan. Gunakan tunnel atau preview Cloud9 yang terautentikasi untuk demo pribadi.

Gunakan akun DB khusus dengan hak hanya pada `kostcycle.*`. `.env`, kunci SSH, token AWS, dan password tidak boleh masuk Git/ECR. Container berjalan sebagai user non-root. Konfigurasi keamanan dan keterbatasan demo dicatat pada bagian IAM dan jaringan.

### Deployment lab dari ECR

Pada EC2 Linux dengan Docker, konfigurasi `.env` serta kredensial AWS **sementara** dari lab. Gunakan IAM role yang sesuai jika tersedia; EC2 proyek tidak memiliki instance profile; tidak ada IAM role aplikasi baru yang dibuat. Push/pull menggunakan kredensial sementara yang dikelola Cloud9 untuk sesi `voclabs`. Aplikasi yang sudah berjalan tidak memerlukan kredensial AWS.

```bash
bash scripts/publish-images.sh v7  # Gunakan tag baru untuk build berikutnya.
bash scripts/deploy-ecr.sh v6     # Gunakan tag rilis yang ingin dijalankan.
```

Script deployment menggunakan `127.0.0.1:8080` secara default. Pada deployment Cloud9 yang diuji, catalog terikat pada host port 8080 agar preview dapat meneruskan request; security group tetap tidak membuka 8080 dari internet. Script menjalankan catalog di port **8080**, reservation hanya di jaringan Docker, dan menyimpan container sebelumnya dalam keadaan berhenti untuk rollback. Script membersihkan token login Docker setelah selesai. Perubahan security group untuk akses demo dilakukan terpisah; RDS tetap private. Mode Compose tetap tersedia untuk lingkungan yang memiliki Docker Compose.

## Entitas CRUD utama: barang

Entitas utama adalah barang, disimpan pada tabel `items` dan diakses melalui API `/api/barang`. Tabel `users` menyimpan akun, sedangkan `reservations` menyimpan pemesanan dan riwayat serah terima.

| Field | Tipe | Aturan |
|---|---|---|
| id | integer, primary key | Identitas unik barang |
| owner_id | integer, foreign key users.id | Pemilik barang; ditentukan dari sesi login |
| name | varchar(100) | Wajib diisi |
| description | text | Wajib, maksimal 1.500 karakter melalui API |
| category | varchar(30) | Furnitur, Elektronik, Dapur, Buku, Fashion, Lainnya |
| condition | varchar(30) | Seperti baru, Baik, Layak pakai |
| offer_type | varchar(10) | free atau sale |
| price | integer | free = 0; sale > 0; maksimum Rp100.000.000 |
| location | varchar(100) | Area pengambilan umum |
| status | varchar(20) | available → reserved → completed; pembatalan mengembalikan available |
| created_at | datetime | Waktu pencatatan |

Pemilik hanya dapat mengubah barang yang masih tersedia. Barang dengan riwayat reservasi tidak dapat dihapus agar riwayat tetap konsisten. Transaksi dan unique active_item_id mencegah dua reservasi aktif untuk satu barang.

## API

| Metode | Endpoint | Akses |
|---|---|---|
| GET | `/health` | Status layanan/database |
| GET | `/api/stats` | Statistik katalog |
| GET | `/api/barang` | Publik; filter q/category/offer_type/status/sort |
| GET | `/api/barang/{id}` | Publik |
| POST | `/api/barang` | Login + CSRF |
| PUT | `/api/barang/{id}` | Pemilik, status tersedia + CSRF |
| DELETE | `/api/barang/{id}` | Pemilik, tersedia, tanpa riwayat reservasi + CSRF |
| GET | `/api/auth/me` | Akun aktif dan CSRF token |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/register` | Registrasi |
| POST | `/api/auth/logout` | Login + CSRF |
| GET | `/api/reservasi` | Reservasi milik pengguna/untuk barang pengguna |
| POST | `/api/reservasi` | Login + CSRF; item_id, note |
| POST | `/api/reservasi/{id}/cancel` | Pemesan/pemilik + CSRF |
| POST | `/api/reservasi/{id}/complete` | Pemilik + CSRF |

Reservasi diteruskan catalog ke layanan reservation melalui HTTP internal dan identitas bertanda tangan. Browser tidak mengakses port reservation secara langsung.

Contoh body barang:

```json
{"name":"Rak buku tiga tingkat","description":"Kokoh, ada bekas pemakaian ringan.","category":"Furnitur","condition":"Baik","offer_type":"sale","price":75000,"location":"Pogung, Sleman"}
```

## Ruang lingkup

KostCycle mencakup katalog barang, pengelolaan akun, reservasi, pembatalan, dan konfirmasi serah terima langsung. Data dan foto katalog digunakan untuk demonstrasi. Transaksi pembayaran dan pengiriman berada di luar ruang lingkup proyek.

## Arsitektur

Arsitektur terdiri dari dua layanan pada EC2 dan satu RDS private. Image masing-masing layanan disimpan di ECR. CI membangun image untuk pemeriksaan; push ke ECR dan deployment dilakukan secara manual.

![Arsitektur KostCycle](docs/arsitektur-kostcycle.png)

[Diagram yang dapat diedit](docs/arsitektur-kostcycle.svg).

Cloud9 `KostCycleIDE` menyediakan lingkungan pengembangan dan jalur preview terautentikasi. Compute aplikasi tetap satu EC2 Amazon Linux 2023 bertipe t3.small di Public Subnet1, LabVPC. Kedua backend berjalan dalam container berbeda pada EC2 yang sama; penyimpanan data berada pada RDS MySQL terpisah. Frontend disajikan oleh catalog, sehingga tidak memerlukan server frontend tambahan.

Diagram menggambarkan arsitektur deployment EC2 yang dipakai pada v6. Garis HTTP dan MySQL menunjukkan alur aplikasi. Jalur ECR dan IAM digunakan untuk pengelolaan deployment. Katalog dan reservasi memiliki proses dan image terpisah serta berkomunikasi melalui satu jaringan Docker. Keduanya berbagi host EC2 dan skema MySQL.

### Alur request dan data

1. Browser mengakses HTTPS preview Cloud9 dengan sesi AWS yang berhak. Preview meneruskan permintaan UI dan API ke catalog pada host port 8080 di EC2.
2. Catalog membaca/menulis tabel barang pada database `kostcycle` di RDS melalui port 3306.
3. Untuk reservasi, catalog meneruskan permintaan HTTP ke reservation di jaringan Docker, menyertakan identitas pengguna yang ditandatangani serta X-Request-ID; cookie dan CSRF tetap diperiksa di catalog.
4. Reservation memperbarui status barang dan reservasi dalam satu transaksi MySQL. Hasil kembali melalui catalog ke browser.
5. ECR hanya terlibat saat distribusi image, bukan pada setiap request pengguna.

### IAM dan jaringan deployment EC2

| Bagian | Konfigurasi yang diperiksa |
|---|---|
| Akses API AWS | Sesi IAM sementara voclabs melalui Cloud9; kredensial tidak disimpan dalam image atau Git |
| EC2 role | Tidak ada instance profile pada EC2 project |
| EC2 | t3.small, Amazon Linux 2023, Public Subnet1 di LabVPC |
| SG EC2 | `sg-0e9c7adbd27b31617`; SSH dari rentang layanan Cloud9 saja; tidak ada inbound 8080 dari internet |
| Akses demo | HTTPS preview Cloud9 pada tab tersendiri, memerlukan sesi AWS yang berhak |
| Reservation | Tanpa port host; HTTP di jaringan Docker dengan identitas bertanda tangan |
| RDS | `kostcycle-db`, MySQL 8.4.11, db.t3.micro, 20 GB gp3, Single-AZ, tidak publik |
| SG RDS | `sg-0355f6b1b9a0ec3b7`; TCP 3306 hanya dari SG EC2 project |
| Akun runtime | kostcycle_app; SELECT, INSERT, UPDATE, DELETE pada kostcycle.*; tanpa hak DDL |
| Pengguna | Login sesi, CSRF di catalog, pemeriksaan kepemilikan dan status transaksi |

IAM AWS mengatur API AWS, akun MySQL mengatur database, dan otorisasi aplikasi mengatur tindakan pengguna. RDS demo ini belum memakai enkripsi penyimpanan dan backup otomatis; cadangan migrasi disimpan terpisah. Koneksi aplikasi ke MySQL belum dikonfigurasi untuk mewajibkan TLS. Cookie Secure belum diaktifkan untuk mendukung tes HTTP internal; browser demo memakai HTTPS melalui preview. Konfigurasi ini untuk data contoh, bukan layanan produksi.

### Inisialisasi RDS khusus

Buat instance dengan identifier `kostcycle-db`, username admin `kostcycleadmin`, dan database awal `kostcycle`. Script `scripts/initialize-rds.py` menolak endpoint lain serta database yang sudah mempunyai tabel. Jalankan script memakai image catalog, dengan direktori private dipasang sebagai `/state`, berisi file `db-admin-password` berizin 600. Mount script sebagai `/run/init.py`, set `PYTHONPATH=/app` dan `DB_HOST` ke endpoint RDS, lalu jalankan `python /run/init.py`. Optional mount `/run/backup.sql` hanya untuk dump KostCycle yang telah diperiksa.

Script membuat tabel/data demo jika tanpa dump, lalu membuat akun runtime terbatas dan menghasilkan `/state/app.env`. Salin file itu menjadi `.env` dengan izin 600. Password admin tidak dimasukkan ke `.env` runtime. Inisialisasi dilakukan satu kali; startup container tidak membuat tabel atau seed ulang.

### Hasil deployment

Bukti tersedia di [lampiran AWS Week 14](docs/Bukti_AWS_KostCycle_Week14.pdf). Folder [docs/evidence](docs/evidence/README.md) menyimpan screenshot asli dan hasil pemeriksaan EC2, ECR, RDS, security group, status container, 17 pemeriksaan HTTP, uji restart dan pemulihan, serta log request antarlayanan. Tag kepemilikan AWS dihilangkan dari salinan metadata JSON untuk menjaga privasi. File SQL, password, cookie, token, kunci SSH, dan `.env` tidak disertakan.

## Anggaran dan lab

Proyek menggunakan satu EC2 khusus dan satu RDS kecil. Docker langsung di EC2 menjaga setup sederhana dan cukup untuk menjalankan dua layanan. ECS merupakan pilihan pengembangan untuk mengelola task dan pemulihan secara terpusat. Pada deployment ini, kedua layanan berbagi satu host dan satu database, sehingga gangguan terhadap host atau RDS dapat memengaruhi keduanya.

Setelah demo dan pengambilan bukti selesai, hentikan EC2 KostCycle melalui konsol. Hentikan juga RDS `kostcycle-db` jika opsi stop tersedia di lab dan database sedang tidak digunakan. Periksa status kedua resource di konsol sebelum mengakhiri sesi. Simpan image ECR dan data selama diperlukan untuk penilaian. Penyimpanan tetap dapat memakai kredit meskipun compute berhenti. Pantau pemakaian di panel Learner Lab karena angkanya dapat terlambat diperbarui.

Referensi: [ECR push image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/docker-push-ecr-image.html), [ECR IAM](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html), [RDS biaya](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_OnDemandDBInstances.html).
