import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import torch
except ImportError:
    raise unittest.SkipTest("torch is not installed (use ComfyUI's Python)")

from pose_prompt.region import crop_region, paste_region, working_size  # noqa: E402


def picture(height=600, width=800, batch=1):
    return torch.rand(batch, height, width, 3, generator=torch.Generator().manual_seed(0))


def painted(top, bottom, left, right, height=600, width=800):
    mask = torch.zeros(1, height, width)
    mask[:, top:bottom, left:right] = 1
    return mask


class RegionTest(unittest.TestCase):
    def test_only_the_area_changes(self):
        image = picture()
        crop, mask, region = crop_region(image, painted(200, 300, 300, 420), grow=10, feather=8)
        out = paste_region(region, torch.zeros_like(crop))
        self.assertEqual(out.shape, image.shape)
        # Painted pixels are replaced; beyond grow + feather nothing moves at all.
        self.assertLess(out[:, 200:300, 300:420].max().item(), 0.01)
        outside = torch.ones(600, 800, dtype=torch.bool)
        outside[182:318, 282:438] = False
        self.assertTrue(torch.equal(out[0][outside], image[0][outside]))

    def test_everything_blended_is_redrawn(self):
        _, mask, region = crop_region(picture(), painted(200, 300, 300, 420), side=1024)
        redraw = torch.nn.functional.interpolate(
            mask[None], size=region["blend"].shape, mode="nearest")[0, 0]
        self.assertTrue(((region["blend"] > 0.02) <= (redraw > 0)).all())

    def test_sizes_fit_the_model(self):
        for box in ((0, 20, 0, 20), (0, 600, 0, 800), (590, 600, 0, 800), (100, 130, 700, 800)):
            crop, mask, region = crop_region(picture(), painted(*box))
            _, height, width, _ = crop.shape
            self.assertEqual((height % 16, width % 16), (0, 0))
            self.assertEqual(mask.shape, (1, height, width))
            top, bottom, left, right = region["box"]
            self.assertTrue(0 <= top < bottom <= 600 and 0 <= left < right <= 800)
            self.assertEqual(paste_region(region, crop).shape, (1, 600, 800, 3))

    def test_working_size(self):
        self.assertEqual(working_size(300, 300, 1024), (1024, 1024))
        height, width = working_size(300, 600, 1024)
        self.assertAlmostEqual(width / height, 2, delta=0.05)

    def test_unchanged_crop_keeps_the_picture(self):
        smooth = torch.linspace(0, 1, 800).expand(600, 800)[None, ..., None].repeat(1, 1, 1, 3)
        crop, _, region = crop_region(smooth, painted(200, 300, 300, 420))
        self.assertLess((paste_region(region, crop) - smooth).abs().max().item(), 0.01)

    def test_several_results_from_one_picture(self):
        image = picture()
        crop, _, region = crop_region(image, painted(200, 300, 300, 420))
        out = paste_region(region, crop.repeat(3, 1, 1, 1))
        self.assertEqual(out.shape[0], 3)
        self.assertTrue(torch.equal(region["image"], image))

    def test_empty_mask_explains_what_to_do(self):
        # Load Image returns a 64 x 64 empty mask when nothing is painted.
        with self.assertRaisesRegex(ValueError, "MaskEditor"):
            crop_region(picture(), torch.zeros(1, 64, 64))

    def test_empty_mask_can_mean_the_whole_picture(self):
        crop, mask, region = crop_region(picture(), torch.zeros(1, 64, 64), allow_unpainted=True)
        self.assertEqual(region["box"], (0, 600, 0, 800))
        self.assertTrue((mask == 1).all())
        self.assertLess(paste_region(region, torch.zeros_like(crop)).max().item(), 0.01)


if __name__ == "__main__":
    unittest.main()
