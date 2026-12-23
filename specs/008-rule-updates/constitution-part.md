# 008 · Rule updates · Additional principles

CyberAus OpenWAF · Adopted with constitution 3.0.0 · Applies to the rule lifecycle in every distribution. Read with the repository constitution and [plan](plan.md).

1. **Trust has two decisions.** Authenticity of upstream bytes and approval to run a complete local candidate require separate evidence. An upstream signature never grants release authority. No automated, manual, offline or recovery path may skip either decision.
2. **Ownership survives replacement.** A provider can replace only its own approved collection. Keep local rules, exclusions, expiry, revocations and site policy outside its write scope. Treat collisions as failed changes.
3. **Effective behaviour decides.** Prove legitimate traffic and enforcement with independent origin observations before accepting a new revision. A version string, configuration check or synthetic marker alone cannot demonstrate success.
4. **One activation owner.** Use 005's durable coordination, 002 validation and 001 operations. An updater has no direct control over gateway processes, the host or Docker. Failures must never create an uninspected route.
5. **Recovery precedes automation.** Revalidate trust and eligibility at activation, restore and rollback. Never revive a revoked rule set, grant, exception or trust key through a backup.

A change to these boundaries requires an explicit decision, affected owner review, a linked requirement and a failing negative test. These principles add to existing obligations.
