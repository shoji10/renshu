import shutil
from pathlib import Path

# --- 設定 ---
# Trueなら削除せず表示のみ、Falseなら実際に削除します
DRY_RUN = False
# ----------------

def clean_files_in_subfolders(parent_path):
    parent = Path(parent_path)
    
    if not parent.exists():
        print(f"エラー: パスが見つかりません: {parent_path}")
        return

    print(f"--- 実行モード: {'[テスト実行]' if DRY_RUN else '[本番削除実行]'} ---")

    for child in parent.iterdir():
        if child.is_dir():
            # そのフォルダ内の削除対象ファイルをリストアップ
            files_to_delete = []
            for item in child.iterdir():
                # 1. フォルダはすべてスキップ
                if item.is_dir():
                    continue 
                # 2. .gifファイルはスキップ
                if item.suffix.lower() == ".gif":
                    continue
                
                # それ以外は削除対象候補
                files_to_delete.append(item)
            
            # 削除対象ファイルがある場合のみ表示/処理
            if files_to_delete:
                if DRY_RUN:
                    print(f"[削除対象あり]: {child.name} (ファイル数: {len(files_to_delete)})")
                else:
                    try:
                        for file in files_to_delete:
                            file.unlink() # ファイル削除
                        print(f"[削除完了]: {child.name} ({len(files_to_delete)}個のファイルを削除しました)")
                    except Exception as e:
                        print(f"[削除失敗]: {child.name} - エラー: {e}")

# 使用例
if __name__ == "__main__":
    clean_files_in_subfolders(r"D:\pixiv")

#主な動作仕様
#探索範囲: 指定した親フォルダの「1階層下のサブフォルダ内」のみが対象です。
#親フォルダ直下に置かれたファイルや、2階層より深いフォルダの中身には手をつけません。
#残すもの: 拡張子が .gif（大文字の .GIF も含む）のファイル、
#およびサブフォルダ内のさらなるフォルダはすべてスキップして保護します。
#消すもの: 上記以外のファイル（.jpg、.png、.txt など）をすべて削除します。
#ゴミ箱への移動ではなく、unlink() による完全削除です。

#使い方（3ステップ）
#対象パスの指定: 最下部の clean_files_in_subfolders(r"C:サンプル") の部分を、
#整理したい親フォルダの正しいパス（例: r"C:\サンプル"）に書き換えます。
#テスト実行（推奨）: 上部の設定を DRY_RUN = True に変更して実行します。
#ファイルは削除されず、「どのサブフォルダに何個の削除対象ファイルがあるか」だけが画面に表示されます。
#本番実行: テスト結果に問題がなければ DRY_RUN = False に戻して実行し、ファイルを削除します。