# Input schema (one row per style/size)

| Column | Type | Notes |
|---|---|---|
| style_id, style_name | text | demo IDs start with `SYN-` |
| category | text | selects the measurement set |
| fit_intent | text | slim, regular, relaxed; used only when adjustments are on |
| size | text | e.g. S, M, L, XL |
| size_rank | int | order within a style; must be unique per style |
| fabric_stretch_pct | number | used only when adjustments are on |
| `{pom}_spec_cm` | number | brand spec. Any `{pom}_spec_cm` column declares a point of measure, which must also have the three columns below |
| `{pom}_measured_cm` | number | measured sample |
| `{pom}_tol_cm` | number > 0 | brand tolerance (±) |
| `{pom}_grade_cm` | number | declared increment from previous size; blank for smallest |
| feedback_n, feedback_too_small, feedback_too_large | number | optional |
| feedback_permission | yes / no / unknown | only `yes` is used |
| illustrative_label | text | illustrative only, never ground truth |
| source_note | text | demo rows must say FICTIONAL |

Blank cells mean missing and are reported, not filled.

Which points of measure a row is checked on depends on its `category` (see METHOD.md).
