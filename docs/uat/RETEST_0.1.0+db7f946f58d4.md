# UAT retest 15, build 0.1.0+db7f946f58d4 (B108)

B108 (LDG-264, the owner's call on 3 Dec 2026): a client starts with Selling, Buying and Stock; Manufacturing, Quality, Projects and Assets start off; CRM and Support are add-ons (they come with Sentire Helpdesk or Sentire Projects) that only the provider can switch. Retest approved by the owner on 6 Dec 2026.

Staging seeds all nine modules on (as the Administrator), so CRM and Support start ticked. Checked before handoff: build 0.1.0+db7f946f58d4, all nine modules on, all five UAT accounts sign in.

| # | Workbook | Retest | Also run first |
| --- | --- | --- | --- |
| 1 | setup-company | SU-011 (new: CRM and Support greyed and locked), then SU-006 (an industry preset leaves CRM and Support as they are) | |

Run SU-011 first: it changes nothing. SU-006 changes Modules and puts them back in its step 4.

The new default (Selling, Buying and Stock for a site that never saved Modules) cannot be seen on staging, because staging saves Modules at every start. It is covered by the automated tests (test_b108_module_defaults).

Password in the UAT chat only: STAGING_UAT_PASSWORD (Dokploy > Ledger Staging > Environment).
