# Edition and import preflight

The [KDP checks manifest](../../standards/amazon_kdp_checks.yaml) lists 6 × 9 premium color on white at 24–828 pages for the KDP.com profile. The edition’s 42 pages are in range. Confirm the actual marketplace and selected edition settings before submitting. KDP’s full-bleed geometry requires an additional 0.125 in width and 0.25 in height. The resulting 6.125 × 9.25 in page is 441 × 666 pt. KDP’s documented 24–150-page gutter minimum is 0.375 in. The book’s 0.5 in from trim is stricter, as are its top, bottom and outside setbacks at 0.625 in from the bleed PDF edge. The protected region is 5 × 8 in per page. The two 0.5 in inner setbacks form the 1 in combined essential-content exclusion.

The raster targets are rounded from physical dimensions or mirrored single-page targets. At 300 PPI the width is 1837.5 pixels per page or 3675 for the continuous canvas. Using 1838 per page and 3676 for a symmetric split preserves the target without changing the exact PDF page dimensions. Preserve source dimensions and report any resampling. A larger exported pixel count cannot establish native detail.

The foundation is present. The KDP reference already flags custom or Japan eligibility and the 79-page spine-text wording. The current edition is below the studio’s 80-page spine-text threshold. If an earlier cover uses lettering on the spine, treat it as legacy and omit that lettering from the eventual compliant cover. No studio requirements changed in this assignment.

Existing artwork checks are blocked as described in the [source index](sources/source_index.md). The pages 4–5 [pilot specification](spreads/P04_P05/pilot.md) requires actual legacy references and exact source copy. Technical preflight, independent visual review and owner approval will use separate evidence.

The ZIP alone is approximately 83.3 MiB compressed and the known pages 6–7 PDF approximately 23.0 MiB. Individual unpacked files and the size of the deduplicated book remain unknown. Evaluate Git LFS when the real binary inventory and revision history are available. Keep the temporary archive out of Git and preserve irreplaceable originals. No LFS setup was performed.
