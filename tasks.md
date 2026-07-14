# 実装計画: CSV Data Inspector

## 概要

MVCパターンに基づきコンポーネントを段階的に実装する。まずデータ層（CsvLoader）と同期層（XAxisSync）を構築し、次にUI層（GraphWidget、SignalPanel、GraphPanel、ToolbarFrame、MainWindow）を実装、最後にAppControllerで全体を結線する。

## タスク

- [x] 1. プロジェクト構造とテスト環境のセットアップ
  - `main.py`、`csv_loader.py`、`app_controller.py`、`main_window.py`、`toolbar_frame.py`、`signal_panel.py`、`graph_panel.py`、`graph_widget.py`、`x_axis_sync.py` の空ファイルを作成する
  - `tests/` ディレクトリと `tests/__init__.py`、`tests/test_csv_loader.py`、`tests/test_x_axis_sync.py`、`tests/test_app_controller.py`、`tests/test_graph_widget.py` を作成する
  - `requirements.txt`（または `pyproject.toml`）に `pandas`、`matplotlib`、`hypothesis` を記載する
  - _Requirements: 11.1, 11.2, 11.3_

- [x] 2. CsvLoaderの実装
  - [x] 2.1 CsvLoaderクラスを実装する
    - `csv_loader.py` に `CsvLoader` クラスを実装する
    - `load(file_path)`: pandasでCSVを読み込み `self.dataframe` と `self.file_path` を設定する
    - `reload()`: `self.file_path` が未設定の場合は `RuntimeError` を、ファイル不在は `FileNotFoundError` を送出する
    - `x_axis_data` プロパティ: `dataframe.iloc[:, 0]` を返す
    - `signal_names` プロパティ: `dataframe.columns[1:].tolist()` を返す
    - `get_signal_data(signal_name)`: 指定列の `pd.Series` を返す
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 2.1_

  - [ ]* 2.2 Property 1: CSVシグナル列の完全性 のプロパティテストを書く
    - **Property 1: CSVシグナル列の完全性**
    - **Validates: Requirements 1.3, 1.5**
    - `tests/test_csv_loader.py` に Hypothesis を使用して実装する
    - 任意の列数・ヘッダー名を持つDataFrameを生成し、`signal_names` がCSV 2列目以降のすべてのヘッダーと一致することを検証する

  - [ ]* 2.3 Property 2: X軸データの一致性 のプロパティテストを書く
    - **Property 2: X軸データの一致性**
    - **Validates: Requirements 1.4**
    - 任意の行数・数値データを持つDataFrameを生成し、`x_axis_data` の各要素がCSV 1列目の対応値と等しいことを検証する

  - [ ]* 2.4 Property 7: 再読み込み後のデータ整合性 のプロパティテストを書く
    - **Property 7: 再読み込み後のデータ整合性**
    - **Validates: Requirements 2.1, 2.2, 2.3**
    - 任意の2つの異なるCSV内容を生成し、`reload()` 後の `signal_names` と `x_axis_data` が新しいファイル内容と一致することを検証する

  - [ ]* 2.5 CsvLoaderのユニットテストを書く
    - `tests/test_csv_loader.py` に例テストを追加する
    - 解析不能なCSVファイル読み込み時の `pd.errors.ParserError` / `UnicodeDecodeError` 処理
    - 存在しないファイルパスで `FileNotFoundError` が送出されること
    - `file_path` 未設定状態での `reload()` 呼び出しで `RuntimeError` が送出されること
    - _Requirements: 1.7, 2.4_

- [x] 3. チェックポイント — テストがすべてパスすることを確認する
  - CsvLoaderのすべてのテストがパスすること。疑問があればユーザーに確認する。

- [x] 4. XAxisSyncの実装
  - [x] 4.1 XAxisSyncクラスを実装する
    - `x_axis_sync.py` に `XAxisSync` クラスを実装する
    - `register(graph)`: `self._graphs` に追加する
    - `unregister(graph)`: `self._graphs` から削除する
    - `on_xlim_changed(source_graph, xlim)`: `_syncing` フラグで無限ループを防止しながら、`source_graph` 以外のすべての登録グラフの `set_xlim` を呼び出す
    - _Requirements: 9.1, 9.2_

  - [ ]* 4.2 Property 6: X軸同期の無限ループなし のプロパティテストを書く
    - **Property 6: X軸同期の伝播（無限ループなし）**
    - **Validates: Requirements 9.1, 9.2**
    - `tests/test_x_axis_sync.py` に GraphWidget をモック化した上で Hypothesis を使用して実装する
    - 任意のグラフ数・X軸範囲を生成し、`on_xlim_changed` 呼び出し後にすべての他グラフが同一xlimに更新され、`_syncing` が `False` に戻ることを検証する

  - [ ]* 4.3 XAxisSyncのユニットテストを書く
    - グラフ登録・登録解除の基本動作を検証する例テストを追加する
    - _Requirements: 9.1, 9.2_

