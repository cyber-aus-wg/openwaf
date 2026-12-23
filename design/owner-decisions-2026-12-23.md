# Owner decisions of 2026-12-23

References such as "review.md Q8c" or "review.md H-13" point to a review working
paper that the owner removed. These are the decisions taken from it. Q1 was
answered no and is handled by the owner; every other question was answered yes.

| Question | Item | Decision |
| --- | --- | --- |
| Q2 | H-07 | Automated independent verifier ([amendment](constitution-amendment-verification.md)) |
| Q3 | H-01 | `main` takes only commits that passed every suite and the verifier in CI |
| Q4 | H-06 | Constitution 3.0.0 and 3.1.0 accepted |
| Q5 | H-08 | The owner may accept scoped, expiring exceptions; agents never |
| Q6 | H-04 | Existing author address stays, future commits use the no-reply address; `artwork/` is outside the MIT grant; the group mark is approved |
| Q7 | H-05 | Indemnity section removed from the disclaimer |
| Q8 | H-12 | FR-009-12 and FR-009-14 deferred; linux/amd64 only; Alpine: newest stable with at least 12 months of support, pinned by digest; budgets: no measure more than 10 per cent worse than a frozen baseline, memory growth under 5 per cent in a six-hour soak |
| Q9 | H-13 | Rule source is the official CRS release listing and archive only; bounds of four times the current archive and 120 seconds |
| Q10 | H-17 | The coordinating agent session is the integration owner for shared files |
| Q11 | H-21 | Site readiness is reported separately from build readiness |
| Q12 | H-18 | R5 confirmed: read-only, no-network identity database read |

Also adopted: H-10 (malformed signed limits are offered as absent), H-13 (LTS end
date 2027-07-01, backoff up to the six-hour interval, Current stays manual).
