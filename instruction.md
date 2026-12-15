# MOIRÉ-27 | Recover the inspection carrier

**Pilot cell P7 / 18 May 2027 / Mechanical acceptance review**

The photonics line images six dies on a common carrier. After a harness replacement the morning checks look acceptable, but one field drifts out of focus on repeated passes. An operator suggests adding preload. Production has frozen the preload, optics and cycle time. You have one matched set of six spacer shims and can change the visit order.

Recover the loom wiring and cold support heights, reconstruct the installed condition including any unloaded seats, then issue the globally best configuration for the supplied deterministic model. The review team needs a route-by-route audit to rule out a better arrangement. The hardware stays unchanged between operating states.

Read the signed model sheet in `/app/files/moire-27/project/model.md` and the eight adjacent CSVs. All data are synthetic. Use only these supplied records. Python 3.12 with its standard library is available offline. No external package or CAD tool is required.

## Deliver one file

Write UTF-8 JSON to `/app/files/moire-27/submission/release.json` (maximum 1,000,000 bytes). Submit exactly one object with these fields. Use finite JSON numbers, never numbers encoded in strings. No duplicate keys or repeated records.

| Key | Format |
| --- | --- |
| mapping | Six channel letters in **seat** order 1 to 6. The first character is the channel plugged into seat 1. |
| bed_um | Array of six unshimmed cold heights in seat order, µm. |
| baseline | Trace of the installed configuration under all three periodic states. |
| shims | Six uppercase shim IDs in seat order, one of each. |
| route | Six digits as a string starting with 1. |
| focus_um | One signed numerical focus setting, an exact multiple of 0.25 µm. |
| worst_um | Maximum absolute optical error for the proposed configuration, µm. |
| release | Trace of the proposed configuration under all three periodic states. |
| certificate | One record per travel-admissible route, including reversed routes and the installed route. |

Each trace is an array of 18 objects. Each object contains `state` (exact label), `die` (integer die ID), `forces` (six seat forces in N, seat order) and `heights` (four optical heights in µm, corner order on the model sheet). Report heights before subtracting focus. Include every state/die pair exactly once. Record order is immaterial.

Each certificate object contains `route` (same format), `feasible` (integer count of mechanically eligible shim permutations for this route, independent of focus) and `best_um` (lowest attainable worst error for this route after optimizing layout and the shared quantized focus). Every admissible route has at least one eligible layout. Count a layout once even if two focus settings tie.

## Acceptance scoring

The verifier independently reconstructs all configurations. Report enough digits for 0.00001 absolute accuracy in the indicated units. This is a computational tolerance under a synthetic model, not instrument accuracy. Use full precision for comparisons. A 1e-9 N numerical allowance applies at force boundaries.

| Evidence | Points |
| --- | ---: |
| Wiring and cold heights | 6 each |
| Installed trace | 18 |
| Route certificate | 20 |
| Legal route, shim set, quantized focus and mechanical eligibility | 10 |
| Candidate trace | 15 |
| Correctly reported candidate peak | 5 |
| Actual candidate peak within 0.000001 µm of global minimum | 20 |

Trace credit is proportional to correct complete force or height vectors. Certificate credit is proportional to routes with both correct fields. Duplicated or unexpected row identifiers invalidate that array. The final four categories require a mechanically eligible configuration, valid route, shim permutation and legal focus. A claimed objective cannot substitute for independently reproduced performance. Missing or malformed files earn zero.
