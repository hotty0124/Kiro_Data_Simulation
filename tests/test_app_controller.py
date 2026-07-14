"""AppController の統合テストモジュール。

以下の統合テストを含む:
- ファイル読み込み失敗時のエラーダイアログ表示
- 再読み込み時のファイル不在エラー
- グラフアクティブ化時のチェックボックス状態同期
"""

from __future__ import annotations

import os
import tempfile
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest


def _write_csv(tmp_path: str, content: str) -> str:
    """内容を一時CSVファイルに書き込んでパスを返す。"""
    path = os.path.join(tmp_path, "test.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def _make_controller(csv_path: str):
    """テスト用 AppController をモックで生成する。"""
    import tkinter as tk
    from app_controller import AppController

    root = MagicMock(spec=tk.Tk)
    root.bind = MagicMock()

    with patch("app_controller.MainWindow") as MockMainWindow:
        mock_mw = MagicMock()
        mock_signal_panel = MagicMock()
        mock_graph_panel = MagicMock()
        mock_graph_panel.graphs = []
        mock_mw.get_signal_panel.return_value = mock_signal_panel
        mock_mw.get_graph_panel.return_value = mock_graph_panel
        MockMainWindow.return_value = mock_mw

        controller = AppController(root, csv_path)

    return controller, mock_signal_panel, mock_graph_panel


class TestAppControllerLoadInitialCsv:
    def test_load_valid_csv_updates_signal_panel(self, tmp_path):
        """有効な CSV 読み込み後に signal_panel.update_signals が呼ばれること。"""
        csv_content = "time,signal_A,signal_B\n0.0,1.0,2.0\n"
        path = _write_csv(str(tmp_path), csv_content)

        controller, mock_signal_panel, mock_graph_panel = _make_controller(path)

        mock_signal_panel.update_signals.assert_called_once_with(["signal_A", "signal_B"])
        mock_graph_panel.initialize_graphs.assert_called_once()

    def test_load_nonexistent_file_shows_error(self):
        """存在しないファイルを指定した場合 _show_error が呼ばれること。"""
        controller, _, _ = _make_controller("/nonexistent/file.csv")

        with patch.object(controller, "_show_error") as mock_error:
            controller._load_initial_csv("/nonexistent/file.csv")
            mock_error.assert_called_once()


class TestAppControllerReloadCsv:
    def test_reload_missing_file_shows_error(self, tmp_path):
        """再読み込み時にファイルが存在しない場合 _show_error が呼ばれること。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)

        controller, mock_signal_panel, mock_graph_panel = _make_controller(path)

        # ファイルを削除してから reload
        os.remove(path)

        with patch.object(controller, "_show_error") as mock_error:
            controller.reload_csv()
            mock_error.assert_called_once()


class TestAppControllerOnGraphActivated:
    def test_on_graph_activated_enables_signal_panel(self, tmp_path):
        """グラフをアクティブ化すると signal_panel.set_enabled(True) が呼ばれること。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)

        controller, mock_signal_panel, mock_graph_panel = _make_controller(path)

        mock_graph = MagicMock()
        mock_graph.get_signal_names.return_value = ["signal_A"]
        mock_graph_panel.graphs = [mock_graph]

        controller.on_graph_activated(0)

        mock_graph_panel.set_active_graph.assert_called_once_with(0)
        mock_signal_panel.update_checkboxes.assert_called_with(["signal_A"])
        mock_signal_panel.set_enabled.assert_called_with(True)
