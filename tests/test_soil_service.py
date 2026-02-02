import unittest
import os
import sys

# Ensure we can import services
sys.path.append(os.getcwd())

from services import AIService

class TestAIService(unittest.TestCase):
    def test_get_soil_data_exact_match(self):
        # 17.385, 78.486 is the first row
        data = AIService.get_soil_data(17.385, 78.486)
        self.assertIsNotNone(data)
        self.assertEqual(data['type'], 'Clay')
        self.assertEqual(data['ph'], '6.5')

    def test_get_soil_data_nearest(self):
        # Coordinates closer to the second row (16.500, 80.640)
        # 16.6, 80.5 is close to 16.5, 80.64
        data = AIService.get_soil_data(16.6, 80.5)
        self.assertIsNotNone(data)
        self.assertEqual(data['type'], 'Loamy')

if __name__ == '__main__':
    unittest.main()
