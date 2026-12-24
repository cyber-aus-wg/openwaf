# Windows test host: synthetic IIS origin (002 verification track)

Status: implementer-run. Not independently verified. This is not Goat, not Trex and not the SC-002-03 comparison.

## What it is

A synthetic origin under IIS on the Windows Server 2025 test host, used to exercise the 002 control sequence and to produce IIS first-point records and origin receipts. It holds one synthetic record (`Alive` to `Eaten`, with revision and handler invocation count). It has no production data.

It is bound to `127.0.0.1:18080` only. The Windows firewall has no rule for that port, and a connection from the workstation timed out. The scheduled session runs as SYSTEM on the host and calls the origin on loopback.

## What it is not

- Goat is not built. `/git/goat` has no code yet (features 100 to 103 are Ready and unassigned), so no authenticated Goat API runs on the host.
- Trex is not present in the workspace.
- No OpenWAF path is involved. The session is origin-only.
- No independent verifier has read these records.

## Files

| File | Purpose |
| --- | --- |
| `tests/protection/windows/kit/origin/synthetic-origin.ashx` | The synthetic origin handler (`state`, `reset`, `eat`) |
| `tests/protection/windows/kit/setup.ps1` | Creates app pool, site and ACLs. Refuses to replace an existing site |
| `tests/protection/windows/kit/session.ps1` | Control sequence, run by the scheduled session. Writes `session-result.json`, `clock.json`, the IIS W3C log and the origin receipts |
| `tests/protection/windows/kit/teardown.ps1` | Removes site, app pool, scheduled task and `C:\owf-test` |
| `tests/protection/windows/run.py` | Workstation driver: `kit`, `run setup`, `run teardown`, `session RUN_ID`, `export RUN_ID` |
| `tests/protection/windows/sanitise.py` | Replaces host identifiers before evidence leaves the host |

The driver reads the host from `OWF_WIN_TARGET` and the replacement pairs from `OWF_WIN_SANITISE` (KEY=VALUE lines). Neither is stored in the repository.

## Sequence (session.ps1)

1. Clock: local UTC, time-service status and an NTP offset sample.
2. `state` (control), `reset`, marked `eat` (`X-Owf-Marker`), `state`, `reset`, unmarked `eat`, `state`, `reset`.
3. Origin receipts: exactly one per `eat` request ID.
4. IIS W3C log: polls up to 180 s until every request ID appears in `cs-uri-query` (`rid=`), and records the delay.

## Procedure

```sh
export OWF_WIN_TARGET='<user>@<windows-test-host>'
export OWF_WIN_SANITISE=$(printf '<address>=<windows-test-host>\n<host-name>=<windows-test-host>\n<account>=<test-admin>')
cd tests/protection/windows
python3 -I run.py kit
python3 -I run.py run setup
python3 -I run.py session <RUN_ID>    # registers a one-off task two minutes ahead, waits, exports sanitised evidence
python3 -I run.py run teardown        # before finishing: removes the site, pool, task and folder
python3 -I -m unittest discover -s tests/protection/windows -p 'test_*.py'
```

Evidence is written to `evidence/002-protection/windows/<RUN_ID>/sanitised/` (git-ignored).

## Host preparation recorded on 2026-12-24

- The host clock was about 19 hours ahead of UTC. `w32tm /resync` refused the correction as too large. The clock was then set from the HTTP Date header and resynchronised with `time.windows.com`. Afterwards the offset was about +0.003 s to +0.5 s. The before and after output is in `evidence/002-protection/windows/clock-correction.txt`; the session clock record is `clock.json` in each run folder.
- IIS 10 and ASP.NET 4.5 were already installed. The `OpenWAF-Core` and `OpenWAF-Framework` app pools and the folder `C:\inetpub\openwaf` were already present and were not touched.
