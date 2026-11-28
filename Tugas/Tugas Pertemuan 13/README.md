# Tugas Pertemuan 13 — Hello World Laravel

Faizal Aldy Armiriawan · NRP 5025231266 · Teknik Informatika ITS · PBKK kelas C.

Praktikum ini membandingkan respons dari closure, action controller, dan Blade
View. Halaman utama menyediakan tautan menuju setiap contoh.

[Laporan Blogspot](Laporan_Tugas_Pertemuan_13_PBKK.html) · [Dokumentasi screenshot](screenshots/)

## Teknologi

Proyek menggunakan Laravel 13.44.1, PHP 8.4, Composer 2.11.3, Blade, CSS lokal, serta
PHPUnit untuk Feature Test. MacBook Pro Intel 2020 diperiksa pada macOS 15.8.3
x86_64 dengan PHP 8.4.12, Composer PHAR 2.11.3, Git 2.48.1, dan Homebrew 6.0.22.
Homebrew dapat digunakan apabila PHP perlu dipasang. Aplikasi berjalan
dengan server Artisan, session dan cache berbasis file, serta queue `sync`.

## Daftar URL

| URL | Implementasi | Tampilan |
| --- | --- | --- |
| [`/`](http://127.0.0.1:8000/) | `Route::view()` dan Blade | Halaman utama dan tautan demonstrasi |
| [`/helo`](http://127.0.0.1:8000/helo) | Closure di `routes/web.php` | `Hello World` |
| [`/hello`](http://127.0.0.1:8000/hello) | `WelcomeController::beriSalam()` | `Hello World` |
| [`/halo`](http://127.0.0.1:8000/halo) | Closure di `routes/web.php` | `Halo, bro` |
| [`/halo-juga`](http://127.0.0.1:8000/halo-juga) | `SiteController::haloJuga()` dan Blade | `halo juga, bro` |

## Menjalankan di macOS Intel

### 1. Buka direktori proyek

Dari direktori yang belum berisi salinan repo, jalankan perintah berikut setelah
folder tugas tersedia di GitHub.

```bash
git clone https://github.com/fazdy/PBKK---C.git
cd "PBKK---C/Tugas/Tugas Pertemuan 13/laravel-hello-world"
```

Untuk memakai salinan yang sudah disiapkan di MacBook ini, langsung masuk
ke direktori proyek.

```bash
cd "/Users/macbook/Documents/PBKK/Tugas/Tugas Pertemuan 13/laravel-hello-world"
```

### 2. Periksa PHP dan Composer

```bash
uname -m
sw_vers -productVersion
php -v
php -m
git --version
composer --version
```

Gunakan PHP 8.4 dengan ekstensi Ctype, cURL, DOM, Fileinfo, Filter, Hash,
Mbstring, OpenSSL, PCRE, PDO, Session, Tokenizer, dan XML. Apabila PHP 8.4
perlu dipasang dan Homebrew sudah tersedia, gunakan `brew install php@8.4`
lalu tambahkan `$(brew --prefix php@8.4)/bin` ke `PATH` pada Terminal.

Pada MacBook ini, Composer tersedia sebagai PHAR di `~/Downloads`. Perintah
berikut memeriksa versinya. Jika file belum ada, unduh Composer dari
[situs resmi](https://getcomposer.org/download/).

```bash
php "$HOME/Downloads/composer.phar" --version
```

### 3. Instal dependensi dan siapkan aplikasi

```bash
if command -v composer >/dev/null 2>&1; then
  composer install --prefer-dist
else
  php "$HOME/Downloads/composer.phar" install --prefer-dist
fi

test -f .env || cp .env.example .env
if grep -qx 'APP_KEY=' .env; then
  php artisan key:generate
fi

php artisan --version
php artisan route:list
php artisan serve --host=127.0.0.1 --port=8000
```

Buka [http://127.0.0.1:8000/](http://127.0.0.1:8000/) di browser. Biarkan
Terminal server berjalan selama halaman digunakan. Jika port 8000 sedang
dipakai, periksa dengan `lsof -nP -iTCP:8000 -sTCP:LISTEN` lalu pilih
`--port=8001` dan buka alamat dengan port 8001.

### 4. Uji, hentikan, dan jalankan ulang

Di tab Terminal kedua, masuk ke direktori yang sama lalu jalankan
`php artisan test`. Ada lima skenario yang memeriksa status HTTP 200, teks
yang tepat, tautan pada beranda, dan View yang digunakan oleh `/halo-juga`.

Tekan **Control+C** di tab server untuk menghentikannya. Pada penggunaan
berikutnya, cukup masuk ke proyek dan jalankan
`php artisan serve --host=127.0.0.1 --port=8000`.

## Struktur berkas

| Lokasi di `laravel-hello-world/` | Peran |
| --- | --- |
| `routes/web.php` | Pemetaan lima jalur demonstrasi |
| `app/Http/Controllers/WelcomeController.php` | Action yang mengembalikan `Hello World` |
| `app/Http/Controllers/SiteController.php` | Action yang meneruskan salam ke View |
| `resources/views/welcome.blade.php` | Beranda dan navigasi |
| `resources/views/layouts/app.blade.php` | Struktur HTML dan identitas mahasiswa |
| `resources/views/site/halo_juga.blade.php` | Halaman salam dengan Blade |
| `public/css/hello-world.css` | Gaya lokal untuk desktop dan mobile |
| `tests/Feature/HelloWorldTest.php` | Pengujian respons HTTP |
| `composer.json`, `composer.lock`, `.env.example` | Dependensi dan contoh konfigurasi |

## Dokumentasi dan verifikasi

Kelima halaman mengembalikan HTTP 200. Feature Test lulus dengan 23
assertion pada [Ubuntu dan Chrome](https://github.com/fazdy/PBKK---C/actions/runs/46150720618/job/140996566874)
serta [macOS Intel](https://github.com/fazdy/PBKK---C/actions/runs/46151366783/job/140998519214).
Pengujian Chrome mencakup navigasi, tampilan pada lebar 390 piksel, dan
akses ulang setelah server dimulai kembali. Pada MacBook, PHP 8.4.12
dan ekstensi diperiksa terhadap dependensi di `composer.lock`.

Buka laporan HTML di editor dan salin isinya ke mode HTML Blogspot.
Screenshot dimuat dari GitHub. Jika gambar diunggah ke Blogspot,
ganti nilai `src` dan tautan gambar dengan URL dari editor Blogspot.

## Referensi

- Materi dosen `Laravel-ppt.pptx.pdf`, 32 halaman.
- [Halo Bro, Membuat Halaman Web Pertama dengan Laravel](https://id-laravel.com/post/halo-bro-membuat-halaman-web-pertama-dengan-laravel/).
- [Dokumentasi Laravel 13](https://laravel.com/docs/13.x).
- [Kerangka aplikasi Laravel 13](https://github.com/laravel/laravel/tree/f32d7019cbd0ab0c378b3154c551d0c60c553ebc), sumber berkas bootstrap dan konfigurasi bawaan berlisensi MIT.
