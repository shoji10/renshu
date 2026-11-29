import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog
from typing import List, Optional

TARGET_HEIGHT = 720
EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".m4v"}
OUTPUT_TXT_NAME = "target_videos_720p_plus.txt"


def select_folder() -> Optional[Path]:
    """フォルダ選択ダイアログを表示し、選択されたパスを返す（キャンセル時はNone）"""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    selected = filedialog.askdirectory(title="調査したい動画が入ったフォルダを選択してください")
    root.destroy()

    if not selected:
        return None
    return Path(selected)


def get_video_height(file_path: Path) -> Optional[int]:
    """ffprobe で先頭ビデオストリームの高さ(px)を取得する"""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=height",
        "-of",
        "csv=p=0",
        str(file_path),
    ]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, check=True, encoding="utf-8"
        )
        raw = result.stdout.strip().splitlines()
        if not raw:
            return None
        return int(raw[0])
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


def main() -> None:
    input_dir = select_folder()
    if input_dir is None:
        print("フォルダ選択がキャンセルされました。終了します。")
        return

    files = [
        p
        for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ]

    if not files:
        print(f"対象の動画ファイルが見つかりませんでした: {input_dir}")
        return

    matched_names: List[str] = []

    for src in sorted(files):
        height = get_video_height(src)
        if height is None:
            print(f"[スキップ] 解像度を取得できませんでした: {src.name}")
            continue

        # 「720p以上（高さ720px以上）」を抽出（720px超のみにしたい場合は `>` に変更）
        if height > TARGET_HEIGHT:
            print(f"[該当 / {height}px] {src.name}")
            matched_names.append(src.name)
        else:
            print(f"[対象外 / {height}px] {src.name}")

    txt_path = input_dir / OUTPUT_TXT_NAME
    txt_path.write_text("\n".join(matched_names) + ("\n" if matched_names else ""), encoding="utf-8")

    print(f"完了しました。該当件数: {len(matched_names)}件")
    print(f"出力ファイル: {txt_path}")


if __name__ == "__main__":
    main()