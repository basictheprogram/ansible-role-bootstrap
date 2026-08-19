# TODO — realtime.bootstrap

Items flagged during the ansible-sync-role session (2026-08-19) that were
not resolved in this session.

## Requires manual action (sandbox limitation)

* **Delete `tasks/eol.yml`** — orphaned dead code targeting CentOS 6 /
  Python 2.6 (both long past EOL). User chose to delete. The sandbox
  could not remove mounted files; delete manually:
  `git rm tasks/eol.yml`

* **Delete `tasks/docker.yml`** — orphaned dead code running `locale-gen`
  for Docker containers; never included from `tasks/main.yml`. User chose
  to delete:
  `git rm tasks/docker.yml`

## Test coverage gaps

* **Timezone assertion** — `conftest.py`'s `host_facts` fixture already
  captures the timezone (`cat /etc/timezone`) but no test asserts it.
  Add a `test_timezone` function to `test_bootstrap.py` asserting
  `host_facts["timezone"] == BOOTSTRAP_TIMEZONE`. Note: `cat /etc/timezone`
  works on Debian/Ubuntu; on EL, use `timedatectl show --property=Timezone`
  or check `/etc/localtime` symlink target instead.

## Decide later

* **`tasks/ubuntu.yml`** — file exists and is reachable from `debian.yml`
  line 66 but is empty (just `---`). Either populate it with
  Ubuntu-specific tasks or remove the `include_tasks: ubuntu.yml` call
  from `debian.yml` and delete the empty file.
