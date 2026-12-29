from typing import Any

import typepy
from dataproperty import ColumnDataProperty, DataProperty

from ._text_writer import TextTableWriter


class CsvTableWriter(TextTableWriter):
    """
    A table writer class for character separated values format.
    The default separated character is a comma (``","``).

        :Example:
            :ref:`example-csv-table-writer`
    """

    FORMAT_NAME = "csv"
    _QUOTED_TYPES = (typepy.Typecode.STRING, typepy.Typecode.DATETIME, typepy.Typecode.IP_ADDRESS)

    @property
    def format_name(self) -> str:
        return self.FORMAT_NAME

    @property
    def support_split_write(self) -> bool:
        return True

    @property
    def margin(self) -> int:
        return self._margin

    @margin.setter
    def margin(self, value: int) -> None:
        # margin setting must be ignored
        return

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self._set_chars("")
        self.indent_string = ""
        self.column_delimiter = kwargs.get("column_delimiter", ",")
        self._margin = 0

        self.is_padding = False
        self.is_formatting_float = False
        self.is_write_header_separator_row = False

        self._use_csv_quoting = False
        self._configure_csv_quoting()
        self._quoting_flags[typepy.Typecode.NULL_STRING] = False

    def _configure_csv_quoting(self) -> None:
        if self.format_name != CsvTableWriter.FORMAT_NAME:
            return

        # DataProperty's backslash escaping loses literal quotes and apostrophes.
        self._use_csv_quoting = not self.value_preprocessor.is_escape_formula_injection
        self._dp_extractor.strip_str_header = "" if self._use_csv_quoting else '"'
        for typecode in self._QUOTED_TYPES:
            self._quoting_flags[typecode] = not self._use_csv_quoting

    def _preprocess_table_dp(self) -> None:
        self._configure_csv_quoting()
        super()._preprocess_table_dp()

    def _quote_string(self, value: str, value_dp: DataProperty) -> str:
        if not self._use_csv_quoting or value_dp.typecode not in self._QUOTED_TYPES:
            return value
        # DataProperty may have already rendered an empty string as a quoted field.
        if value == '""':
            return value
        return '"' + value.replace('"', '""') + '"'

    def _to_header_item(self, col_dp: ColumnDataProperty, value_dp: DataProperty) -> str:
        return self._quote_string(super()._to_header_item(col_dp, value_dp), value_dp)

    def _to_row_item(self, row_idx: int, col_dp: ColumnDataProperty, value_dp: DataProperty) -> str:
        return self._quote_string(super()._to_row_item(row_idx, col_dp, value_dp), value_dp)

    def _write_header(self) -> None:
        if typepy.is_empty_sequence(self.headers):
            return

        super()._write_header()

    def _get_opening_row_items(self) -> list[str]:
        return []

    def _get_value_row_separator_items(self) -> list[str]:
        return []

    def _get_closing_row_items(self) -> list[str]:
        return []
