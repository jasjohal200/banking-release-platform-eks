#!/usr/bin/env python3
"""Offline structural checks for the Helm, Compose and monitoring config.

Uses only the Python standard library so it can run anywhere, including a
support engineer's laptop without Helm, Docker or cloud credentials. It is a
sanity check, not a replacement for `helm lint` / `helm template` or for
`docker compose config`.
"""

import json
import re
import sys
from pathlib import Path

REQUIRED_PATHS = [
    "compose.yaml",
    "helm/banking/Chart.yaml",
    "helm/banking/values.yaml",
    "helm/banking/values.schema.json",
    "helm/banking/environments/dev.yaml",
    "helm/banking/environments/stage.yaml",
    "helm/banking/environments/uat.yaml",
    "helm/banking/environments/prod.yaml",
    "apps/Account.Api/Dockerfile",
    "apps/Payment.Api/Dockerfile",
    "docs/deployment/monitoring/grafana-dashboard.json",
]


def _read(root, relative):
    return (root / relative).read_text(encoding="utf-8")


def _section_flag(text, section, key):
    """Return the boolean value of `key` directly under a top-level section."""
    in_section = False
    for line in text.splitlines():
        if re.match(rf"^{re.escape(section)}:\s*$", line):
            in_section = True
            continue
        if in_section:
            if line and not line[0].isspace():
                break
            match = re.match(rf"^\s+{re.escape(key)}:\s*(true|false)\s*$", line)
            if match:
                return match.group(1) == "true"
    return None


def validate_repo(root):
    """Return a list of human-readable problems; empty means the checks pass."""
    root = Path(root)
    errors = []

    for relative in REQUIRED_PATHS:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")
    if errors:
        return errors

    chart = _read(root, "helm/banking/Chart.yaml")
    if not re.search(r"^apiVersion:\s*v2\s*$", chart, re.M):
        errors.append("Chart.yaml: apiVersion must be v2")
    if not re.search(r"^name:\s*banking\s*$", chart, re.M):
        errors.append("Chart.yaml: name must be banking")
    if not re.search(r"^version:\s*\d+\.\d+\.\d+\s*$", chart, re.M):
        errors.append("Chart.yaml: version must look like x.y.z")

    values = _read(root, "helm/banking/values.yaml")
    for key in ("replicaCount", "images", "resources", "ingress", "messaging"):
        if not re.search(rf"^{key}:", values, re.M):
            errors.append(f"values.yaml: missing top-level key {key}")
    match = re.search(r"^replicaCount:\s*(\d+)\s*$", values, re.M)
    if not match or int(match.group(1)) < 1:
        errors.append("values.yaml: replicaCount must be an integer >= 1")
    # Safe defaults: nothing public or messaging-related turns on by accident.
    for section in ("ingress", "messaging"):
        for key in ("enabled", "approved"):
            if _section_flag(values, section, key) is not False:
                errors.append(
                    f"values.yaml: {section}.{key} must default to false"
                )

    for yaml_path in sorted((root / "helm").rglob("*.yaml")):
        if "\t" in yaml_path.read_text(encoding="utf-8"):
            errors.append(f"{yaml_path.relative_to(root)}: tab characters in YAML")

    for relative in (
        "helm/banking/values.schema.json",
        "docs/deployment/monitoring/grafana-dashboard.json",
    ):
        try:
            json.loads(_read(root, relative))
        except json.JSONDecodeError as exc:
            errors.append(f"{relative}: invalid JSON ({exc})")

    compose = _read(root, "compose.yaml")
    for service in ("account-api", "payment-api"):
        if not re.search(rf"^\s+{service}:\s*$", compose, re.M):
            errors.append(f"compose.yaml: missing service {service}")
    for port in ("127.0.0.1:5101:8080", "127.0.0.1:5102:8080"):
        if port not in compose:
            errors.append(f"compose.yaml: expected loopback port mapping {port}")
    if compose.count("read_only: true") < 2:
        errors.append("compose.yaml: both services should use read_only: true")
    if "no-new-privileges:true" not in compose:
        errors.append("compose.yaml: expected no-new-privileges security option")

    for relative in ("apps/Account.Api/Dockerfile", "apps/Payment.Api/Dockerfile"):
        for line in _read(root, relative).splitlines():
            if line.startswith("FROM") and ":latest" in line:
                errors.append(f"{relative}: base image must not use :latest")

    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = Path(argv[0]) if argv else Path(__file__).resolve().parents[1]
    errors = validate_repo(root)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"{len(errors)} problem(s) found")
        return 1
    print("PASS: deployment config structure looks sane")
    return 0


if __name__ == "__main__":
    sys.exit(main())
