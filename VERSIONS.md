# Versioned copies

| Version | Date | Requested by | Change | URL |
|---|---|---|---|---|
| team-v1 | Oct 16 2026 | Shashank | Homepage hero replaced by the image-quiz hero (big image, frosted search + 4 chips, rail, trust ribbon). Rest of the site is identical to main. | /team-v1/ |
| quiz | Oct 17 2026 | Shashank via Baymax | Full site copy. Home: image-quiz hero (face fix) + rail, then Baymax gap-fill sections (lens finder + reorder reminder, how it works, frame-shape guide, why-us strip, store cards) and the specialist-v2 home section; duplicate main-home sections dropped. specialty.html = specialist-v2 landing. "About us" added to desktop nav and mobile menu. Built by `src/p2/team.py` (`quiz()`). | /quiz/ |
| focus | Dec 3 2026 | Shashank | New design direction built on a copy of quiz/ (all shop features kept). One typeface (Instrument Sans) with IBM Plex Mono for labels, square 4px corners, hairlines instead of shadows, white and mist only, burgundy only for Book. New home page: an interactive hero lens that sharpens a blurred photo, lens cards that show how long a box lasts and the cost per day, a specialist-clinic index (what you notice → what we do), clear test prices, real storefront photos. Inner pages: photo heroes become split heroes with no text on photos; serif headings removed. Arabic home keeps its old layout for now. Styles in `focus/assets/focus.css`, home behaviour in `focus/assets/focus.js`. | /focus/ |

Built by `src/p2/team.py` (run from `src/p2/build.py`); the main site at the root is unchanged.
