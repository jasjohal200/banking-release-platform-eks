# Banking Release Platform on AWS EKS

> **Project contributors:** Jas Johal (@jasjohal200) and Earlier Contributor (@earlier-contributor). **Original repository:** [earlier-contributor/BankingReleasePlatform-AWS-EKS](https://github.com/earlier-contributor/BankingReleasePlatform-AWS-EKS).

A fictional banking release platform built to practise the work behind
application support, production support and junior DevOps roles: two .NET
APIs, containers, Kubernetes deployment with Helm, Terraform-managed AWS
infrastructure, CI/CD gates, monitoring and incident runbooks. All customers,
accounts and payments are made up. No real money moves.

> **Repository notes:** Earlier commit history is preserved in this repository.
> This portfolio copy includes this README, an offline
> deployment-config validator with tests and CI
> ([`tools/validate_deployment_config.py`](tools/validate_deployment_config.py)),
> a [troubleshooting guide](docs/TROUBLESHOOTING.md), and updated owner
> labels for this version. The application, Terraform, Helm chart and
> remaining project documents come from the original repository, with historical
> assignment and deployment records removed and deployment identity replaced
> by placeholders in this adapted copy.

## What it does

- **Account API** serves fictional sample accounts and validates whether a
  payment amount can be taken from an account.
- **Payment API** calls the Account API, records the simulated payment
  decision, supports idempotency keys, and returns `503` with a clear error
  code when the Account service is unavailable.
- Both APIs expose `/health` (process is alive), `/ready` (storage is ready)
  and `/metrics` (Prometheus format).
- The same services run locally with Docker Compose, and are packaged for
  Amazon EKS with the Helm chart in [`helm/banking`](helm/banking).
- Terraform under [`infra/`](infra) describes the AWS side (networking, EKS,
  ECR, data, IAM prerequisites), and GitHub Actions workflows under
  [`.github/workflows`](.github/workflows) cover build, validation, publish,
  deploy and rollback. Cloud deployment is gated and approval-based and is
  not live from this copy; deployment identity is placeholder configuration
  (see the documentation map note below).

## Architecture

```mermaid
flowchart LR
    Client[Client / smoke script] -->|HTTP :5102| Payment[Payment API]
    Client -->|HTTP :5101| Account[Account API]
    Payment -->|validate account| Account
    Payment -. optional, gated .-> SQS[SQS via transactional outbox]
    Account -. optional .-> DB[(PostgreSQL)]
    Payment -. optional .-> DB
```

Locally, Compose puts both APIs on one private network and only exposes
loopback ports `5101` and `5102` on your machine. In Kubernetes, the Helm
chart runs both services with private service discovery, resource requests
and limits, and safe defaults: ingress and messaging are **disabled and
unapproved** until someone deliberately turns them on.

## Run it locally

Prerequisites: Docker with Compose v2, or the .NET 10 SDK. Free ports
`5101` and `5102`.

With Docker Compose (from the repository root):

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps
curl http://localhost:5101/health
curl http://localhost:5102/health
curl http://localhost:5101/api/accounts
curl -X POST http://localhost:5102/api/payments \
  -H "Content-Type: application/json" \
  -d '{"accountId":"ACC1001","amount":25,"currency":"USD"}'
docker compose down
```

Expected: both health checks return `Healthy`, and the payment returns
HTTP 200 with `"status": "simulated"`.

Without Docker, run each API in its own terminal:

```bash
dotnet run --project apps/Account.Api -- --urls http://localhost:5101
dotnet run --project apps/Payment.Api -- --urls http://localhost:5102 \
  --AccountApi:BaseUrl http://localhost:5101/
```

## Checks you can run anywhere

The adapted version adds an offline validator that needs only Python 3.12,
no Docker, Helm or cloud account. It checks the Helm chart metadata, safe
defaults in `values.yaml` (ingress/messaging off), environment files, JSON
validity, Compose loopback ports and hardening options, and that base images
do not use `:latest`:

```bash
python3 tools/validate_deployment_config.py
python3 -m unittest discover -s tools/tests -v
```

The existing .NET test suite (needs the .NET SDK):

```bash
dotnet restore BankingReleasePlatform.sln --locked-mode
dotnet test BankingReleasePlatform.sln -c Release --no-restore
```

## Skills demonstrated

- **Application / production support:** health vs readiness endpoints, clear
  error codes (`400`/`404`/`409`/`422`/`503`), idempotency, dependency
  failure behaviour, logs and metrics, incident runbooks.
- **Cloud support / IT operations:** AWS EKS, ECR, IAM roles and OIDC,
  environment promotion (dev, stage, uat, main), monitoring and alerts.
- **Junior DevOps:** Docker and Compose hardening (read-only filesystem, no
  capabilities, no privilege escalation), Helm values per environment,
  Terraform modules, GitHub Actions CI/CD with approval gates, rollback
  procedures, and offline config validation in CI.

## Documentation map

Start with the engineering documentation that remains in this adapted copy:

| Topic | Document |
| --- | --- |
| Architecture overview | [`docs/architecture.md`](docs/architecture.md) |
| Deployment architecture | [`docs/deployment/ARCHITECTURE.md`](docs/deployment/ARCHITECTURE.md) |
| Day-to-day runbook | [`docs/deployment/RUNBOOK.md`](docs/deployment/RUNBOOK.md) |
| Incident handling | [`docs/deployment/INCIDENTS.md`](docs/deployment/INCIDENTS.md) |
| Monitoring and alerts | [`docs/deployment/monitoring/README.md`](docs/deployment/monitoring/README.md) |
| Infrastructure index | [`docs/infrastructure/INDEX.md`](docs/infrastructure/INDEX.md) |
| Troubleshooting (adapted) | [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) |

Historical assignment, phase, governance, and deployment-evidence documents
from the original project were removed in this adapted copy; they remain in
the original repository and in earlier commits here. Deployment identity is
placeholder configuration: `123456789012` stands in for the AWS account ID
(the AWS documentation example account), role names use neutral `banking-` /
`cloudops-` prefixes, and GitHub OIDC subjects use `<GITHUB_OWNER_ID>` /
`<GITHUB_REPO_ID>`. Configure your own AWS account, IAM roles, state bucket,
and OIDC trust before running any cloud workflow; do not deploy as-is.

## Troubleshooting

See [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) for the common
local problems: ports already in use, Payment returning `503`, health
passing while payments fail, and config validation failures.

## Notes and limits

- This is a training/lab platform with fictional data, not a real banking
  system. There is no customer authentication and no real ledger.
- AWS resources are not created by running anything in this README. Cloud
  steps in the original docs require explicit approval and an AWS account.
