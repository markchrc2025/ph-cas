# UAT retest 14, build 0.1.0+eb4a02a65149 (B107)

Retest 13 (build 0.1.0+d75382e68d2d): 6 passed, 1 failed (PS-009, LDG-262). The owner reported the same thing on 3 Dec 12:58: hovering the far-left icons laid a panel over the sidebar, covering its top row and menu, with a grey stub at the bottom. B107 removes that panel; each icon shows a small name label instead.

The deploy rebuilt staging (fresh data, Team plan). Passed cases from retest 13 are not rerun, except PS-008, because B107 changed the same column where your initials sit.

| # | Workbook | Retest | Also run first |
| --- | --- | --- | --- |
| 20 | plan-and-settings | PS-009 (LDG-262), PS-008 | |

What to look at most closely: PS-009 step 1. No panel opens over the sidebar, no grey bar appears at the bottom, and the sidebar's top row stays visible.

Password in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
