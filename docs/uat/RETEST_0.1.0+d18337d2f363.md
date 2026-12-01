# UAT retest 11, build 0.1.0+d18337d2f363 (B104)

From retest 10 (second run) on build 0.1.0+efb036e6be15: 7 passed, 1 failed (SU-009, LDG-259: Owner A's Help still listed System Health and it opened the System Health Report). Fix in B104; retest of SU-009 only approved by the owner on 1 Dec 2026.

The deploy rebuilt staging (fresh data, Team plan). No data cases are needed.

| # | Workbook | Retest | Also run first |
| --- | --- | --- | --- |
| 1 | setup-company | SU-009 (LDG-254, LDG-259): apps screen has only the Sentire Ledger tile; the rail "Users and data" shows only Users, Email and Data; Help has no System Health; no Flow chat button | |

Also look at (no verdict, note in the report): as Owner A, open https://ledger-staging.apps.sentire.solutions/desk/system-health-report by address. It should refuse. As Accountant A, open /desk/ph-cas-settings: the message should name Sentire Ledger Settings.

Password in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
