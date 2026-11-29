import os
import shutil
from pathlib import Path

# --- 【設定項目】---
# 整理したいフォルダ（1000個のフォルダが入っている場所）のパスを指定してください
# 例: TARGET_DIR = r'D:\Photos\A_Folder'
TARGET_DIR = r'C:\Users\subta\Downloads\リサイズ済' 

def flatten_resized_folders():
    root_path = Path(TARGET_DIR)
    
    # パスが存在するか確認
    if not root_path.exists():
        print(f"エラー: 指定されたフォルダが存在しません: {TARGET_DIR}")
        return

    print(f"--- 整理を開始します: {root_path} ---")
    count = 0

    # 1. Aフォルダ直下の各フォルダを走査
    for sub_dir in root_path.iterdir():
        if not sub_dir.is_dir():
            continue
        
        # 2. 各フォルダの中に 'resized' フォルダがあるか確認
        resized_dir = sub_dir / 'resized'
        
        if resized_dir.exists() and resized_dir.is_dir():
            print(f"  [移動中] {sub_dir.name}/resized 内のファイルを移動します")
            
            # 3. resized内のファイルを一つ上の階層へ移動
            for file_path in resized_dir.iterdir():
                # 移動先のパス（sub_dir直下）
                destination = sub_dir / file_path.name
                
                # ファイル移動（上書き確認なしで移動します）
                shutil.move(str(file_path), str(destination))
            
            # 4. 空になった resized フォルダを削除
            resized_dir.rmdir()
            count += 1
            
    print(f"--- 完了しました ---")
    print(f"合計 {count} 個の 'resized' フォルダを整理しました。")

if __name__ == '__main__':
    flatten_resized_folders()