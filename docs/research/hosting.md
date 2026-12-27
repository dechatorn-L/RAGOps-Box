# Hosting options for 0 to 300 THB per month

Checked on 2026-12-27. Every price and limit below was read on that date.

## Summary

- Lowest cost with the most RAM: **Oracle Cloud Always Free**, 2 Arm OCPUs and 12 GB RAM for 0 USD. The free allowance was halved in 2026, creation can fail with "out of host capacity", and idle instances can be reclaimed.
- Best paid fit that could be ordered: **Contabo Cloud VPS 4**, 4 vCPU and 8 GB RAM. In the EU it is about 6.84 USD per month (234 THB). In Singapore it is about 9.52 USD (326 THB), slightly over budget.
- Best paid offer on paper: **OVHcloud VPS-1** in Singapore, 4 GB RAM for 5.35 USD. The OVHcloud order page said "No VPS is available at the moment", so it cannot be bought today.
- Hetzner in Singapore, DigitalOcean, Vultr and an always-on Fly.io machine all cost 20 USD or more for 4 GB. Cloud Run is close to free, but only if the background worker and Redis are redesigned and slow first requests are acceptable.
- How much RAM the stack needs has not been measured. That number decides whether 4 GB is enough, so measure it before paying for anything.

Conversions: 1 EUR = 1.0695 USD ([ECB reference rate, 2026-12-24](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml)) and 34.2 THB = 1 USD (project assumption, so 300 THB is about 8.77 USD). Prices exclude tax unless stated.

## Comparison

"4 GB plan" means the smallest plan with at least 4 GB RAM. Sources are in the notes under the table.

