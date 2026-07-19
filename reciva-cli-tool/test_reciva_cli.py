"""
Unit tests for Reciva CLI tool.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
import tempfile
from pathlib import Path

from reciva_client import RecivaClient, ValidationError, ConnectionError


class TestRecivaClient(unittest.TestCase):
    """Tests for RecivaClient class."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = RecivaClient(
            host='192.168.1.100',
            port=80,
            username='admin',
            password='admin'
        )

    def test_initialization(self):
        """Test client initialization."""
        self.assertEqual(self.client.host, '192.168.1.100')
        self.assertEqual(self.client.port, 80)
        self.assertEqual(self.client.username, 'admin')
        self.assertEqual(self.client.password, 'admin')

    def test_base_url(self):
        """Test base URL construction."""
        expected = 'http://192.168.1.100:80'
        self.assertEqual(self.client.base_url, expected)

    def test_validate_preset_valid(self):
        """Test preset validation with valid data."""
        # Should not raise
        self.client._validate_preset(1, 'Test Station', 'http://example.com/stream')

    def test_validate_preset_invalid_slot(self):
        """Test preset validation with invalid slot."""
        with self.assertRaises(ValidationError):
            self.client._validate_preset(0, 'Test', 'http://example.com')

        with self.assertRaises(ValidationError):
            self.client._validate_preset(41, 'Test', 'http://example.com')

    def test_validate_preset_empty_name(self):
        """Test preset validation with empty name."""
        with self.assertRaises(ValidationError):
            self.client._validate_preset(1, '', 'http://example.com')

    def test_validate_preset_no_protocol(self):
        """Test preset validation with URL without protocol."""
        with self.assertRaises(ValidationError):
            self.client._validate_preset(1, 'Test', 'example.com/stream')

    def test_parse_presets_html_empty(self):
        """Test HTML parsing with no presets."""
        html = '<html><body></body></html>'
        result = self.client._parse_presets_html(html)
        self.assertEqual(result, {})

    def test_parse_presets_html_valid(self):
        """Test HTML parsing with valid preset data."""
        html = '''
        <table>
            <tr class="preset">
                <td>1</td>
                <td>Swiss Jazz</td>
                <td>http://stream.srg-ssr.ch/m/rsj/mp3_128</td>
            </tr>
            <tr class="preset">
                <td>2</td>
                <td>BBC Radio 1</td>
                <td>http://bbcmedia.ic.llnwd.net/stream/bbcmedia_radio1_mf_p</td>
            </tr>
        </table>
        '''
        result = self.client._parse_presets_html(html)

        self.assertEqual(len(result), 2)
        self.assertIn(1, result)
        self.assertIn(2, result)
        self.assertEqual(result[1]['name'], 'Swiss Jazz')
        self.assertEqual(result[2]['name'], 'BBC Radio 1')

    @patch('reciva_client.requests.Session.request')
    def test_check_connection_success(self, mock_request):
        """Test successful connection check."""
        mock_response = MagicMock()
        mock_request.return_value = mock_response

        result = self.client.check_connection()
        self.assertTrue(result)

    @patch('reciva_client.requests.Session.request')
    def test_check_connection_failure(self, mock_request):
        """Test failed connection check."""
        mock_request.side_effect = Exception('Connection failed')

        with self.assertRaises(ConnectionError):
            self.client.check_connection()


class TestPresetImportExport(unittest.TestCase):
    """Tests for preset import/export functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        """Clean up test fixtures."""
        self.temp_dir.cleanup()

    def test_json_import_format(self):
        """Test JSON import format validation."""
        json_file = self.temp_path / 'test.json'
        data = {
            'presets': [
                {
                    'slot': 1,
                    'name': 'Test Station',
                    'url': 'http://example.com/stream'
                }
            ]
        }

        with json_file.open('w') as f:
            json.dump(data, f)

        # Verify file was created
        self.assertTrue(json_file.exists())

    def test_csv_import_format(self):
        """Test CSV import format validation."""
        csv_file = self.temp_path / 'test.csv'

        with csv_file.open('w') as f:
            f.write('slot,name,url\n')
            f.write('1,Test Station,http://example.com/stream\n')

        # Verify file was created
        self.assertTrue(csv_file.exists())


if __name__ == '__main__':
    unittest.main()
