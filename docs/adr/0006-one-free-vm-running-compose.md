# One free VM running the whole Compose stack

Hosting must cost the owner nothing. The whole stack runs with Docker Compose on one Oracle Cloud Always Free Arm machine (12 GB RAM, Singapore), described in Terraform. If Oracle has no capacity or takes the machine back, the fallback is a VM paid from Azure for Students credit, switched on only when someone needs to see the demo. Its Terraform gets written only if Oracle really fails us. Prices and limits are in [the hosting note](../research/hosting.md).

## Considered Options

- **Contabo VPS**: about 234 THB a month and no capacity lottery, but not free.
- **Cloud Run with a managed database**: close to free, but the worker and Redis would need a redesign, and the first visitor waits for the models to load.

## Consequences

- We cannot promise uptime, so the README has to show the project without the live site.
- Tests, the eval gate and image builds run on GitHub's free Arm runners, so the scores come from the same kind of CPU as production. Compressed models can score differently on another CPU type.
- Published images are `arm64` only. Moving to Azure would mean adding `amd64` and measuring again.
- The Oracle account stays on the free tier. Upgrading it to Pay As You Go would allow charges.
