#!/usr/bin/env python3
"""
YouTube Research Helper
Usage: python3 yt_research.py "query" --max 5 --lang tr,en
Outputs JSON: [{id, title, url, description, transcript, duration}]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

WHISPER_ENV = os.path.expanduser("~/whisper-env/bin/python3")


def run(cmd, capture=True):
    result = subprocess.run(
        cmd, shell=True, capture_output=capture, text=True
    )
    return result.stdout.strip(), result.returncode


def search_videos(query, max_results=8):
    """Return list of {id, title, url, description, duration} via yt-dlp."""
    cmd = (
        f'yt-dlp "ytsearch{max_results}:{query}" '
        f'--print "%(id)s\t%(title)s\t%(duration)s\t%(description)s" '
        f'--no-download --no-warnings --quiet'
    )
    out, code = run(cmd)
    if code != 0 or not out:
        return []

    videos = []
    for line in out.splitlines():
        parts = line.split('\t', 3)
        if len(parts) < 3:
            continue
        vid_id = parts[0].strip()
        title = parts[1].strip()
        duration = parts[2].strip()
        description = parts[3].strip() if len(parts) > 3 else ""
        videos.append({
            "id": vid_id,
            "title": title,
            "url": f"https://www.youtube.com/watch?v={vid_id}",
            "duration": duration,
            "description": description[:500],
            "transcript": ""
        })
    return videos


def get_transcript(video_id, tmpdir, langs="tr,en"):
    """Try auto-subs first, fallback to whisper. Returns transcript string."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    out_tmpl = os.path.join(tmpdir, "%(id)s")

    # 1. Try auto-generated subtitles
    sub_cmd = (
        f'yt-dlp "{url}" --write-auto-subs --skip-download '
        f'--sub-lang "{langs}" --sub-format vtt '
        f'-o "{out_tmpl}" --no-warnings --quiet'
    )
    run(sub_cmd)

    # Find .vtt file
    for f in os.listdir(tmpdir):
        if f.startswith(video_id) and f.endswith(".vtt"):
            vtt_path = os.path.join(tmpdir, f)
            return parse_vtt(vtt_path)

    # 2. Fallback: download audio + whisper
    audio_path = os.path.join(tmpdir, f"{video_id}.mp3")
    audio_cmd = (
        f'yt-dlp "{url}" -x --audio-format mp3 '
        f'-o "{audio_path}" --no-warnings --quiet'
    )
    _, code = run(audio_cmd)
    if code != 0 or not os.path.exists(audio_path):
        return ""

    # Run faster-whisper
    whisper_script = f"""
import sys
sys.path.insert(0, '{os.path.expanduser("~/whisper-env/lib/python3.13/site-packages")}')
from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe("{audio_path}", beam_size=1)
text = " ".join(seg.text for seg in segments)
print(text)
"""
    whisper_cmd = f'{WHISPER_ENV} -c \'{whisper_script}\''
    out, code = run(whisper_cmd)
    if code == 0 and out:
        return out.strip()
    return ""


def parse_vtt(path):
    """Strip VTT timestamps, return clean text."""
    with open(path, encoding="utf-8") as f:
        content = f.read()

    lines = []
    seen = set()
    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("WEBVTT") or line.startswith("Kind:") or line.startswith("Language:"):
            continue
        if re.match(r'^\d+$', line):
            continue
        if re.match(r'[\d:.,\s]+-->', line):
            continue
        # Strip inline VTT tags
        line = re.sub(r'<[^>]+>', '', line)
        line = re.sub(r'&amp;', '&', line)
        if line and line not in seen:
            seen.add(line)
            lines.append(line)

    return " ".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", help="Search query")
    parser.add_argument("--max", type=int, default=8, help="Max videos to fetch")
    parser.add_argument("--lang", default="tr,en", help="Subtitle languages")
    parser.add_argument("--transcript", action="store_true", help="Also fetch transcripts")
    args = parser.parse_args()

    videos = search_videos(args.query, args.max)
    if not videos:
        print(json.dumps({"error": "No videos found", "query": args.query}))
        sys.exit(1)

    if args.transcript:
        with tempfile.TemporaryDirectory() as tmpdir:
            for video in videos:
                video["transcript"] = get_transcript(video["id"], tmpdir, args.lang)

    print(json.dumps(videos, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
