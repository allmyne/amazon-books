# Imported asset size and approved Git storage

The archive wrappers total 183,960,957 B compressed. Both archives expand to 188,883,441 B. The 84 supplied file records, including the standalone PDF duplicate, total 213,051,631 B. The 65 unique file contents total 106,587,883 B (101.65 MiB), including 106,443,501 B (101.51 MiB) across 15 unique original binary assets. These are uncompressed file totals across distinct contents. Git pack and clone sizes depend on compression and future revisions. [Import evidence](source_index.md)

| Largest distinct imported file | Bytes | Approx. MiB |
|---|---:|---:|
| Pages_04-05_SafeLayout_Review.pdf | 26,269,002 | 25.05 |
| 06.Pages_06-07_KDP_Final.pdf | 24,168,190 | 23.05 |
| Pages_04-05_SafeLayout_Review.docx | 21,397,335 | 20.41 |
| Pages_04-05_Panoramic_Master_SafeLayout_Review.png | 10,758,503 | 10.26 |
| Page_04_SafeLayout_Review_300dpi.png | 5,639,872 | 5.38 |
| Page_04_SafeMargin_Guide.png | 5,579,994 | 5.32 |
| Page_05_SafeLayout_Review_300dpi.png | 5,078,597 | 4.84 |
| Page_05_SafeMargin_Guide.png | 5,015,383 | 4.78 |

GitHub’s regular Git file warning threshold is over 50 MiB and its rejection threshold is over 100 MiB. All individual imported members are below 50 MiB. The largest legacy PDF is above the browser-editor upload limit of 25 MiB by 54,602 B. The 106,597,689 B latest ZIP wrapper exceeds the ordinary Git limit by 1,740,089 B. The 77,363,268 B earlier ZIP exceeds 50 MiB. Both wrappers remain in ignored `incoming/`. [GitHub’s official file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## Tracking plan approved on 2026-12-05

- Track the active text/configuration and provenance, and one byte-exact copy of each recovered source document, benchmark, original badge and historical evidence file at the inventory destination. Use ordinary Git CLI in the private repository for this fixed set. This makes a clone sufficient to inspect and reproduce the imported book setup across laptops.
- Preserve the exact historical PDFs, review DOCX and guides for provenance and comparison. Although the split pixels can be reproduced from the panorama, the original PNG encodings were supplied as historical review inputs and are included in the approved plan. Rebuild future temporary split images, contact sheets, safety overlays, intermediate conversions and caches from deterministic inputs where practical. The legacy 6–7 PDF is the only supplied carrier of its two pages.
- Keep the raw source packages separately backed up alongside verified digests. Keep `incoming/` excluded from Git. A portable checkout can use the extracted members directly and verify them against the inventory; the backup additionally preserves the original transfer containers. After an authorized commit and push, verify representative originals from a fresh clone. Preserve an additional owner-approved backup of irreplaceable files.
- Defer Git LFS at this stage. Reassess file sizes, Git history growth and portability as production artwork and revisions accumulate.

Owner approval covers the storage strategy. Backup completion is unverified. Any Git checkpoint remains a separate action.

The [studio housekeeping workflow](../../../standards/production_workflow.md#storage-and-housekeeping) applies to future production. The [final housekeeping report](../final_housekeeping_handover.md) records the authorized cleanup, retained historical dependencies and the portable draft.
