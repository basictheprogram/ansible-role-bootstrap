# TODO — realtime.bootstrap

Items flagged during the ansible-sync-role sessions (2026-08-19 and
2026-12-10) that are not resolved. Resolved on 2026-12-10 and removed
from this list: deleting `tasks/eol.yml`, `tasks/docker.yml` and the
empty `tasks/ubuntu.yml` (and its `include_tasks`), and dropping the
never-implemented `bootstrap_locale` from the docs.

## Uncommitted work that is not part of the sync

These were already modified in the working tree before the sync and were
left alone. Commit them separately from the sync changes:

* `tasks/debian.yml` and `meta/argument_specs.yml` — tolerate sysctls the
  host kernel refuses inside an LXC container
* `vars/jammy.yml` — `python-apt` becomes `python3-apt`
* `.pre-commit-config.yaml` — the commented-out `jumanjihouse` hooks were
  removed (kept on purpose; it differs from the template)

## Behavior changes made by the sync (call out in the commit)

* **Preflight now fails on unsupported OS families.** A host whose
  `os_family` is neither Debian nor RedHat used to get a partial
  bootstrap (hostname, timezone, `/etc/hosts`, no packages); it now
  fails in preflight. Breaking for any consumer that ran the role
  against, for example, SUSE.
* **`tasks/redhat.yml` notified `python3`, but the handler listens on
  `Python3`.** On EL the play failed with "requested handler 'python3'
  was not found" whenever the `dnf` task changed something. Fixed by
  matching the name.
* **`bootstrap_fqdn` now has a default** of
  `bootstrap_hostname.bootstrap_domainname`, as `meta/argument_specs.yml`
  already claimed. Previously omitting it failed in the `/etc/hosts`
  task. Consumers that set it are unaffected.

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
  * `templates/etc/timezone.j2` — duplicates what
    `community.general.timezone` already does. Recommend removing.
  * `templates/etc/default/locale.j2` — needs `bootstrap_locale`, which
    no longer exists. Wiring it in means a new `bootstrap_locale`
    default, a `template:` task to `/etc/default/locale` and a test.
  * `files/00docker-defaults` — apt `Install-Suggests "false"`. Wiring it
    in means a `copy:` task to `/etc/apt/apt.conf.d/00docker-defaults`
    on Debian-family hosts.
* **Unused variables in `vars/`:** `ssh_host_keys_dir`,
  `ssh_client_config_file`, `ssh_server_config_file` and
  `ssh_host_rsa_key_size` (`Debian.yml`, `Ubuntu.yml`, `jammy.yml`), and
  `end_of_life: false` in `RedHat.yml`. Nothing reads them.
* **`vars/jammy.yml` installs `ntp`**, while the other releases install
  `chrony`. Intentional?
* **`tasks/redhat.yml` sets `ansible_distribution_release`** with
  `set_fact`, and nothing reads it afterwards. Probably dead.
* **`LICENSE` is missing**, although `meta/main.yml` and the README say
  MIT. Add one with the right copyright holder and year (not invented
  here).
* **`ansible.cfg` is tracked** with `debug=True`, `keep_remote_files=True`
  and `/workspace/...` paths. `debug=True` floods `ansible-lint` output.

## Test and CI gaps

* **No CI.** The role has no `.github/` workflow, so molecule has never
  run in CI (and local molecule runs are not allowed). Everything below
  is unverified until it does. When adding CI, add `mock_modules` entries
  to `.ansible-lint` for `ansible.posix.sysctl`,
  `community.general.alternatives` and `community.general.timezone`, as
  the docker_nginx role does; the shared file only mocks docker and
  windows modules.
* **`test_etc_hosts_contains_fqdn` may fail under Docker.** The role
  skips the `/etc/hosts` update when `virtualization_type` is `docker`
  (the file is bind-mounted), yet the test asserts the FQDN is in it.
  Check on the first CI run.
* **Timezone assertion** — add `test_timezone`. `conftest.py`'s
  `host_facts` fixture reads `/etc/timezone`, which does not exist on EL,
  and no test uses the fixture. A portable check is that `/etc/localtime`
  resolves to `/usr/share/zoneinfo/America/Chicago`.
* **Not exercised by `converge.yml`:** `bootstrap_etc_hosts` (the bind
  mount makes it fail under Docker), `sysctl_conf`,
  `bootstrap_python_alternatives`, the cloud-init edits, and the new
  `bootstrap_fqdn` default (`converge.yml` sets it explicitly).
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
