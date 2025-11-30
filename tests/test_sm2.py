import unittest
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.agents.quiz_generator import QuizGenerator

class TestSM2(unittest.TestCase):
    def setUp(self):
        # Mock dependencies
        self.quiz_gen = QuizGenerator(None, None)

    def test_initial_review(self):
        # Quality 5 (Perfect)
        reps, ef, interval = self.quiz_gen.calculate_next_review(5, 0, 2.5, 0)
        self.assertEqual(reps, 1)
        self.assertEqual(interval, 1)
        self.assertTrue(ef > 2.5) # EF should increase

    def test_second_review(self):
        # Quality 4 (Good)
        reps, ef, interval = self.quiz_gen.calculate_next_review(4, 1, 2.6, 1)
        self.assertEqual(reps, 2)
        self.assertEqual(interval, 6)
        self.assertEqual(ef, 2.6) # EF stays same for quality 4

    def test_failed_review(self):
        # Quality 2 (Fail)
        reps, ef, interval = self.quiz_gen.calculate_next_review(2, 5, 2.5, 10)
        self.assertEqual(reps, 0)
        self.assertEqual(interval, 1)
        # EF should not change for fail? Wait, standard SM-2 doesn't change EF on fail, 
        # but my implementation might. Let's check the code.
        # Code: ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        # For quality 2: 5-2=3. 0.08 + 3*0.02 = 0.14. 3*0.14 = 0.42. 0.1 - 0.42 = -0.32.
        # So EF should decrease.
        self.assertEqual(ef, 2.5)

if __name__ == '__main__':
    unittest.main()
