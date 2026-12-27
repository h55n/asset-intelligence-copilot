"""A repair that has not finished is an open repair (offline synthetic SQLite)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from core import Copilot


class OpenRepairs(unittest.TestCase):
    def setUp(self):
        self.c = Copilot(':memory:', today='2026-11-08')
        self.c.db.executescript('''
            CREATE TABLE wells(asset_id TEXT, well_type TEXT, area_id TEXT, lat REAL, lon REAL,
                status TEXT, recorded_status TEXT);
            INSERT INTO wells VALUES ('W1', 'T200', 'A1', 0, 0, 'active', 'active');
            CREATE TABLE inspections(inspection_id TEXT, asset_id TEXT,
                inspected_at TEXT, wellhead_temp_c REAL, ambient_temp_c REAL,
                inspector_user_id TEXT, spill_detected INTEGER);
            CREATE TABLE users(user_id TEXT, name TEXT);
            CREATE TABLE notes(note_id TEXT, asset_id TEXT, created_at TEXT, author_user_id TEXT,
                note_type TEXT, inspection_id TEXT, text TEXT, valid_from TEXT, valid_to TEXT);
            CREATE TABLE maintenance(maintenance_id TEXT, asset_id TEXT, started_at TEXT,
                completed_at TEXT, maintenance_type TEXT, equipment_kind TEXT, issue TEXT);
        ''')

    def tearDown(self):
        self.c.db.close()

    def add(self, mid, started_at, completed_at, asset='W1'):
        self.c.db.execute('INSERT INTO maintenance VALUES (?,?,?,?,?,?,?)',
                          (mid, asset, started_at, completed_at, 'corrective', 'pump_jack', 'issue'))

    def test_a_repair_still_in_progress_is_an_open_repair(self):
        self.add('closed', '2026-10-01T09:00:00Z', '2026-10-02T09:00:00Z')
        self.add('in-progress', '2026-11-05T09:00:00Z', None)
        self.add('finishing-later', '2026-11-07T09:00:00Z', '2026-11-20T09:00:00Z')

        open_ids = [r['maintenance_id'] for r in self.c.well_status('W1')['open_repairs']]

        self.assertEqual(open_ids, ['in-progress', 'finishing-later'])

    def test_a_repair_completed_on_an_earlier_day_is_not_open(self):
        self.add('closed', '2026-10-01T09:00:00Z', '2026-10-02T09:00:00Z')

        self.assertEqual(self.c.well_status('W1')['open_repairs'], [])


if __name__ == '__main__':
    unittest.main()
