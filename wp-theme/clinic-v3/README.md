# Sight Savers Optics WordPress theme, v3 (built from clinic/)

v3 is the current site (`clinic/`, English and Arabic, 42 pages including the store pages, tools and privacy) as a
WordPress theme. It keeps the v2.1.3 scaffold and booking system (bookings saved under wp-admin → Bookings, team email
with Confirm / Suggest another time buttons, customer email).

From v3.1.0 it also has the **Sight Savers Content** editor in wp-admin: every text, photo and photo description on every
page can be changed in English and Arabic, plus the phone numbers, WhatsApp, email, map links and booking inbox.

Build (from a checkout with clinic/):

```
python -X utf8 build_wp.py <path to clinic> sight-savers-optics --version 3.2.3
python -X utf8 editable.py sight-savers-optics --pages pages.json --old v213-content-defaults.php
python -X utf8 prune.py sight-savers-optics        # drop images no page uses
python -X utf8 render.py                           # optional: preview/ as WordPress would serve it
```

Then zip `sight-savers-optics/` (forward-slash paths) and upload it in WordPress (Appearance → Themes → Add New → Upload,
"Replace current with uploaded"). On the next wp-admin visit the theme creates any pages that are new in this version.

## Browser caching (3.2.2)

`assets.htaccess` is copied into the theme as `assets/.htaccess`. Apache reads it for the theme's
assets folder only: pictures, icons and fonts are kept by visitors' browsers for 30 days. CSS, JS
and the pages themselves are not affected. If a picture is replaced under the same file name,
returning visitors can see the old one for up to 30 days, so give replaced pictures a new name.

## Security (3.2.0)

- `inc/harden.php`: security headers, no version numbers in the page source, login names hidden from visitors (REST user
  list, `/?author=1`, sitemap, embeds), XML-RPC logins and pingbacks off.
- Bookings go only to `inc/booking.php`; `build_wp.py` removes the static site's FormSubmit fallback from the theme.
- The booking form has no nonce on purpose: Bluehost caches pages, and a cached nonce expires and blocks real bookings.
  It refuses requests from other websites and limits requests per IP address and per email address instead.
- Site pages do not load WooCommerce, Contact Form 7 or Smart Coupons files (`sso_drop_plugin_assets()`).
- PHP has not been run on the build machine: test a new version on Bluehost staging first.

## The content editor

- `editable.py` turns each run of page text into `<?php sso_t( 'group', N, 'en' ); ?>` and each theme photo into an
  `sso_img()` choice with `sso_alt()` for its description. English and Arabic slots of a page are paired by position, so
  one admin row holds both languages. Header, menus and footer are the same on every page and form one group (`site`).
- The original bytes of every slot are in `inc/content/<group>.php`; with nothing saved the pages print exactly what
  v3.0.0 printed (`render.py` output is byte-identical).
- Phone numbers, WhatsApp, email and map links are swapped on the whole page output (`inc/content.php`,
  `sso_contact_filter`), and `assets/app.js` reads the WhatsApp number from `SSO_WP.wa`.
- Edits are stored in the option `sso_content_v3`. On first use, edits saved by the v2.1.3 editor (option `sso_content`)
  are carried over where the original text is still on the site (`inc/content-migrate.php`, made from
  `v213-content-defaults.php`). The old option is left untouched.
- Each saved edit carries a fingerprint of the original it replaced. If a rebuild puts different text in that slot, the
  edit is ignored (the new original shows) instead of landing on the wrong field.
- The site search index (`assets/search-index.json`) is built from clinic/ and does not see edits.

Hand-written: `sight-savers-optics/{functions.php, header*.php, footer*.php, 404.php, index.php, front-page.php, style.css,
inc/booking.php, inc/setup.php, inc/content.php, inc/harden.php}` and `wp-shim.js`. Everything else in the theme is generated; don't
edit it by hand.
