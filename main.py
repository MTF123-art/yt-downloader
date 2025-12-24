import argparse
import os
import sys
import shutil
from typing import Optional, List

try:
    import yt_dlp as ytdlp
except Exception as e:
    print("yt-dlp belum terpasang. Jalankan: pip install yt-dlp", file=sys.stderr)
    raise


def detect_ffmpeg(override_dir: Optional[str] = None) -> tuple[bool, Optional[str]]:
    suffix = ".exe" if os.name == "nt" else ""

    # 1) If user provided an override directory, validate it first
    if override_dir:
        ff = os.path.join(override_dir, f"ffmpeg{suffix}")
        fp = os.path.join(override_dir, f"ffprobe{suffix}")
        if os.path.isfile(ff) and os.path.isfile(fp):
            return True, override_dir

    ff_on_path = shutil.which("ffmpeg")
    fp_on_path = shutil.which("ffprobe")
    if ff_on_path and fp_on_path:
        return True, None

    try:
        import imageio_ffmpeg as iio_ffmpeg
        exe = iio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.isfile(exe):
            d = os.path.dirname(exe)
            ff = os.path.join(d, f"ffmpeg{suffix}")
            fp = os.path.join(d, f"ffprobe{suffix}")
            if os.path.isfile(ff) and os.path.isfile(fp):
                return True, d
    except Exception:
        pass

    # Maybe ffmpeg exists on PATH but not ffprobe, or vice versa.
    return False, None


def progress_hook(d):
    status = d.get("status")
    if status == "downloading":
        p = d.get("_percent_str", "").strip()
        s = d.get("_speed_str", "").strip()
        eta = d.get("eta")
        eta_str = f" ETA {eta}s" if eta is not None else ""
        msg = f"[Mengunduh] {p} {s}{eta_str}"
        print(msg, end="\r", flush=True)
    elif status == "finished":
        print("\nUnduhan selesai, memproses file…", flush=True)


def build_opts(fmt: str, outdir: str, ffmpeg_location_override: Optional[str] = None) -> dict:
    ff_ok, ffmpeg_loc = detect_ffmpeg(ffmpeg_location_override)
    outtmpl = os.path.join(outdir, "%(title)s [%(id)s].%(ext)s")

    common = {
        "outtmpl": outtmpl,
        "progress_hooks": [progress_hook],
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": False,
        "quiet": False,
        "no_warnings": True,
    }

    if ffmpeg_loc:
        common["ffmpeg_location"] = ffmpeg_loc
        common["prefer_ffmpeg"] = True

    if fmt == "mp4":
        if ff_ok:
            opts = {
                **common,
                "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
                "merge_output_format": "mp4",
            }
            return opts
        else:
            print(
                "Peringatan: ffmpeg/ffprobe tidak terdeteksi. Menggunakan video progresif saja (tanpa merge). Kualitas mungkin lebih rendah.",
                file=sys.stderr,
            )
            opts = {
                **common,
                # Hanya unduh stream progresif MP4 (video+audio dalam satu file)
                "format": "b[ext=mp4]/best",
            }
            return opts

    if fmt == "mp3":
        if ff_ok:
            opts = {
                **common,
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
            }
            return opts
        else:
            print(
                "Peringatan: ffmpeg/ffprobe tidak terdeteksi. Audio akan diunduh tanpa konversi ke MP3 (akan tetap m4a/webm).",
                file=sys.stderr,
            )
            opts = {
                **common,
                "format": "bestaudio/best",
            }
            return opts

    raise ValueError("Format tidak dikenal. Gunakan 'mp3' atau 'mp4'.")


def parse_args():
    p = argparse.ArgumentParser(
        description="YouTube downloader sederhana (mp3/mp4) berbasis yt-dlp"
    )
    p.add_argument("--url", "-u", help="URL video/playlist YouTube")
    p.add_argument(
        "--urls-file",
        "-U",
        help="Path file berisi daftar URL (satu per baris). Jika tidak diisi dan 'urls.txt' ada, otomatis digunakan.",
    )
    p.add_argument(
        "--ffmpeg-location",
        "-L",
        help="Folder yang berisi ffmpeg dan ffprobe (mis. C:/ffmpeg/bin). Akan diprioritaskan bila valid.",
    )
    p.add_argument(
        "--format",
        "-f",
        choices=["mp3", "mp4"],
        help="Pilih format keluaran: mp3 (audio) atau mp4 (video)",
    )
    p.add_argument(
        "--outdir",
        "-o",
        default="downloads",
        help="Folder keluaran (default: downloads)",
    )
    return p.parse_args()


def ensure_outdir(path: str):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)


def read_urls_file(path: str) -> List[str]:
    items: List[str] = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                items.append(s)
    except FileNotFoundError:
        return []
    return items


def main():
    args = parse_args()

    targets: List[str] = []
    urls_path = args.urls_file or ("urls.txt" if os.path.isfile("urls.txt") else None)
    if urls_path:
        targets = read_urls_file(urls_path)
        if not targets:
            print(f"File daftar URL kosong atau tidak ditemukan: {urls_path}", file=sys.stderr)
            sys.exit(2)
    else:
        url = args.url
        if not url:
            url = input("Masukkan URL YouTube: ").strip()
        if not url:
            print("URL tidak boleh kosong.")
            sys.exit(2)
        targets = [url]

    fmt = args.format
    if not fmt:
        print("Pilih format:")
        print("  1) MP3 (audio saja)")
        print("  2) MP4 (video)")
        choice = input("Masukkan pilihan [1/2]: ").strip()
        fmt = "mp3" if choice == "1" else "mp4"

    outdir = args.outdir
    ensure_outdir(outdir)

    opts = build_opts(fmt, outdir, args.ffmpeg_location)

    try:
        with ytdlp.YoutubeDL(opts) as ydl:
            print(f"Memproses {len(targets)} URL…")
            ydl.download(targets)
        print(f"\nSelesai. File tersimpan di: {os.path.abspath(outdir)}")
    except KeyboardInterrupt:
        print("\nDibatalkan oleh pengguna.")
        sys.exit(130)
    except Exception as e:
        print(f"Terjadi kesalahan: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
