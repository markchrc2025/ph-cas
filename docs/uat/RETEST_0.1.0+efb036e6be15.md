# UAT retest 10 (second run), build 0.1.0+efb036e6be15 (B103)

From the full rerun on build 0.1.0+e014db15dbc5: 255 passed, 3 failed (LDG-254 SU-009, LDG-256 RP-007, LDG-257 GK-005), 3 blocked (BA-012, PS-006, PS-007). Fixes in B102, approved by the owner on 1 Dec 2026. The first run of retest 10 (build 0.1.0+82d4ba3b8ae7) stopped at once: every client page gave Server Error 500 (LDG-258). B103 fixes that; the owner approved running retest 10 again on 1 Dec 2026. Same 8 cases.

Owner's rule (1 Dec 2026): HUMAN cases the owner marked Passed are not retested. Where a retest case needs their data, the runner makes the data (marked "data only") without giving those cases a verdict.

The deploy rebuilt staging (fresh data, Team plan). Run in this order. Cases in "Also run first" are for their data only: run them, but record no verdict for them.

| # | Workbook | Retest | Also run first (data only) |
| --- | --- | --- | --- |
| 1 | setup-company | SU-009 (LDG-254: rail "Users and data" with only Users, Email, Data; no System Health in Help; no Flow chat button) | |
| 2 | roles-permissions | RP-007 (LDG-256: Not found or Not Permitted for Accountant A and Accounting Manager A; expected result changed with the owner's approval) | |
| 3 | sales-collections, then books-audit | BA-012 (print records) | SL-001, SL-002, SL-003; then, as Owner A, open the SL-003 invoice and click Print twice (data only: these are not SL-013 or SL-014) |
| 4 | import-templates | IM-012 (go-live line now "1 customer(s), 1 supplier(s) in the opening entry") | IM-008 to IM-011 |
| 5 | go-live | GL-011 (lines now "in the opening entry" and "opening inventory 25,000.00") | GL-001 to GL-010 |
| 6 | get-to-know | GK-005 (file registration_pack_UAT_Bagong_Bukas_Corp.zip; card stays and reads "All done" if every step is ticked) | GK-001 to GK-004 |
| 7 | plan-and-settings | PS-006, PS-007 | PS-003. Staging is moved to Business by the provider before the run (PS-005 was passed by the owner and is not repeated). Check Your plan reads Business first. |

Also look out for (no verdict, note in the report): a posted Journal Entry reads "Submitted"; typing an Item Code leaves Item Name empty; the paper-check pack shows a progress dialog; a refused page names the document.

Passwords in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
