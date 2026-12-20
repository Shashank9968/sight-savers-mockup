# Sight Savers Optics WordPress theme, v3 (built from clinic/)

v3.0.0 is the current site (`clinic/` on `main`, English and Arabic, 42 pages including the store pages, tools and privacy)
as a WordPress theme. It keeps the v2.1.3 scaffold and booking system (bookings saved under wp-admin → Bookings, team email
with Confirm / Suggest another time buttons, customer email), without the v2.x "Sight Savers Content" editor.

Build (from a checkout of `main` for clinic/):

```
python -X utf8 build_wp.py <path to clinic> sight-savers-optics --version 3.0.0
python -X utf8 prune.py sight-savers-optics        # drop images no page uses
python -X utf8 render.py                           # optional: preview/ as WordPress would serve it
```

Then zip `sight-savers-optics/` (forward-slash paths) and upload it in WordPress (Appearance → Themes → Add New → Upload,
"Replace current with uploaded"). On the next wp-admin visit the theme creates any pages that are new in this version.

Hand-written: `sight-savers-optics/{functions.php, header*.php, footer*.php, 404.php, index.php, front-page.php, style.css,
inc/booking.php, inc/setup.php}` and `wp-shim.js`. Everything else in the theme is generated; don't edit it by hand.