- [x] 5. GraphWidgetの実装
  - [x] 5.1 GraphWidgetクラスを実装する
    - `graph_widget.py` に `GraphWidget(ttk.Frame)` クラスを実装する
    - `__init__`: matplotlib `Figure`/`Axes` を生成し `FigureCanvasTkAgg` でtkinterに埋め込む。`NavigationToolbar2Tk` を配置する
    - `add_signal(signal_name, x_data, y_data)`: matplotlibのカラーサイクルで色を割り当て `axes.plot` でプロットし `signals` dictに `Line2D` を格納する。Legendを表示する
    - `remove_signal(signal_name)`: 対象 `Line2D` を削除し、シグナルが0本になったらLegendを非表示にする
    - `update_signal(signal_name, x_data, y_data)`: 既存 `Line2D` のデータを更新する
    - `get_signal_names()`: `list(self.signals.keys())` を返す
    - `set_active(active)`: `ACTIVE_BORDER_COLOR`/`DEFAULT_BORDER_COLOR` でハイライトを切り替える
    - `set_xlim(xlim)` / `get_xlim()`: Axesのx軸範囲を設定・取得する
    - `_redraw()`: `canvas.draw_idle()` を呼び出す
    - `_on_click(event)`: `controller.on_graph_activated(self.graph_id)` を呼び出す
    - `_on_xlim_changed(axes)`: `x_axis_sync.on_xlim_changed(self, self.get_xlim())` を呼び出す
    - _Requirements: 5.1, 5.2, 5.3, 6.1, 6.2, 6.3, 6.4, 6.5, 8.1, 8.2_

  - [ ]* 5.2 Property 3: シグナル追加後の描画一致 のプロパティテストを書く
    - **Property 3: シグナル追加後の描画一致**
    - **Validates: Requirements 6.1, 6.2**
    - `tests/test_graph_widget.py` に tkinter/matplotlib をモック化した上で実装する
    - `add_signal` 呼び出し後に `get_signal_names()` が追加シグナル名を含むことを検証する

  - [ ]* 5.3 Property 4: シグナル削除後の不在 のプロパティテストを書く
    - **Property 4: シグナル削除後の不在**
    - **Validates: Requirements 6.4, 6.5**
    - `remove_signal` 呼び出し後に `get_signal_names()` が対象シグナル名を含まないことを検証する

  - [ ]* 5.4 GraphWidgetのユニットテストを書く
    - アクティブ化・非アクティブ化時のスタイル変更、Legend表示/非表示切り替えの例テストを追加する
    - _Requirements: 5.2, 5.3, 6.3, 6.5_

- [~] 6. チェックポイント — テストがすべてパスすることを確認する
  - XAxisSyncおよびGraphWidgetのすべてのテストがパスすること。疑問があればユーザーに確認する。

- [ ] 7. SignalPanelの実装
  - [-] 7.1 SignalPanelクラスを実装する
    - `signal_panel.py` に `SignalPanel(ttk.Frame)` クラスを実装する
    - `update_signals(signal_names)`: 既存チェックボックスをすべて破棄し `_check_vars` と `_check_buttons` を再生成する
    - `update_checkboxes(active_signal_names)`: `active_signal_names` に含まれるシグナルのみチェックを入れる
    - `set_enabled(enabled)`: 全チェックボタンの `state` を `tk.NORMAL` / `tk.DISABLED` に切り替える
    - `_on_checkbox_toggled(signal_name)`: `controller.on_signal_toggled(signal_name, checked)` を呼び出す
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [ ]* 7.2 Property 5: チェックボックス状態とActive Graphの一致 のプロパティテストを書く
    - **Property 5: チェックボックス状態とActive Graphの一致**
    - **Validates: Requirements 5.5**
    - `tests/test_app_controller.py` に SignalPanel・GraphPanel をモック化した上で実装する
    - `set_active_graph` 呼び出し後にSignalPanelのチェック状態がActive Graphの `get_signal_names()` と完全一致することを検証する

- [ ] 8. GraphPanelの実装
  - [-] 8.1 GraphPanelクラスを実装する
    - `graph_panel.py` に `GraphPanel(ttk.Frame)` クラスを実装する
    - `__init__`: `XAxisSync` インスタンスを生成し、スクロール可能な `Canvas` + `Frame` を構築する
    - `initialize_graphs(count=8)`: `GraphWidget` を8つ生成し `x_axis_sync.register` で登録する
    - `add_graph()`: 新しい `GraphWidget` を末尾に追加し `x_axis_sync.register` で登録後、`_update_scroll_region()` を呼び出す
    - `set_active_graph(graph_id)`: 全グラフに `set_active(False)` を呼び出した後、対象グラフに `set_active(True)` を呼び出す
    - `reset_all_graphs()`: 全グラフのすべてのシグナルを削除する
    - `update_all_graphs(csv_loader)`: 全グラフの既存シグナルを `update_signal` で最新データに更新する
    - `_update_scroll_region()`: Canvasの `scrollregion` をグラフ数に合わせて更新する
    - _Requirements: 4.1, 4.2, 4.3, 5.1, 5.2, 5.3, 7.1, 7.2, 9.1, 9.2_

