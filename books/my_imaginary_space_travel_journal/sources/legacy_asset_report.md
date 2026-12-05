# Legacy visual and PDF inspection

Checkpoint `87b3ca8` plus the original imports in the [inventory](asset_inventory.csv). Inspect the [structured measurements](legacy_asset_measurements.json) for each asset SHA-256, path, image mode, profile, encoded density, placed raster, PDF page dictionary and font resources. This inspection documents historical evidence. Version-specific technical clearance, independent studio review and owner approval will occur on the future rendered candidates.

## Raster originals

| Assets | Source grid | Format, color and alpha | Effective density at intended size |
|---|---:|---|---:|
| Page 3 | 1024 × 1536 (0.667) | RGB PNG, opaque | 167.18 × 166.05 PPI if placed across an entire 6.125 × 9.25 in page |
| Pages 4–5 panorama | 3676 × 2775 (1.325) | RGB PNG, opaque | 300.08 × 300.00 PPI across 12.25 × 9.25 in |
| Page 4 and 5 split originals, margin guides | 1838 × 2775 each (0.662) | RGB PNG, opaque | 300.08 × 300.00 PPI across 6.125 × 9.25 in |
| Blank and numbered stars | 180 × 165 each (1.091) | RGBA PNG, transparency | 300 × 300 PPI at 0.60 × 0.55 in |

Pillow detected no embedded ICC or PNG sRGB chunk in the supplied PNGs. The grids above describe recovered encoded dimensions. Upstream generation dimensions and any earlier resizing are unverified. Page 3 has a different aspect ratio than a full-bleed page. The full-page density is a placement calculation, not a proposal to stretch it. The review DOCX embeds the byte-identical shared panorama and both historical guides. Those images stay inside the intact DOCX; the matching standalone files are the directly usable references.

## PDFs

| File | Pages and boxes | Raster and lettering | Approval consequence |
|---|---|---|---|
| [Pages 4–5 review](../spreads/P04_P05/references/legacy-pdfs/Pages_04-05_SafeLayout_Review.pdf) | Two portrait pages, 441 × 666 pt (6.125 × 9.25 in). Explicit MediaBox [0, 0, 441, 666] on both. CropBox, TrimBox and BleedBox are absent and default to the full page in the tools. | One 1838 × 2775 8-bit DeviceRGB image covering each page at 300.08 × 300.00 PPI. Decoded pixels match the corresponding PNG and exact half of the 3676-pixel panorama. | Geometry and split verified. Visual design is a benchmark. Exact PDF approval unverified and safety findings are open. |
| [Pages 6–7 legacy PDF](../spreads/P06_P07/references/legacy-pdfs/06.Pages_06-07_KDP_Final.pdf) | Same dimensions, boxes and orientation. | Same placed dimensions and image properties. No separate originals available for pixel-match or split-provenance checks. | Historical design approval reported. Supplied hash-level approval unverified and safety findings are open. |

Both PDFs are unencrypted PDF 1.3, with no passwords, annotations, embedded files, forms, image soft masks or output intents detected. Page streams set a Helvetica resource without showing any PDF text, then draw the full-page image. Helvetica is Type 1 WinAnsi, unembedded and unsubsetted, with no ToUnicode mapping. PyMuPDF returned empty text, and Poppler lists the unused resource. Exact displayed font family and point size cannot be measured from these appearances. Fonts used in future live lettering must be embedded. Text in the two pairs was visually transcribed from the rendered pages. No printer marks were observed in the renders. Exact PDF/X conformance was not tested.

## Geometry and observed issues

Top-left PDF coordinate reference. Safe bounds on even pages are x=45–405 pt and y=45–621 pt, and on odd pages x=36–396 pt and y=45–621 pt. These are the book’s essential-content limits. The gutter is x=405–441 pt on the left and x=0–36 pt on the right. Paired center clearance totals 72 pt. Every legacy PDF image covers its MediaBox; physical cover-through-bleed alone cannot establish clear content or suitable image edges.

The 4–5 review DOCX calls cyan the trim and red the conservative safe area. Guide pixel differences relative to clean PNGs locate the center of the red bands around x=190.5/1685.5 (page 4) and x=152.5/1647.5 (page 5), and y=190.5/2585.5 on both. These are within roughly 1 pt of the applicable geometric guides. Pixel differences and direct PDF object measurements are deterministic. The following content bounds are **visual estimates** from mirrored safe rectangles over the renders. Exact glyph and object boxes are inaccessible in the flattened source.

| Page | Visual findings |
|---|---|
| 03 | Primary likeness and design reference. The title, form fields, mission goals and star appear within the normalized mockup safety rectangle. Main features and typography read clearly on screen. Visible rectangular edge transitions near the lower and right edges warrant investigation as possible image-processing seams. A full-size placement remains below 300 PPI. |
| 04 | Character, costume and colors match the reference identity; heading and checklist are strongly styled. The checklist panel crosses the x=405 pt inner safe boundary and the ends of “Communications” and “Mission pack” reach approximately x=414–417 pt. Its page star begins around x=29 pt and ends below y=621 pt. The title panel’s decorative border reaches above the top safe line. |
| 05 | The launch scene reads as the right half of the same hangar/launch composition. The reconstructed pair has the exact PNG split, and a visible dark change at the center edge merits seam inspection at print scale. The full star extends to about x=412 pt and below y=621 pt. Some outer portions of decorative panels also cross x=396 pt. The countdown and launch message are readily readable in the screen render. |
| 06 | The boy has recognizable hair, face and suit details. The station routine is visually clear, but the heading crosses y=45 pt and rightmost lettering in the speech bubble and routine reaches beyond x=405 pt. The complete star reaches to about x=17 and y=642 pt. The panel and the astronaut’s outstretched limbs extend beyond the book safety rectangle. |
| 07 | Same boy and panel motif. The heading reaches above y=45 pt, and the complete star reaches to about x=430 and y=643 pt. Some astronaut artwork and decorative panel edges cross the protected area; observation copy and response lines appear inside. The two pages share cabin colors and details but the viewpoint and forms change sharply at the join. A true panorama split for 6–7 is unverified. Compare the illustrated Earth geography before treating it as factual map detail. |

The historical stars are recognizable but differ in apparent size and placement across pages 3–7. Preserve the shared PNG artwork and test consistent physical sizing and whole-badge safety. The supplied visual references retain value as design evidence even where print constraints fail. No common blank bands or visible printer marks were observed in the rendered PDFs. Print-scale legibility, color on paper, native art detail and full safety compliance remain checks on the future renders. Missing artwork for 8–15 prevents visual verification of the reported faded margins, background object or inset. No original files were touched by inspection.
