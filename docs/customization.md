# Tokyo Night

Run `python3 generate.py` from the repository root. No packages, downloads or font installation are needed. Commit the changed sources and generated SVGs together. A second run should leave `git diff -- assets` unchanged.

- `src/profile.json` controls the identity, palette and transcript. Times are seconds. The three commands share fixed output layouts: system summary, six directories and two lines of philosophy. If a label gets longer, check the right edge. Update the README introduction, alt text and footer separately.
- `src/terminal.svg` contains the window and summary. `terminal()` builds the prompts, cursor and character reveals from the same clock. The last output lands at 16 seconds; the completed session holds for 12 seconds and fades over the final second of the 29-second loop.
- `src/card.svg` owns the frame, type, rarity mark and foil. `src/river.svg` and `river()` supply the TN-001 illustration and seeded detail. For a new subject, reuse the frame, supply new scene art and patterns, and change the serial, labels and accent. Keep element IDs distinct from the terminal’s. The foil starts half a second after the last output.

Open `assets/hero.svg` and `assets/mobile.svg` in a browser. The standalone components are `terminal.svg` and `trading-card.svg`. Composing them at build time avoids external SVG references, table borders, wrapping and timing drift. The transparent gap shows GitHub’s own background. The README switches to the stacked image below 940 CSS pixels to allow for GitHub’s sidebar. It selects animation-free `-static.svg` files first for reduced motion. The animated versions also default to the completed scene without CSS animation.

The picture sources point at `main` so they work from the profile URL. For a fork or branch preview, change the raw URLs or use local files. To check sanitization without publishing, run `gh api markdown -f mode=gfm -f context=totoluto/totoluto -F text=@README.md`. Check the actual profile after pushing: the API alone cannot verify image delivery. Try a narrow phone, tablet and desktop, both themes and reduced motion.

The latest-release link resolves on GitHub. The collapsed statistics use the existing self-hosted endpoints. Neither needs a scheduled commit, a write token or another service.
