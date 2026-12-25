"""A note is active only inside its own validity window."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from core import Copilot


class ActiveNotes(unittest.TestCase):
    def setUp(self):
        self.c = Copilot(':memory:', today='2026-11-08')
        self.c.db.executescript('''
            CREATE TABLE notes(note_id TEXT, asset_id TEXT, note_type TEXT, text TEXT,
                author_user_id TEXT, created_at TEXT, valid_from TEXT, valid_to TEXT);
        ''')

    def add(self, note_id, valid_from, valid_to):
        self.c.db.execute(
            'INSERT INTO notes VALUES (?,?,?,?,?,?,?,?)',
            (note_id, 'W1', 'info', note_id, 'u1', '2026-01-01', valid_from, valid_to),
        )

    def active_ids(self):
        return [n['note_id'] for n in self.c.active_notes('W1')]

    def test_expired_note_is_not_active(self):
        self.add('EXPIRED', '2026-01-01', '2026-03-01')
        self.add('CURRENT', '2026-11-01', None)
        active = self.active_ids()
        self.assertNotIn('EXPIRED', active)
        self.assertIn('CURRENT', active)

    def test_note_that_starts_later_is_not_active_yet(self):
        self.add('LATER', '2026-12-01', None)
        self.assertNotIn('LATER', self.active_ids())

    def test_note_active_inside_its_window(self):
        self.add('WINDOW', '2026-11-01', '2026-12-01')
        self.assertIn('WINDOW', self.active_ids())


if __name__ == '__main__':
    unittest.main()
