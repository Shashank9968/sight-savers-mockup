=== Sight Savers Optics ===

The Sight Savers Optics information website (eye tests, specialist clinic, eyewear,
contact lenses, stores) in English and Arabic, packaged as a WordPress theme.
Version 1.0.0. Needs WordPress 6.0 or newer and PHP 7.4 or newer.
Tested on WordPress 7.1.5 with PHP 8.3.


== Install ==

1. In WordPress go to Appearance > Themes > Add New > Upload Theme.
2. Choose sight-savers-wp-theme.zip and click Install Now, then Activate.
   If WordPress says the file is too large, ask your host to raise the upload limit,
   or upload the unzipped folder "sight-savers-optics" into wp-content/themes/
   with the host's File Manager or FTP, then activate it under Appearance > Themes.
3. Activating sets the site up automatically. A green message lists what was done:
   - 18 English pages: Home (the front page), /about/, /book/, /eye-tests/, /eyewear/, ...
   - 18 Arabic pages under /ar/: /ar/ (Arabic home), /ar/about/, /ar/book/, ...
   - Settings > Reading is set to show the page "Home" as the front page.
   - If Settings > Permalinks was "Plain", it is changed to "Post name".
   Pages whose address already exists are left alone and listed in the message.
   Activating again later does not create duplicates.
4. Open the site and check the home page, the EN / AR switch and the booking page.


== Things to check in Settings ==

- Settings > Reading > "Search engine visibility".
  The preview site was hidden from search engines on purpose (noindex).
  This theme does not hide anything; WordPress controls it with this tick box.
  Tick it while testing, untick it when the site should appear on Google.
- Settings > Reading > "Your homepage displays": A static page, Homepage = Home.
  To use another front page, pick it here. Pick "Home" again to go back.
- Settings > Permalinks must stay on "Post name". With "Plain" the page addresses change.


== How the site works ==

- Each page uses a page template named "Sight Savers – ... (EN)" or "(AR)".
  The text, photos and layout come from the theme, not from the WordPress editor:
  typing into these pages in the editor does not change what visitors see.
  Changing the site text means changing the site files and rebuilding the theme.
- Navigation is the site's own header. WordPress menus and widgets are not used.
- Old addresses such as book.html or ar/book.html are sent to the matching page.
- Fonts (Source Serif 4, Inter Tight, IBM Plex Sans Arabic) are inside the theme.
  The pages load nothing from other websites.


== What works and what does not ==

- WhatsApp buttons show a ready message and open WhatsApp to +971 56 710 3775.
- Phone links (tel:) and the email link open the phone or mail app.
- Search is done in the visitor's browser from a fixed list inside the theme
  (assets/search-index.json). It only finds what is in that list.
- Booking page: choosing a service, store and time works, and the "Open WhatsApp"
  button on that page puts the chosen details into a WhatsApp message. The booking form itself does not send
  anything anywhere: there is no email, database or booking system behind it.
  In this version, pressing "Request this appointment" shows nothing (a script error
  that is also in the preview site). Connect a booking tool, or rely on WhatsApp,
  before taking bookings through the form.
- Store "Directions" buttons show a "Coming soon" note instead of opening a map.
- The "page" address (/page/?p=insurance, privacy, terms, ...) shows a short
  "Coming soon" information page.


== Please confirm before going live ==

- Some brand campaign photos (eyewear page and others) came from the brands' own
  websites. Confirm you are allowed to use them on the live site.
- When you are logged in, the WordPress admin bar shows at the top; the site header
  moves down to sit below it. Visitors do not see the bar. WordPress itself loads
  your profile picture from gravatar.com in that bar (Settings > Discussion > Avatars
  turns it off).


== Image sources ==

- Scleral hero stills (assets/story/s1-with.jpg, s1-without.jpg, s2-with.jpg,
  s2-without.jpg, s3-with.jpg, s3-without.jpg): owner-supplied originals
  (confirmed by Shashank, Dec 1 2026).


== Licence ==

Proprietary – all rights reserved. Sight Savers Optics.
