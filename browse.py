import json
import os
import webbrowser
import sys
import time


def open_pages_for_owner(owner_id: str,
                         pages_by_owner_file: str = 'pages_by_owner.json',
                         delay: float = 0.5):
    """
    Open all pages for a specific owner in Chrome browser tabs.

    Args:
        owner_id: The owner ID to filter pages
        pages_by_owner_file: Path to the pages_by_owner JSON file
        delay: Delay in seconds between opening tabs (default: 0.5)
    """
    # Load pages by owner
    if not os.path.exists(pages_by_owner_file):
        raise ValueError(f"File not found: {pages_by_owner_file}")

    with open(pages_by_owner_file, 'r', encoding='utf-8') as f:
        pages_by_owner = json.load(f)

    # Find the owner's pages
    if owner_id not in pages_by_owner:
        print(f"Owner ID '{owner_id}' not found in the file.")
        print(f"\nAvailable owner IDs:")
        for available_id in pages_by_owner.keys():
            page_count = pages_by_owner[available_id]['page_count']
            print(f"  - {available_id} ({page_count} pages)")
        return

    owner_data = pages_by_owner[owner_id]
    pages = owner_data['pages']
    page_count = owner_data['page_count']

    print(f"Opening {page_count} pages for owner: {owner_id}")
    print(f"Press Ctrl+C to cancel...\n")

    # Get Chrome browser
    chrome_path = None
    if sys.platform == 'darwin':  # macOS
        chrome_path = 'open -a /Applications/Google\\ Chrome.app %s'
    elif sys.platform == 'win32':  # Windows
        chrome_path = 'C:/Program Files/Google/Chrome/Application/chrome.exe %s'
    elif sys.platform.startswith('linux'):  # Linux
        chrome_path = '/usr/bin/google-chrome %s'

    if chrome_path:
        webbrowser.get(chrome_path)

    # Open each page
    try:
        for i, url in enumerate(pages, 1):
            print(f"Opening ({i}/{page_count}): {url}")
            webbrowser.open(url, new=2)  # new=2 opens in a new tab
            time.sleep(delay)
    except KeyboardInterrupt:
        print(f"\n\nCanceled. Opened {i-1} out of {page_count} pages.")
        return

    print(f"\nSuccessfully opened all {page_count} pages!")


if __name__ == "__main__":
    # Configuration
    PAGES_BY_OWNER_FILE = os.environ.get('PAGES_BY_OWNER_FILE', 'pages_by_owner.json')
    DELAY = float(os.environ.get('TAB_DELAY', '0.5'))

    # Get owner ID from command line argument
    if len(sys.argv) < 2:
        print("Usage: python open_pages_by_owner.py <owner_id>")
        print("\nExample:")
        print("  python open_pages_by_owner.py '557058:0c4f465b-23c6-4ee1-a82c-55532f603573'")
        sys.exit(1)

    open_pages_for_owner(sys.argv[1], PAGES_BY_OWNER_FILE, DELAY)
