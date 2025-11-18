"""Web fetcher for retrieving bug bounty program pages."""
import logging
import time
from typing import Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
from config import settings

logger = logging.getLogger(__name__)


class WebFetcher:
    """Handles web requests and HTML content retrieval."""

    def __init__(self):
        """Initialize the web fetcher."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': settings.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        self.timeout = settings.request_timeout
        self.max_retries = settings.max_retries

    def fetch_url(
        self,
        url: str,
        retry_count: int = 0,
        additional_headers: Optional[Dict[str, str]] = None
    ) -> Optional[str]:
        """
        Fetch HTML content from a URL.

        Args:
            url: The URL to fetch
            retry_count: Current retry attempt
            additional_headers: Optional additional headers to include

        Returns:
            HTML content as string, or None if fetch failed
        """
        try:
            logger.info(f"Fetching URL: {url}")

            headers = {}
            if additional_headers:
                headers.update(additional_headers)

            response = self.session.get(
                url,
                timeout=self.timeout,
                headers=headers,
                allow_redirects=True
            )

            response.raise_for_status()

            logger.info(f"Successfully fetched {url} (Status: {response.status_code})")
            return response.text

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")

            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds... (Attempt {retry_count + 1}/{self.max_retries})")
                time.sleep(wait_time)
                return self.fetch_url(url, retry_count + 1, additional_headers)

            logger.error(f"Failed to fetch {url} after {self.max_retries} retries")
            return None

    def fetch_json(
        self,
        url: str,
        retry_count: int = 0,
        additional_headers: Optional[Dict[str, str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch JSON content from a URL.

        Args:
            url: The URL to fetch
            retry_count: Current retry attempt
            additional_headers: Optional additional headers

        Returns:
            Parsed JSON as dictionary, or None if fetch failed
        """
        try:
            logger.info(f"Fetching JSON from URL: {url}")

            headers = {'Accept': 'application/json'}
            if additional_headers:
                headers.update(additional_headers)

            response = self.session.get(
                url,
                timeout=self.timeout,
                headers=headers,
                allow_redirects=True
            )

            response.raise_for_status()

            logger.info(f"Successfully fetched JSON from {url}")
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching JSON from {url}: {e}")

            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.info(f"Retrying in {wait_time} seconds... (Attempt {retry_count + 1}/{self.max_retries})")
                time.sleep(wait_time)
                return self.fetch_json(url, retry_count + 1, additional_headers)

            logger.error(f"Failed to fetch JSON from {url} after {self.max_retries} retries")
            return None

    def clean_html(self, html_content: str) -> str:
        """
        Clean and extract text from HTML for better AI processing.

        Args:
            html_content: Raw HTML content

        Returns:
            Cleaned HTML or text content
        """
        try:
            soup = BeautifulSoup(html_content, 'lxml')

            # Remove script and style elements
            for element in soup(['script', 'style', 'meta', 'link', 'noscript']):
                element.decompose()

            # Get text or prettified HTML
            # For AI processing, we keep some HTML structure for context
            cleaned = soup.prettify()

            logger.debug(f"Cleaned HTML: {len(html_content)} -> {len(cleaned)} characters")
            return cleaned

        except Exception as e:
            logger.warning(f"Error cleaning HTML: {e}, returning original")
            return html_content

    def extract_text(self, html_content: str) -> str:
        """
        Extract plain text from HTML.

        Args:
            html_content: Raw HTML content

        Returns:
            Plain text content
        """
        try:
            soup = BeautifulSoup(html_content, 'lxml')

            # Remove unwanted elements
            for element in soup(['script', 'style', 'meta', 'link', 'noscript']):
                element.decompose()

            text = soup.get_text(separator='\n', strip=True)
            return text

        except Exception as e:
            logger.warning(f"Error extracting text: {e}")
            return html_content