| Option | 4 GB plan | USD per month, IPv4 included | 2 GB / 8 GB price | Closest region | Sleeps or reclaimed | Terraform provider | Card needed | Within 300 THB |
|---|---|---|---|---|---|---|---|---|
| Oracle Always Free (A1, Arm) | 2 OCPU, 12 GB, up to 200 GB disk | 0 | n/a | Singapore, Batam, Kulai | Can be reclaimed when idle | [oracle/oci](https://registry.terraform.io/providers/oracle/oci/latest) (partner) | Yes, credit or credit-like debit | Yes |
| Contabo Cloud VPS 4, EU | 4 vCPU, 8 GB, 100 GB SSD | about 6.84 (6.40 EUR), plus 2 EUR setup on a 1-month term | no 2 GB plan / this is the 8 GB plan | EU | No | [contabo/contabo](https://registry.terraform.io/providers/contabo/contabo/latest) (community tier, published by Contabo) | No, PayPal and others accepted | Yes |
| Contabo Cloud VPS 4, Singapore | same | about 9.52 (8.90 EUR), plus 2 EUR setup | same | Singapore | No | same | same | No, about 326 THB |
| OVHcloud VPS-1 2027 | 2 vCore, 4 GB, 40 GB NVMe | 5.35 monthly, 4.54 if 12 months are prepaid | none / 10.00 monthly, 8.50 prepaid | Singapore | No | [ovh/ovh](https://registry.terraform.io/providers/ovh/ovh/latest) (partner) | No, PayPal accepted | Yes, but **sold out** |
| Tencent Cloud Lighthouse, Linux General | 2 vCPU, 4 GB, 90 GB SSD | 8.50, Singapore price not confirmed | 4.20 / not checked | Singapore | No, but prepaid | [tencentcloudstack/tencentcloud](https://registry.terraform.io/providers/tencentcloudstack/tencentcloud/latest) (partner) | Credit or debit card | Yes, about 291 THB |
| Hetzner CX23 (EU only) | 2 vCPU, 4 GB, 40 GB NVMe | about 6.41 (5.99 EUR) | none / 9.61 (CX33) | Germany, Finland | No | [hetznercloud/hcloud](https://registry.terraform.io/providers/hetznercloud/hcloud/latest) (partner) | No, PayPal accepted | Yes, but shown as **not available** |
| Hetzner CPX22, Singapore | 2 vCPU, 4 GB, 80 GB NVMe | about 28.87 (26.99 EUR) | 17.10 / 52.93 | Singapore | No | same | same | No |
| Vultr Cloud Compute | 2 vCPU, 4 GB, 80 GB | 20 | 10 / 40 | Singapore | No | [vultr/vultr](https://registry.terraform.io/providers/vultr/vultr/latest) (partner) | No, PayPal and others accepted | No |
| DigitalOcean Basic Droplet | 2 vCPU, 4 GB, 80 GB SSD | 24 | 12 / 48 | Singapore | No | [digitalocean/digitalocean](https://registry.terraform.io/providers/digitalocean/digitalocean/latest) (partner) | No, PayPal accepted | No |
| Cloud Run + Neon or Supabase | up to 32 GiB per instance | 0 for about 25 active hours at 2 vCPU and 4 GiB | n/a | Bangkok (Cloud Run), Singapore (database) | Scales to zero, slow first request | [hashicorp/google](https://registry.terraform.io/providers/hashicorp/google/latest) (official), database providers below | Yes for Google Cloud, no for Neon | Only at low use |
| Fly.io | shared-cpu-2x, 4 GB | about 32.24 always on, Singapore, storage extra | about 16.12 / 64.47 | Singapore | Optional autostop | None maintained | Yes for the monthly 5 USD of free usage | Only with autostop |

## Notes: single VPS

A VPS has no web address of its own with HTTPS. It needs a domain name and a certificate, which are not in the prices above. It does run the Compose stack unchanged, and pgvector is then a normal Postgres extension under your control.

### Oracle Cloud Always Free

- **Allowance.** "The first 1,500 OCPU hours and 9,000 GB hours per month" on `VM.Standard.A1.Flex`, equal to 2 OCPUs and 12 GB, as one instance or two. Boot and block volumes share 200 GB. [Always Free resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)
- **Older guides are wrong.** Many still say 4 OCPUs and 24 GB. The cut is reported as effective 15 June 2026. [InfoQ, July 2026](https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/) (secondary, unverified)
- **Idle rule.** Oracle may reclaim an instance if, over 7 days, all of these hold: 95th percentile CPU below 20%, network below 20%, and memory below 20% (memory applies to A1 only). [Same page](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm). Our reading, not Oracle's statement: since all three must hold, a stack that keeps more than about 2.4 GB of the 12 GB in use should not count as idle.
- **Idle account.** "Accounts left idle for 30 days or more may be deemed abandoned" and can be suspended or terminated. [Free Tier FAQ](https://www.oracle.com/cloud/free/faq/)
- **Capacity.** "Out of host capacity" means a temporary lack of free shapes in the home region. The FAQ says new capacity "might take several days". Free instances must be created in the home region. [Docs](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [FAQ](https://www.oracle.com/cloud/free/faq/)
- **Upgrading to Pay As You Go** gives different capacity limits, and only usage above the free limits is charged. [FAQ](https://www.oracle.com/cloud/free/faq/)
- **Regions near Thailand.** Singapore, Singapore West, Batam and Kulai. [Regions](https://docs.oracle.com/en-us/iaas/Content/General/Concepts/regions.htm)
- **Card.** A credit card, or a debit card that works like one, is required. Prepaid, virtual, single-use and PIN debit cards are refused. [FAQ](https://www.oracle.com/cloud/free/faq/)
- **Arm.** Every container image must have an `arm64` build.

### Contabo

- **Price.** Cloud VPS 4 (4 vCPU, 8 GB, 100 GB SSD) is 6.40 EUR on a 1-month term with a 2.00 EUR setup fee, 6.08 EUR for 12 months and 5.76 EUR for 24 months. One IPv4 is included. [Plan page](https://contabo.com/en/vps/cloud-vps-core-4/)
- **Headline prices need a 24-month term.** [Pricing page](https://contabo.com/en/pricing/)
- **Singapore costs 2.50 EUR more per month.** The fee appears after choosing Region, then Asia. That gives 8.90 EUR (1 month), 8.58 EUR (12 months) or 8.26 EUR (24 months, about 302 THB). [Plan page](https://contabo.com/en/vps/cloud-vps-core-4/)
- **Latency.** The same page, opened from Thailand, showed 53 ms to Singapore and 204 ms to the EU. Singapore could be selected; the India location was marked out of stock.
- **Tax.** Prices are labelled "Including VAT", and the country list shows no VAT rate for Thailand. [Pricing page](https://contabo.com/en/pricing/)
- **Payment.** Bank transfer, credit card, PayPal or Skrill. [Terms, clause 4](https://contabo.com/en/legal/terms-and-conditions/)
- **Terraform.** `contabo_instance` accepts region `SIN`, cloud-init and terms of 1, 3, 6 or 12 months. [Provider docs](https://github.com/contabo/terraform-provider-contabo/blob/main/docs/resources/instance.md)

### OVHcloud (added)

- **Price.** VPS-1 2027 is 5.35 USD month to month, 5.08 with 6 months prepaid and 4.54 with 12 months prepaid. VPS-2 (4 vCore, 8 GB, 75 GB) is 10.00, 9.50 and 8.50. Singapore (`SGP`) is in the datacentre list. [Public catalogue API](https://ca.api.ovh.com/1.0/order/catalog/public/vps?ovhSubsidiary=ASIA), [VPS page](https://www.ovhcloud.com/asia/vps/)
- **Included.** One IPv4 and a weekly backup. Singapore has a traffic quota of 500 GB per month on VPS-1. [VPS page](https://www.ovhcloud.com/asia/vps/)
- **Sold out.** The [order page](https://www.ovhcloud.com/asia/vps/configurator/?planCode=vps-2027-model1) said "No VPS is available at the moment", and the [stock API](https://ca.api.ovh.com/1.0/vps/order/rule/datacenter?ovhSubsidiary=ASIA&planCode=vps-2027-model1) returned `out-of-stock` for every datacentre. Users reported the same in July 2026, with stock returning at random. [Community thread](https://community.ovhcloud.com/t/configurateur-vps-vps-temporairement-indisponibles/53492) (secondary, unverified)
- **Terraform.** `ovh_vps` orders the server, and the account needs a default payment method first. [Resource docs](https://github.com/ovh/terraform-provider-ovh/blob/master/docs/resources/vps.md)
- **Payment.** Credit card or PayPal. [Payment methods](https://docs.ovhcloud.com/en/guides/account-and-service-management/managing-billing-payments-and-services/manage-payment-methods)

### Tencent Cloud Lighthouse (added)

- **Price.** Linux General (2 vCPU, 4 GB, 90 GB SSD, 2.5 TB traffic) is listed at 8.50 USD per month, and the 2 GB Linux Starter at 4.20. [Product page](https://www.tencentcloud.com/products/lighthouse)
- **Region.** Singapore is in the region list. [Product page FAQ](https://www.tencentcloud.com/products/lighthouse). The price is not split by region there, and Tencent's own documents say unit prices "may vary by region". [Refund page](https://www.tencentcloud.com/document/product/1103/41406)
- **Terraform.** `tencentcloud_lighthouse_instance` supports terms from 1 month. [Resource docs](https://github.com/tencentcloudstack/terraform-provider-tencentcloud/blob/master/website/docs/r/lighthouse_instance.html.markdown)
- **Payment.** Credit or debit card. [Payment docs](https://www.tencentcloud.com/document/product/555/7425)

### Hetzner Cloud

- **Singapore is not cheap.** Per month excluding VAT: CPX12 (2 GB) 15.99 EUR, CPX22 (4 GB) 26.99 EUR, CPX32 (8 GB) 49.49 EUR. [Regular Performance](https://www.hetzner.com/cloud/regular-performance/)
- **The cheap plans are EU only.** CX23 (4 GB) 5.99 EUR, CAX11 (4 GB, Arm) 6.49 EUR, CX33 (8 GB) 8.99 EUR. All were marked "not available" with "This product is currently unavailable". [Cost-Optimized](https://www.hetzner.com/cloud/cost-optimized/)
- **Prices rose** for new orders on 15 June 2026. [Hetzner notice](https://www.hetzner.com/pressroom/standardization-and-price-adjustment-of-our-server-products/)
- **IPv4** is 0.50 EUR per month if bought separately. The plan pages have a "Price incl. IPv4" setting, so we read the prices above as including it. [Primary IPs](https://docs.hetzner.com/cloud/servers/primary-ips/overview/)
- **Payment.** Card, PayPal or SEPA. [Payment overview](https://docs.hetzner.com/general/billing-and-account-management/billing-at-hetzner/payment-overview/)

### DigitalOcean and Vultr

- **DigitalOcean.** 2 GB for 12 USD, 4 GB for 24 USD, 8 GB for 48 USD, IPv4 included. [Droplet pricing](https://www.digitalocean.com/pricing/droplets). Singapore is region `SGP1`. [Regions](https://docs.digitalocean.com/platform/regional-availability/). Cards, PayPal and others. [Payment methods](https://docs.digitalocean.com/platform/billing/manage-payment-methods/)
- **Vultr.** 2 GB for 10 USD, 4 GB for 20 USD, 8 GB for 40 USD, in stock in Singapore. [Plans API](https://api.vultr.com/v2/plans?per_page=500), [Singapore stock API](https://api.vultr.com/v2/regions/sgp/availability). Cards, PayPal and others. [Payment methods](https://docs.vultr.com/support/platform/billing/what-payment-methods-do-you-accept). Vultr's pricing page blocked automated reading, so whether IPv4 is included was not confirmed.

## Notes: Cloud Run plus managed Postgres

- **Memory.** Up to 32 GiB per instance. 1 vCPU allows up to 4 GiB and 2 vCPU up to 8 GiB. [Memory limits](https://docs.cloud.google.com/run/docs/configuring/services/memory-limits)
- **Free each month (request-based billing).** 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests. [Pricing](https://cloud.google.com/run/pricing)
- **What that buys.** Calculated from the listed Bangkok rates: about 25 hours of active time at 2 vCPU and 4 GiB, then about 0.21 USD per hour.
- **Region.** Bangkok (`asia-southeast3`) exists and is in the cheaper Tier 1. Singapore is Tier 2. [Pricing](https://cloud.google.com/run/pricing)
- **Cold start.** With no traffic the service scales to zero. An idle instance is kept for at most 15 minutes, and a new one must listen for requests within 4 minutes. The visitor waits while the container starts and the model loads into RAM, and starting time is billed. [Container contract](https://docs.cloud.google.com/run/docs/container-contract), [Pricing](https://cloud.google.com/run/pricing)
- **Where to keep a 0.5 to 2 GB model.** Google suggests the container image for models under 10 GB, and rates downloading from the internet at startup as slow and risky. [Model loading](https://docs.cloud.google.com/run/docs/configuring/services/gpu-best-practices) (written for GPU services). Files written at runtime use the instance's RAM. [Container contract](https://docs.cloud.google.com/run/docs/container-contract)
- **Image storage.** 0.5 GB is free, then about 0.10 USD per GiB per month. [Artifact Registry pricing](https://cloud.google.com/artifact-registry/pricing)
- **Avoiding the cold start is over budget.** One warm idle instance at 2 vCPU and 4 GiB is about 38.88 USD per month, calculated from the Bangkok idle rates. [Pricing](https://cloud.google.com/run/pricing)
- **The worker does not fit as it is.** With request-based billing, CPU is only allocated while a request is processed. [Billing settings](https://docs.cloud.google.com/run/docs/configuring/billing-settings). An always-on 1 vCPU and 4 GiB service is about 62 USD per month after the free allowance (calculated). The worker would need to become a Cloud Run job.
- **Redis is not included.** Upstash has a free Redis with 250 MB and 500,000 commands per month. [Upstash pricing](https://upstash.com/pricing/redis)
- **Card.** Google Cloud asks for a card or other payment method at signup. [Free program](https://docs.cloud.google.com/free/docs/free-cloud-features)

| Free database | Storage | pgvector | When idle | Singapore | Terraform provider |
|---|---|---|---|---|---|
| Neon | [1 GB per project](https://neon.com/docs/introduction/plans) | [Yes](https://neon.com/docs/extensions/pgvector) | [Suspends after 5 minutes](https://neon.com/docs/introduction/plans), cannot be turned off, 100 CU-hours per month | [Yes](https://neon.com/docs/introduction/regions) | [kislerdm/neon](https://registry.terraform.io/providers/kislerdm/neon/latest) (community, widely used), [neondatabase/neon](https://registry.terraform.io/providers/neondatabase/neon/latest) (Neon's own, latest version is a beta) |
| Supabase | [500 MB](https://supabase.com/pricing) | [Yes](https://supabase.com/docs/guides/database/extensions/pgvector) | [Paused after about a week of low activity](https://supabase.com/docs/guides/platform/free-project-pausing), restorable for 1 year | [Yes](https://supabase.com/docs/guides/platform/regions) | [supabase/supabase](https://registry.terraform.io/providers/supabase/supabase/latest) (community tier, published by Supabase) |

Neon states that no credit card is required. [Neon pricing](https://neon.com/pricing)

## Notes: Fly.io

- **Free plan.** 5 USD of usage per month once a card is added, up to 3 machines and 5 GB volumes. Going over 5 USD moves the organization to the paid plan, and the whole month is billed from the first cent. [Free plan](https://docs.fly.io/about/free-plan)
- **Price.** Calculated with the unit prices and the Singapore markup on the [pricing page](https://fly.io/docs/about/pricing/): 2 GB is 16.12 USD, 4 GB is 32.24 USD and 8 GB is 64.47 USD per 30 days. The free 5 USD covers about 110 hours per month of a 4 GB machine, before storage.
- **Sleep.** Machines can stop or suspend when idle and start on the next request. A stopped machine costs only its root disk. [Autostop](https://docs.fly.io/launch/autostop-autostart)
- **Postgres.** The Developer plan is 4 USD per month with up to 5 GB, and pgvector is supported. [Pricing](https://fly.io/docs/about/pricing/), [Managed Postgres](https://docs.fly.io/postgres)
- **IPv4.** A shared address is free, a dedicated one is 2 USD per month. [Pricing](https://fly.io/docs/about/pricing/)
- **Terraform.** The official [fly-apps/fly](https://registry.terraform.io/providers/fly-apps/fly/latest) provider was last released in June 2023, and its [repository](https://github.com/fly-apps/terraform-provider-fly) was archived on 1 March 2024. Only small community forks remain, so this option would need a script.

## Notes: Grafana Cloud

- **Free tier.** 10,000 active metric series, 50 GB of logs, 14 days of retention, 3 active users, no credit card. [Grafana pricing](https://grafana.com/pricing/)
- **Terraform.** [grafana/grafana](https://registry.terraform.io/providers/grafana/grafana/latest) (partner tier).
- **Use here.** It could replace self-hosted Grafana and Prometheus to save RAM on a 4 GB server. A small collector still has to send the metrics.

## Looked at and dropped

- **Hugging Face Spaces.** The free CPU hardware has 2 cores and 16 GB, but creating a Docker Space now needs a paid plan and the disk is not persistent. [Spaces overview](https://huggingface.co/docs/hub/spaces-overview). PRO is 9 USD per month. [Pricing](https://huggingface.co/pricing)
- **netcup.** 4 GB for 9.50 EUR monthly including 19% VAT, with Singapore as a location. Over budget, and no official Terraform provider was found. [VPS page](https://www.netcup.com/en/server/vps)
- **AWS Lightsail.** 2 GB for 12 USD and 4 GB for 24 USD. [Pricing](https://aws.amazon.com/lightsail/pricing/)
- **Alibaba Cloud Simple Application Server.** 2 vCPU and 4 GB is listed at 19 USD per month. [Pricing](https://www.alibabacloud.com/en/product/swas/pricing) (read from a search result, not the page itself)
- **Azure for Students.** 100 USD of credit per year for verified full-time students, no card, renewable while studying. [Program page](https://learn.microsoft.com/en-us/azure/education-hub/about-azure-for-students). A 4 GB Arm VM (B2pls v2) in Southeast Asia lists at 0.0424 USD per hour, about 31 USD per month before disk and IP, so the credit lasts about 3 months always on. [Retail prices API](https://prices.azure.com/api/retail/prices)
- **GitHub Student Developer Pack.** The [pack page](https://education.github.com/pack) no longer mentions DigitalOcean, so do not plan around that credit.

## Open points

1. **RAM use is unknown.** Nobody has measured the full stack with the embedding model and reranker loaded. If it does not fit in 4 GB, only Oracle and Contabo remain near the budget.
2. **Oracle A1 capacity in Singapore, Batam or Kulai** can only be learned by trying to create an instance. The home region has to be chosen first.
3. **Oracle reclaim on paid accounts.** The docs do not say whether upgrading to Pay As You Go stops idle reclaim. They also do not clearly state that a public IPv4 is free on A1.
4. **OVHcloud restock date** is unknown.
5. **Tencent Lighthouse** price, stock and included IPv4 in Singapore were not confirmed on an official price table.
6. **Hetzner CX and CAX availability** was read from the website, not from the Hetzner Console.
7. **Tax.** Whether each provider adds VAT or GST for a customer in Thailand was not confirmed. The OVHcloud catalogue shows a 9% rate for its Asia entity. With 9% added, VPS-2 prepaid goes from 8.50 to 9.27 USD and leaves the budget. VPS-1 stays inside it.
8. **Cold start time** on Cloud Run was not measured, and Google gives no figure for a CPU model of this size.
9. **Arm support** for every image and Python package in the stack has not been checked. It matters only for Oracle.
10. **Domain name cost** for the VPS options was not researched.
