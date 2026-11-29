import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog
from typing import Optional

TARGET_HEIGHT = 720
EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".m4v"}


def select_folder() -> Optional[Path]:
    """フォルダ選択ダイアログを表示し、選択されたパスを返す（キャンセル時はNone）"""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    selected = filedialog.askdirectory(title="変換したい動画が入ったフォルダを選択してください")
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

    output_dir = input_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    files = [
        p
        for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ]

    if not files:
        print(f"対象の動画ファイルが見つかりませんでした: {input_dir}")
        return

    print(f"対象フォルダ: {input_dir}")
    print(f"出力先フォルダ: {output_dir}")

    for src in sorted(files):
        height = get_video_height(src)
        if height is None:
            print(f"[スキップ] 解像度を取得できませんでした: {src.name}")
            continue

        # ファイル名は変更せず、別フォルダへ出力
        dst = output_dir / src.name

        # 720pより高解像度な動画をグラボ(3060)でエンコードを実行させ...ないでCPUで実行にしてる
        if height > TARGET_HEIGHT:
            print(f"[720p化] {src.name} (元高さ: {height}px) -> {dst}")
            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(src),
                "-vf",
                f"scale=-2:{TARGET_HEIGHT}",
                "-c:v",
                    #グラボ用をコメントアウト
                #"h264_nvenc",
                #"-cq",
                #"23",
                #"-preset",
                #"p7",
                    # NVENC のプリセットは p1（最速・効率低）〜 p7（低速・効率高）で指定する
                    # いきなり最速寄りにすると画質・容量の効率が落ちやすい
                    # p4（標準）や p5 付近から試し、必要なら -cq（数値が大きいほど容量減・画質低下）で調整する
                "libx264",
                "-crf",
                "20",
                "-preset",
                "medium",
                # ↑プリセットはデフォルト
                "-c:a",
                "copy",
                str(dst),
            ]
            subprocess.run(cmd, check=True)
        else:
            # 720p以下の場合は再エンコードせず -c copy で output へそのままコピーします
            #（完全に何もしない場合は else: 内の subprocess.run(...) を消して pass に変えてください）
            print(f"[スルー / コピー] {src.name} (元高さ: {height}px) -> {dst}")
            cmd = ["ffmpeg", "-y", "-i", str(src), "-c", "copy", str(dst)]
            # subprocess.run(cmd, check=True)
            pass
           

    print("完了しました。")


if __name__ == "__main__":
    main()