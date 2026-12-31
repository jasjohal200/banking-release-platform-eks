# Troubleshooting

Common problems when running the Banking Release Platform locally, and what
to check first. Adapted for the Jas Johal portfolio version.

## Port 5101 or 5102 is already in use

Something else is already listening. Find it, stop it, or run the APIs on
different ports:

```bash
# Linux/macOS: who is on the port?
ss -ltnp | grep -E '5101|5102'   # or: lsof -i :5101
docker compose ps                # is an old Compose stack still up?
docker compose down              # stop this project's containers
```

With `dotnet run`, change `--urls http://localhost:<port>` for both APIs and
update Payment's `--AccountApi:BaseUrl` to match the Account port.

## `/health` is fine but payments return 503

This is expected behaviour when the Account API is down. `/health` only
proves the Payment process is alive; a payment needs the Account service.
The response code `account_service_unavailable` tells you the dependency,
not Payment itself, is the problem.

```bash
curl http://localhost:5101/health   # is Account actually up?
docker compose logs --tail 50 account-api payment-api
docker compose start account-api
```

Also check the base URL: inside Compose, Payment must use
`http://account-api:8080/` (the service name), not `localhost`, because
`localhost` inside a container is the container itself.

## Payment returns 422, 400 or 409

- `422`: the account exists but the payment was declined, for example an
  inactive account or an amount above the balance. Try sample account
  `ACC1001` with a small amount.
- `400`: invalid input. Amounts must be positive, at most 1,000,000, with at
  most two decimal places; currency is three uppercase letters (`USD`).
- `409`: an `Idempotency-Key` was reused with a different request body.
  Reuse the same key with the same body to replay, or pick a new key.

## Containers start but health checks fail

Compose start order does not mean the app is ready. Wait a few seconds and
check logs before assuming it is broken:

```bash
docker compose ps
docker compose logs --tail 50
curl -v http://localhost:5101/health
curl -v http://localhost:5101/ready
```

`/ready` returning `503` while `/health` passes points at storage or
migrations (PostgreSQL mode), not at the process.

## Config validator fails

```bash
python3 tools/validate_deployment_config.py
```

Each `FAIL:` line names the file and the problem, for example ingress or
messaging turned on in default `values.yaml`, a missing environment file,
invalid JSON, or a `:latest` base image. Fix the file it names; do not
delete the check. The validator is a structural sanity check only. For a
real chart render, use `helm lint` and `helm template` with Helm installed.

## Builds or tests fail locally

- Check the SDK version first: this repo pins .NET 10 via `global.json`.
  `dotnet --list-sdks` shows what is installed.
- Restore with the committed lock files:
  `dotnet restore BankingReleasePlatform.sln --locked-mode`.
- If Docker builds fail on restore, confirm you are building from the
  repository root so the build context includes the shared project.

## Still stuck

Collect the basics before escalating: exact command, full error text,
`docker compose ps`, the last 50 log lines from both services, and whether
`/health` and `/ready` pass on each API. That set answers most first-line
support questions for this platform. For incident-style handling, see
[`deployment/INCIDENTS.md`](deployment/INCIDENTS.md) and the
[runbook](deployment/RUNBOOK.md).
