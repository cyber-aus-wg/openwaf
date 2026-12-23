# Gateway policy sources

| Folder | Content |
| --- | --- |
| `baseline/` | Local CyberAus settings and behaviour probes. The upstream Core Rule Set is staged from the pinned image into the read-only mount `/opt/openwaf/upstream` (`deploy/gateway/upstream/stage.py`) and is not copied here. |
| `test-only/` | The synthetic marker rule (ID 100001). Refused by the validator unless a test allows it. |

A deployable policy is a signed bundle built from these folders with
`deploy/gateway/validation/bundle.py`. No signing key or signed bundle is kept
in the repository. Every local blocking rule needs a `deny` probe.

Optional `limits` (owner-approved `defaults` and `maximums`) are passed to
`bundle.py build --limits FILE` and signed with the rest of `settings.json`.
`limits.template.json` is the shape to fill in: its values are `null`, so a
bundle built from it is refused as `LIMITS`. Fill a copy outside the repository.
`docs/protection/README.md` describes the schema. The shipped folders set none.
