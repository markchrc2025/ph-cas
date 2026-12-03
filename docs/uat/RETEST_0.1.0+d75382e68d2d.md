# UAT retest 13, build 0.1.0+d75382e68d2d (B106)

Retest 12 (build 0.1.0+5920f4f1464d) stopped at PS-005: 2 passed, 0 failed, 3 blocked. The owner then could not find Your plan: the steps named a sidebar menu whose arrow was hidden, and inside the app the initials menu had no Your plan (LDG-261). B106 fixes both; the owner asked for the fix before the retest goes on (3 Dec 2026).

The deploy rebuilt staging (fresh data, Team plan, 4 companies). No data cases are needed. Run in this order: PS-008, PS-009, PS-003, PS-004, PS-005, PS-006, PS-007. PS-005 moves staging to Business; PS-006 and PS-007 need it.

| # | Workbook | Retest | Also run first |
| --- | --- | --- | --- |
| 20 | plan-and-settings | PS-008 and PS-009 (LDG-261: initials menu, sidebar header arrow), then PS-003 to PS-007 (B105 plan limits; every path now starts from your initials) | |

PS-005 step 2 is HUMAN: the owner clicks "Upgrade now" and Yes. Hand the owner these steps, wait for "done", then check step 3 and the Event Log:
1. Sign in as Owner A.
2. Click your initials (UO) at the bottom left > Your plan > Change plan.
3. On the Business row click "Upgrade now"; in "Upgrade to Business now? The new fee starts today." click Yes.
4. Check the green alert "You are now on Business."; tell the tester "done".

What to look at most closely: PS-005 step 3, Companies "4 of 3" in red with "Reduce to 3 or change plan", Users "of 15"; and PS-009, the arrow on the sidebar's top row.

Password in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
