# Gateway policy sources

| Folder | Content |
| --- | --- |
| `baseline/` | Local CyberAus settings and behaviour probes. The upstream Core Rule Set comes from the pinned image and is not copied here. |
| `test-only/` | The synthetic marker rule (ID 100001). Refused by the validator unless a test allows it. |

A deployable policy is a signed bundle built from these folders with
`deploy/gateway/validation/bundle.py`. No signing key or signed bundle is kept
in the repository. Every local blocking rule needs a `deny` probe.
