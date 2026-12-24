# вставить песню в готовый ролик: python muzyka.py ролик песня скорость начало_в_песне длина [добавка_громкости_дБ]
# скорость < 1: песня замедлена вместе с тоном, как «slowed» в тиктоке. Картинка не пересжимается
import subprocess, sys
F = "C:/1DEX1/tools/ffmpeg.exe"
video, song, speed, start, length = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
gain = float(sys.argv[6]) if len(sys.argv) > 6 else 0
out = video.replace(".mp4", "_muzyka.mp4")
a = f"[1:a]aresample=44100,atrim=start={start:.4f}:duration={length * speed + .2:.4f},asetpts=PTS-STARTPTS,asetrate={round(44100 * speed)},aresample=48000,volume={gain}dB,alimiter=limit=0.95:level=false,atrim=duration={length},afade=t=in:d=0.05,afade=t=out:st={length - .7:.3f}:d=0.7[a]"
subprocess.run([F, "-v", "error", "-y", "-i", video, "-i", song, "-filter_complex", a, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
print(out)
