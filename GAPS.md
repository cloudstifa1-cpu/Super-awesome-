# Gaps

- Portraits load from minislop.studio, so each one needs internet the first time; the site lets phones keep them for 7 days. They are not bundled in the app. Everything else is offline.
- APKs built by GitHub are not signed with the app's key (it is kept out of this public repo), so they will not install over a copy Claude sent. Builds that must update an installed app need `raid-app-key.keystore` in the repo's top folder; Raven has the file. It is git-ignored.
- HellHades guide notes exist for only 5 of 1,060 champions. HellHades' robots.txt blocks AI crawlers, so do not collect its pages.
- No built-in AI assistant yet.

# Notes

- Champion page links, Back button and phone Back: `python3 tests/link_test.py`. Icon: full-bleed adaptive icon in `res/drawable-v26` (Android 8+).
- Tier List page uses the bundled minislop.studio ratings. The two HellHades buttons only open its public pages in the browser. Tests: `python3 tests/tier_test.py`.
- Filter tests: `python3 tests/filter_test.py`.
- "AoE: attacks all enemies" means the skill text has a sentence starting "Attacks all enemies". Skills that only sometimes hit everyone have their own option.
- Abilities page: the `ABILITIES` list in index.html holds each meaning, counter tips and counter filters. Champion counter lists are worked out from skill text. "Full game text" is the official wording already in the data. Sheep, Pain Link, Life Barrier, Obscure and Keen Sight came from Plarium pages; Siphon, Infest and HP Burn doing 5x to Stone Skin came from fan sites. A new effect in the data needs a new row, and `python3 tests/ability_test.py` fails until it has one.
