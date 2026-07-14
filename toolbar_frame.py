"""機能ボタンを提供する上部ツールバーコンポーネントモジュール。

「グラフの追加」「CSV 再読み込み」ボタンを配置する ttk.Frame サブクラスを定義する。
"""

from __future__ import annotations

import tkinter as tk
import tkinter.ttk as ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app_controller import AppController


class ToolbarFrame(ttk.Frame):
    """画面上部に機能ボタンを並べるツールバーコンポーネント。

    「CSV再読み込み」と「グラフの追加」ボタンを左側から横並びで配置する。
    """

    def __init__(self, parent: tk.Widget, controller: AppController) -> None:
        """ToolbarFrame を初期化し、ボタンを配置する。

        Args:
            parent: 親ウィジェット。
            controller: アプリケーションコントローラー。
        """
        super().__init__(parent)
        self._controller = controller
        self._build_buttons()

    def _build_buttons(self) -> None:
        """ツールバーのボタンを生成して配置する。"""
        reload_button = ttk.Button(
            self,
            text="CSV再読み込み",
            command=self._controller.reload_csv,
        )
        reload_button.pack(side=tk.LEFT, padx=4, pady=4)

        add_graph_button = ttk.Button(
            self,
            text="グラフの追加",
            command=self._controller.add_graph,
        )
        add_graph_button.pack(side=tk.LEFT, padx=4, pady=4)
