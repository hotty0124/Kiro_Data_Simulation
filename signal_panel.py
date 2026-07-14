"""左側のシグナル一覧とチェックボックスを管理する UI コンポーネントモジュール。

CSV の 2 列目以降のヘッダーをチェックボックス付きでリスト表示する ttk.Frame サブクラスを定義する。
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app_controller import AppController


class SignalPanel(ttk.Frame):
    """左側のシグナル一覧とチェックボックスを管理する UI コンポーネント。

    シグナルが多い場合に備えてスクロール可能なリストを提供する。
    アクティブな Graph が存在しない間はチェックボックス操作を無効化する。
    """

    def __init__(self, parent: tk.Widget, controller: "AppController") -> None:
        """SignalPanel を初期化する。

        Args:
            parent: 親ウィジェット。
            controller: アプリケーションコントローラー。
        """
        super().__init__(parent)
        self._controller = controller
        self._check_vars: dict[str, tk.BooleanVar] = {}
        self._check_buttons: dict[str, ttk.Checkbutton] = {}

        self._build_scrollable_list()
        self.set_enabled(False)

    # ------------------------------------------------------------------
    # 公開メソッド
    # ------------------------------------------------------------------

    def update_signals(self, signal_names: list[str]) -> None:
        """シグナル一覧を更新する（チェックボックスを再生成する）。

        既存のチェックボックスをすべて破棄し、新しいシグナル名で再生成する。
        再生成後はチェックボックスを無効化した状態にする。

        Args:
            signal_names: CSV の 2 列目以降の列ヘッダー名リスト。
        """
        # 既存ウィジェットをすべて破棄
        for btn in self._check_buttons.values():
            btn.destroy()
        self._check_vars.clear()
        self._check_buttons.clear()

        # 新しいチェックボックスを生成
        for name in signal_names:
            var = tk.BooleanVar(value=False)
            btn = ttk.Checkbutton(
                self._inner_frame,
                text=name,
                variable=var,
                command=lambda n=name: self._on_checkbox_toggled(n),
            )
            btn.pack(anchor="w", padx=4, pady=1)
            self._check_vars[name] = var
            self._check_buttons[name] = btn

        self._update_scroll_region()
        self.set_enabled(False)

    def update_checkboxes(self, active_signal_names: list[str]) -> None:
        """Active_Graph の現在のシグナルに合わせてチェック状態を更新する。

        すべてのチェックボックスをまず False にリセットしてから、
        active_signal_names に含まれるものだけ True にする。

        Args:
            active_signal_names: Active_Graph に現在プロットされているシグナル名リスト。
        """
        for name, var in self._check_vars.items():
            var.set(name in active_signal_names)

    def set_enabled(self, enabled: bool) -> None:
        """チェックボックス群の操作可否を切り替える。

        Args:
            enabled: True のときチェックボックスを有効化、False のとき無効化する。
        """
        state = tk.NORMAL if enabled else tk.DISABLED
        for btn in self._check_buttons.values():
            btn.configure(state=state)

    # ------------------------------------------------------------------
    # 非公開メソッド
    # ------------------------------------------------------------------

    def _build_scrollable_list(self) -> None:
        """スクロール可能なシグナルリスト領域を構築する。"""
        # ラベル
        label = ttk.Label(self, text="Signals", font=("", 10, "bold"))
        label.pack(side="top", fill="x", padx=4, pady=(4, 2))

        # スクロール可能な Canvas + Scrollbar の組み合わせ
        self._canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        # チェックボックスを配置する内部フレーム
        self._inner_frame = ttk.Frame(self._canvas)
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=self._inner_frame, anchor="nw"
        )

        # 内部フレームのサイズ変更に追従してスクロール領域を更新
        self._inner_frame.bind("<Configure>", self._on_inner_frame_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)

    def _on_inner_frame_configure(self, event: tk.Event) -> None:  # noqa: ARG002
        """内部フレームのリサイズ時にスクロール領域を更新する。"""
        self._update_scroll_region()

    def _on_canvas_configure(self, event: tk.Event) -> None:
        """Canvas のリサイズ時に内部フレームの幅を Canvas に合わせる。"""
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _update_scroll_region(self) -> None:
        """スクロール領域を内部フレームのサイズに合わせて更新する。"""
        self._canvas.update_idletasks()
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_checkbox_toggled(self, signal_name: str) -> None:
        """チェックボックス操作時のコールバック。コントローラーへ通知する。

        Args:
            signal_name: 操作されたチェックボックスに対応するシグナル名。
        """
        checked = self._check_vars[signal_name].get()
        self._controller.on_signal_toggled(signal_name, checked)
