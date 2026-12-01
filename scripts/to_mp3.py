"""Extract one local audio stream to a verified MP3 using installed tools."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def find_binary(name, sibling=None):
    explicit = os.environ.get(name.upper())
    skill_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    candidates = [explicit] if explicit else [
        (sibling.parent / name) if sibling else name,
        name,
        skill_home / "skills" / "manim" / ".runtime" / "bin" / name,
    ]
    for candidate in candidates:
        found = shutil.which(str(candidate))
        if found:
            return Path(found)
    raise ValueError(f"找不到可运行的 {name}，可用 {name.upper()} 指定本机已有的程序。")


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{args[0]} 运行失败")
    return result.stdout


def inspect(probe, path):
    return json.loads(run(probe, "-v", "error", "-select_streams", "a",
                          "-show_entries", "format=format_name:stream=index,codec_name:stream_tags=language,title",
                          "-of", "json", path))


def select_stream(streams, number):
    if not streams:
        raise ValueError("源文件没有音轨。")
    if number is None and len(streams) == 1:
        return streams[0]
    for stream in streams:
        if stream["index"] == number:
            return stream
    choices = []
    for stream in streams:
        tags = stream.get("tags", {})
        choices.append(" · ".join(str(x) for x in (stream["index"], stream["codec_name"],
                                                    tags.get("language"), tags.get("title")) if x is not None))
    raise ValueError("请用 --track 选择音轨编号。可用音轨如下\n" + "\n".join(choices))


def check_audio(ffmpeg, path):
    run(ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", path, "-map", "0:a:0", "-f", "null", "-")


def convert(args):
    source = args.source.expanduser().resolve(strict=True)
    dest = args.output.expanduser().absolute() if args.output else source.with_suffix(".mp3")
    if dest.suffix.lower() != ".mp3":
        raise ValueError("输出文件需使用 .mp3 扩展名。")
    ffmpeg = find_binary("ffmpeg")
    probe = find_binary("ffprobe", ffmpeg)
    media = inspect(probe, source)
    stream = select_stream(media.get("streams", []), args.track)
    original_mp3 = media["format"]["format_name"] == "mp3" and stream["codec_name"] == "mp3"
    if original_mp3 and (not args.output and source.suffix.lower() == ".mp3" or dest.resolve() == source):
        check_audio(ffmpeg, source)
        return source
    if dest.exists() or dest.is_symlink():
        raise ValueError(f"输出位置已占用，请指定其他 .mp3 路径：{dest}")
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        staged = Path(scratch) / "audio.mp3"
        if original_mp3:
            shutil.copyfile(source, staged)
        else:
            encoding = ["-c:a", "copy"] if stream["codec_name"] == "mp3" else ["-c:a", "libmp3lame", "-q:a", "2"]
            run(ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", source,
                "-map", f"0:{stream['index']}", *encoding, staged)
        converted = inspect(probe, staged)
        if [s["codec_name"] for s in converted.get("streams", [])] != ["mp3"]:
            raise ValueError("导出的文件未通过 MP3 编码检查。")
        check_audio(ffmpeg, staged)
        with staged.open("rb") as src, dest.open("xb") as dst:
            try:
                shutil.copyfileobj(src, dst)
                dst.flush()
            except BaseException:
                dest.unlink()
                raise
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--track", type=int, help="输入文件里的音轨编号")
    try:
        print(convert(parser.parse_args()))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
