"""CSV Data Inspector のエントリーポイントモジュール。

アプリケーションを起動し、tkinter のメインループを開始する。
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog

from app_controller import AppController


def _select_csv_file() -> str:
    """起動時の CSV ファイル選択ダイアログを表示する。

    独立した一時 Tk インスタンスを使用することで、メインウィンドウの
    mainloop() 開始前でも安全にダイアログを表示できる。

    Returns:
        選択されたファイルのパス。キャンセル時は空文字列。
    """
    selector = tk.Tk()
    selector.withdraw()  # 一時ウィンドウ本体は非表示にする
    path = filedialog.askopenfilename(
        parent=selector,
        title="CSV ファイルを選択してください",
        filetypes=[("CSV ファイル", "*.csv"), ("すべてのファイル", "*.*")],
    )
    selector.destroy()
    return path


def main() -> None:
    """アプリケーションのエントリーポイント。"""
    # mainloop() の前にファイル選択を完了させる
    csv_path = _select_csv_file()

    if not csv_path:
        # キャンセル時はそのまま終了
        return

    # メインウィンドウを起動
    root = tk.Tk()
    root.geometry("1280x900")
    AppController(root, csv_path)
    root.mainloop()


if __name__ == "__main__":
    main()
