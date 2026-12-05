# Pages 4–5 — revision 03 draft visual handover

This is the owner's visual-feedback checkpoint. The owner accepted the revision 02 visual direction for page 4 and requested a closer return to the recovered original on page 5. The v01 and v02 candidates are historical and remain byte-exact.

- Draft candidate ID `b18cf6d72eb4198cfd2bc28e3260e8d84cdc7454272a6f2014efa96b6bfe1c95`
- PDF SHA-256 `6949386b5971db334ff638efc36dcb8c068570f66428c59b7355cdb15fd990b7`
- [Portable draft candidate PDF](creative-draft/candidate.pdf), [manifest](creative-draft/manifest.json) and [technical preflight](creative-draft/preflight.txt)
- [Clean comparison](../../../../build/pilot-v03/comparisons/original-vs-regenerated-clean.pdf), [technical comparison](../../../../build/pilot-v03/comparisons/original-vs-regenerated-technical.pdf) and [producer assessment](comparison-assessment.json)
- [Native right-page generation](page-5-edit-native.png), [source provenance](art-provenance.json), [editable copy](content.json) and [editable layout](layout.json)

## Creative changes and selective hybrid production

The revised panorama keeps the exact v02 page 4 raster, including the character, equipment, panels and display title. The local typesetter unbreaks “Communications” at 14 pt using tighter tracking on that label alone. The common gold stars have the same adjusted dimensions on both pages. Their placement differs vertically to keep the page 4 folio away from the crew and cargo tag and the page 5 folio clear of the launch ornament.

The right page restores the three illustrated imaginary countdown rows, uses a more prominent rocket, and brings back the dimensional lift-off burst with a compact caption panel. The “First stop: Earth orbit!” line is live and occupies the inset. The art retains a visible golden tower detail behind the shuttle. A 50-pixel blend starts on the right of the fold and ends inside the safe exclusion zone. Only background is blended, with the entire left half unchanged.

| Layer | Contents | Change path |
|---|---|---|
| Embedded illustrated art | The astronaut, equipment pictures, title plaque, speech bubble display type, countdown heading and three decorative row inscriptions, rocket, cargo and Lift off! title | Fixed lettering calls for a local patch or localized art edit when a reliable patch is unavailable. Re-read all fixed wording visually after editing. |
| Live text | Page 4 equipment and response labels, page 5 Earth-orbit caption and both page numerals | Edit the source and rerender locally. Changes to live copy and its position do not require new artwork. |
| Separate graphics | Rounded checkbox assets, golden-star badge art and vector response lines | Adjust their placement and size or replace the individual source component. |
| Reusable reference assets | Recovered originals, verified v02 page 4 pixels, existing gold-star badge and rounded checkbox | Retain native bytes and record reuse. |

## File sizes and quality

| File | Bytes |
|---|---:|
| Clean comparison PDF | 2,249,219 |
| Technical comparison PDF | 2,250,223 |
| Draft candidate PDF | 807,925 |
| Preserved v02 native panorama source | 2,501,430 |
| New native page 5 generation in panorama context | 2,448,241 |
| Composite working panorama | 2,521,835 |

Both source panoramas are 1448 × 1086 pixels. After the aspect crop, the working panorama is 1438 × 1086 (about 117 native PPI); the candidate embeds 719 × 1086 pixels per page, with no background upscaling. Draft exports use the 120 PPI review target with JPEG quality 85. The PDF has exact 441 × 666 pt page boxes. The two comparisons each have three matched views and an assessment, with vector technical guides on the marked PDF. Files are for visual review. Print resolution and independent review remain open.

Rebuild the working panorama from the versioned sources with [prepare-layout.py](prepare-layout.py) and render with the [existing engine](../../../../../../tools/README.md#production-quality) using `--quality draft` after creating unused output locations. Preserve the exact comparison input identity in the assessment file. Version 03 supersedes version 02 only for this creative-review checkpoint. Independent review, exact candidate approval and release checks are pending.

## Portable creative review

The [archived creative draft](creative-draft/candidate.pdf) is a byte-exact copy of the PDF identified above. The archive retains its manifest and preflight evidence. It is an unapproved historical snapshot. Open it for the next unit session or replay the comparison PDFs from the archive without generating any art:

```sh
book=books/my_imaginary_space_travel_journal
unit="$book/spreads/P04_P05"
python3 -B -m tools.book_engine.visual_review "$unit/versions/v03/creative-draft" \
  "$unit/versions/v03/comparison-assessment.json" --originals "$unit/references/visual-review.json" \
  --output tmp/p04-p05-v03-creative-review
```

Run from the verified repository root. Create `tmp/` if needed and choose a new output directory. The current toolchain must reproduce the archived PDF-preview hashes. If it differs, the preserved PDF is still readable. Use a compatible renderer to replay its exact review evidence.

For authorized future production, create `build/pilot-v03/` beneath the book if missing and run `python3 -B "$unit/versions/v03/prepare-layout.py" --raster-only` to restore or verify the archived working panorama. This verifies the result against the recorded source digest and keeps the versioned layout, copy and provenance intact. The archived bundle is not a complete independent handoff or a publishable candidate.
