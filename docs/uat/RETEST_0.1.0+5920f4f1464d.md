# UAT retest 12, build 0.1.0+5920f4f1464d (B105)

B105 changes the plan limits, owner-approved on 2 Dec 2026: Business allows up to 3 companies (was 1), and a row over its limit on Your plan shows in red with "Reduce to N or change plan". Retest of the plan cases PS-003 to PS-007 approved by the owner on 2 Dec 2026.

The deploy rebuilt staging (fresh data, Team plan, 4 companies). No data cases are needed. Run the cases in order: PS-005 changes the staging tier to Business, and PS-006 and PS-007 need it.

| # | Workbook | Retest | Also run first |
| --- | --- | --- | --- |
| 20 | plan-and-settings | PS-003, PS-004, PS-005, PS-006, PS-007 | |

What to look at most closely: in PS-005 step 3, Companies reads "4 of 3" in red with "Reduce to 3 or change plan", and Users reads "of 15".

Password in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
