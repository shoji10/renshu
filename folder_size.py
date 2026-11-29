import os
import sys
import argparse
from pathlib import Path


def format_size(bytes_size: int) -> str:
    """バイト数を適切な単位 (B, KB, MB, GB, TB) に変換"""
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(bytes_size)
    unit_index = 0
    while size >= 1024.0 and unit_index < len(units) - 1:
        size /= 1024.0
        unit_index += 1
    return f"{size:.2f} {units[unit_index]}"


def get_dir_size(path: Path) -> int:
    """指定パス配下の全ファイル合計サイズを再帰的に取得（リンクは追従しない）"""
    total = 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat(follow_symlinks=False).st_size
                    elif entry.is_dir(follow_symlinks=False):
                        total += get_dir_size(Path(entry.path))
                except (PermissionError, FileNotFoundError, OSError):
                    continue
    except (PermissionError, FileNotFoundError, OSError):
        pass
    return total


def analyze_directory(target_path: Path):
    target_path = target_path.resolve()
    if not target_path.exists() or not target_path.is_dir():
        print(f"エラー: 指定されたディレクトリが存在しません: {target_path}")
        return

    print(f"集計中: {target_path} ...\n")

    root_total = get_dir_size(target_path)
    print(f"{target_path.name} (合計: {format_size(root_total)})")

    # 第1階層のフォルダを取得
    try:
        l1_dirs = [p for p in target_path.iterdir() if p.is_dir()]
    except (PermissionError, OSError) as e:
        print(f"ディレクトリの読み取り権限がありません: {e}")
        return

    # 第1階層のサイズを計算して降順ソート
    l1_data = []
    for d1 in l1_dirs:
        size1 = get_dir_size(d1)
        l1_data.append((d1, size1))
    l1_data.sort(key=lambda x: x[1], reverse=True)

    # 表示処理
    for d1, size1 in l1_data:
        print(f"{d1.name}: {format_size(size1)}")

        # 第2階層のフォルダを取得
        try:
            l2_dirs = [p for p in d1.iterdir() if p.is_dir()]
            l2_data = []
            for d2 in l2_dirs:
                size2 = get_dir_size(d2)
                l2_data.append((d2, size2))
            l2_data.sort(key=lambda x: x[1], reverse=True)

            for d2, size2 in l2_data:
                print(f"  {d2.name}: {format_size(size2)}")
        except (PermissionError, OSError):
            print(f"  [アクセス不可]")


def main():
    parser = argparse.ArgumentParser(
        description="指定フォルダから2階層下までの容量を一覧表示します。"
    )
    parser.add_argument(
        "folder",
        nargs="?",
        default=None,
        help="対象フォルダのパス（省略時は入力を求めます）",
    )
    args = parser.parse_args()

    if args.folder:
        target = Path(args.folder.strip('"\''))
    else:
        user_input = input("対象フォルダのパスを入力（またはドラッグ＆ドロップ）: ")
        target = Path(user_input.strip('"\''))

    analyze_directory(target)


if __name__ == "__main__":
    main()