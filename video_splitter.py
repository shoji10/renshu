import os
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox


def get_ffmpeg_path():
    """FFmpegが利用可能かチェック"""
    try:
        subprocess.run(
            ["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        return "ffmpeg"
    except FileNotFoundError:
        messagebox.showerror(
            "エラー",
            "FFmpegが見つかりません。環境変数を通すか、スクリプト内のパスを設定してください。",
        )
        return None


def split_video():
    """1. 動画を【絶対に5分未満（4分59秒）】で正確に分割する関数"""
    ffmpeg_cmd = get_ffmpeg_path()
    if not ffmpeg_cmd:
        return

    # 入力ファイル選択
    input_file = filedialog.askopenfilename(
        title="分割する動画ファイルを選択してください",
        filetypes=[("MP4 files", "*.mp4")],
    )
    if not input_file:
        return

    # 出力フォルダ選択
    output_dir = filedialog.askdirectory(title="分割後の保存先フォルダを選択してください")
    if not output_dir:
        return

    base_name = os.path.splitext(os.path.basename(input_file))[0]

    # 出力ファイルテンプレート名
    output_template = os.path.join(output_dir, f"{base_name}_%03d.mp4")

    # 4分59秒（299秒）でシビアにカットするための再エンコード設定
    cmd = [
        ffmpeg_cmd,
        "-i",
        input_file,
        "-force_key_frames",
        "expr:gte(t,n_forced*299)",  # 299秒ごとに正確な区切り（キーフレーム）を強制配置
        "-f",
        "segment",
        "-segment_time",
        "299",  # 299秒で確実に区切る
        "-segment_start_number",
        "1",  # ナンバーを「001」から開始させる
        "-reset_timestamps",
        "1",
        "-c:v",
        "libx264",  # 高互換のH.264で再エンコード
        "-crf",
        "18",  # 最高峰の画質キープ
        "-c:a",
        "aac",  # 音声の音ズレを完全に防止
        output_template,
    ]

    try:
        print(
            "正確な分割処理中（再エンコードを伴うため少し時間がかかります）..."
        )
        subprocess.run(cmd, check=True)
        messagebox.showinfo(
            "完了",
            f"絶対に5分を超えない分割（4分59秒区切り）が完了しました！\nスタート番号: 001\n保存先: {output_dir}",
        )
    except subprocess.CalledProcessError as e:
        messagebox.showerror("エラー", f"分割処理に失敗しました:\n{e}")


def join_videos():
    """2. AI補正後の動画を結合する関数（保存先もフォルダ指定に改良）"""
    ffmpeg_cmd = get_ffmpeg_path()
    if not ffmpeg_cmd:
        return

    # 補正後動画があるフォルダ選択
    target_dir = filedialog.askdirectory(
        title="AI補正後の動画（連番）があるフォルダを選択してください"
    )
    if not target_dir:
        return

    # フォルダ内のmp4ファイルを取得してソート（ナンバー順）
    files = [f for f in os.listdir(target_dir) if f.endswith(".mp4")]
    files.sort()

    if not files:
        messagebox.showwarning(
            "警告", "指定されたフォルダに.mp4ファイルが見つかりません。"
        )
        return

    # FFmpeg用の結合リスト（テキストファイル）を作成
    list_file_path = os.path.join(target_dir, "file_list.txt")
    with open(list_file_path, "w", encoding="utf-8") as f:
        for file in files:
            safe_path = file.replace("'", "'\\''")
            f.write(f"file '{safe_path}'\n")

    # 【改良】出力ファイルの「保存先フォルダ」を指定
    output_dir = filedialog.askdirectory(
        title="結合後の動画を保存するフォルダを選択してください"
    )

    if not output_dir:
        os.remove(list_file_path)
        return

    # 保存先フォルダ内に「combined_output.mp4」という名前で自動作成
    output_file = os.path.join(output_dir, "combined_output.mp4")

    # 結合時は再エンコードなし（-c copy）で、画質劣化なし・瞬時に結合
    cmd = [
        ffmpeg_cmd,
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        list_file_path,
        "-c",
        "copy",
        output_file,
    ]

    try:
        print("結合処理中...")
        subprocess.run(cmd, check=True)
        messagebox.showinfo(
            "完了",
            f"結合が完了しました！\nファイル名: combined_output.mp4\n保存先: {output_dir}",
        )
    except subprocess.CalledProcessError as e:
        messagebox.showerror("エラー", f"結合処理に失敗しました:\n{e}")
    finally:
        if os.path.exists(list_file_path):
            os.remove(list_file_path)


# GUI画面の構築
root = tk.Tk()
root.title("動画 分割・結合ツール (AI補正前後に)")
root.geometry("400x200")

label = tk.Label(
    root, text="処理を選択してください", font=("Helvetica", 12, "bold")
)
label.pack(pady=20)

btn_split = tk.Button(
    root,
    text="1. 動画を5分未満で正確に分割",
    command=split_video,
    bg="#e1f5fe",
    width=25,
    height=2,
)
btn_split.pack(pady=5)

btn_join = tk.Button(
    root,
    text="2. 動画を順番に結合",
    command=join_videos,
    bg="#e8f5e9",
    width=25,
    height=2,
)
btn_join.pack(pady=5)

root.mainloop()