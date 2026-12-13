# Data

Nothing in this folder except this file and the `.gitkeep` placeholders is tracked by git.

| Folder | Purpose |
| --- | --- |
| `raw/` | Immutable source data exactly as received (SEG-Y, miniSEED, field files, catalogs, ...). Never edit in place. |
| `interim/` | Intermediate artefacts of the pipelines (converted formats, cached downloads, partial results). Safe to delete. |
| `processed/` | Final, analysis-ready datasets and database dumps. |
| `external/` | Third-party reference data (DEMs, GIS layers, global velocity models, published catalogs). |

Large or sensitive data should live on a file share / object storage; document where in the app README.
