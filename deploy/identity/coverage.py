#!/usr/bin/env python3
"""Build the authentication coverage report (IAM-10, TEST-IAM-10, T021).

    coverage.py --register deploy/identity/access-paths.yaml \
                --proxy deploy/management/nginx.conf.template \
                --output deploy/identity/authentication-coverage.json

One entry per declared user class and service combination, judged by
access_paths.check(). Paths listed under `open:` have no policy this
feature can state; they are reported uncovered with their owner, never
as covered. Exit 0 when the register and proxy agree, 1 on findings,
2 on unreadable input.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import access_paths  # noqa: E402


def build(register, proxy):
    findings = access_paths.check(register, proxy)
    entries = []
    for path in register["paths"]:
        entry = {key: path.get(key) for key in
                 ("id", "kind", "userClass", "dataSensitivity", "provider", "mfa",
                  "assurance", "enforcement", "routes")}
        entry["covered"] = not any(f.endswith(f" {path['id']}") or f.split(" ", 1)[-1] in path.get("routes", [])
                                   for f in findings)
        entries.append(entry)
    return {"generatedFrom": "deploy/identity/access-paths.yaml + "
                            "deploy/management/nginx.conf.template",
            "findings": findings, "entries": entries,
            "open": [{"id": path["id"], "owner": path["owner"], "covered": False}
                     for path in register.get("open", [])]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--register", required=True)
    parser.add_argument("--proxy", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        import yaml
        report = build(yaml.safe_load(Path(args.register).read_text()),
                       Path(args.proxy).read_text())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    Path(args.output).write_text(json.dumps(report, indent=2) + "\n")
    return 0 if not report["findings"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
