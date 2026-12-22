import datetime as dt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from focus import Timer

class TestFocus(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/'timer.json'
        self.now=dt.datetime(2026,12,17,23,50).timestamp()
        self.t=Timer(self.path,lambda:self.now)

    def test_midnight_restart_and_break(self):
        t=self.t
        t.action('toggle')
        self.now+=700
        self.assertEqual(t.totals(),((100,0),(700,0)))
        t=Timer(self.path,lambda:self.now)
        self.now+=810
        self.assertTrue(t.update())
        self.assertFalse(t.update())
        self.assertEqual(t.totals(),((900,1),(1500,1)))
        t.action('toggle')
        self.now+=300
        self.assertTrue(t.update())
        self.assertEqual(t.phase,'focus')
        self.assertEqual(t.totals(),((900,1),(1500,1)))
        t=Timer(self.path,lambda:self.now)
        self.assertFalse(t.update())
        self.assertEqual(t.totals(),((900,1),(1500,1)))

    def test_pause_and_end(self):
        t=self.t
        t.action('toggle')
        self.now+=101
        t.action('toggle')
        self.now+=999
        self.assertEqual(t.remaining(),1399)
        t.action('toggle')
        self.now+=53
        t.action('end')
        self.assertEqual(t.totals(),((53,0),(154,0)))
        self.assertEqual(t.remaining(),1500)

    def test_durations(self):
        for length in [45,50,15,25]:
            self.t.action('length')
            self.assertEqual(self.t.remaining(),length*60)
            self.t.action('toggle')
            self.now+=length*60
            self.t.update()
            self.t.action('end')
        self.assertEqual(self.t.totals()[1],(8100,4))

