"""matplotlib の Figure/Axes を保持する個々のグラフコンポーネントモジュール。

シグナルのプロット追加・削除・更新、アクティブ状態のハイライト、X 軸同期コールバックを提供する。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import tkinter.ttk as ttk

if TYPE_CHECKING:
    from app_controller import AppController
    from x_axis_sync import XAxisSync


class GraphWidget(ttk.Frame):
    """matplotlib の Figure/Axes を保持する個々のグラフコンポーネント。

    シグナルのプロット追加・削除・更新、アクティブ状態のハイライト、
    X 軸同期コールバックを提供する。

    Requirements: 5.1, 5.2, 5.3, 6.1, 6.2, 6.3, 6.4, 6.5, 8.1, 8.2
    """

    ACTIVE_BORDER_COLOR = "#0078D7"
    DEFAULT_BORDER_COLOR = "#AAAAAA"
    ACTIVE_BORDER_WIDTH = 3
    DEFAULT_BORDER_WIDTH = 1

    def __init__(
        self,
        parent: tk.Widget,
        graph_id: int,
        controller: AppController,
        x_axis_sync: XAxisSync,
    ) -> None:
        """GraphWidget を初期化する。

        Args:
            parent: 親ウィジェット。
            graph_id: このグラフの識別 ID。
            controller: アプリケーションコントローラー。
            x_axis_sync: X 軸同期コンポーネント。
        """
        super().__init__(
            parent,
            relief="solid",
            borderwidth=self.DEFAULT_BORDER_WIDTH,
        )

        self.graph_id = graph_id
        self.controller = controller
        self.x_axis_sync = x_axis_sync

        # matplotlib Figure と Axes を生成
        self.figure: Figure = Figure(figsize=(8, 2))
        self.axes = self.figure.add_subplot(111)

        # 軸ラベルを設定する
        self.axes.set_xlabel("時間 [s]")
        self.axes.set_ylabel("値")

        # FigureCanvasTkAgg で tkinter に埋め込む
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # NavigationToolbar2Tk を配置
        toolbar_frame = tk.Frame(self)
        toolbar_frame.pack(side=tk.TOP, fill=tk.X)
        self.nav_toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.nav_toolbar.update()

        # シグナル管理辞書
        self.signals: dict[str, matplotlib.lines.Line2D] = {}

        # canvas クリックイベントで _on_click を呼ぶ
        self.canvas.mpl_connect("button_press_event", self._on_click)

        # Axes の xlim_changed イベントで _on_xlim_changed を呼ぶ
        self.axes.callbacks.connect("xlim_changed", self._on_xlim_changed)

        # デフォルトの枠線スタイルを設定
        self.configure(
            relief="solid",
            borderwidth=self.DEFAULT_BORDER_WIDTH,
        )

    def add_signal(
        self,
        signal_name: str,
        x_data: pd.Series,
        y_data: pd.Series,
    ) -> None:
        """指定 Signal をプロットに追加する。

        matplotlib のカラーサイクルで色を自動割り当てしてプロットし、
        signals dict に Line2D を格納する。Legend を表示して再描画する。

        Args:
            signal_name: 追加するシグナルの名前。
            x_data: X 軸データ系列。
            y_data: Y 軸データ系列。
        """
        # カラーサイクルから色を自動割り当て
        color_cycle = plt.rcParams["axes.prop_cycle"].by_key()["color"]
        color = color_cycle[len(self.signals) % len(color_cycle)]

        (line,) = self.axes.plot(x_data, y_data, label=signal_name, color=color)
        self.signals[signal_name] = line

        # Y 軸をオートスケールする
        self.axes.relim()
        self.axes.autoscale_view(scalex=False, scaley=True)

        self.axes.legend()
        self._redraw()

    def remove_signal(self, signal_name: str) -> None:
        """指定 Signal のプロットを削除する。

        対象 Line2D を remove() で削除し signals dict から除去する。
        シグナルが 0 本になったら Legend を非表示にする。

        Args:
            signal_name: 削除するシグナルの名前。
        """
        if signal_name not in self.signals:
            return

        line = self.signals.pop(signal_name)
        line.remove()

        if self.signals:
            self.axes.legend()
        else:
            legend = self.axes.get_legend()
            if legend is not None:
                legend.remove()

        # Y 軸をオートスケールする
        self.axes.relim()
        self.axes.autoscale_view(scalex=False, scaley=True)

        self._redraw()

    def update_signal(
        self,
        signal_name: str,
        x_data: pd.Series,
        y_data: pd.Series,
    ) -> None:
        """既存 Signal のデータを更新する（再読み込み用）。

        既存 Line2D の set_xdata/set_ydata を更新し、
        axes.relim()/axes.autoscale_view() を呼び再描画する。

        Args:
            signal_name: 更新するシグナルの名前。
            x_data: 新しい X 軸データ系列。
            y_data: 新しい Y 軸データ系列。
        """
        if signal_name not in self.signals:
            return

        line = self.signals[signal_name]
        line.set_xdata(x_data)
        line.set_ydata(y_data)

        self.axes.relim()
        self.axes.autoscale_view()
        self._redraw()

    def get_signal_names(self) -> list[str]:
        """現在プロットされているシグナル名のリストを返す。

        Returns:
            プロット中のシグナル名リスト。
        """
        return list(self.signals.keys())

    def set_active(self, active: bool) -> None:
        """アクティブ状態に応じてハイライトスタイルを適用する。

        active=True ならハイライト枠線色・幅を適用、False ならデフォルトに戻す。

        Args:
            active: アクティブ状態にするかどうか。
        """
        if active:
            self.configure(
                relief="solid",
                borderwidth=self.ACTIVE_BORDER_WIDTH,
            )
            self.tk.call(
                "ttk::style", "configure",
                f"Active{self.graph_id}.TFrame",
                "-background", self.ACTIVE_BORDER_COLOR,
            )
            # tkinter の configure で枠線色を変更
            self.canvas.get_tk_widget().configure(
                highlightbackground=self.ACTIVE_BORDER_COLOR,
                highlightthickness=self.ACTIVE_BORDER_WIDTH,
            )
        else:
            self.configure(
                relief="solid",
                borderwidth=self.DEFAULT_BORDER_WIDTH,
            )
            self.canvas.get_tk_widget().configure(
                highlightbackground=self.DEFAULT_BORDER_COLOR,
                highlightthickness=self.DEFAULT_BORDER_WIDTH,
            )

    def set_xlim(self, xlim: tuple[float, float]) -> None:
        """X 軸の表示範囲を設定する（同期用）。

        Args:
            xlim: 新しい X 軸範囲 (x_min, x_max) のタプル。
        """
        self.axes.set_xlim(xlim)
        self._redraw()

    def sync_tick_interval(self, interval: float) -> None:
        """X 軸の目盛り間隔を設定する（全グラフ同期用）。

        Args:
            interval: 目盛り間隔の値。
        """
        import matplotlib.ticker as ticker
        self.axes.xaxis.set_major_locator(ticker.MultipleLocator(interval))
        self._redraw()

    def reset_view(self) -> None:
        """グラフの表示範囲をデータ全体が収まる原寸サイズにリセットする。

        X 軸・Y 軸ともに autoscale を有効にして再描画する。
        データが存在しない場合は何もしない。
        """
        if not self.signals:
            return
        self.axes.autoscale(enable=True, axis="both")
        self.axes.relim()
        self.axes.autoscale_view()
        self._redraw()

    def get_xlim(self) -> tuple[float, float]:
        """現在の X 軸の表示範囲を返す。

        Returns:
            現在の X 軸範囲 (x_min, x_max) のタプル。
        """
        return self.axes.get_xlim()

    def _redraw(self) -> None:
        """グラフを再描画する。"""
        self.canvas.draw_idle()

    def _on_click(self, event: object) -> None:
        """グラフクリック時のコールバック。コントローラーへ通知する。

        Args:
            event: matplotlib のボタン押下イベント。
        """
        self.controller.on_graph_activated(self.graph_id)

    def _on_xlim_changed(self, axes: object) -> None:
        """X 軸範囲変更時のコールバック。XAxisSync へ通知する。

        Args:
            axes: X 軸範囲が変更された Axes オブジェクト。
        """
        self.x_axis_sync.on_xlim_changed(self, self.get_xlim())
