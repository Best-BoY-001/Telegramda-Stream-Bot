import asyncio
import subprocess

# Global process
_ffmpeg_process = None

async def start_stream(video_path: str, rtmp_url: str):
    global _ffmpeg_process

    if _ffmpeg_process is not None and _ffmpeg_process.returncode is None:
        return "⚠️ Oqim allaqachon ishlayapti!"

    cmd = [
        "ffmpeg",
        "-re",  # videoni real vaqt rejimida uzatadi
        "-i", video_path,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-tune", "zerolatency",
        "-c:a", "aac",
        "-ar", "44100",
        "-b:a", "128k",
        "-f", "flv",
        rtmp_url
    ]

    _ffmpeg_process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    return "✅ Oqim boshlandi!"


async def stop_stream():
    global _ffmpeg_process
    if _ffmpeg_process is not None:
        _ffmpeg_process.terminate()
        try:
            await _ffmpeg_process.wait()
        except Exception:
            pass
        _ffmpeg_process = None
        print("🛑 Oqim to‘xtatildi!")
    else:
        print("⚠️ Oqim ishlamayapti!")


def is_streaming() -> bool:
    global _ffmpeg_process
    return _ffmpeg_process is not None and _ffmpeg_process.returncode is None
