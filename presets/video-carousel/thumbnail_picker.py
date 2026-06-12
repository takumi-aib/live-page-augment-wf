"""動画URLからベストサムネを自動選定する（Vimeo/YouTube/任意mp4 対応）。

ステップ:
  1. yt-dlp で動画ダウンロード（mp4直リンクならスキップ可）
  2. ffprobe で長さ取得
  3. ffmpeg で等間隔に複数フレーム抽出
  4. Gemini Vision で「BEST: frame_X.jpg」回答
  5. フォールバック: API失敗時は中央フレームを採用
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
from common import get_gemini_client, gemini_model  # type: ignore


PROMPT = """これはあるオンライン動画の候補フレームです。
このフレームの中から「YouTube/SNSのサムネとして、思わず動画をクリックして見たくなる」最も魅力的な1枚を選んでください。

評価軸：
1. 人物の表情・身振りが伝わる人物カット（顔がはっきり写っているもの優先）
2. 画面共有の内容が「面白そう」と一目でわかるもの
3. 暗転・読み込み中・空白・ロゴだけ・タイトル画面のようなフレームは避ける
4. テキストが過剰・読めない・潰れているフレームは避ける

最後に「BEST: <ファイル名>」の形式で1枚だけ選んでください。理由を1〜2文で添えてください。
"""


def _url_for(v: dict) -> str:
    src = v.get("source", "vimeo")
    if src == "vimeo":
        h = v.get("hash") or ""
        return f"https://player.vimeo.com/video/{v['id']}" + (f"?h={h}" if h else "")
    elif src == "youtube":
        return f"https://www.youtube.com/watch?v={v['id']}"
    elif src == "direct_mp4":
        return v.get("link_url") or v["id"]
    raise ValueError(f"unknown source: {src}")


def _download(v: dict, tmp_dir: Path) -> Path | None:
    """yt-dlp で動画をダウンロード。direct_mp4 は URL を直接 ffmpeg に渡せるので None を返してもよい。"""
    if v.get("source") == "direct_mp4":
        # ffmpeg は URL を直接読めるので URL を返す
        url = _url_for(v)
        # We won't actually download, just signal ffmpeg to use URL directly
        return None  # caller handles by passing url to ffmpeg
    if shutil.which("yt-dlp") is None:
        raise RuntimeError("yt-dlp not found. brew install yt-dlp")
    out = tmp_dir / f"{v['id']}.mp4"
    if out.exists():
        return out
    cmd = ["yt-dlp", "-o", str(out)]
    # 限定公開の埋め込み動画は埋め込み元ドメインの Referer が必要なことがある。
    # 動画ごとに inputs の "referer" で指定（未指定なら付けない）。
    referer = v.get("referer") or os.environ.get("VIDEO_REFERER")
    if referer:
        cmd += ["--referer", referer]
    cmd += ["-f", "bv*[height<=480]/bv*[height=360]/best", _url_for(v)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        print(f"[thumb] yt-dlp failed for {v['id']}: {r.stderr[-500:]}", file=sys.stderr)
        return None
    return out


def _ffprobe_duration(video_path) -> float:
    cmd = ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(video_path)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def _extract_frames(video, dest: Path, count: int = 11) -> list[Path]:
    dur = _ffprobe_duration(video)
    if dur <= 0:
        return []
    step = max(1, int(dur / (count + 1)))
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for i in range(1, count + 1):
        sec = step * i
        out = dest / f"frame_{sec:04d}.jpg"
        cmd = ["ffmpeg", "-ss", str(sec), "-i", str(video), "-frames:v", "1", "-q:v", "2",
               str(out), "-y", "-loglevel", "error"]
        subprocess.run(cmd, capture_output=True)
        if out.exists():
            paths.append(out)
    return paths


def _gemini_pick(frames: list[Path]) -> Path | None:
    """Gemini Vision にフレームを渡し BEST: <name> を返してもらう。"""
    client = get_gemini_client()
    if client is None:
        return None
    model = gemini_model()
    contents = [PROMPT]
    for f in frames:
        with open(f, "rb") as fp:
            contents.append({"inline_data": {"mime_type": "image/jpeg", "data": fp.read()}})
        contents.append(f"^ {f.name}")
    try:
        resp = client.models.generate_content(model=model, contents=contents)
        text = resp.text or ""
    except Exception as e:
        print(f"[thumb] Gemini error: {e}", file=sys.stderr)
        return None
    m = re.search(r"BEST[:\s]*([a-zA-Z0-9_\-]+\.jpg)", text)
    if not m:
        return None
    name = m.group(1)
    for f in frames:
        if f.name == name:
            return f
    return None


def pick_thumbnails_for_videos(videos: list[dict], out_dir: Path) -> dict[str, Path]:
    """各動画について1枚ずつサムネを選定して out_dir に thumb_{id}.jpg として保存。返り値: {id: path}."""
    tmp_video = out_dir / "_tmp_videos"
    tmp_frames = out_dir / "_tmp_frames"
    tmp_video.mkdir(parents=True, exist_ok=True)
    tmp_frames.mkdir(parents=True, exist_ok=True)

    results: dict[str, Path] = {}
    for v in videos:
        try:
            vp = _download(v, tmp_video)
            if vp is None and v.get("source") == "direct_mp4":
                vp = _url_for(v)  # ffmpeg can accept URLs
            if not vp:
                print(f"[thumb] skip {v['id']}: download failed", file=sys.stderr)
                continue
            frame_dir = tmp_frames / v["id"]
            frames = _extract_frames(vp, frame_dir)
            if not frames:
                print(f"[thumb] no frames for {v['id']}", file=sys.stderr)
                continue
            best = _gemini_pick(frames) or frames[len(frames) // 2]
            final = out_dir / f"thumb_{v['id']}.jpg"
            shutil.copyfile(best, final)
            results[v["id"]] = final
            print(f"[thumb] {v['id']} -> {final.name}", file=sys.stderr)
        except Exception as e:
            print(f"[thumb] error on {v.get('id')}: {e}", file=sys.stderr)
    return results
