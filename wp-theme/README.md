# Sight Savers Optics · WordPress theme

The installable theme is in `sight-savers-optics/`. To install it, zip that folder and upload it in WordPress under Appearance → Themes → Add New → Upload. Activating the theme creates the pages and sets the home page.

## Versions

| Version | Built from | Notes |
|---|---|---|
| 2.0.0 | `quiz/` (online store) | Shop, lens ordering with power per eye, cart, lens advisor, frames lookbook and the specialist pages. Arabic has the home page only, because `quiz/` has only `ar.html`. |
| 1.3.0 | `info/` (info-only site) | The baseline from before 2.0.0, kept in git history (first commit on this branch). |

## Rebuilding after a change to the static site

```
python wp-theme/build_theme.py quiz --version 2.0.1
```

The script keeps the PHP scaffold (`functions.php`, `header*.php`, `footer*.php`, `inc/setup.php`) as it is. It regenerates `parts/`, `templates/`, `inc/pages.php` and `assets/` from the source folder. For other versions, pass `info` or `oct17` instead of `quiz`.

Do not edit the generated files by hand: change the static site, then rebuild.

What the build adapts for WordPress:
- **Links:** `book.html?s=eye` becomes `/book/?s=eye`, and `ar.html` becomes `/ar/`. Links to pages that have no Arabic version go to the English page.
- **Asset paths:** in the HTML, they point to the theme folder. In scripts, they are prefixed at runtime with `window.SSO_A`, which `assets/wp-shim.js` sets. Without this, `/lens/` would try to load `/lens/assets/…`.
- **`?p=` and `?s=`:** WordPress normally reads these as a post id and a search. On site pages it ignores them (`functions.php`), so `lens/?p=11441` and `search/?q=…` work.

Every change is its own commit on this branch (`wp-theme`). The mockups on `main` and GitHub Pages are not affected.
