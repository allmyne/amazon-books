# Source and reference index

Start with the [member-level asset inventory](asset_inventory.csv), [legacy technical inspection](legacy_asset_report.md), [Book Bible references](../book_bible/references/README.md) and [production tracker](../production_status.yaml). Assignment 04 used the three originals in the repository’s ignored `incoming/` directory. Assignment 02’s unavailable repository ZIP was superseded as a transfer dependency by this local handoff.

| Source | Archive size | Expanded size or PDF size | SHA-256 |
|---|---:|---:|---|
| `incoming/My_Imaginary_Space_Travel_Journal_MASTER_PACKAGE(5).zip` | 77,363,268 B | 82,295,558 B | `8f1513f0e66e81bbe192fa870c18a1faa2ffd2b94da4e3212970d1bcdeea99f0` |
| `incoming/Space_Journal_Latest_Conversation_Export.zip` | 106,597,689 B | 106,587,883 B | `1fd9c62fcc94668339a700dfbe6896011762ba2b61bdb10fbb913dc2b0558bb6` |
| `incoming/06.Pages_06-07_KDP_Final.pdf` | — | 24,168,190 B | `16204a96073db732227830cee92c6730dee1382d5d459b136bc85371b2c00bd7` |

Both ZIPs passed CRC testing. Pre-extraction checks covered traversal, absolute paths and separators, portable filename characters, case and normalization collisions, duplicate entries, symlinks and special files, executable bits and unexpected member types, encryption, per-member and aggregate expanded size and compression ratio. Member limits were 200,000,000 bytes, a ratio of 500:1 and a 600,000,000-byte aggregate per archive. Extraction and inspection took place inside the repository. The master has 18 members and no supplied digest list. The latest export has 65 members, with all 64 listed sizes and SHA-256 values verified against the [supplied manifest](recovered-export/manifest.md). The manifest does not list its own hash. The incoming PDF matches the archive member byte for byte.

Both ZIPs together total 183,960,957 B compressed and 188,883,441 B expanded. Adding the separately supplied PDF yields 84 file records and 213,051,631 B before deduplication. There are 65 distinct contents (106,587,883 B) and 19 duplicate groups, each occurring twice. This includes 15 unique original binary assets (106,443,501 B) and 15 duplicate binary occurrences. The ZIP wrappers are provenance containers retained in place. Two recovery-text members already matched checkpoint copies, so they also reuse their existing repository paths. Each inventory record identifies the exact destination, including for duplicate records.

## Evidence routing

| Evidence | Authority or use |
|---|---|
| [Assignment 02 owner instructions](assignment-02-text-retrieval.txt) and current Assignment 04 | Confirm active 42-page edition, pagination, benchmarks, future regeneration and pilot-only hybrid workflow. |
| [Master project standard TXT](original-documents/My_Imaginary_Space_Travel_Journal_Master_Project_Document.txt) and [DOCX](original-documents/My_Imaginary_Space_Travel_Journal_Master_Project_Document.docx) | Original visual, content, geometry and QC rules. The two formats agree on those core requirements; the TXT includes expanded wording and additional formatting guidance. Earlier 40-page plan remains historical. |
| [Original 40-page structure TXT](original-documents/My_Imaginary_Space_Travel_Journal_Approved_40_Page_Structure.txt) and [DOCX](original-documents/My_Imaginary_Space_Travel_Journal_Approved_40_Page_Structure.docx) | Verify earlier chapter labels and the original page numbers. |
| [Reusable prompt TXT](original-documents/My_Imaginary_Space_Travel_Journal_Reusable_Prompt.txt) and [DOCX](original-documents/My_Imaginary_Space_Travel_Journal_Reusable_Prompt.docx) | Preserve historical instructions verbatim. See [decisions](../decisions.md) for pilot and packaging differences. |
| [Original Galactic Explorer Mission Logbook](original-documents/Galactic_Explorer_Mission_Logbook_22Pages.docx) and [derived XML text](logbook_source_text.md) | Educational source and activity ideas. Logbook section numbers differ from both journal editions. |
| [Master package README](original-documents/README_MASTER_FILES.txt) | Identifies SafeLayout Review as the approved pages 4–5 design benchmark and links its use to the PDF and guides. |
| [Recovered book requirements](recovered-export/MASTER/book_requirements.md), [recovered 42-page map](recovered-export/MASTER/latest_book_structure.md) and [missing-material record](recovered-export/missing_materials.md) | Evidence from the latest export. See each unit for the distinction between recovered owner instructions, reported approvals and missing proof. |

Recovered-export Markdown is archived byte for byte. Its links may describe paths inside the original ZIP. Use the inventory for the local destination of any reorganized member. Live requirements are the current project documents, under the root hierarchy. The archived copies of policies and trackers are historical. The archived AGENTS document is stored as AGENTS.source.md so it is read as evidence.

## Missing materials

| Scope | Missing in both ZIPs and the standalone PDF | Effect |
|---|---|---|
| 01–02 | Finished title/copyright copy and legacy page artwork/PDF | Set exact front matter during its production. Identity is confirmed. |
| 03 | Print PDF and editable artwork/text | Character reference and visually checked transcription are available. |
| 04–05 | Editable background and text, exact historical per-spread prompt and documentary sign-off on copy/PDF | Pilot must create new editable inputs. Original visual references, rendered copy evidence and review artwork are available. |
| 06–07 | Original panorama, split PNGs, guides, editable text and original prompt | PDF supports visual continuity comparisons and copy transcription. Exact hash-level owner approval remains unverified. |
| 08–09 | Sun artwork, PDF, exact chapter text and source prompt | Logbook objectives and safety review item preserved. |
| 10–11 | `Moon_10-11_Inset_Proof.png`, `Moon_10-11_Inset_Proof(1).png`, `Moon_10-11_Inset_Proof.pdf`, exact text and approval | Lunar source and proof names retained. |
| 12–13 | `Solar_12-13_Continuous.png`, `Solar_12-13_Print_Proof.png`, `Solar_12-13_Safety_Guide.png`, corrected PDF and exact text | Recovered owner corrections and the approved insertion are actionable specification evidence. Exact rendering, belt treatment and faded-margin correction remain unverified. |
| 14–15 | `Mercury_14-15_Proof.png`, `Mercury_14-15_Proof(1).png`, `Mercury_14-15_Proof(1).pdf`, exact text and approval | Source scope and correction requests retained. |
| 16–42 | Historical rendered pages, exact journal copy, prompts and approvals | Relevant source sections and objectives are mapped for each unit. |
| Shared | Previously named WebP badge versions and former Assignment 02 draft-repository ZIP | Original gold-star PNGs and all files in the local handoff are available. |

No verbatim original generation or correction prompt specific to any unit was recovered. Exact-copy gaps block production approval for the affected units when reached. Missing historic visual files limit verification of earlier outputs. They can be deferred for new work when the unit’s requirements, approved applicable references and adjacent-page evidence are available under the review policy.

## Assignment 11 incremental recovery

See the [incremental source index](incremental-recovery/README.md) for the 13 ZIP records, byte-exact mapped members, approval and uncertainty notes and contact sheets. The missing-material table above documents the initial import. The incremental records identify what subsequently became available.
