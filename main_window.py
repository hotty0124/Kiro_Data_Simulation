"""tkinter のメインウィンドウとレイアウトを構成するビューモジュール。

ToolbarFrame、SignalPanel、GraphPanel を配置し、アプリケーションの全体レイアウトを定義する。
"""

from __future__ import annotations

import tkinter as tk
import tkinter.ttk as ttk
from typing import TYPE_CHECKING

from toolbar_frame import ToolbarFrame
from signal_panel import SignalPanel
from graph_panel import GraphPanel

if TYPE_CHECKING:
    from app_controller import AppController


class MainWindow:
    """tkinter のメインウィンドウとレイアウトを管理するビュークラス。

    ToolbarFrame（上部）、SignalPanel（左側）、GraphPanel（右側）を
    配置してアプリケーションの全体レイアウトを構成する。
    """

    def __init__(self, root: tk.Tk, controller: AppController) -> None:
        """MainWindow を初期化する。

        Args:
            root: tkinter のルートウィンドウ。
            controller: アプリケーションコントローラー。
        """
        self.root = root
        self._controller = controller
        self.toolbar_frame: ToolbarFrame
        self.signal_panel: SignalPanel
        self.graph_panel: GraphPanel

    def build_layout(self) -> None:
        """ウィンドウのレイアウトを構築する。

        上部にツールバー、左側にSignalPanel、右側にGraphPanelを配置し、
        ウィンドウタイトルを設定する。
        """
        self.root.title("CSV Data Inspector")

        # 上部ツールバー
        self.toolbar_frame = ToolbarFrame(self.root, self._controller)
        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

        # 左右分割用コンテナ
        content_frame = ttk.Frame(self.root)
        content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 左側: SignalPanel（固定幅 200px）
        self.signal_panel = SignalPanel(content_frame, self._controller)
        self.signal_panel.pack(side=tk.LEFT, fill=tk.Y, ipadx=0)
        self.signal_panel.configure(width=200)

        # 右側: GraphPanel（残りの幅を全部使用）
        self.graph_panel = GraphPanel(content_frame, self._controller)
        self.graph_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def get_signal_panel(self) -> SignalPanel:
        """SignalPanel インスタンスを返す。

        Returns:
            左側に配置された SignalPanel。
        """
        return self.signal_panel

    def get_graph_panel(self) -> GraphPanel:
        """GraphPanel インスタンスを返す。

        Returns:
            右側に配置された GraphPanel。
        """
        return self.graph_panel
