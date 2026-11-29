# UAT retest 8, build 0.1.0+886a9f4c8145 (B98)

From UAT retest 7 (build 0.1.0+4b25ccde6d8c): 11 passed, 2 failed (PS-004, PS-005 step 1, both LDG-250), one observation (LDG-252). Fixes in B98; retest approved by the owner on 29 Nov 2026.

The deploy rebuilt staging (fresh data, Team plan). Run in this order; "Also run first" cases are for their data only.

| # | Workbook | Retest | Also run first (their data) |
| --- | --- | --- | --- |
| 1 | plan-and-settings | PS-004 and PS-005 step 1 only (LDG-250: on the first click Your plan closes and only Change plan shows). Do not run PS-005 steps 2 and 3: they change the plan. | PS-003 |
| 2 | role-homes | RH-011 (LDG-252: Accountant A opens /desk/setup/home with no permission error) | |

Passwords go in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy, Ledger Staging, Environment tab).
