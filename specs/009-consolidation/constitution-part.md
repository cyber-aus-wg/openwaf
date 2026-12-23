# 009 · Consolidation · Feature principles

CyberAus OpenWAF · Adopted with constitution 3.1.0 · Applies across every supported variant and published platform.

1. **Publish before assembly.** Complete application compilation, native builds, website publication, guide generation and tests outside Docker. The assembly process receives only explicitly approved runtime outputs. No source or build toolchain may enter the build context, an intermediate image or a shipped layer. Later deletion cannot cure inclusion.
2. **Prove the entire image.** Inspect inherited layers and material supplied at runtime as well as OpenWAF additions. A digest identifies content. Acceptance also requires evidence for its provenance, contents, behaviour and supported lifetime.
3. **Share decisions across interfaces.** CLI and API reuse the same services and policy decisions. Each establishes its caller independently. Reuse conveys no privilege, signing rights, host access or backup custody.
4. **Preserve isolation.** Keep public enforcement independent of private administration, identity and backup authority. A shared executable may run in multiple isolated roles. Combining binaries never justifies combining their permissions.
5. **Migrate by evidence.** Preserve application behaviour, local policy, audit delivery, recovery and existing control obligations. Refuse cutover if the final artefacts or effective permissions differ from the approved candidate.

The global constitution prevails. This addition does not itself authorise replacing management NGINX or changing support obligations. Record amendments with affected owners, linked negative tests and independent review before changing those boundaries. See the [plan](plan.md) for the decision sequence.
