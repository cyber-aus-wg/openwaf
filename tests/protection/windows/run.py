"""Drive the synthetic IIS origin on the Windows test host over SSH.

Environment (never stored in this repository):
  OWF_WIN_TARGET    user@address of the Windows test host (key-based SSH)
  OWF_WIN_SANITISE  KEY=VALUE lines replacing host identifiers in exported evidence

Commands:
  kit                  copy kit/ to C:\\owf-test\\kit
  run SCRIPT           run kit/SCRIPT.ps1 on the host (setup, teardown)
  session RUN_ID       register the isolated scheduled session, wait, export sanitised evidence
  export RUN_ID        copy and sanitise an existing run folder
"""
import base64
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
LAB_PREFIX = "".join(["10", ".11", ".22", "."])
EVIDENCE = os.path.join(REPO, "evidence", "002-protection", "windows")
SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=15"]


def target():
    value = os.environ.get("OWF_WIN_TARGET", "")
    if not value:
        sys.exit("OWF_WIN_TARGET is not set")
    return value


def encoded(script):
    return base64.b64encode(script.encode("utf-16-le")).decode()


def ps(script, timeout=600):
    command = "powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand " + encoded(script)
    result = subprocess.run(["ssh", *SSH_OPTS, target(), command],
                            capture_output=True, text=True, timeout=timeout)
    return result.returncode, result.stdout, result.stderr


def ps_file(script_name, *args):
    arg_text = " ".join(args)
    command = (f"powershell -NoProfile -ExecutionPolicy Bypass -File C:\\owf-test\\kit\\{script_name}.ps1 {arg_text}")
    return subprocess.run(["ssh", *SSH_OPTS, target(), command],
                          capture_output=True, text=True, timeout=900)


def copy_kit():
    code, out, err = ps("New-Item -ItemType Directory -Force -Path C:\\owf-test | Out-Null")
    if code:
        sys.exit(f"mkdir failed: {err}")
    result = subprocess.run(["scp", "-r", *SSH_OPTS, os.path.join(HERE, "kit"), f"{target()}:C:/owf-test/"],
                            capture_output=True, text=True, timeout=300)
    if result.returncode:
        sys.exit(f"scp failed: {result.stderr}")
    print("kit copied to C:\\owf-test\\kit")


def register_session(run_id, minutes=2):
    script = f"""
$ErrorActionPreference = 'Stop'
$at = (Get-Date).AddMinutes({minutes})
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\\owf-test\\kit\\session.ps1 -RunId {run_id}'
$trigger = New-ScheduledTaskTrigger -Once -At $at
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName 'owf-test-session' -Action $action -Trigger $trigger -Principal $principal -Force | Out-Null
Write-Output ('registered for ' + $at.ToString('o'))
"""
    code, out, err = ps(script)
    if code:
        sys.exit(f"register failed: {err}")
    print(out.strip())


def wait_for_session(timeout=900):
    deadline = time.time() + timeout
    while time.time() < deadline:
        code, out, err = ps("$t = Get-ScheduledTask -TaskName 'owf-test-session'; $i = Get-ScheduledTaskInfo -TaskName 'owf-test-session'; "
                            "Write-Output ($t.State.ToString() + ' ' + $i.LastTaskResult + ' ' + $i.LastRunTime.ToString('o'))")
        line = out.strip()
        print("session state:", line)
        parts = line.split()
        if len(parts) >= 2 and parts[0] != "Running" and parts[1] != "267011":
            return int(parts[1])
        time.sleep(15)
    sys.exit("session did not finish in time")


def export(run_id):
    if not os.environ.get("OWF_WIN_SANITISE"):
        sys.exit("OWF_WIN_SANITISE is not set; refusing to export unsanitised evidence")
    raw = os.path.join(EVIDENCE, run_id, "raw")
    out_dir = os.path.join(EVIDENCE, run_id, "sanitised")
    shutil.rmtree(os.path.join(EVIDENCE, run_id), ignore_errors=True)
    os.makedirs(raw)
    result = subprocess.run(["scp", "-r", *SSH_OPTS, f"{target()}:C:/owf-test/evidence/{run_id}/.", raw],
                            capture_output=True, text=True, timeout=300)
    if result.returncode:
        sys.exit(f"scp failed: {result.stderr}")
    shutil.copytree(raw, out_dir)
    sys.path.insert(0, HERE)
    from sanitise import sanitise_text
    mapping = dict(line.split("=", 1) for line in os.environ["OWF_WIN_SANITISE"].splitlines() if "=" in line)
    # Any other lab-network address in the access log is a client, not the origin.
    mapping.setdefault(LAB_PREFIX, "<lab-client>.")
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(sanitise_text(text, mapping))
    shutil.rmtree(raw)
    print("sanitised export:", out_dir)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    command = argv[1]
    if command == "kit":
        copy_kit()
    elif command == "run":
        result = ps_file(argv[2])
        sys.stdout.write(result.stdout)
        sys.stderr.write(result.stderr)
        return result.returncode
    elif command == "session":
        run_id = argv[2]
        register_session(run_id)
        code = wait_for_session()
        print("session exit code:", code)
        export(run_id)
        return 0 if code == 0 else 1
    elif command == "export":
        export(argv[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
