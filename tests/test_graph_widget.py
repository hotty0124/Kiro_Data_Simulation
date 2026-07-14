"""GraphWidget のシグナル管理テストモジュール。

以下のプロパティおよびユニットテストを含む:
- Property 3: シグナル追加後の描画一致（Validates: Requirements 6.1, 6.2）
- Property 4: シグナル削除後の不在（Validates: Requirements 6.4, 6.5）
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch, PropertyMock

import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def _make_graph_widget():
    """tkinter/matplotlib をモックして GraphWidget を生成する。"""
    with patch("graph_widget.FigureCanvasTkAgg") as MockCanvas, \
         patch("graph_widget.NavigationToolbar2Tk") as MockToolbar, \
         patch("graph_widget.Figure") as MockFigure, \
         patch("graph_widget.ttk.Frame.__init__", return_value=None), \
         patch("graph_widget.ttk.Frame.configure", return_value=None), \
         patch("graph_widget.ttk.Frame.pack", return_value=None):

        mock_axes = MagicMock()
        mock_axes.get_xlim.return_value = (0.0, 1.0)
        mock_axes.callbacks = MagicMock()
        mock_axes.callbacks.connect = MagicMock()
        mock_figure = MagicMock()
        mock_figure.add_subplot.return_value = mock_axes
        MockFigure.return_value = mock_figure

        mock_canvas_instance = MagicMock()
        mock_canvas_instance.get_tk_widget.return_value = MagicMock()
        MockCanvas.return_value = mock_canvas_instance

        from graph_widget import GraphWidget
        controller = MagicMock()
        x_axis_sync = MagicMock()

        widget = GraphWidget.__new__(GraphWidget)
        widget.graph_id = 0
        widget.controller = controller
        widget.x_axis_sync = x_axis_sync
        widget.figure = mock_figure
        widget.axes = mock_axes
        widget.canvas = mock_canvas_instance
        widget.nav_toolbar = MagicMock()
        widget.signals = {}

        return widget


class TestGraphWidgetSignals:
    def test_add_signal_stores_in_dict(self):
        """add_signal 後に signals dict にシグナルが追加されること。"""
        widget = _make_graph_widget()

        mock_line = MagicMock()
        widget.axes.plot.return_value = (mock_line,)

        x_data = pd.Series([0.0, 0.05, 0.1])
        y_data = pd.Series([1.0, 2.0, 3.0])
        widget.add_signal("signal_A", x_data, y_data)

        assert "signal_A" in widget.signals

    def test_add_signal_get_signal_names(self):
        """add_signal 後に get_signal_names() がシグナル名を含むこと。"""
        widget = _make_graph_widget()
        mock_line = MagicMock()
        widget.axes.plot.return_value = (mock_line,)

        x_data = pd.Series([0.0, 0.05])
        y_data = pd.Series([1.0, 2.0])
        widget.add_signal("signal_A", x_data, y_data)

        assert "signal_A" in widget.get_signal_names()

    def test_remove_signal_not_in_names(self):
        """remove_signal 後に get_signal_names() からシグナルが消えること。"""
        widget = _make_graph_widget()
        mock_line = MagicMock()
        widget.axes.plot.return_value = (mock_line,)

        x_data = pd.Series([0.0, 0.05])
        y_data = pd.Series([1.0, 2.0])
        widget.add_signal("signal_A", x_data, y_data)
        widget.remove_signal("signal_A")

        assert "signal_A" not in widget.get_signal_names()

    def test_remove_nonexistent_signal_no_error(self):
        """存在しないシグナルを remove_signal しても例外が発生しないこと。"""
        widget = _make_graph_widget()
        widget.remove_signal("nonexistent")  # エラーなし

    def test_get_signal_names_empty_initially(self):
        """初期状態では get_signal_names() が空リストを返すこと。"""
        widget = _make_graph_widget()
        assert widget.get_signal_names() == []


# ---------------------------------------------------------------------------
# プロパティテスト
# ---------------------------------------------------------------------------

signal_name_strategy = st.text(
    alphabet=st.characters(
        blacklist_characters="\x00",
        blacklist_categories=("Cs",),
    ),
    min_size=1,
    max_size=20,
).filter(lambda s: s.strip() != "")


@given(
    signal_names=st.lists(signal_name_strategy, min_size=1, max_size=8, unique=True),
)
@settings(max_examples=50)
def test_property_3_add_signal_completeness(signal_names):
    """Property 3: シグナル追加後の描画一致

    add_signal 呼び出し後、get_signal_names() が追加したシグナル名を含むこと。

    **Validates: Requirements 6.1, 6.2**
    """
    widget = _make_graph_widget()
    mock_line = MagicMock()
    widget.axes.plot.return_value = (mock_line,)

    x_data = pd.Series([0.0, 0.05, 0.1])
    y_data = pd.Series([1.0, 2.0, 3.0])

    for name in signal_names:
        widget.add_signal(name, x_data, y_data)

    for name in signal_names:
        assert name in widget.get_signal_names()


@given(
    signal_names=st.lists(signal_name_strategy, min_size=1, max_size=8, unique=True),
)
@settings(max_examples=50)
def test_property_4_remove_signal_absence(signal_names):
    """Property 4: シグナル削除後の不在

    remove_signal 呼び出し後、get_signal_names() からシグナルが消えること。

    **Validates: Requirements 6.4, 6.5**
    """
    widget = _make_graph_widget()
    mock_line = MagicMock()
    widget.axes.plot.return_value = (mock_line,)

    x_data = pd.Series([0.0, 0.05, 0.1])
    y_data = pd.Series([1.0, 2.0, 3.0])

    for name in signal_names:
        widget.add_signal(name, x_data, y_data)

    # 全シグナルを削除
    for name in signal_names:
        widget.remove_signal(name)

    for name in signal_names:
        assert name not in widget.get_signal_names()
