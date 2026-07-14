"""XAxisSync のユニットテストおよびプロパティテストモジュール。

以下のプロパティおよびユニットテストを含む:
- Property 6: X軸同期の伝播（無限ループなし）（Validates: Requirements 9.1, 9.2）
- ユニットテスト: グラフ登録・登録解除の基本動作
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from x_axis_sync import XAxisSync


# ---------------------------------------------------------------------------
# ユニットテスト
# ---------------------------------------------------------------------------

class TestXAxisSyncRegister:
    def test_register_adds_graph(self):
        """register() でグラフが登録されること。"""
        sync = XAxisSync()
        graph = MagicMock()
        sync.register(graph)
        assert graph in sync._graphs

    def test_unregister_removes_graph(self):
        """unregister() でグラフが削除されること。"""
        sync = XAxisSync()
        graph = MagicMock()
        sync.register(graph)
        sync.unregister(graph)
        assert graph not in sync._graphs

    def test_unregister_nonexistent_graph_no_error(self):
        """存在しないグラフを unregister() しても例外が発生しないこと。"""
        sync = XAxisSync()
        graph = MagicMock()
        sync.unregister(graph)  # エラーなし

    def test_register_multiple_graphs(self):
        """複数グラフを登録できること。"""
        sync = XAxisSync()
        graphs = [MagicMock() for _ in range(5)]
        for g in graphs:
            sync.register(g)
        assert len(sync._graphs) == 5


class TestXAxisSyncOnXlimChanged:
    def test_propagates_xlim_to_other_graphs(self):
        """xlim 変更が source_graph 以外の全グラフに伝播すること。"""
        sync = XAxisSync()
        source = MagicMock()
        other1 = MagicMock()
        other2 = MagicMock()
        sync.register(source)
        sync.register(other1)
        sync.register(other2)

        xlim = (0.0, 10.0)
        sync.on_xlim_changed(source, xlim)

        other1.set_xlim.assert_called_once_with(xlim)
        other2.set_xlim.assert_called_once_with(xlim)
        source.set_xlim.assert_not_called()

    def test_syncing_flag_resets_after_call(self):
        """on_xlim_changed() 呼び出し後に _syncing フラグが False に戻ること。"""
        sync = XAxisSync()
        graph = MagicMock()
        sync.register(graph)

        sync.on_xlim_changed(graph, (0.0, 5.0))
        assert sync._syncing is False

    def test_no_infinite_loop(self):
        """_syncing フラグにより無限ループが発生しないこと。"""
        sync = XAxisSync()

        # set_xlim が呼ばれると再度 on_xlim_changed を呼ぼうとするモック
        call_count = {"n": 0}

        def side_effect(xlim):
            call_count["n"] += 1
            sync.on_xlim_changed(graph, xlim)  # 再帰呼び出しを試みる

        graph = MagicMock()
        graph.set_xlim.side_effect = side_effect
        source = MagicMock()
        sync.register(source)
        sync.register(graph)

        sync.on_xlim_changed(source, (0.0, 10.0))
        # 再帰ループが止まっていれば呼び出し回数は 1 回のみ
        assert call_count["n"] == 1

    def test_tick_interval_applied_to_all_graphs(self):
        """目盛り間隔が全グラフに適用されること。"""
        sync = XAxisSync()
        graphs = [MagicMock() for _ in range(3)]
        for g in graphs:
            sync.register(g)

        sync.on_xlim_changed(graphs[0], (0.0, 10.0))
        for g in graphs:
            g.sync_tick_interval.assert_called_once()


# ---------------------------------------------------------------------------
# プロパティテスト
# ---------------------------------------------------------------------------

@given(
    n_graphs=st.integers(min_value=1, max_value=10),
    x_min=st.floats(min_value=-1e6, max_value=1e6, allow_nan=False, allow_infinity=False),
    x_span=st.floats(min_value=0.01, max_value=1e6, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100)
def test_property_6_x_axis_sync_no_infinite_loop(n_graphs, x_min, x_span):
    """Property 6: X軸同期の伝播（無限ループなし）

    任意のグラフ数・X軸範囲について、on_xlim_changed 呼び出し後に
    すべての他グラフが同一 xlim に更新され、_syncing が False に戻ること。

    **Validates: Requirements 9.1, 9.2**
    """
    sync = XAxisSync()
    graphs = [MagicMock() for _ in range(n_graphs)]
    for g in graphs:
        sync.register(g)

    source = graphs[0]
    xlim = (x_min, x_min + x_span)
    sync.on_xlim_changed(source, xlim)

    # source 以外の全グラフに xlim が伝播していること
    for g in graphs[1:]:
        g.set_xlim.assert_called_once_with(xlim)

    # source には set_xlim が呼ばれていないこと
    source.set_xlim.assert_not_called()

    # _syncing フラグが False に戻っていること
    assert sync._syncing is False
