# TODO — realtime.bootstrap

Items flagged during the ansible-sync-role sessions (2026-08-19 and
2026-12-10) that are not resolved. Resolved on 2026-12-10 and removed
from this list: deleting `tasks/eol.yml`, `tasks/docker.yml` and the
empty `tasks/ubuntu.yml`, `templates/etc/timezone.j2`, the unused `ssh_*`
and `end_of_life` variables and `vars/jammy.yml` (Ubuntu 22.04 support
dropped), and wiring in `bootstrap_locale` (including generating it). Added the `LICENSE`, the CI
workflow and Dependabot.

## Behavior changes made since the last release (call out when releasing)

* **Preflight now fails on unsupported OS families.** A host whose
  `os_family` is neither Debian nor RedHat used to get a partial
  bootstrap (hostname, timezone, `/etc/hosts`, no packages); it now
  fails in preflight. Breaking for any consumer that ran the role
  against, for example, SUSE.
* **Ubuntu 22.04 (jammy) is no longer supported or tested.** Its
  release-specific vars file is gone, so a jammy host gets the
  `vars/Ubuntu.yml` package list (chrony, no ntp, no deborphan, no
  locales). Breaking.
* **Docker containers keep the hostname Docker gave them.** The
  `Set hostname` task now has the same `virtualization_type != docker`
  guard as the `/etc/hosts` update, because Docker bind-mounts
  `/etc/hostname` and the task failed with "Device or resource busy".
  No change on VMs, bare metal or LXC.
* **`tasks/redhat.yml` notified `python3`, but the handler listens on
  `Python3`.** On EL the play failed with "requested handler 'python3'
  was not found" whenever the `dnf` task changed something. Fixed by
  matching the name.
* **`bootstrap_fqdn` now has a default** of
  `bootstrap_hostname.bootstrap_domainname`, as `meta/argument_specs.yml`
  already claimed. Previously omitting it failed in the `/etc/hosts`
  task. Consumers that set it are unaffected.
* **`bootstrap_locale` is a new optional variable with no default.** On
  Debian and Ubuntu, setting it installs the `locales` package,
  generates the locale and writes `LANG=<value>` to `/etc/default/locale`;
  unset leaves the locale alone, so existing hosts are unchanged. Decide
  later whether it should default to something (for example
  `en_US.UTF-8`); a default would install `locales` and rewrite
  `/etc/default/locale` on every existing host.

## Decide later

* **Seven handlers are never notified by this role:** Update tzdata,
  Restart sshguard, Reload sshguard, Reload sshd, Restart sshd, Delete
  ssh host keys, Reconfigure openssh server. Kept because a consumer's
  playbook or another role may notify them by name; removing them is a
  breaking change. Remove in a major release once confirmed unused.
* **Unreferenced templates and files** (no task uses any of them):
  * `templates/dump_variables.j2`, `templates/dumpall.j2` — debug dumps
    of all hostvars and environment. Wiring them in would write secrets
    to disk, so it would need a `dest`, `mode: "0600"` and `no_log`.
    Recommend removing.
  * `files/00docker-defaults` — apt `Install-Suggests "false"`. Wiring it
    in means a `copy:` task to `/etc/apt/apt.conf.d/00docker-defaults`
    on Debian-family hosts.
* **`tasks/redhat.yml` sets `ansible_distribution_release`** with
  `set_fact`, and nothing reads it afterwards. Probably dead.
* **`ansible.cfg` is tracked** with `debug=True`, `keep_remote_files=True`
  and `/workspace/...` paths. `debug=True` floods `ansible-lint` output.
  The CI workflow overrides `ANSIBLE_COLLECTIONS_PATH` and `ANSIBLE_DEBUG`
  because of it.
* **`.ansible-lint` differs from the template** by the `mock_modules`
  entries for `ansible.posix.sysctl`, `community.general.alternatives` and
  `community.general.timezone`. The CI lint job has only ansible-core, so
  they are needed there. Consider adding such entries to the template
  mechanism instead of editing each role's copy.

## Test and CI gaps

* **CI passes** (run 48609543387: lint plus 5 platforms on ansible-core
  2.20 and latest; converge, idempotence and verify). Molecule runs only
  in CI; local runs are not allowed.
* **Under Docker the role skips the hostname and `/etc/hosts` tasks**
  (both files are bind-mounted). The molecule platforms set
  `hostname: bootstrap.molecule.test` instead, so the hostname and FQDN
  tests check what Docker wrote, not what the role did. The role's own
  hostname and `/etc/hosts` logic is therefore not exercised by CI. Test
  it on a VM or LXC host if it changes.
* **Timezone assertion** — add `test_timezone`. `conftest.py`'s
  `host_facts` fixture reads `/etc/timezone`, which does not exist on EL,
  and no test uses the fixture. A portable check is that `/etc/localtime`
  resolves to `/usr/share/zoneinfo/America/Chicago`.
* **Not exercised by `converge.yml`:** `bootstrap_etc_hosts` (the bind
  mount makes it fail under Docker), `sysctl_conf`,
  `bootstrap_python_alternatives`, the cloud-init edits, the hostname
  task, and the `bootstrap_fqdn` default (`converge.yml` sets it explicitly).
* **`molecule/default/verify.yml`** is the placeholder "Example
  assertion" playbook and is unused with the testinfra verifier.

## Template and skill defects (not this role)

* `roles/_template/.gitignore` is not in sorted order, so it fails the
  template's own `file-contents-sorter` hook. The first `pre-commit` run
  in this role reordered the same nine lines of `.gitignore` (no rule
  added or removed), so it now differs from the template by order only.
  Sort the template's copy so synced roles stop getting this rewrite.
* `assets/molecule-requirements.txt` in the ansible-sync-role skill is
  not in the order the `file-contents-sorter` pre-commit hook expects
  (`molecule-plugins[docker]` before `molecule`, `pytest-testinfra`
  before `pytest`), so copying it verbatim makes the hook fail and
  rewrite it. Fix the asset's order.
* The ansible-sync-role skill never creates a `LICENSE`, a CI workflow or
  a Dependabot config, and it does not flag a platform that is close to
  its end of life (only one already past it).
