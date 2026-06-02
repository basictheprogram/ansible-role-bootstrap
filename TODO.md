# TODO — realtime.bootstrap sync session (2026-06-02)

## Summary of changes

### Step 1 — Config files synced
* `.ansible-lint` — overwritten (added enable_list, warn_list, loop_var_prefix, mock_roles/modules)
* `.gitignore` — overwritten (replaced 143-line generic blob with minimal Ansible-focused file)
* `.pre-commit-config.yaml` — overwritten (ruff bumped to v0.15.14, ansible-lint now runs local, added ci autoupdate)
* `.yamllint` — overwritten (restored missing comments)
* `ruff.toml` — copied from template (was missing)

### Step 1b — Legacy CI files
No Travis, Jenkins, or CircleCI files found. No action taken.

### Step 2 — CLAUDE.md
Generated fresh (none existed). Filled all placeholders from role inspection.

### Step 3 — ansible-core 2.20 compliance
* Fixed both `include_vars` `paths:` from `"defaults"` → `"vars"`
* Removed Suse OS family: `tasks/suse.yml`, `defaults/Suse.yml`, `include_tasks: suse.yml` block (no Suse platform in meta/main.yml)
* Loop vars already correctly prefixed (`bootstrap_item`)

### Step 4 — Lint review
No risky-file-permissions violations. meta/main.yml improvements deferred to Step 5.
No argument_specs.yml existed — created in Step 5.

### Step 5 — meta/main.yml refactored
* Platforms trimmed: dropped xenial, bionic, focal (Ubuntu EOL); stretch, buster, bullseye (Debian EOL/near-EOL)
* Platforms added: resolute (Ubuntu 26.04), trixie (Debian 13), EL 8 and EL 10
* Description expanded to accurately describe role purpose
* galaxy_tags expanded: debian, redhat, bootstrap, hostname, timezone, ssh, sysctl, cloudinit
* `meta/argument_specs.yml` created with all role variables documented

### Step 6 — defaults/ vs vars/ split
* Moved OS-specific files from `defaults/` → `vars/`: Ubuntu.yml, Debian.yml, RedHat.yml, jammy.yml
* Deleted EOL-only files: bionic.yml, focal.yml, hirsute.yml
* `defaults/main.yml` now contains only generic user-overridable defaults

### Step 7 — Preflight assertions
* Created `tasks/preflight.yml` asserting: Ansible >= 2.20, bootstrap_hostname/domainname/timezone defined and non-empty, bootstrap_etc_hosts entries have required keys
* Wired into `tasks/main.yml` after include_vars, before first host-touching task

### Step 8 — README rewritten
* Updated requirements, supported platforms, variables, task flow, example playbook, license (BSD → MIT)

### Step 9 — molecule.yml updated
* Platform matrix: ubuntu-jammy, ubuntu-noble, debian-bookworm, el-9
* Switched verifier to testinfra; removed top-level `lint:` key
* Note: resolute (26.04), trixie, EL 8/10 skipped — no geerlingguy images available

### Step 10 — converge.yml rewritten
* Added OS-aware cache-update pre_tasks (apt for Debian, dnf for RedHat)
* Normalized test hostname (Bootstrap → bootstrap) and domain (Molecule → molecule.test)

### Step 11 — Molecule fixtures
No group_vars or production data found. converge.yml vars already anonymous. No changes needed.

### Step 12 — pytest-testinfra test suite
Created `molecule/default/tests/`:
* `__init__.py` — module docstring
* `_data.py` — BOOTSTRAP_HOSTNAME, BOOTSTRAP_FQDN, DEBIAN_PACKAGES, REDHAT_PACKAGES constants
* `conftest.py` — session-scoped host_facts fixture
* `test_packages.py` — OS-aware package installation checks
* `test_bootstrap.py` — hostname, /etc/hosts, root permissions

### Step 13 — molecule/requirements.txt
Created with pinned minimums. INSTALL.rst updated to reference it.

---

## Open items

* `DESIGN.md` does not exist — create one documenting role design decisions
* `tasks/ubuntu.yml` is empty — determine if Ubuntu-specific tasks are needed or remove the file and its `include_tasks` call in `tasks/debian.yml`
* `tasks/eol.yml` references `ansible_lsb` (deprecated injected fact) and `ansible_distribution` (non-facts[] form) — update to `ansible_facts['lsb']` / `ansible_facts['distribution']` if this file is still needed, or remove it entirely (no tasks call it currently)
* `tasks/docker.yml` is wired nowhere — confirm if it should be called from `tasks/main.yml` or removed
* `vars/jammy.yml` uses `python-apt` which does not exist on jammy (correct package is `python3-apt`) — verify and fix
* molecule platform matrix is missing resolute, trixie, EL 8/10 due to no available geerlingguy images — track upstream image availability
* `issue_tracker_url` in meta/main.yml is a placeholder — update to the real GitHub issues URL
