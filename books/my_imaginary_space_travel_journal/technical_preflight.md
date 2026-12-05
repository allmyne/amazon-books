# Edition and import preflight

The [KDP checks manifest](../../standards/amazon_kdp_checks.yaml) lists 6 × 9 premium color on white at 24–828 pages for the KDP.com profile. The edition’s 42 pages are in range. Confirm the selected marketplace and actual title settings before submission. The 42-page wrap will have a physical spine. The book falls below the studio’s 80-page spine-text threshold.

| Check | Active specification |
|---|---|
| Trim and bleed | 6 × 9 in trim; add 0.125 in at top, bottom and outside only. Each PDF page is exactly 6.125 × 9.25 in or 441 × 666 pt. |
| Margin minimums | For 42 pages, the applicable KDP.com reference gives 0.375 in at binding and 0.375 in from the exported outer/top/bottom bleed edges. Book requirements are stricter at 0.5 in from trim, making the corresponding PDF-edge setbacks 0.5 in inner and 0.625 in outer/top/bottom. |
| Safe rectangles | 5 × 8 in per page. From the PDF top left, even safe box [45, 45, 405, 621] pt and odd safe box [36, 45, 396, 621] pt. At least 1 in total protected across the center. |
| Panorama grid | 12.25 × 9.25 in and 3676 × 2775 px when mirrored with 1838 × 2775 per page. At 300 PPI the exact width equals 1837.5 px per page; symmetric whole-pixel rounding does not change physical PDF dimensions. Record native grid and any resizing separately. |
| PDF production | Every physical page has its own PDF page at exact size. Plan continuous cover-through-bleed, inspect trim and the fold, verify placed raster PPI, embed live fonts, flatten output transparency as required and exclude printer marks and annotations. Deliver one 42-page interior with separate cover at release. |

Both supplied PDFs have the expected two pages and MediaBox geometry with 300 PPI placed RGB rasters. Legacy flattened text and safety failures, the page 3 reference’s lower print density and absent proofs are documented in the [legacy asset report](sources/legacy_asset_report.md). This is import inspection evidence. Future PDF preflight and independent studio review remain necessary.

The [pages 4–5 pilot](spreads/P04_P05/pilot.md) has the required visual inputs and neighboring references. Use the fixed geometry for engine design. Confirm the test copy and interaction scope before producing the fidelity candidate. Record actual tools, fonts, art grid, output PDF and review identifiers with the candidate.
