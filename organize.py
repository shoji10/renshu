import os
import shutil
from pathlib import Path
import patoolib  # 追加

# --- 設定項目 ---
#cドライブのダウンロード内に変換フォルダを入れた例→r'C:\Users\subta\Downloads\renshu'#
ROOT_DIR = r'F:\イラスト\0PxDownloader\301-400'
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
# 対応する圧縮形式
ARCHIVE_EXTENSIONS = {'.zip', '.rar', '.7z', '.tar', '.gz'}

def organize_files():
    path_obj = Path(ROOT_DIR)
    
    for parent_folder in path_obj.iterdir():
        if not parent_folder.is_dir():
            continue
        
        print(f"--- 処理中: {parent_folder.name} ---")
        
        # 1. & 2. 圧縮ファイルの展開と削除
        for file in parent_folder.iterdir():
            if file.suffix.lower() in ARCHIVE_EXTENSIONS:
                print(f"  [展開開始] {file.name}")
                try:
                    # patoolで解凍 (outdirに展開先を指定)
                    patoolib.extract_archive(str(file), outdir=str(parent_folder), verbosity=-1)
                    file.unlink() # 展開成功後に削除
                    print(f"  [削除完了] {file.name}")
                except Exception as e:
                    print(f"  [エラー] {file.name} の解凍に失敗しました: {e}")

        # 3. & 4. & 5. サブフォルダ内の処理 (以前のまま)
        for sub_folder in parent_folder.iterdir():
            if sub_folder.is_dir():
                images = [f for f in sub_folder.iterdir() if f.suffix.lower() in IMAGE_EXTENSIONS]
                
                if images:
                    print(f"  [画像移動] {sub_folder.name} から {len(images)} 枚の画像を移動")
                    for i, img_path in enumerate(sorted(images)):
                        new_name = f"{sub_folder.name}_{i+1:03}{img_path.suffix}"
                        destination = parent_folder / new_name
                        shutil.move(str(img_path), str(destination))
                
                # 5. 空になったサブフォルダを削除
                if not any(sub_folder.iterdir()):
                    sub_folder.rmdir()
                    print(f"  [フォルダ削除] {sub_folder.name}")

if __name__ == '__main__':
    organize_files()
    print("すべての作業が完了しました。")