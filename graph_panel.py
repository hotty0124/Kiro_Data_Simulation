"""スクロール可能なグラフエリアを管理する UI コンポーネントモジュール。

複数の GraphWidget を縦に並べて表示するスクロール可能な ttk.Frame サブクラスを定義する。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tkinter as tk
import tkinter.ttk as ttk

from graph_widget import GraphWidget
from x_axis_sync import XAxisSync

if TYPE_CHECKING:
    from app_controller import AppController
    from csv_loader import CsvLoader


class GraphPanel(ttk.Frame):
    """スクロール可能なグラフエリアを管理する UI コンポーネント。

    複数の GraphWidget を縦に並べて表示し、マウスホイールによる
    スクロールと X 軸同期を提供する。

    Requirements: 4.1, 4.2, 4.3, 5.1, 5.2, 5.3, 7.1, 7.2, 9.1, 9.2
    """

    def __init__(self, parent: tk.Widget, controller: AppController) -> None:
        """GraphPanel を初期化する。

        スクロール可能な Canvas + 内部 Frame を構築し、
        XAxisSync インスタンスを生成する。

        Args:
            parent: 親ウィジェット。
            controller: アプリケーションコントローラー。
        """
        super().__init__(parent)

        self.controller = controller
        self.x_axis_sync = XAxisSync()
        self.graphs: list[GraphWidget] = []

        # スクロール可能な領域を構築
        self._canvas = tk.Canvas(self, highlightthickness=0)
        self._scrollbar = ttk.Scrollbar(
            self,
            orient=tk.VERTICAL,
            command=self._canvas.yview,
        )
        self._canvas.configure(yscrollcommand=self._scrollbar.set)

        # スクロールバーと Canvas を配置
        self._scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Canvas の中に GraphWidget を縦に並べる内部 Frame を配置
        self._inner_frame = ttk.Frame(self._canvas)
        self._canvas_window = self._canvas.create_window(
            (0, 0),
            window=self._inner_frame,
            anchor=tk.NW,
        )

        # Canvas リサイズ時に内部 Frame の幅を合わせる
        self._canvas.bind("<Configure>", self._on_canvas_configure)

        # マウスホイールでスクロールできるようバインド
        self._canvas.bind("<MouseWheel>", self._on_mousewheel)
        self._canvas.bind("<Button-4>", self._on_mousewheel)  # Linux スクロールアップ
        self._canvas.bind("<Button-5>", self._on_mousewheel)  # Linux スクロールダウン
        self._inner_frame.bind("<MouseWheel>", self._on_mousewheel)

    # ------------------------------------------------------------------
    # 公開メソッド
    # ------------------------------------------------------------------

    def initialize_graphs(self, count: int = 8) -> None:
        """GraphWidget を count 個生成して初期化する。

        既存グラフがあれば先にすべて削除してから生成する。

        Args:
            count: 生成するグラフ数。デフォルトは 8。
        """
        # 既存グラフをすべて削除
        for graph in self.graphs:
            self.x_axis_sync.unregister(graph)
            graph.destroy()
        self.graphs.clear()

        # 新規グラフを生成・登録
        for _ in range(count):
            self._create_and_register_graph()

        self._update_scroll_region()

    def add_graph(self) -> GraphWidget:
        """新しい GraphWidget を末尾に追加する。

        X 軸同期に登録し、スクロール領域を更新する。

        Returns:
            追加した GraphWidget インスタンス。
        """
        graph = self._create_and_register_graph()
        self._update_scroll_region()
        return graph

    def set_active_graph(self, graph_id: int) -> None:
        """指定 ID のグラフをアクティブ化する。

        全グラフを非アクティブ化してから、指定 ID のグラフをアクティブにする。

        Args:
            graph_id: アクティブにするグラフの ID。
        """
        for graph in self.graphs:
            graph.set_active(False)

        if 0 <= graph_id < len(self.graphs):
            self.graphs[graph_id].set_active(True)

    def reset_all_graphs(self) -> None:
        """全グラフのすべてのシグナルを削除する（再読み込み時）。"""
        for graph in self.graphs:
            for signal_name in graph.get_signal_names():
                graph.remove_signal(signal_name)

    def update_all_graphs(self, csv_loader: CsvLoader) -> None:
        """全グラフの既存シグナルデータを最新の CSV データで更新する。

        各グラフの各シグナルに対して update_signal を呼び出す。

        Args:
            csv_loader: 最新データを保持する CsvLoader インスタンス。
        """
        for graph in self.graphs:
            for signal_name in graph.get_signal_names():
                x_data = csv_loader.x_axis_data
                y_data = csv_loader.get_signal_data(signal_name)
                if x_data is not None and y_data is not None:
                    graph.update_signal(signal_name, x_data, y_data)

    def reset_all_views(self) -> None:
        """全グラフの表示範囲をデータ全体が収まる原寸サイズにリセットする。

        スペースキー押下時に AppController から呼び出される。
        """
        for graph in self.graphs:
            graph.reset_view()

    # ------------------------------------------------------------------
    # 内部メソッド
    # ------------------------------------------------------------------

    def _create_and_register_graph(self) -> GraphWidget:
        """GraphWidget を生成して内部 Frame に配置し、X 軸同期に登録する。

        Returns:
            生成した GraphWidget インスタンス。
        """
        graph_id = len(self.graphs)
        graph = GraphWidget(
            self._inner_frame,
            graph_id=graph_id,
            controller=self.controller,
            x_axis_sync=self.x_axis_sync,
        )
        graph.pack(fill=tk.X, expand=True, pady=2)
        self.graphs.append(graph)
        self.x_axis_sync.register(graph)
        return graph

    def _update_scroll_region(self) -> None:
        """Canvas の scrollregion をグラフ数・内部 Frame サイズに合わせて更新する。"""
        self._inner_frame.update_idletasks()
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        """Canvas リサイズ時に内部 Frame の幅を Canvas 幅に合わせる。

        Args:
            event: Configure イベント。
        """
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event: tk.Event) -> None:
        """マウスホイールによるスクロール処理。

        Windows/macOS と Linux で delta の取り方が異なる。

        Args:
            event: マウスホイールイベント。
        """
        if event.num == 4:
            # Linux スクロールアップ
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            # Linux スクロールダウン
            self._canvas.yview_scroll(1, "units")
        else:
            # Windows / macOS
            self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
