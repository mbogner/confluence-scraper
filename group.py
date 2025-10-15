import json
import os
from collections import defaultdict


def group_pages_by_owner(pages_file: str = 'confluence_pages.json',
                         output_file: str = 'pages_by_owner.json'):
    """
    Group pages by owner ID and extract only the URLs.

    Args:
        pages_file: Path to the confluence pages JSON file
        output_file: Path to the output JSON file
    """
    # Load pages
    with open(pages_file, 'r', encoding='utf-8') as f:
        pages = json.load(f)

    # Group pages by owner
    pages_by_owner = defaultdict(list)
    pages_without_owner = []

    for page in pages:
        owner_id = page.get('ownerId')
        page_url = page.get('url')

        if not page_url:
            continue

        if owner_id:
            pages_by_owner[owner_id].append(page_url)
        else:
            pages_without_owner.append(page_url)

    # Build output
    output = {}

    for owner_id, urls in pages_by_owner.items():
        output[owner_id] = {
            'page_count': len(urls),
            'pages': urls
        }

    # Add pages without owner
    if pages_without_owner:
        output['No Owner'] = {
            'page_count': len(pages_without_owner),
            'pages': pages_without_owner
        }

    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    # Print summary
    print(f"Grouped pages by owner:")
    for owner_id, data in output.items():
        print(f"  {owner_id}: {data['page_count']} pages")
    print(f"\nSaved to {output_file}")


if __name__ == "__main__":
    # Configuration from environment variables
    PAGES_FILE = os.environ.get('PAGES_FILE', 'confluence_pages.json')
    OUTPUT_FILE = os.environ.get('OUTPUT_FILE', 'pages_by_owner.json')

    if not os.path.exists(PAGES_FILE):
        raise ValueError(f"Pages file not found: {PAGES_FILE}")

    group_pages_by_owner(PAGES_FILE, OUTPUT_FILE)
