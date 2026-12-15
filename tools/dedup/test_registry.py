"""Tests for tools/dedup/registry.py.

Run: python3 -I -m unittest discover -s tools/dedup -v
"""
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("registry", os.path.join(HERE, "registry.py"))
registry = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(registry)
canonical = registry.canonical

REEL = "https://www.instagram.com/reel/Ab3dEfGh1Jk/"


class InstagramCanonical(unittest.TestCase):
    def test_share_parameter_does_not_change_the_address(self):
        # `dmpr` differs on every share of the same reel.
        self.assertEqual(canonical(REEL + "?dmpr=c2hhcmUtb25l"), canonical(REEL))
        self.assertEqual(canonical(REEL + "?dmpr=c2hhcmUtdHdv"), canonical(REEL))

    def test_other_query_parameters_do_not_change_the_address(self):
        self.assertEqual(canonical(REEL + "?igsh=ZXhhbXBsZQ&img_index=2"), canonical(REEL))

    def test_every_link_form_of_one_media_is_the_same_address(self):
        forms = [
            "https://www.instagram.com/reels/Ab3dEfGh1Jk/",
            "https://www.instagram.com/p/Ab3dEfGh1Jk/",
            "https://www.instagram.com/tv/Ab3dEfGh1Jk/",
            "https://instagram.com/some.user/reel/Ab3dEfGh1Jk/",
            "https://m.instagram.com/reel/Ab3dEfGh1Jk",
            "https://www.instagram.com/reel/Ab3dEfGh1Jk/embed/",
        ]
        for url in forms:
            with self.subTest(url=url):
                self.assertEqual(canonical(url), canonical(REEL))

    def test_shortcodes_that_differ_only_in_case_are_different_media(self):
        self.assertNotEqual(canonical("https://www.instagram.com/reel/Ab3dEfGh1Jk/"),
                            canonical("https://www.instagram.com/reel/ab3defgh1jk/"))

    def test_share_token_link_is_not_read_as_a_shortcode(self):
        # /share/reel/<token> carries an opaque token, not the media shortcode.
        self.assertNotEqual(canonical("https://www.instagram.com/share/reel/Ab3dEfGh1Jk/"), canonical(REEL))


    def test_sound_pages_are_not_read_as_one_media(self):
        self.assertNotEqual(canonical("https://www.instagram.com/reels/audio/111/"),
                            canonical("https://www.instagram.com/reels/audio/222/"))


class RegistryRows(unittest.TestCase):
    def test_every_web_row_is_still_found_by_its_own_url(self):
        # A change to canonical() must not orphan a source already triaged.
        for row in registry.load():
            if not row["url"].startswith(("http://", "https://")):
                continue
            with self.subTest(url=row["url"]):
                key = canonical(row["url"])
                self.assertTrue(key == row["canonical"] or key in row.get("aliases", []),
                                f"{key} does not match the row ({row['canonical']})")


if __name__ == "__main__":
    unittest.main()
