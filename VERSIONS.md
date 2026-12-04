# Versioned copies

| Version | Date | Requested by | Change | URL |
|---|---|---|---|---|
| team-v1 | Oct 16 2026 | Shashank | Homepage hero replaced by the image-quiz hero (big image, frosted search + 4 chips, rail, trust ribbon). Rest of the site is identical to main. | /team-v1/ |
| quiz | Oct 17 2026 | Shashank via Baymax | Full site copy. Home: image-quiz hero (face fix) + rail, then Baymax gap-fill sections (lens finder + reorder reminder, how it works, frame-shape guide, why-us strip, store cards) and the specialist-v2 home section; duplicate main-home sections dropped. specialty.html = specialist-v2 landing. "About us" added to desktop nav and mobile menu. Built by `src/p2/team.py` (`quiz()`). | /quiz/ |
| clinic | Dec 3 2026 | Shashank | Information site in the oct17 design, with no online store (no cart, account, checkout or product buying). Content from theme zip v1.3.0-1, EN + AR. Home follows oct17's home (dark hero, frosted search + 4 chips, rail) with shop sections removed. Every inner page uses the scleral-lenses layout: split hero (text left, photo right) and full-width numbered sections instead of the side menu. Stock store photos replaced with the real storefront or a "Store photo coming soon" panel. Built by `src/clinic/build.py`. | /clinic/ |

Built by `src/p2/team.py` (run from `src/p2/build.py`); the main site at the root is unchanged.
