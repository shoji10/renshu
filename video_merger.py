import os
import subprocess
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox

class VideoMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("動画結合ツール (FFmpeg版)")
        self.root.geometry("500x400")
        self.file_paths = []

        tk.Label(root, text="結合する動画ファイルを選択してください", font=("Helvetica", 10, "bold")).pack(pady=10)

        self.listbox = tk.Listbox(root, selectmode=tk.SINGLE, width=60, height=10)
        self.listbox.pack(pady=5)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="ファイル追加", command=self.add_files).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="選択解除/削除", command=self.remove_file).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="上へ移動", command=self.move_up).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="下へ移動", command=self.move_down).grid(row=0, column=3, padx=5)

        tk.Button(root, text="結合して保存", command=self.merge_videos, bg="#4CAF50", fg="white", font=("Helvetica", 11, "bold")).pack(pady=15)

    def add_files(self):
        files = filedialog.askopenfilenames(
            title="動画ファイルを選択",
            filetypes=[("動画ファイル", "*.mp4 *.avi *.mov *.mkv"), ("すべてのファイル", "*.*")]
        )
        for f in files:
            if f not in self.file_paths:
                self.file_paths.append(f)
                self.listbox.insert(tk.END, os.path.basename(f))

    def remove_file(self):
        selected = self.listbox.curselection()
        if selected:
            idx = selected[0]
            self.listbox.delete(idx)
            del self.file_paths[idx]

    def move_up(self):
        selected = self.listbox.curselection()
        if selected and selected[0] > 0:
            idx = selected[0]
            self.file_paths[idx], self.file_paths[idx-1] = self.file_paths[idx-1], self.file_paths[idx]
            text = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx-1, text)
            self.listbox.selection_set(idx-1)

    def move_down(self):
        selected = self.listbox.curselection()
        if selected and selected[0] < len(self.file_paths) - 1:
            idx = selected[0]
            self.file_paths[idx], self.file_paths[idx+1] = self.file_paths[idx+1], self.file_paths[idx]
            text = self.listbox.get(idx)
            self.listbox.delete(idx)
            self.listbox.insert(idx+1, text)
            self.listbox.selection_set(idx+1)

    def merge_videos(self):
        if len(self.file_paths) < 2:
            messagebox.showwarning("警告", "結合するには2つ以上の動画ファイルを選択してください。")
            return

        output_path = filedialog.asksaveasfilename(
            title="結合後の保存先とファイル名を入力",
            defaultextension=".mp4",
            filetypes=[("MP4 file", "*.mp4")]
        )

        if not output_path:
            return

        try:
            # FFmpeg用のリストファイルを作成
            with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt", encoding="utf-8") as f:
                list_file_path = f.name
                for path in self.file_paths:
                    # Windowsパスのバックスラッシュをエスケープ
                    clean_path = path.replace("\\", "/")
                    f.write(f"file '{clean_path}'\n")

            # FFmpegの実行（再エンコードなしの高速結合）
            cmd = [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", list_file_path, "-c", "copy", output_path
            ]
            
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            # 一時ファイルの削除
            if os.path.exists(list_file_path):
                os.remove(list_file_path)

            if result.returncode == 0:
                messagebox.showinfo("完了", f"動画の結合が完了しました！\n保存先: {output_path}")
            else:
                messagebox.showerror("エラー", f"FFmpegの処理でエラーが発生しました:\n{result.stderr}")

        except Exception as e:
            messagebox.showerror("エラー", f"実行エラーが発生しました:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoMergerApp(root)
    root.mainloop()