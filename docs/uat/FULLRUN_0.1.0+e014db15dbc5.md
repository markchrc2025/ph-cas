# Full UAT rerun, build 0.1.0+e014db15dbc5 (B101)

All 20 workbooks, 261 cases, on one freshly deployed staging. Approved by the owner on 30 Nov 2026 after retests 5 to 9. B100 and B101 are in this build: LDG-169 (no internal names; new case SU-010), LDG-191 (BIR return actions under the Return menu; BIR steps updated) and LDG-170 (System tools for the provider only; new case SU-009).

## Rules

- Run the workbooks in the order of UAT_MASTER_CHECKLIST.md (1 to 20), one UAT chat per workbook. Later workbooks use data the earlier ones made, so do not skip ahead.
- Confirm the build under Help > Get help before each workbook: it must read 0.1.0+e014db15dbc5.
- No deploy and no restart of Ledger Staging until workbook 20 is done. A deploy wipes the data the later workbooks need.
- Mark columns M to S only. HUMAN steps are the owner's.
- Passwords go in the UAT chat only, from Dokploy > Ledger Staging > Environment: STAGING_UAT_PASSWORD for the UAT accounts; ADMIN_PASSWORD for the Administrator (framework-branding FW-004, FW-005).
- Plan-and-settings (20) changes the plan to Business in PS-005; it runs last on purpose.

## Order

| # | Workbook | UAT task | Cases | HUMAN |
| --- | --- | --- | --- | --- |
| 1 | setup-company | LDG-163 | 10 | 1 |
| 2 | paid-now-card-counter | LDG-148 | 15 | 0 |
| 3 | record-expense | LDG-144 | 9 | 0 |
| 4 | roles-permissions | LDG-154 | 40 | 0 |
| 5 | role-homes | LDG-147 | 11 | 0 |
| 6 | reports-page | LDG-155 | 12 | 1 |
| 7 | sales-collections | LDG-156 | 16 | 2 |
| 8 | masters-stock | LDG-161 | 11 | 0 |
| 9 | purchases-payables | LDG-157 | 14 | 2 |
| 10 | approvals | LDG-162 | 11 | 0 |
| 11 | journals-periods | LDG-158 | 8 | 0 |
| 12 | bir-returns | LDG-159 | 19 | 1 |
| 13 | books-audit | LDG-160 | 14 | 2 |
| 14 | ledgers-cash-position | LDG-146 | 10 | 5 |
| 15 | import-templates | LDG-145 | 17 | 1 |
| 16 | go-live | LDG-143 | 14 | 0 |
| 17 | paper-check-pack | LDG-149 | 7 | 4 |
| 18 | framework-branding | LDG-184 | 6 | 0 |
| 19 | get-to-know | LDG-153 | 10 | 0 |
| 20 | plan-and-settings | LDG-153 | 7 | 0 |
| | **Total** | | **261** | **19** |
