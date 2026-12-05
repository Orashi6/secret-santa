from __future__ import annotations

import unittest

from bot.i18n import SUPPORTED_LANGS, TEXTS, format_date_display, t


class TestI18n(unittest.TestCase):
    def test_all_languages_have_identical_keys(self) -> None:
        base_keys = set(TEXTS["uz"].keys())
        for lang in SUPPORTED_LANGS:
            lang_keys = set(TEXTS[lang].keys())
            self.assertEqual(
                lang_keys,
                base_keys,
                f"Translation key mismatch for language '{lang}'",
            )

    def test_format_date_display(self) -> None:
        self.assertEqual(format_date_display("2026-12-31", "uz"), "31.12.2026")
        self.assertEqual(format_date_display("", "uz"), t("uz", "not_specified"))
        self.assertEqual(format_date_display("", "en"), t("en", "not_specified"))

    def test_fallback_for_unknown_language(self) -> None:
        self.assertEqual(t("fr", "cancelled"), t("uz", "cancelled"))


if __name__ == "__main__":
    unittest.main()
