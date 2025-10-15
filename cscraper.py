import json
import os
from typing import List, Dict

import requests


class ConfluenceScraper:
    def __init__(self, base_url: str, api_token: str, email: str):
        """
        Initialize the Confluence scraper.

        Args:
            base_url: Your Confluence base URL (e.g., 'https://orcore.atlassian.net')
            api_token: Your Atlassian API token
            email: Your Atlassian account email
        """
        self.base_url = base_url.rstrip('/')
        self.api_url = f"{self.base_url}/wiki/api/v2"
        self.auth = (email, api_token)
        self.pages_data = []

    def get_space_pages(self, space_key: str) -> List[Dict]:
        """
        Get all pages in a Confluence space.

        Args:
            space_key: The space key (e.g., 'OH')

        Returns:
            List of page objects with content
        """
        all_pages = []
        cursor = None

        while True:
            url = f"{self.api_url}/spaces/{space_key}/pages"
            params = {
                'limit': 250,
                'body-format': 'storage'
            }

            if cursor:
                params['cursor'] = cursor

            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()

            data = response.json()
            pages = data.get('results', [])

            if not pages:
                break

            all_pages.extend(pages)

            # Check if there are more pages
            links = data.get('_links', {})
            if 'next' not in links:
                break

            # Extract cursor from next link
            cursor = links.get('next', '').split('cursor=')[-1] if 'cursor=' in links.get('next', '') else None
            if not cursor:
                break

        return all_pages

    def get_page_content(self, page_id: str) -> Dict:
        """
        Get detailed content for a specific page.

        Args:
            page_id: The page ID

        Returns:
            Page object with full content
        """
        url = f"{self.api_url}/pages/{page_id}"
        params = {
            'body-format': 'storage'
        }

        response = requests.get(url, auth=self.auth, params=params)
        response.raise_for_status()

        return response.json()

    def get_child_pages(self, page_id: str) -> List[Dict]:
        """
        Get all child pages of a given page.

        Args:
            page_id: The parent page ID

        Returns:
            List of child page objects
        """
        all_children = []
        cursor = None

        while True:
            url = f"{self.api_url}/pages/{page_id}/children"
            params = {
                'limit': 250
            }

            if cursor:
                params['cursor'] = cursor

            response = requests.get(url, auth=self.auth, params=params)
            response.raise_for_status()

            data = response.json()
            children = data.get('results', [])

            if not children:
                break

            all_children.extend(children)

            # Check if there are more pages
            links = data.get('_links', {})
            if 'next' not in links:
                break

            # Extract cursor from next link
            cursor = links.get('next', '').split('cursor=')[-1] if 'cursor=' in links.get('next', '') else None
            if not cursor:
                break

        return all_children

    def scrape_all_pages(self, space_key: str, root_page_id: str = None):
        """
        Recursively scrape all pages starting from a root page or entire space.

        Args:
            space_key: The space key (e.g., 'OH')
            root_page_id: Optional root page ID to start from (e.g., '3319529690')
        """
        visited = set()

        def scrape_recursive(page_id: str):
            if page_id in visited:
                return

            visited.add(page_id)

            try:
                # Get full page content
                page_data = self.get_page_content(page_id)

                # Store the complete page data from API
                # Add a convenience URL field
                if '_links' in page_data and 'webui' in page_data['_links']:
                    page_data['url'] = f"{self.base_url}/wiki{page_data['_links']['webui']}"

                self.pages_data.append(page_data)
                print(f"Scraped: {page_data['title']} (ID: {page_id})")

                # Get and scrape child pages
                children = self.get_child_pages(page_id)
                for child in children:
                    scrape_recursive(child['id'])

            except requests.exceptions.RequestException as e:
                print(f"Error scraping page {page_id}: {e}")

        if root_page_id:
            # Start from specific root page
            scrape_recursive(root_page_id)
        else:
            # Get all pages in the space
            pages = self.get_space_pages(space_key)
            for page in pages:
                scrape_recursive(page['id'])

    def save_to_file(self, filename: str):
        """
        Save scraped pages to a JSON file.

        Args:
            filename: Output filename
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.pages_data, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(self.pages_data)} pages to {filename}")


# Example usage
if __name__ == "__main__":
    # Configuration from environment variables
    BASE_URL = os.environ.get('BASE_URL')
    API_TOKEN = os.environ.get('API_TOKEN')
    EMAIL = os.environ.get('EMAIL')
    SPACE_KEY = os.environ.get('SPACE_KEY')
    ROOT_PAGE_ID = os.environ.get('ROOT_PAGE_ID')
    PAGES_FILE = os.environ.get('PAGES_FILE', 'confluence_pages.json')

    if not BASE_URL:
        raise ValueError("BASE_URL environment variable not set")
    if not API_TOKEN:
        raise ValueError("API_TOKEN environment variable not set")
    if not EMAIL:
        raise ValueError("EMAIL environment variable not set")
    if not SPACE_KEY:
        raise ValueError("SPACE_KEY environment variable not set")
    if not ROOT_PAGE_ID:
        raise ValueError("ROOT_PAGE_ID environment variable not set")

    # Initialize scraper
    scraper = ConfluenceScraper(BASE_URL, API_TOKEN, EMAIL)

    # Scrape all pages starting from the root page
    print(f"Starting scrape of space '{SPACE_KEY}'...")
    scraper.scrape_all_pages(SPACE_KEY, ROOT_PAGE_ID)

    print(f"\nTotal pages scraped: {len(scraper.pages_data)}")

    # Save to file
    scraper.save_to_file(PAGES_FILE)
