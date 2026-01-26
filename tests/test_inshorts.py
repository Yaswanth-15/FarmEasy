import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add parent directory to path to import inshorts
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from inshorts import getNews

class TestInshorts(unittest.TestCase):
    @patch('inshorts.requests.get')
    def test_get_news_all(self, mock_get):
        # Mock response for category 'all'
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'data': {
                'news_list': [
                    {
                        'news_obj': {
                            'author_name': 'Author Name',
                            'title': 'Test Title',
                            'image_url': 'http://image.url',
                            'shortened_url': 'http://short.url',
                            'content': 'Test Content',
                            'created_at': 1600000000000,
                            'source_url': 'http://source.url'
                        }
                    }
                ]
            }
        }
        mock_get.return_value = mock_response

        result = getNews('all')

        self.assertTrue(result['success'])
        self.assertEqual(result['category'], 'all')
        self.assertEqual(len(result['data']), 1)
        self.assertEqual(result['data'][0]['title'], 'Test Title')

    @patch('inshorts.requests.get')
    def test_get_news_science(self, mock_get):
        # Mock response for category 'science'
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'data': {
                'news_list': [
                     {
                        'news_obj': {
                            'author_name': 'Author Name',
                            'title': 'Science Title',
                            'image_url': 'http://image.url',
                            'shortened_url': 'http://short.url',
                            'content': 'Science Content',
                            'created_at': 1600000000000,
                            'source_url': 'http://source.url'
                        }
                    }
                ]
            }
        }
        mock_get.return_value = mock_response

        result = getNews('science')

        self.assertTrue(result['success'])
        self.assertEqual(result['category'], 'science')
        self.assertEqual(len(result['data']), 1)
        self.assertEqual(result['data'][0]['title'], 'Science Title')

if __name__ == '__main__':
    unittest.main()
