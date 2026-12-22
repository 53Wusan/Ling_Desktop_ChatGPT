import unittest
from PIL import Image
from autumn import frame, rounded
from butterfly import DURATION, FPS, SHOE, pose, visit_frame
from wardrobe import ORDER, render


class TestArtwork(unittest.TestCase):
    def test_circle_and_timer_coverage(self):
        for scale in (1, 1.25, 1.5, 1.75, 2):
            for width in (28, 72):
                w, h = round(width*scale), round(28*scale)
                mask = rounded(w, h, h/2, '#111825').getchannel('A')
                self.assertEqual(mask.getpixel((0, 0)), 0)
                self.assertEqual(mask.getpixel((w//2, h//2)), 255)
                self.assertGreater(len(mask.getcolors()), 2)
                for flip in (Image.Transpose.FLIP_LEFT_RIGHT, Image.Transpose.FLIP_TOP_BOTTOM):
                    self.assertEqual(mask.tobytes(), mask.transpose(flip).tobytes())

    def test_visit_timing(self):
        for start in (9.6, 69.6):
            self.assertIsNone(visit_frame(start-.01))
            self.assertEqual(visit_frame(start), 0)
            self.assertEqual(visit_frame(start+DURATION-.01), DURATION*FPS-1)
            self.assertIsNone(visit_frame(start+DURATION))
        self.assertTrue(all(pose(k)==0 for k in range(48, 76)))

    def test_all_outfits_and_clean_exit(self):
        for outfit in ORDER:
            idle = render(outfit, 'idle', 0, 144).tobytes()
            for k in range(DURATION*FPS):
                tile = render(outfit, 'butterfly', k, 144)
                self.assertEqual(tile.size, (144, 144))
                self.assertEqual(tile.mode, 'RGBA')
            if outfit in SHOE:
                self.assertEqual(tile.tobytes(), idle)
                self.assertEqual(frame(0, 144, outfit).tobytes(), idle)
                x,y = SHOE[outfit]
                landing = render(outfit, 'butterfly', 48, 144)
                self.assertGreater(landing.getpixel((x, y-5))[3], 200)


if __name__=='__main__':
    unittest.main()
