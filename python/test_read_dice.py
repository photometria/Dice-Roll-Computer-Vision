"""Synthetic fixtures for the overhead dice reader."""

import unittest

import cv2
import numpy as np

from read_dice import read_dice


def roll(values, brightness=230):
    image = np.full((160, 140 * len(values), 3), 45, dtype=np.uint8)
    for i, value in enumerate(values):
        x = 70 + 140 * i
        cv2.rectangle(image, (x-50, 30), (x+50, 130), (brightness,) * 3, -1)
        dots = [(0, 0)] if value % 2 else []
        if value >= 2:
            dots.extend([(-28, -28), (28, 28)])
        if value >= 4:
            dots.extend([(28, -28), (-28, 28)])
        if value >= 6:
            dots.extend([(-28, 0), (28, 0)])
        for dx, dy in dots:
            cv2.circle(image, (x+dx, 80+dy), 7, (20, 20, 20), -1)
    return image


class DiceTests(unittest.TestCase):
    def test_values_and_order(self):
        values = [6, 1, 3, 5, 4, 2]
        photo = roll(values)
        original = photo.copy()
        result, annotated = read_dice(photo)
        self.assertEqual(result, values)
        np.testing.assert_array_equal(photo, original)
        self.assertFalse(np.array_equal(annotated, photo))

    def test_dim_faces(self):
        photo = roll([2, 5], brightness=145)
        self.assertEqual(read_dice(photo)[0], [])
        self.assertEqual(read_dice(photo, 120)[0], [2, 5])

    def test_blank_and_seven_pips_are_excluded(self):
        self.assertEqual(read_dice(roll([0, 7, 4]))[0], [4])

    def test_empty_scene(self):
        self.assertEqual(read_dice(np.zeros((100, 100, 3), np.uint8))[0], [])


if __name__ == "__main__":
    unittest.main()
