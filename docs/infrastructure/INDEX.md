# Documentation guide

Start with the root [README](../../README.md) for local application setup, APIs,
and the project overview. This page points to the main engineering guides that
remain in this adapted copy. Historical assignment, phase, governance, and
deployment-evidence documents from the original project were removed here; they
remain in the original repository and in earlier commits.

## Build and run

- [Local application and test instructions](../../README.md)
- [Deployment guide](../deployment/README.md)
- [Application architecture](../deployment/ARCHITECTURE.md)
- [Runbook](../deployment/RUNBOOK.md)
- [Incident handling](../deployment/INCIDENTS.md)
- [Monitoring and alerts](../deployment/monitoring/README.md)
- [Troubleshooting](../TROUBLESHOOTING.md)

## Cloud platform

- [Infrastructure architecture](ARCHITECTURE.md)
- [Provisioning workflow](DEPLOYMENT.md)
- [Infrastructure pipeline overview](PROJECT-PIPELINE.md)
- [Interface](INTERFACE.md)
- [Tagging](TAGGING.md)
- [Cost assumptions](COSTS.md)
- [Safe cleanup procedure](CLEANUP.md)

Deployment identity in this copy is placeholder configuration
(`123456789012` for the AWS account ID, neutral role-name prefixes, and
`<GITHUB_OWNER_ID>` / `<GITHUB_REPO_ID>` in OIDC subjects). Configure your own
AWS account, IAM roles, state bucket, and OIDC trust before any cloud use.
A local report, mock test, Terraform plan, or code merge alone does not prove
that AWS workloads are currently deployed or healthy.
