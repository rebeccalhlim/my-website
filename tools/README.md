# Page generators

The pages are static HTML. These scripts rebuild them from content copied from the original site.

- `source/ctf-site-content.json`: content of the original chingtienfoundation.com pages (December 2026 snapshot)
- `convert.py`: builds About, Our history, Programs, Impact, Founder, Team, Contact, the alumni pages, the News list, and every news article
- `programs.py`: builds /masters/ and /undergraduate/
- `articles.py`: builds the two hand-designed articles (medal and new scholars)

Each script copies the menu and footer from `index.html`, so after you change the menu, run all three from the repository's parent folder:

    python3 my-website/tools/articles.py my-website
    python3 my-website/tools/programs.py my-website
    python3 my-website/tools/convert.py my-website/tools/source/ctf-site-content.json my-website

Vercel ignores this folder.
