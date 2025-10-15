# Confluence Scaper

I couldn't find a way to list all pages in a Confluence space by its owner. So I wrote a short script to scrape all
pages of a space and group them by ownerId.

You need the following environment variables:

```properties
BASE_URL=https://<company>.atlassian.net
API_TOKEN=<token from https://id.atlassian.com/manage-profile/security/api-tokens>
EMAIL=<your@mail.address>
SPACE_KEY=<SPACE_KEY>
ROOT_PAGE_ID=<root page id (numeric)>
```

With those in place you can run the scripts:

```shell
#!/usr/bin/env bash
./scraper.py # creates confluence_pages.json
./group.py # creates pages_by_owner.json based on confluence_pages.json
```

Mapping of ownerId to real names required more rights than I had at the time of creating this — so I skipped it. Just
open some within the group and you will see who is who.

You can also open all links of an owner in a browser:

```shell
#!/usr/bin/env bash
./browse.py "ownerId"
```

The `ownerId` is used as key within `pages_by_owner.json`.

-------

- git: https://github.com/mbogner/confluence-scraper