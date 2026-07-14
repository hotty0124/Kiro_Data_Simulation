"""アプリケーション全体の状態管理と各コンポーネントの調整を担当するコントローラーモジュール。

MVC パターンにおけるコントローラー層として、モデルとビュー間の調整を行う。
"""

from __future__ import annotations

from typing import Optional

import tkinter as tk
from tkinter import filedialog, messagebox

import pandas as pd

from csv_loader import CsvLoader
from main_window import MainWindow


class AppController:
    """アプリケーション全体の状態管理と各コンポーネントの調整を担当するコントローラークラス。

    CSV_Loader（モデル）と MainWindow（ビュー）の間を取り持ち、
    ユーザー操作に応じた状態遷移を管理する。

    Requirements: 1.1, 1.6, 1.7, 2.1, 2.2, 2.3, 2.4, 5.4, 6.1, 6.4, 7.1
    """

    def __init__(self, root: tk.Tk, csv_path: str) -> None:
        """AppController を初期化する。

        Args:
            root: tkinter のルートウィンドウ。
            csv_path: 起動時に選択された CSV ファイルのパス。
        """
        self.root = root
        self.csv_loader = CsvLoader()
        self.active_graph_id: Optional[int] = None

        self.main_window = MainWindow(root, self)
        self.main_window.build_layout()

        # スペースキーで全グラフを原寸サイズにリセットする
        self.root.bind("<space>", lambda event: self.reset_view())

        # 起動時 CSV を読み込む
        self._load_initial_csv(csv_path)

    def _load_initial_csv(self, csv_path: str) -> None:
        """起動時の CSV ファイルを読み込む。

        Args:
            csv_path: 読み込む CSV ファイルのパス。
        """
        try:
            self.csv_loader.load(csv_path)
        except FileNotFoundError as e:
            self._show_error(str(e))
            return
        except pd.errors.ParserError as e:
            self._show_error(str(e))
            return
        except UnicodeDecodeError as e:
            self._show_error(str(e))
            return
        except Exception as e:  # noqa: BLE001
            self._show_error(str(e))
            return

        self.main_window.get_signal_panel().update_signals(self.csv_loader.signal_names)
        self.main_window.get_graph_panel().initialize_graphs()

    def open_csv_dialog(self) -> None:
        """ファイル選択ダイアログを開き、CSV を読み込む（再選択用）。

        読み込みに失敗した場合はエラーダイアログを表示してアプリを継続する。
        """
        path = filedialog.askopenfilename(
            parent=self.root,
            filetypes=[("CSV ファイル", "*.csv"), ("すべてのファイル", "*.*")],
        )

        if not path:
            return

        try:
            self.csv_loader.load(path)
        except FileNotFoundError as e:
            self._show_error(str(e))
            return
        except pd.errors.ParserError as e:
            self._show_error(str(e))
            return
        except UnicodeDecodeError as e:
            self._show_error(str(e))
            return
        except Exception as e:  # noqa: BLE001
            self._show_error(str(e))
            return

        self.main_window.get_signal_panel().update_signals(self.csv_loader.signal_names)
        self.main_window.get_graph_panel().initialize_graphs()

    def reload_csv(self) -> None:
        """現在の CSV ファイルを再読み込みする。

        成功時はシグナルパネルを更新し、全グラフのデータを最新化する。
        ファイルが存在しない場合はエラーダイアログを表示する。
        """
        try:
            self.csv_loader.reload()
        except FileNotFoundError as e:
            self._show_error(str(e))
            return

        signal_panel = self.main_window.get_signal_panel()
        graph_panel = self.main_window.get_graph_panel()

        signal_panel.update_signals(self.csv_loader.signal_names)
        graph_panel.update_all_graphs(self.csv_loader)

    def on_graph_activated(self, graph_id: int) -> None:
        """グラフがアクティブ化されたときのコールバック。

        アクティブグラフを切り替え、Signal_Panel のチェックボックス状態を更新する。

        Args:
            graph_id: アクティブ化されたグラフの ID。
        """
        self.active_graph_id = graph_id

        self.main_window.get_graph_panel().set_active_graph(graph_id)

        active_graph = self.main_window.get_graph_panel().graphs[graph_id]
        self.main_window.get_signal_panel().update_checkboxes(active_graph.get_signal_names())
        self.main_window.get_signal_panel().set_enabled(True)

    def on_signal_toggled(self, signal_name: str, checked: bool) -> None:
        """チェックボックスが操作されたときのコールバック。

        アクティブグラフに対してシグナルの追加または削除を行う。

        Args:
            signal_name: 操作されたシグナルの名前。
            checked: チェックされた場合 True、外された場合 False。
        """
        if self.active_graph_id is None:
            return

        active_graph = self.main_window.get_graph_panel().graphs[self.active_graph_id]

        if checked:
            active_graph.add_signal(
                signal_name,
                self.csv_loader.x_axis_data,
                self.csv_loader.get_signal_data(signal_name),
            )
        else:
            active_graph.remove_signal(signal_name)

    def add_graph(self) -> None:
        """Graph_Panel に新しいグラフを追加する。"""
        self.main_window.get_graph_panel().add_graph()

    def reset_view(self) -> None:
        """全グラフの表示範囲を原寸サイズにリセットする。

        スペースキー押下時のコールバック。
        """
        self.main_window.get_graph_panel().reset_all_views()

    def _show_error(self, message: str) -> None:
        """エラーダイアログを表示する。

        Args:
            message: 表示するエラーメッセージ。
        """
        messagebox.showerror("エラー", message)
