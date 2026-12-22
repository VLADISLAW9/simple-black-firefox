import tempfile
import unittest
from pathlib import Path
from setup import NAME, update


class InstallerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.profile = Path(directory.name) / 'Test profile'
        self.chrome = self.profile / 'chrome'
        self.chrome.mkdir(parents=True)
        self.prefs = self.profile / 'prefs.js'
        self.original = b'user_pref("sidebar.verticalTabs", false);\n'
        self.prefs.write_bytes(self.original)

    def test_roundtrip(self):
        css = self.chrome / 'userChrome.css'
        css.write_bytes(b'/* my styles */\r\n')
        update(self.profile)
        update(self.profile)
        self.assertEqual(css.read_bytes().count(b'@import'), 1)
        self.assertIn(b'Test%20profile', self.prefs.read_bytes())
        self.assertTrue((self.chrome / NAME / 'index.html').exists())
        extra = b'user_pref("test.example", 1);\n'
        self.prefs.write_bytes(self.prefs.read_bytes()+extra)
        update(self.profile, remove=True)
        self.assertEqual(self.prefs.read_bytes(), extra+self.original)
        self.assertEqual(css.read_bytes(), b'/* my styles */\r\n')
        self.assertFalse((self.chrome / 'userContent.css').exists())
        self.assertFalse((self.chrome / NAME).exists())

    def test_theme(self):
        update(self.profile, theme_only=True)
        self.assertNotIn(b'browser.startup', self.prefs.read_bytes())
        update(self.profile, remove=True)
        self.assertEqual(self.prefs.read_bytes(), self.original)

    def test_unknown_folder(self):
        (self.chrome / NAME).mkdir()
        with self.assertRaises(ValueError):
            update(self.profile)
