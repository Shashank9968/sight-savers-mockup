# Launch kit: moving sightsaversoptics.ae to the new site

The site in `clinic/` is the new sightsaversoptics.ae. Its canonical and schema addresses still
point at the GitHub preview (`https://shashank9968.github.io/sight-savers-mockup/clinic/`).
Switch them only on launch day, with the steps below.

## Files

| File | What it does |
|---|---|
| `set_domain.py` | Replaces every preview address with `https://sightsaversoptics.ae/`. Stops if any is left. |
| `launch_kit.py` | Writes `sitemap.xml`, `robots.txt`, `llms.txt`, `.htaccess` and `redirects.csv` into the web root. |
| `old-site-urls.txt` | The 634 addresses in the old WordPress sitemap (December 2026). |

## On launch day

1. Copy `clinic/` to a new folder. That folder is the web root.
2. Run `python set_domain.py <web-root>`.
3. Run `python launch_kit.py <web-root> old-site-urls.txt`. Add `--github-pages` if the site will be
   served by GitHub Pages.
4. Upload the web root, or point the domain at it (see below).
5. In Google Search Console, add `https://sightsaversoptics.ae/sitemap.xml`. Then use URL Inspection on
   the home page, the three store pages, the eye tests page and the low vision page.
6. Update each store's Google Business Profile website link to its store page
   (`/stores/karama.html`, `/stores/burjuman.html`, `/stores/dip.html`).

## Redirects from the old site

- Old pages go to the matching new page. For example, `/low-vision-aids/` goes to `/low-vision.html`,
  `/rta-eye-test/` to `/eye-tests.html`, and `/privacy-policy/` to `/privacy.html`.
- Old contact lens products go to `/contact-lenses.html`, and old frame and sunglass products go to
  `/eyewear.html`.
- Leftover theme demo posts (cameras, laptops, the sample page) return 410 Gone.
- The full list is in `redirects.csv` after step 3.

## Where to host

- **Bluehost (Apache).** The `.htaccess` file carries every redirect as a real 301, plus https and
  non-www. This is the best option for keeping old Google rankings.
- **GitHub Pages.** It cannot read `.htaccess`, so `--github-pages` writes small forwarding pages for
  the main old addresses. Old product URLs will show a 404 page there.
  - Serve the web root from the root of a repository (or a `docs/` folder), not from `clinic/`.
    Otherwise the site appears at `/clinic/`.
  - Add a `CNAME` file containing `sightsaversoptics.ae`.

When you change DNS, change only the A/AAAA and CNAME records. Never change the MX records, or
email stops working. The WordPress site stays on Bluehost until you delete it.

## Before launch

- `privacy.html` and `ar/privacy.html` are drafts with `noindex`. When the wording is approved, remove
  the "Draft for review" label and the `<meta name="robots" content="noindex,follow">` line.
- Confirm the store landmarks with each store: 11th Street (Al Karama), Shop 1012 (BurJuman), and
  European Business Centre, DIP 1 (Dubai Investment Park).
