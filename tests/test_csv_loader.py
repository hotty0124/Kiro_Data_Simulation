"""CsvLoader のユニットテストおよびプロパティテストモジュール。

以下のプロパティおよびユニットテストを含む:
- Property 1: CSVシグナル列の完全性（Validates: Requirements 1.3, 1.5）
- Property 2: X軸データの一致性（Validates: Requirements 1.4）
- Property 7: 再読み込み後のデータ整合性（Validates: Requirements 2.1, 2.2, 2.3）
- ユニットテスト: 無効なCSV、ファイル不在、reload() エラー処理
"""

import io
import os
import tempfile

import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from csv_loader import CsvLoader


# ---------------------------------------------------------------------------
# ヘルパー
# ---------------------------------------------------------------------------

def _write_csv(tmp_path: str, content: str) -> str:
    """内容を一時CSVファイルに書き込んでパスを返す。"""
    path = os.path.join(tmp_path, "test.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


# ---------------------------------------------------------------------------
# ユニットテスト
# ---------------------------------------------------------------------------

class TestCsvLoaderInit:
    def test_initial_state(self):
        """初期状態では file_path と dataframe が None であること。"""
        loader = CsvLoader()
        assert loader.file_path is None
        assert loader.dataframe is None

    def test_signal_names_without_data(self):
        """dataframe が None の場合 signal_names は空リストを返すこと。"""
        loader = CsvLoader()
        assert loader.signal_names == []

    def test_x_axis_data_without_data(self):
        """dataframe が None の場合 x_axis_data は None を返すこと。"""
        loader = CsvLoader()
        assert loader.x_axis_data is None


class TestCsvLoaderLoad:
    def test_load_valid_csv(self, tmp_path):
        """有効な CSV ファイルを読み込めること。"""
        csv_content = "time,signal_A,signal_B\n0.0,1.0,2.0\n0.1,1.1,2.1\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        df = loader.load(path)
        assert isinstance(df, pd.DataFrame)
        assert loader.file_path == path
        assert loader.dataframe is not None

    def test_load_sets_file_path(self, tmp_path):
        """load() 後に file_path が設定されること。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        assert loader.file_path == path

    def test_load_nonexistent_file_raises(self):
        """存在しないファイルの場合 FileNotFoundError を送出すること。"""
        loader = CsvLoader()
        with pytest.raises(FileNotFoundError):
            loader.load("/nonexistent/path/file.csv")

    def test_load_invalid_csv_raises(self, tmp_path):
        """解析不能なファイルの場合 pd.errors.ParserError を送出すること。"""
        # クォートが閉じられていない不正なCSV
        bad_content = 'time,signal_A\n0.0,"unclosed\n0.1,1.0\n'
        path = _write_csv(str(tmp_path), bad_content)
        loader = CsvLoader()
        with pytest.raises(pd.errors.ParserError):
            loader.load(path)

    def test_load_returns_dataframe(self, tmp_path):
        """load() が DataFrame を返すこと。"""
        csv_content = "time,signal_A,signal_B\n0.0,1.0,2.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        result = loader.load(path)
        assert isinstance(result, pd.DataFrame)


class TestCsvLoaderReload:
    def test_reload_without_file_path_raises(self):
        """file_path が未設定の場合 RuntimeError を送出すること。"""
        loader = CsvLoader()
        with pytest.raises(RuntimeError):
            loader.reload()

    def test_reload_missing_file_raises(self, tmp_path):
        """reload() 時にファイルが存在しない場合 FileNotFoundError を送出すること。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        # ファイルを削除してから reload
        os.remove(path)
        with pytest.raises(FileNotFoundError):
            loader.reload()

    def test_reload_returns_updated_data(self, tmp_path):
        """reload() が最新ファイル内容を返すこと。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        # ファイルを更新
        new_content = "time,signal_A\n0.0,9.9\n0.1,8.8\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        df = loader.reload()
        assert len(df) == 2
        assert df.iloc[0, 1] == pytest.approx(9.9)


class TestCsvLoaderProperties:
    def test_x_axis_data(self, tmp_path):
        """x_axis_data が行インデックスを時間（秒）に変換した値を返すこと。"""
        from csv_loader import DATA_PERIOD_MS
        csv_content = "time,signal_A\n0.0,1.0\n0.1,1.1\n0.2,1.2\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        x = loader.x_axis_data
        expected = [i * DATA_PERIOD_MS / 1000.0 for i in range(3)]
        assert list(x) == pytest.approx(expected)

    def test_signal_names(self, tmp_path):
        """signal_names が2列目以降のヘッダー名を返すこと。"""
        csv_content = "time,signal_A,signal_B,signal_C\n0.0,1.0,2.0,3.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        assert loader.signal_names == ["signal_A", "signal_B", "signal_C"]

    def test_signal_names_excludes_first_column(self, tmp_path):
        """signal_names にX軸列（1列目）が含まれないこと。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        assert "time" not in loader.signal_names

    def test_get_signal_data_existing(self, tmp_path):
        """get_signal_data が存在する列の Series を返すこと。"""
        csv_content = "time,signal_A\n0.0,1.0\n0.1,2.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        series = loader.get_signal_data("signal_A")
        assert series is not None
        assert list(series) == pytest.approx([1.0, 2.0])

    def test_get_signal_data_nonexistent(self, tmp_path):
        """get_signal_data が存在しない列名の場合 None を返すこと。"""
        csv_content = "time,signal_A\n0.0,1.0\n"
        path = _write_csv(str(tmp_path), csv_content)
        loader = CsvLoader()
        loader.load(path)
        result = loader.get_signal_data("nonexistent_column")
        assert result is None

    def test_get_signal_data_without_dataframe(self):
        """dataframe が None の場合 get_signal_data は None を返すこと。"""
        loader = CsvLoader()
        assert loader.get_signal_data("signal_A") is None


# ---------------------------------------------------------------------------
# プロパティテスト
# ---------------------------------------------------------------------------

# ヘッダー名として使える文字列戦略
# - カンマ・改行・ダブルクォート・NULLバイトを除外
# - サロゲート文字（UTF-8でエンコード不能）を除外
# - 空白のみの文字列を除外（pandasが "Unnamed: N" に変換するため）
header_name_strategy = st.text(
    alphabet=st.characters(
        blacklist_characters=",\n\r\"\x00",
        blacklist_categories=("Cs",),  # サロゲート文字カテゴリを除外
    ),
    min_size=1,
    max_size=20,
).filter(lambda s: s.strip() != "")

# 数値データ戦略（float の範囲を制限して安定化）
numeric_value_strategy = st.floats(
    min_value=-1e6,
    max_value=1e6,
    allow_nan=False,
    allow_infinity=False,
)


def _make_csv_string(headers: list[str], rows: list[list[float]]) -> str:
    """ヘッダーと行データからCSV文字列を生成する。"""
    lines = [",".join(headers)]
    for row in rows:
        lines.append(",".join(str(v) for v in row))
    return "\n".join(lines) + "\n"


@given(
    extra_headers=st.lists(header_name_strategy, min_size=1, max_size=5, unique=True),
    rows=st.lists(
        st.lists(numeric_value_strategy, min_size=2, max_size=6),
        min_size=1,
        max_size=10,
    ),
)
@settings(max_examples=100)
def test_property_1_csv_signal_completeness(extra_headers, rows):
    """Property 1: CSVシグナル列の完全性
    
    有効なCSVファイル（1行目ヘッダー、2列以上）について、
    読み込み後の signal_names は必ずCSVの2列目以降のすべてのヘッダー名を含み、
    かつそれ以外を含まない。
    
    **Validates: Requirements 1.3, 1.5**
    """
    # ヘッダーを確定させる（列数をそろえる）
    n_cols = len(extra_headers) + 1  # +1 for x-axis column
    headers = ["time"] + extra_headers

    # 各行の列数をヘッダー数にそろえる
    adjusted_rows = []
    for row in rows:
        padded = (list(row) + [0.0] * n_cols)[:n_cols]
        adjusted_rows.append(padded)

    csv_content = _make_csv_string(headers, adjusted_rows)

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = os.path.join(tmp_dir, "test.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write(csv_content)

        loader = CsvLoader()
        loader.load(path)

        assert loader.signal_names == extra_headers


@given(
    n_signals=st.integers(min_value=1, max_value=5),
    n_rows=st.integers(min_value=1, max_value=20),
)
@settings(max_examples=100)
def test_property_2_x_axis_data_consistency(n_signals, n_rows):
    """Property 2: X軸データの一致性

    x_axis_data の各要素は index * DATA_PERIOD_MS / 1000.0 と等しい。

    **Validates: Requirements 1.4**
    """
    from csv_loader import DATA_PERIOD_MS
    headers = ["time"] + [f"signal_{i}" for i in range(n_signals)]

    rows = [[float(r)] + [0.0] * n_signals for r in range(n_rows)]
    csv_content = _make_csv_string(headers, rows)

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = os.path.join(tmp_dir, "test.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write(csv_content)

        loader = CsvLoader()
        loader.load(path)

        x_axis = loader.x_axis_data
        assert x_axis is not None
        assert len(x_axis) == n_rows
        for i, actual in enumerate(x_axis):
            expected = i * DATA_PERIOD_MS / 1000.0
            assert actual == pytest.approx(expected)


@given(
    headers_v1=st.lists(header_name_strategy, min_size=1, max_size=4, unique=True),
    headers_v2=st.lists(header_name_strategy, min_size=1, max_size=4, unique=True),
    rows_v2=st.lists(
        st.lists(numeric_value_strategy, min_size=2, max_size=5),
        min_size=1,
        max_size=5,
    ),
)
@settings(max_examples=100)
def test_property_7_reload_data_consistency(headers_v1, headers_v2, rows_v2):
    """Property 7: 再読み込み後のデータ整合性

    reload() 後の signal_names と x_axis_data は新しいファイル内容と一致する。

    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    n_cols_v2 = len(headers_v2) + 1
    full_headers_v2 = ["time"] + headers_v2

    adjusted_rows_v2 = []
    for row in rows_v2:
        padded = (list(row) + [0.0] * n_cols_v2)[:n_cols_v2]
        adjusted_rows_v2.append(padded)

    # 初回読み込み用（別のヘッダー）
    n_cols_v1 = len(headers_v1) + 1
    full_headers_v1 = ["time"] + headers_v1
    initial_rows = [[float(i)] + [0.0] * len(headers_v1) for i in range(2)]
    csv_v1 = _make_csv_string(full_headers_v1, initial_rows)
    csv_v2 = _make_csv_string(full_headers_v2, adjusted_rows_v2)

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = os.path.join(tmp_dir, "test.csv")

        # 初回読み込み
        with open(path, "w", encoding="utf-8") as f:
            f.write(csv_v1)
        loader = CsvLoader()
        loader.load(path)

        # ファイル更新して reload
        with open(path, "w", encoding="utf-8") as f:
            f.write(csv_v2)
        loader.reload()

        # reload 後の signal_names が v2 のヘッダーと一致すること
        assert loader.signal_names == headers_v2

        # reload 後の x_axis_data が行数分のインデックスベース時間と一致すること
        from csv_loader import DATA_PERIOD_MS
        x_axis = loader.x_axis_data
        assert x_axis is not None
        assert len(x_axis) == len(adjusted_rows_v2)
        for i, actual in enumerate(x_axis):
            expected = i * DATA_PERIOD_MS / 1000.0
            assert actual == pytest.approx(expected)
