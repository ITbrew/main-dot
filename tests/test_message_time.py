from datetime import datetime, timedelta, timezone
import unittest
from message_time import timestamp_label


class TimestampTests(unittest.TestCase):
    def test_local_clock_and_utc_input(self):
        now = datetime.now().astimezone().replace(hour=16, minute=7, second=0)
        self.assertEqual(timestamp_label(now.isoformat(), now), '4:07 PM')
        self.assertEqual(timestamp_label(now.astimezone(timezone.utc).isoformat(), now), '4:07 PM')

    def test_older_message_includes_date(self):
        now = datetime.now().astimezone()
        old = now - timedelta(days=2)
        self.assertIn(old.strftime('%b ') + str(old.day), timestamp_label(old, now))
        old = now.replace(year=now.year-1, month=1, day=1)
        self.assertIn(str(old.year), timestamp_label(old, now))

    def test_missing_or_bad_time_is_not_invented(self):
        for value in (None, '', 'not a timestamp', '2026-99-99'):
            self.assertEqual(timestamp_label(value), '')


if __name__ == '__main__':
    unittest.main()
