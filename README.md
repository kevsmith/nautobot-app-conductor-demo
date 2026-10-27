# nautobot-app-conductor-demo

Demo content for Conductor (`nautobot-app-conductor`).

- `jobs/`: the demo jobs `SetDeviceStatus`, `CloseChange`, and `Sleep`. Register this repository in Nautobot as a Git repository that provides jobs, and sync it.
- `conductor_workflows/`: the demo workflows `new_branch_router` and `cancel_demo`. Until Conductor reads workflows from Git, paste them into the Conductor workflow add form.

The jobs load into the module `nautobot_app_conductor_demo.jobs` when the repository is named `nautobot-app-conductor-demo` in Nautobot, so the workflows use that module in their job paths.
