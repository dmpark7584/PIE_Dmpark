#!/usr/bin/env python3
"""쇼츠 한 편을 timeline.json 하나로 조립합니다.

이미지에 움직임(확대/이동)을 주고, 장면 전환, 한글 자막, 대사·효과음·배경음을 합쳐
9:16 mp4로 내보냅니다. 자막 파일(.srt)도 함께 만들어 업로드할 때 쓸 수 있어요.

사용법
    python3 tools/build_short.py shorts/01_payphone-father
    python3 tools/build_short.py shorts/01_payphone-father --placeholders   # 이미지가 없으면 임시 이미지 생성
    python3 tools/build_short.py shorts/01_payphone-father --preview        # 540x960 빠른 시험본

대사 싱크
    lines[]에 "audio" 파일이 있으면 그 녹음 길이에 맞춰 자막이 끝나요.
    녹음이 없으면 timeline.json에 적힌 start/end를 그대로 씁니다.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FONTS = REPO / "assets" / "fonts"

MOTIONS = {
    # zoom 식, x 식, y 식  (p = 0→1 진행률)
    "zoom_in":      ("1+0.10*{p}",  "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    "zoom_in_slow": ("1+0.05*{p}",  "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    "zoom_in_fast": ("1+0.18*{p}",  "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    "zoom_out":     ("1.12-0.10*{p}", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
    "pan_right":    ("1.12", "(iw-iw/zoom)*{p}",     "(ih-ih/zoom)/2"),
    "pan_left":     ("1.12", "(iw-iw/zoom)*(1-{p})", "(ih-ih/zoom)/2"),
    "pan_up":       ("1.12", "(iw-iw/zoom)/2", "(ih-ih/zoom)*(1-{p})"),
    "pan_down":     ("1.12", "(iw-iw/zoom)/2", "(ih-ih/zoom)*{p}"),
    "hold":         ("1.03", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),
}

# ASS 자막 스타일 (PlayRes 1080x1920 기준)
# 이름, 글꼴, 크기, 글자색, 테두리색, 굵게, 기울임, 테두리, 그림자, 정렬, 세로여백
STYLES = [
    ("caption",  "NanumSquare",      82, "&H00FFFFFF", "&H00000000", 1, 0, 6, 2, 8, 360),
    ("dialogue", "NanumSquare",      66, "&H00FFFFFF", "&H00000000", 1, 0, 5, 2, 2, 560),
    ("thought",  "NanumSquare",      62, "&H00E8D9C8", "&H00301E10", 1, 1, 5, 2, 2, 560),
    ("phone",    "NanumSquare",      64, "&H00C8F0FF", "&H00002030", 1, 1, 5, 2, 2, 560),
    ("sfx",      "NanumSquare",      54, "&H00B4B4B4", "&H00000000", 0, 1, 4, 0, 2, 760),
    ("note",     "Nanum Pen Script", 120, "&H00202838", "&H00F0F4F8", 0, 0, 2, 0, 5, 0),
    ("ending",   "NanumMyeongjo",    86, "&H00FFFFFF", "&H00000000", 1, 0, 5, 3, 8, 330),
]
SPEAKER_COLOR = "&H0066D9FF&"  # 화자 이름: 노란빛


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"실패: {' '.join(map(str, cmd[:6]))} ...")
    return r


def audio_len(path: Path) -> float:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path)) as w:
                return w.getnframes() / w.getframerate()
        except wave.Error:
            pass
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.strip())


def ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def resolve_lines(tl, base: Path):
    """녹음 파일이 있으면 자막 끝 시각을 녹음 길이에 맞춤."""
    out = []
    for ln in tl["lines"]:
        ln = dict(ln)
        a = ln.get("audio")
        if a and (base / a).exists():
            ln["end"] = round(ln["start"] + audio_len(base / a) + 0.25, 2)
            ln["synced"] = True
        out.append(ln)
    return out


def write_ass(lines, path: Path, size):
    w, h = size
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    ]
    for (n, f, s, c, oc, b, i, o, sh, al, mv) in STYLES:
        head.append(f"Style: {n},{f},{s},{c},&H000000FF,{oc},&H80000000,"
                    f"{-1 if b else 0},{-1 if i else 0},0,0,100,100,0,0,1,{o},{sh},{al},90,90,{mv},1")
    head += ["", "[Events]",
             "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ev = []
    for ln in lines:
        st = ln["style"]
        text = ln["text"]
        if st == "thought":
            text = f"({text})"
        if ln.get("speaker") and st in ("dialogue", "thought", "phone"):
            tag = ln["speaker"] + (" (전화)" if st == "phone" else "")
            text = f"{{\\c{SPEAKER_COLOR}\\fs48}}{tag}{{\\r}}\\N{text}"
        fade = "{\\fad(600,400)}" if st in ("ending", "note") else "{\\fad(150,150)}"
        ev.append(f"Dialogue: 0,{ass_time(ln['start'])},{ass_time(ln['end'])},{st},,0,0,0,,{fade}{text}")
    path.write_text("\n".join(head + ev) + "\n", encoding="utf-8")


def write_srt(lines, path: Path):
    rows = []
    for i, ln in enumerate([l for l in lines if l["style"] != "sfx"], 1):
        t = ln["text"].replace("\\N", "\n")
        if ln.get("speaker"):
            t = f"{ln['speaker']}: {t}"
        rows.append(f"{i}\n{srt_time(ln['start'])} --> {srt_time(ln['end'])}\n{t}\n")
    path.write_text("\n".join(rows), encoding="utf-8")


def make_placeholder(shot, path: Path, size):
    from PIL import Image, ImageDraw, ImageFont
    w, h = size
    hue = [(28, 34, 58), (44, 30, 30), (24, 44, 40), (48, 40, 24), (30, 30, 46)][shot["id"] % 5]
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = 0.45 + 0.55 * (1 - abs(y / h - 0.45))
        d.line([(0, y), (w, y)], fill=tuple(int(c * k * 1.6) for c in hue))
    for x in range(0, w, 120):  # 움직임이 보이도록 격자
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 30), width=1)
    for y in range(0, h, 120):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 30), width=1)
    big = ImageFont.truetype(str(FONTS / "NanumSquareB.ttf"), 260)
    mid = ImageFont.truetype(str(FONTS / "NanumSquareB.ttf"), 54)
    d.text((w / 2, h * 0.40), f"{shot['id']:02d}", font=big, anchor="mm", fill=(235, 235, 235))
    label = shot.get("label", "")
    # 긴 설명은 줄바꿈
    words, rows, cur = label.split(" "), [], ""
    for wd in words:
        if len(cur + " " + wd) > 16:
            rows.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    rows.append(cur)
    for i, r in enumerate(rows):
        d.text((w / 2, h * 0.52 + i * 72), r, font=mid, anchor="mm", fill=(220, 220, 220))
    d.text((w / 2, h * 0.93), "임시 이미지", font=mid, anchor="mm", fill=(150, 150, 150))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def render_shot(shot, src: Path, out: Path, size, fps):
    w, h = size
    dur = shot["end"] - shot["start"]
    n = max(1, int(round(dur * fps)))
    z, x, y = MOTIONS.get(shot.get("motion", "hold"), MOTIONS["hold"])
    p = f"(on/{max(n - 1, 1)})"
    z, x, y = (e.format(p=p) for e in (z, x, y))
    vf = [
        f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase",
        f"crop={w * 2}:{h * 2}",
        f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={w}x{h}:fps={fps}",
    ]
    if shot.get("fade_in"):
        vf.append(f"fade=t=in:st=0:d={shot['fade_in']}")
    if shot.get("fade_out"):
        vf.append(f"fade=t=out:st={dur - shot['fade_out']:.3f}:d={shot['fade_out']}")
    vf.append("format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", ",".join(vf),
         "-frames:v", str(n), "-r", str(fps), "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", str(out)])


def build_audio(tl, lines, base: Path, out: Path, duration: float):
    inputs, filters, labels = [], [], []
    items = [(l["start"], base / l["audio"], 1.0) for l in lines if l.get("audio") and (base / l["audio"]).exists()]
    items += [(s["start"], base / s["file"], s.get("volume", 1.0)) for s in tl.get("sfx", []) if (base / s["file"]).exists()]
    for i, (start, f, vol) in enumerate(items):
        inputs += ["-i", str(f)]
        ms = int(start * 1000)
        filters.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    bgm = tl.get("bgm")
    if bgm and (base / bgm["file"]).exists():
        i = len(items)
        inputs += ["-stream_loop", "-1", "-i", str(base / bgm["file"])]
        fo = bgm.get("fade_out", 2)
        filters.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{duration},"
                       f"volume={bgm.get('volume', 0.25)},afade=t=out:st={duration - fo}:d={fo}[a{i}]")
        labels.append(f"[a{i}]")
    used = [str(p) for _, p, _ in items] + ([bgm["file"]] if bgm and (base / bgm["file"]).exists() else [])
    if not labels:
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-t", str(duration), "-c:a", "pcm_s16le", str(out)])
        return used
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                   f"apad,atrim=0:{duration},alimiter=limit=0.95[out]")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters),
         "-map", "[out]", "-c:a", "pcm_s16le", str(out)])
    return used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("short_dir")
    ap.add_argument("--placeholders", action="store_true", help="없는 이미지는 임시 이미지로 채움")
    ap.add_argument("--preview", action="store_true", help="540x960 빠른 시험본")
    args = ap.parse_args()

    base = Path(args.short_dir).resolve()
    tl = json.loads((base / "timeline.json").read_text(encoding="utf-8"))
    size = tuple(tl.get("size", [1080, 1920]))
    if args.preview:
        size = (size[0] // 2, size[1] // 2)
    fps = tl.get("fps", 30)
    duration = tl.get("duration") or max(s["end"] for s in tl["shots"])

    missing = [s for s in tl["shots"] if not (base / s["image"]).exists()]
    if missing and not args.placeholders:
        names = ", ".join(s["image"] for s in missing)
        raise SystemExit(f"이미지가 없어요: {names}\n임시 이미지로 시험하려면 --placeholders 를 붙이세요.")
    for s in missing:
        make_placeholder(s, base / s["image"], tuple(tl.get("size", [1080, 1920])))

    lines = resolve_lines(tl, base)
    outdir = base / "output"
    outdir.mkdir(exist_ok=True)
    stem = base.name + ("_preview" if args.preview else "")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        parts = []
        for s in tl["shots"]:
            seg = td / f"shot{s['id']:02d}.mp4"
            print(f"장면 {s['id']:02d} 만드는 중 ({s['start']}~{s['end']}초, {s.get('motion', 'hold')})")
            render_shot(s, base / s["image"], seg, size, fps)
            parts.append(seg)
        (td / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(td / "list.txt"),
             "-c", "copy", str(td / "video.mp4")])

        ass = td / "subs.ass"
        write_ass(lines, ass, (1080, 1920))  # PlayRes 고정 → 시험본에서도 비율 그대로
        used = build_audio(tl, lines, base, td / "audio.wav", duration)

        final = outdir / f"{stem}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(td / "video.mp4"), "-i", str(td / "audio.wav"),
             "-vf", f"ass={ass}:fontsdir={FONTS}", "-c:v", "libx264", "-preset", "medium",
             "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
             "-t", str(duration), "-movflags", "+faststart", str(final)])
        shutil.copy(ass, outdir / f"{stem}.ass")
    write_srt(lines, outdir / f"{base.name}.srt")

    synced = sum(1 for l in lines if l.get("synced"))
    print(f"\n완성: {final}")
    print(f"자막: {outdir / (base.name + '.srt')}")
    print(f"녹음에 맞춘 대사: {synced}개 / 녹음 없는 대사는 timeline.json 시간 사용")
    print(f"사용한 소리 파일: {len(used)}개" + ("" if used else " (무음)"))
    if missing:
        print(f"임시 이미지: {len(missing)}장 (images/ 폴더의 같은 이름 파일을 바꾸면 돼요)")


if __name__ == "__main__":
    main()
