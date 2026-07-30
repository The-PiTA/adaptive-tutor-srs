"""Tests for libs/language.py — source-language detection for prompts."""

from libs.language import detect_language, directive_for, is_vietnamese


class TestIsVietnamese:
    def test_detects_vietnamese_with_diacritics(self):
        text = "Nhà Trần được thành lập năm 1225 khi Lý Chiêu Hoàng nhường ngôi."
        assert is_vietnamese(text) is True

    def test_detects_vietnamese_without_diacritics(self):
        # Typed without tone marks; only the stopword signal can fire here.
        text = "Nha Tran duoc thanh lap nam 1225, cac tuong cua nguoi Viet"
        assert is_vietnamese(text) is True

    def test_rejects_english(self):
        text = "The Tran dynasty was founded in 1225 after an abdication."
        assert is_vietnamese(text) is False

    def test_rejects_english_naming_vietnamese_entities(self):
        # Unaccented proper nouns must not be mistaken for Vietnamese prose.
        text = "Ly Chieu Hoang abdicated in favour of Tran Canh that year."
        assert is_vietnamese(text) is False

    def test_rejects_source_code(self):
        text = "def fib(n): return n if n < 2 else fib(n - 1) + fib(n - 2)"
        assert is_vietnamese(text) is False

    def test_handles_empty_string(self):
        assert is_vietnamese("") is False

    def test_detects_mixed_technical_vietnamese(self):
        text = "Python là ngôn ngữ lập trình bậc cao, được dùng rộng rãi."
        assert is_vietnamese(text) is True


class TestDetectLanguage:
    def test_returns_vi_tag(self):
        assert detect_language("Trần Hưng Đạo là tác giả Hịch tướng sĩ") == "vi"

    def test_returns_none_when_unidentified(self):
        assert detect_language("Hello world, this is plain English.") is None


class TestDirectiveFor:
    def test_names_vietnamese_explicitly(self):
        directive = directive_for("Quốc Tử Giám được mở rộng dưới nhà Trần.")
        assert "Vietnamese" in directive
        assert "diacritics" in directive

    def test_falls_back_to_matching_source(self):
        directive = directive_for("A short passage of English prose.")
        assert "same language as the source" in directive
        assert "Vietnamese" not in directive

    def test_always_returns_a_directive(self):
        # Even unidentifiable input must not leave the model to guess.
        assert directive_for("").strip()
        assert directive_for("12345 !!!").strip()
