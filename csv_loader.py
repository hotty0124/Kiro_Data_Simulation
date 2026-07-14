"""CSV ファイルの読み込みを担当するモデルモジュール。

pandas を使用して CSV ファイルを読み込み、X 軸データとシグナルデータを提供する。
"""

from __future__ import annotations

import os
from typing import Optional

import pandas as pd

# CAN 通信データの周期（ミリ秒）。将来の周期変更はこの値を変更すること。
DATA_PERIOD_MS: float = 50.0


class CsvLoader:
    """CSVファイルの読み込みを担当するモデルクラス。

    Attributes:
        file_path: 現在読み込まれているCSVファイルのパス。
        dataframe: 読み込まれたデータのDataFrame。
    """

    def __init__(self) -> None:
        self.file_path: Optional[str] = None
        self.dataframe: Optional[pd.DataFrame] = None

    def load(self, file_path: str) -> pd.DataFrame:
        """CSVファイルを読み込み、DataFrameを返す。

        Args:
            file_path: 読み込むCSVファイルのパス。

        Returns:
            読み込んだデータのDataFrame。

        Raises:
            FileNotFoundError: ファイルが存在しない場合。
            pd.errors.ParserError: CSVとして解析できない場合。
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")

        df = pd.read_csv(file_path)
        self.file_path = file_path
        self.dataframe = df
        return df

    def reload(self) -> pd.DataFrame:
        """現在のファイルパスで再読み込みを行う。

        Returns:
            再読み込みしたデータのDataFrame。

        Raises:
            RuntimeError: file_pathが未設定の場合。
            FileNotFoundError: ファイルが存在しない場合。
        """
        if self.file_path is None:
            raise RuntimeError("ファイルパスが設定されていません。先に load() を呼び出してください。")

        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"ファイルが見つかりません: {self.file_path}")

        return self.load(self.file_path)

    @property
    def x_axis_data(self) -> Optional[pd.Series]:
        """行インデックスを DATA_PERIOD_MS で時間（秒）に変換した X 軸データを返す。

        時間[s] = index * DATA_PERIOD_MS / 1000.0

        Returns:
            時間軸の pd.Series（単位: 秒）。dataframe が None の場合は None。
        """
        if self.dataframe is None:
            return None
        n = len(self.dataframe)
        time_seconds = pd.Series(
            [i * DATA_PERIOD_MS / 1000.0 for i in range(n)],
            name="時間 [s]",
        )
        return time_seconds

    @property
    def signal_names(self) -> list:
        """2列目以降の列ヘッダー名リストを返す。

        Returns:
            シグナル名のリスト。dataframeがNoneの場合は空リスト。
        """
        if self.dataframe is None:
            return []
        return self.dataframe.columns[1:].tolist()

    def get_signal_data(self, signal_name: str) -> Optional[pd.Series]:
        """指定したシグナルのデータ系列を返す。

        Args:
            signal_name: 取得するシグナルの列名。

        Returns:
            指定列のSeries。存在しない場合はNone。
        """
        if self.dataframe is None:
            return None
        if signal_name not in self.dataframe.columns:
            return None
        return self.dataframe[signal_name]
