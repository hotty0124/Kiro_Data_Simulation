"""全グラフの X 軸範囲を同期させるコンポーネントモジュール。

無限ループ防止フラグを保持しながら、登録された全 GraphWidget の X 軸範囲を連動させる。
"""

from __future__ import annotations

import math

import matplotlib.ticker

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from graph_widget import GraphWidget


class XAxisSync:
    """全グラフの X 軸範囲を同期させるコンポーネント。

    無限ループ防止のフラグ (_syncing) を保持し、登録された全 GraphWidget の
    X 軸範囲を連動させる。

    Requirements: 9.1, 9.2
    """

    def __init__(self) -> None:
        self._graphs: list = []
        self._syncing: bool = False  # 無限ループ防止フラグ

    def register(self, graph) -> None:
        """同期対象に GraphWidget を登録する。

        Args:
            graph: 登録する GraphWidget インスタンス。
        """
        self._graphs.append(graph)

    def unregister(self, graph) -> None:
        """同期対象から GraphWidget を削除する。

        存在しない場合は無視する。

        Args:
            graph: 削除する GraphWidget インスタンス。
        """
        try:
            self._graphs.remove(graph)
        except ValueError:
            pass

    def on_xlim_changed(self, source_graph, xlim: tuple) -> None:
        """変更元グラフ以外の全グラフの X 軸範囲を更新する。

        無限ループを防止するため _syncing フラグを使用する。
        try/finally で _syncing を確実に False に戻す。
        また全グラフの X 軸目盛り間隔を同期する。

        Args:
            source_graph: X 軸範囲を変更したグラフ（このグラフには伝播しない）。
            xlim: 新しい X 軸範囲 (x_min, x_max) のタプル。
        """
        if self._syncing:
            return

        # 目盛り間隔を計算し、全グラフに伝播する（無限ループの原因にならない）
        span = xlim[1] - xlim[0]
        tick_interval = self._calc_tick_interval(span)
        for graph in self._graphs:
            graph.sync_tick_interval(tick_interval)

        self._syncing = True
        try:
            for graph in self._graphs:
                if graph is not source_graph:
                    graph.set_xlim(xlim)
        finally:
            self._syncing = False

    def _calc_tick_interval(self, span: float) -> float:
        """表示範囲幅に応じた適切な目盛り間隔を返す。

        Args:
            span: X 軸の表示範囲幅。

        Returns:
            適切な目盛り間隔の値。
        """
        if span <= 0:
            return 1.0
        # 10段階程度の目盛りになるよう、10の累乗に丸める
        raw = span / 10.0
        magnitude = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1.0
        normalized = raw / magnitude
        if normalized < 1.5:
            step = 1.0
        elif normalized < 3.5:
            step = 2.0
        elif normalized < 7.5:
            step = 5.0
        else:
            step = 10.0
        return step * magnitude
