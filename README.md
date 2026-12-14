# nautobot-app-conductor-demo

Demo data for Nautobot Conductor.

## Branches

- `main`: the full demo, with job and approval steps (milestones 2 and 3).
- `m1`: milestone 1 only. It holds the task workflow `site_survey`.
- `m1-v2`: `m1` with revision 2 of `site_survey` (demo step 5).
- `m1-bad-files`: `m1-v2` with two files that the sync refuses (demo step 7).
- `m2`: milestone 2. It holds the workflows `turn_up`, `service_change`, and `long_wait`, and the demo jobs.

## Token

This repository is private. Set the variable `NAUTOBOT_CONDUCTOR_DEMO_TOKEN` in the shell before you start the development stack. Do not write the token into a file.

The demo data command of Conductor (`invoke generate-test-data`) registers this repository.
