# Feature 006 tests

Run `tests/006-wizard/run.sh`. The xUnit cases are in
`tests/administration/CyberAus.OpenWAF.Tests/Setup/`.

`fixtures/draft/v1/` holds synthetic drafts with their expected reason codes, and
`fixtures/projection.json` the refusals of a candidate. Their content digests were
computed with Python, apart from the C# that checks them.

Evidence logs go to `evidence/` here. Git and container builds ignore that folder;
keep paths relative and never put site data in it.