- [ ] 9. ToolbarFrameとMainWindowの実装
  - [-] 9.1 ToolbarFrameクラスを実装する
    - `toolbar_frame.py` に `ToolbarFrame(ttk.Frame)` クラスを実装する
    - 「CSV再読み込み」ボタン: `controller.reload_csv` をコマンドに設定する
    - 「グラフの追加」ボタン: `controller.add_graph` をコマンドに設定する
    - _Requirements: 10.1_

  - [-] 9.2 MainWindowクラスを実装する
    - `main_window.py` に `MainWindow` クラスを実装する
    - `build_layout()`: `ToolbarFrame`（上部）、`SignalPanel`（左側）、`GraphPanel`（右側）を `grid` または `pack` で配置する
    - _Requirements: 10.1, 10.2, 10.3, 10.4_

- [ ] 10. AppControllerの実装と全体の結線
  - [~] 10.1 AppControllerクラスを実装する
    - `app_controller.py` に `AppController` クラスを実装する
    - `__init__`: `CsvLoader` を生成し `MainWindow` を構築して `build_layout()` を呼び出す後、`open_csv_dialog()` を呼び出す
    - `open_csv_dialog()`: `filedialog.askopenfilename` でCSVを選択し、キャンセル時はアプリを終了、成功時は `csv_loader.load` → `signal_panel.update_signals` → `graph_panel.initialize_graphs` を実行する
    - `reload_csv()`: `csv_loader.reload` → `signal_panel.update_signals` → `graph_panel.update_all_graphs` を実行する。失敗時は `_show_error` を呼び出す
    - `on_graph_activated(graph_id)`: `active_graph_id` を更新し `graph_panel.set_active_graph` → `signal_panel.update_checkboxes` → `signal_panel.set_enabled(True)` を呼び出す
    - `on_signal_toggled(signal_name, checked)`: `checked=True` なら `graph_widget.add_signal`、`False` なら `graph_widget.remove_signal` を呼び出す
    - `add_graph()`: `graph_panel.add_graph()` を呼び出す
    - `_show_error(message)`: `messagebox.showerror("エラー", message)` を呼び出す
    - _Requirements: 1.1, 1.6, 1.7, 2.1, 2.2, 2.3, 2.4, 5.4, 6.1, 6.4, 7.1_

  - [~] 10.2 main.pyのエントリーポイントを実装する
    - `main.py` に `main()` 関数を実装し、`tk.Tk()` を生成して `AppController(root)` を起動する
    - `if __name__ == "__main__":` ブロックで `main()` を呼び出す
    - _Requirements: 11.1, 11.2_

  - [ ]* 10.3 AppControllerの統合テストを書く
    - `tests/test_app_controller.py` に SignalPanel・GraphPanel・CsvLoader をモック化した統合テストを追加する
    - ファイル選択キャンセル時のアプリ終了を検証する
    - 無効なCSVファイル読み込み時に `_show_error` が呼ばれることを検証する
    - 再読み込み時のファイル不在エラーを検証する
    - _Requirements: 1.6, 1.7, 2.4_

- [~] 11. 最終チェックポイント — すべてのテストがパスすることを確認する
  - すべてのユニットテスト・プロパティテスト・統合テストがパスすること。疑問があればユーザーに確認する。

## Notes

- `*` が付いたタスクはオプションであり、MVPを優先する場合はスキップ可能
- 各タスクは特定の要件を参照しトレーサビリティを確保している
- プロパティテストは Hypothesis（`max_examples=100`）を使用する
- tkinter/matplotlibを使用するUIコンポーネントのテストはモックを活用する
- チェックポイントで段階的な動作確認を行う

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["2.1", "4.1"] },
    { "id": 1, "tasks": ["2.2", "2.3", "2.4", "2.5", "4.2", "4.3"] },
    { "id": 2, "tasks": ["5.1"] },
    { "id": 3, "tasks": ["5.2", "5.3", "5.4", "7.1"] },
    { "id": 4, "tasks": ["7.2", "8.1"] },
    { "id": 5, "tasks": ["9.1", "9.2"] },
    { "id": 6, "tasks": ["10.1"] },
    { "id": 7, "tasks": ["10.2", "10.3"] }
  ]
}
```
