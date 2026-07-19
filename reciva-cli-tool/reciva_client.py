"""
Reciva Radio HTTP Client

Communicates with Sharpfin-patched Reciva radios via HTTP.
"""

import logging
import requests
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin
from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


class RecivaClientError(Exception):
    """Base exception for Reciva client errors."""
    pass


class ConnectionError(RecivaClientError):
    """Connection-related errors."""
    pass


class ValidationError(RecivaClientError):
    """Validation-related errors."""
    pass


class RecivaClient:
    """HTTP client for communicating with Reciva radios running Sharpfin."""

    def __init__(
        self,
        host: str,
        port: int = 80,
        username: str = 'admin',
        password: str = 'admin',
        timeout: int = 30
    ):
        """
        Initialize the Reciva client.

        Args:
            host: Radio IP address or hostname
            port: HTTP port (default: 80)
            username: Admin username (default: admin)
            password: Admin password (default: admin)
            timeout: Connection timeout in seconds
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.timeout = timeout
        self.base_url = f'http://{host}:{port}'
        self.session = requests.Session()
        self.session.auth = (username, password)
        self.session.timeout = timeout

    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """
        Make an HTTP request to the radio.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (relative to base URL)
            **kwargs: Additional arguments to pass to requests

        Returns:
            Response object

        Raises:
            ConnectionError: If the request fails
        """
        url = urljoin(self.base_url, endpoint)
        logger.debug(f'{method} {url}')

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f'Failed to connect to radio at {self.host}: {e}')

    def get_presets(self) -> Dict[int, Dict[str, str]]:
        """
        Get all presets from the radio.

        Returns:
            Dictionary mapping slot numbers to preset data (name, url)
        """
        try:
            response = self._request('GET', '/admin/?action=manage_presets')
            presets = self._parse_presets_html(response.text)
            logger.info(f'Retrieved {len(presets)} presets from radio')
            return presets
        except Exception as e:
            raise RecivaClientError(f'Failed to get presets: {e}')

    def add_preset(self, slot: int, name: str, url: str) -> bool:
        """
        Add a new preset to the radio.

        Args:
            slot: Preset slot number (1-40)
            name: Preset name
            url: Stream URL

        Returns:
            True if successful
        """
        self._validate_preset(slot, name, url)

        try:
            data = {
                'action': 'store',
                'index': str(slot),
                'name': name,
                'url': url
            }
            self._request('POST', '/admin/', data=data)
            logger.info(f'Added preset "{name}" to slot {slot}')
            return True
        except Exception as e:
            raise RecivaClientError(f'Failed to add preset: {e}')

    def update_preset(self, slot: int, name: Optional[str] = None, url: Optional[str] = None) -> bool:
        """
        Update an existing preset.

        Args:
            slot: Preset slot number
            name: New preset name (optional)
            url: New stream URL (optional)

        Returns:
            True if successful
        """
        if not name and not url:
            raise ValidationError('At least one of name or url must be provided')

        presets = self.get_presets()
        if slot not in presets:
            raise ValidationError(f'Preset slot {slot} does not exist')

        current = presets[slot]
        new_name = name if name else current.get('name', '')
        new_url = url if url else current.get('url', '')

        return self.add_preset(slot, new_name, new_url)

    def delete_preset(self, slot: int) -> bool:
        """
        Delete a preset from the radio.

        Args:
            slot: Preset slot number

        Returns:
            True if successful
        """
        try:
            data = {
                'action': 'delete',
                'index': str(slot)
            }
            self._request('POST', '/admin/', data=data)
            logger.info(f'Deleted preset from slot {slot}')
            return True
        except Exception as e:
            raise RecivaClientError(f'Failed to delete preset: {e}')

    def check_connection(self) -> bool:
        """
        Check if the radio is accessible.

        Returns:
            True if connection is successful
        """
        try:
            self._request('GET', '/')
            logger.info(f'Successfully connected to radio at {self.host}')
            return True
        except ConnectionError:
            raise

    @staticmethod
    def _validate_preset(slot: int, name: str, url: str) -> None:
        """
        Validate preset parameters.

        Args:
            slot: Preset slot number
            name: Preset name
            url: Stream URL

        Raises:
            ValidationError: If validation fails
        """
        if not 1 <= slot <= 40:
            raise ValidationError(f'Slot must be between 1 and 40, got {slot}')

        if not name or len(name) > 100:
            raise ValidationError('Name must be between 1 and 100 characters')

        if not url or len(url) > 500:
            raise ValidationError('URL must be between 1 and 500 characters')

        if not url.startswith(('http://', 'https://')):
            raise ValidationError('URL must start with http:// or https://')

    @staticmethod
    def _parse_presets_html(html: str) -> Dict[int, Dict[str, str]]:
        """
        Parse preset data from radio HTML page.

        Args:
            html: HTML content from radio admin page

        Returns:
            Dictionary of presets
        """
        presets = {}
        soup = BeautifulSoup(html, 'html.parser')

        # Look for preset entries in the HTML
        # This is a simplified parser - adjust based on actual Sharpfin HTML structure
        preset_rows = soup.find_all('tr', class_='preset')
        for row in preset_rows:
            try:
                cells = row.find_all('td')
                if len(cells) >= 3:
                    slot = int(cells[0].text.strip())
                    name = cells[1].text.strip()
                    url = cells[2].text.strip()
                    if name and url:
                        presets[slot] = {'name': name, 'url': url}
            except (ValueError, IndexError, AttributeError):
                continue

        return presets
