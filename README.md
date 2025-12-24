# YouTube Downloader (mp3/mp4)

Downloader sederhana berbasis `yt-dlp` dengan opsi MP3 (audio) atau MP4 (video).

## Instalasi

Pastikan Python terpasang, lalu install dependensi:

```bash
pip install -r requirements.txt
```

Catatan: Untuk konversi MP3 dan penggabungan MP4, dibutuhkan FFmpeg dan FFprobe. Paket `imageio-ffmpeg` membantu menyediakan `ffmpeg` saja; jika `ffprobe` tidak ada, script akan memakai fallback (MP3 tidak dikonversi, MP4 progresif). Disarankan memasang FFmpeg resmi dan pastikan ada di PATH atau gunakan opsi `-L` untuk menunjuk foldernya.

### FFmpeg di Windows

Jika konversi MP3 gagal karena FFmpeg/FFprobe tidak ditemukan, instal FFmpeg dengan salah satu cara berikut:

```powershell
# via Winget (direkomendasikan)
winget install --id FFmpeg.FFmpeg -e

# atau via Chocolatey
choco install ffmpeg -y
```

Setelah instalasi, tutup dan buka ulang terminal, lalu coba lagi.

## Penggunaan Cepat

Interaktif (akan diminta URL dan format):

```bash
python main.py
```

Langsung lewat argumen:

```bash
# Unduh sebagai MP3 (audio)
python main.py -u "https://www.youtube.com/watch?v=VIDEO_ID" -f mp3 -o downloads

# Unduh sebagai MP4 (video)
python main.py -u "https://www.youtube.com/watch?v=VIDEO_ID" -f mp4 -o downloads
```

-  Output akan disimpan ke folder `downloads` (bisa diubah via `-o`).
-  Untuk playlist, cukup berikan URL playlist; `yt-dlp` akan memproses semua item.

### Daftar URL (urls.txt)

Anda bisa mengunduh banyak URL sekaligus dengan file daftar.

1. Buat file `urls.txt` di folder proyek, isi satu URL per baris. Baris kosong dan yang diawali `#` diabaikan.

Contoh `urls.txt`:

```
# Single video
https://www.youtube.com/watch?v=VIDEO_ID_1

# Playlist juga boleh
https://www.youtube.com/playlist?list=PLAYLIST_ID
```

2. Jalankan perintah berikut (format berlaku untuk semua URL):

```bash
python main.py -f mp3  # atau -f mp4
```

Opsional: gunakan nama file lain dengan `--urls-file`:

```bash
python main.py -f mp3 --urls-file my_urls.txt
```

### Menentukan Lokasi FFmpeg Secara Manual

Jika Anda menginstal FFmpeg tetapi PATH belum terset, Anda bisa menunjuk foldernya langsung:

```bash
python main.py -f mp3 -L "C:/ffmpeg/bin"
```

Syarat: folder tersebut harus berisi `ffmpeg` dan `ffprobe`.

## Catatan Kualitas MP4 tanpa FFmpeg

Jika FFmpeg tidak terpasang, script akan otomatis menghindari penggabungan audio+video dan hanya mengunduh stream MP4 progresif (sudah berisi audio). Ini mencegah error, tetapi kualitas/resolusi bisa lebih rendah dibanding format terpisah yang digabung dengan FFmpeg. Untuk kualitas terbaik, pasang FFmpeg lalu jalankan lagi.

## Troubleshooting

-  MP3 gagal atau output bukan MP3: kemungkinan FFmpeg/FFprobe tidak terdeteksi. Pasang FFmpeg resmi atau berikan lokasi dengan `-L`. `imageio-ffmpeg` hanya menyediakan `ffmpeg`, bukan `ffprobe`.
   -  Jika masih gagal, pastikan `ffmpeg` dan `ffprobe` dapat dipanggil di terminal: `ffmpeg -version` dan `ffprobe -version`.
-  Kecepatan lambat: ini normal tergantung koneksi. Coba ulang di waktu berbeda.
-  Nama file aneh: script mengaktifkan `restrictfilenames` agar aman di Windows; ini memodifikasi sebagian karakter khusus.
