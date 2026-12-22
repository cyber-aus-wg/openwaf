# The test VM

> **Who is this for?** OpenWAF **developers** only. If you are installing
> OpenWAF to protect your own web server, you do not need this page and nothing
> here runs on your appliance. It is a development and testing tool.

## What it is

The test VM is a small, throwaway Debian 13 computer that runs inside your own
machine. Developers use it as a stand-in for the real OpenWAF appliance host,
so they can try things that would be unsafe or impossible on their own
workstation.

## Why developers need it

OpenWAF is more than a set of containers. Parts of it configure the host
itself, and those parts can only be proven on a real machine with its own
kernel, firewall and boot sequence:

| What is being tested | Why a container is not enough |
| --- | --- |
| Blocking unapproved programs (execution policy) | It acts on the whole machine's kernel, which a container shares with your workstation |
| Audit records of what ran | There is one audit system per kernel |
| Firewall rules for the host and for Docker's forwarded traffic | They need a host that runs Docker itself |
| Behaviour after a reboot or a kernel update | A container restart is not a reboot |
| Installing onto, and restoring onto, a clean machine | It needs a machine that starts empty |

Everything else, including the gateway, the management portal and monitoring,
runs in ordinary containers and does not need the VM.

The VM is disposable by design. Break it, put it back to new in seconds, or
delete it. Your own machine is never changed by what happens inside it.

## Set it up

From the repository root, on a Linux x86_64 machine:

```bash
tools/setup-vm.sh
```

That one command does three things, and asks before either step that needs
`sudo`:

1. Installs the virtual machine software (QEMU) if it is missing.
2. Lets your user run fast, hardware-accelerated virtual machines.
3. Downloads Debian 13 (about 450 MB, once), then creates and starts the VM.

Allow five minutes the first time. Run it again whenever you like; it skips
what is already done.

## Use it

```bash
tools/replica.sh ssh                 # open a shell inside the VM
tools/replica.sh ssh sudo apt update # or run a single command
tools/replica.sh copy ./deploy /tmp/ # copy files in
tools/replica.sh reset               # back to a freshly installed machine
tools/replica.sh reboot              # a real reboot, and wait until it is back
tools/replica.sh stop                # stop it for the day
tools/replica.sh up                  # start it again
tools/replica.sh status              # see what is going on
```

Inside the VM you are the user `openwaf` and `sudo` needs no password. It is a
plain Debian 13 install. Docker and OpenWAF are **not** pre-installed, so
installer and clean-machine tests begin from the real starting point.

Save your place before something risky, and come back to it afterwards:

```bash
tools/replica.sh snapshot before-update
tools/replica.sh reset before-update
```

## Remove it

```bash
tools/remove-vm.sh          # delete the VM, keep the downloaded Debian image
tools/remove-vm.sh --all    # delete every test VM and the downloaded image
```

## Good to know

- **It is private to your machine.** Nothing outside your computer can reach
  the VM. To reach a service inside it from your own machine, name the ports
  when you first create it:

  ```bash
  REPLICA_FORWARDS=8443:443 tools/setup-vm.sh
  curl -k https://127.0.0.1:8443/
  ```

  Ports are fixed when the VM is created. To change them, remove it and set it
  up again.

- **You can have more than one.** Give each a name and its own port:

  ```bash
  REPLICA_NAME=second REPLICA_SSH_PORT=2223 tools/setup-vm.sh
  REPLICA_NAME=second tools/replica.sh ssh
  ```

- **It lives outside the repository**, in `~/.cache/openwaf/replica/`, so its
  disk and keys can never be committed by accident.

- **It is not a customer network.** The VM proves how the appliance host
  behaves. Checks that need separate client, management and application
  machines belong to commissioning at a real site.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `hardware acceleration NOT AVAILABLE` | Run `tools/setup-vm.sh` and answer yes to step 2. The VM still works without it, only slowly. |
| `port 2222 is in use` | Use another port: `REPLICA_SSH_PORT=2223 tools/setup-vm.sh`. |
| `no SSH after ...s` | Run `tools/remove-vm.sh`, then `tools/setup-vm.sh` again. The message names a boot log if you want to look. |
| `did not match its pinned checksum` | The download was incomplete or altered and nothing was kept. Run `tools/setup-vm.sh` again; if it repeats, stop and report it. |
| `This machine does not use apt` | Install QEMU, `qemu-img`, `cloud-localds` and an SSH client with your own package manager, then run `tools/setup-vm.sh` again. |
