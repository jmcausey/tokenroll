import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tokenroll import TokenRoll, TokenRoller, load_roller, load_rollers, parse_roller_file
from tokenroll.linguistics import estimate_syllables, split_ideas, tokenize
from tokenroll.generator import create_project
from tokenroll.sources import _ReadableText, _extract_section


class LinguisticTests(unittest.TestCase):
    def test_tokenize_normalizes_words(self):
        self.assertEqual(tokenize("River's edge, cold wind!"), ["river's", "edge", "cold", "wind"])

    def test_syllable_estimate(self):
        self.assertEqual(estimate_syllables("frost"), 1)
        self.assertEqual(estimate_syllables("valley"), 2)

    def test_split_ideas(self):
        self.assertEqual(len(split_ideas("Rain falls. Wind rises!")), 2)


class RollerTests(unittest.TestCase):
    def test_roll_returns_ideas_and_ranked_tokens(self):
        result = TokenRoller().roll_text("Rain covers the window. Rain fills the river.", name="weather")
        self.assertEqual(len(result.ideas), 2)
        rain = next(token for token in result.tokens if token.text == "rain")
        self.assertEqual(rain.count, 2)
        self.assertEqual(len(rain.ideas), 2)

    def test_token_scope(self):
        result = TokenRoller().roll_text("Rain covers the window. Wind fills the valley.", token_scope=2)
        self.assertEqual(len(result.tokens), 2)

    def test_syllable_scope(self):
        result = TokenRoller().roll_text("Rain covers the window. Wind fills the valley.", syllable_scope=2)
        self.assertLessEqual(result.syllable_count, 2)

    def test_json_round_trip(self):
        result = TokenRoller().roll_text("Rain falls.", name="test", url="https://example.com/page")
        restored = TokenRoll.from_dict(result.to_dict())
        self.assertEqual(restored.name, "test")
        self.assertEqual(restored.ideas[0].text, "Rain falls.")
        self.assertEqual(restored.url, "https://example.com/page")


class GeneratorTests(unittest.TestCase):
    def test_create_project_writes_request_consumer_and_readme(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = create_project("sample-site", "https://example.com/page", parent=directory)
            request = (folder / "request.roller").read_text(encoding="utf-8")
            consumer = (folder / "source.roller").read_text(encoding="utf-8")
            self.assertIn('name = "sample-site"', request)
            self.assertIn('type = "request"', consumer)
            self.assertTrue((folder / "README.md").is_file())

    def test_create_project_refuses_existing_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "existing").mkdir()
            with self.assertRaises(FileExistsError):
                create_project("existing", "https://example.com", parent=directory)

    def test_create_project_rejects_invalid_url(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                create_project("sample", "file:///etc/passwd", parent=directory)


class RollerFileTests(unittest.TestCase):
    def test_load_roller_relative_text_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "source.txt").write_text("Rain covers the window. Wind crosses the valley.", encoding="utf-8")
            (root / "sample.roller").write_text(
                '[roll]\nname = "sample"\ntoken_scope = 5\n\n[source]\ntype = "text"\nlocation = "source.txt"\n',
                encoding="utf-8",
            )
            result = load_roller(root / "sample.roller")
        self.assertEqual(result.name, "sample")
        self.assertLessEqual(len(result.tokens), 5)
        self.assertEqual(len(result.ideas), 2)
        self.assertIsNone(result.url)

    def test_html_extraction_preserves_inline_boundaries(self):
        parser = _ReadableText()
        parser.feed("<div><a>Newest</a><a>Oldest</a><a>Popular</a></div>")
        self.assertIn("Newest Oldest Popular", "".join(parser.parts))

    def test_extract_url_section_between_markers(self):
        self.assertEqual(
            _extract_section("header Rate: poem title and lines Font size: footer",
                section="poem", start_after="Rate:", stop_before="Font size:"),
            "poem title and lines",
        )

    def test_extract_url_section_reports_missing_marker(self):
        with self.assertRaisesRegex(ValueError, "start marker"):
            _extract_section("page without the expected heading", section="comments",
                start_after="Comments", stop_before="Footer")

    def test_parse_roller_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.roller"
            path.write_text('[source]\ntype = "url"\nlocation = "https://example.com"\n', encoding="utf-8")
            config = parse_roller_file(path)
        self.assertEqual(config["source"]["type"], "url")

    def test_named_request_is_fetched_once_for_multiple_rollers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "shared.roller").write_text(
                '[request]\nname = "shared-page"\ntype = "url"\nlocation = "https://example.com/random"\n',
                encoding="utf-8",
            )
            common = '[source]\ntype = "request"\nname = "shared-page"\n'
            (root / "first.roller").write_text(
                '[roll]\nname = "first"\n' + common +
                'section = "first"\nstart_after = "FIRST"\nstop_before = "END"\n',
                encoding="utf-8",
            )
            (root / "second.roller").write_text(
                '[roll]\nname = "second"\n' + common +
                'section = "second"\nstart_after = "SECOND"\nstop_before = "END"\n',
                encoding="utf-8",
            )
            with patch("tokenroll.rollerfile.read_url_page", return_value=("FIRST one END SECOND two END", "https://example.com/poem/1")) as fetch:
                results = load_rollers([root / "shared.roller", root / "first.roller", root / "second.roller"])
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual([result.name for result in results], ["first", "second"])
        self.assertEqual(results[0].url, "https://example.com/poem/1")
        self.assertEqual(results[1].url, "https://example.com/poem/1")
        self.assertIn("one", results[0].ideas[0].text)
        self.assertIn("two", results[1].ideas[0].text)


if __name__ == "__main__":
    unittest.main()
