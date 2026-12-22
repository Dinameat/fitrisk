# Data intake checklist (Phase 5, draft)

No real data enters FitRisk until **every** required item below is checked and recorded in a
provenance record (template at the end). A missing item means the data is rejected, not
"accepted for now".

Status: draft for discussion. Not legal advice; the brand's and FitRisk's counsel should review
it before first use.

## A. Authorization (required)

- [ ] Written authorization from the brand (or the rights holder) to use the specs and measurements
      for the stated purpose: flagging style/size rows for human review before production.
- [ ] Signatory has authority to grant it (name, role, date).
- [ ] Scope stated: which styles, seasons, categories and date range.
- [ ] Prohibited uses stated: virtual try-on, consumer size advice, automatic pattern correction,
      production sign-off, model training for any other purpose, sharing with third parties.
- [ ] The data is the brand's own or properly licensed. **Publicly downloadable third-party
      datasets are not accepted**, even if the brand supplies them.

## B. Garment specs and measurements (required)

- [ ] Measurement manual supplied: definition of each point of measure, units, how measured.
- [ ] Tolerances and grade rules come from the brand's own tech packs.
- [ ] Sample source recorded (proto, fit, pre-production) and who measured it.
- [ ] Known errors, re-measurements and late spec changes are flagged by the brand.

## C. Fit feedback (only if supplied)

- [ ] Documented lawful basis for collection in each jurisdiction involved (e.g. consent or
      another basis the brand's counsel confirms).
- [ ] The people who gave feedback were told it may be used for product fit review.
- [ ] Feedback arrives **aggregated per style/size** (counts only). No names, emails, order
      numbers, body measurements, photos or free text that could identify anyone.
- [ ] Minimum cell size agreed (FitRisk default: 30 responses before it's scored).
- [ ] Survey wording, collection period and channel recorded, so bias can be discussed.
- [ ] `feedback_permission = yes` is set only when all of the above are true.

## D. Handling (required)

- [ ] Storage location, access list and encryption agreed.
- [ ] Retention period and deletion date agreed; deletion confirmed in writing at the end.
- [ ] Data is not copied into the public repository, issues, examples or demos.
- [ ] Breach notification contact and timeline agreed.
- [ ] Brand can withdraw the data; withdrawal procedure written down.

## E. Before the first run

- [ ] File passes FitRisk schema validation without manual fixes.
- [ ] A brand config file is agreed, versioned, and its fingerprint recorded.
- [ ] Named human reviewers on the brand side; they know FitRisk never approves anything.

---

## Provenance record (one per dataset)

```
dataset_id:
brand / rights holder:
authorization document + date:
signatory (name, role):
purpose (as authorized):
styles / seasons / categories:
measurement manual version:
sample stage(s):
feedback included: yes / no
  lawful basis + evidence reference:
  aggregation + minimum cell size:
storage location:
access list:
retention until / deletion due:
config fingerprint used:
intake checked by (name, date):
```
