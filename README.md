# realtime.bootstrap

Bootstrap Linux hosts: set hostname, timezone, `/etc/hosts` entries, install
base packages, apply sysctl tweaks, and configure cloud-init hostname
preservation. Supports Ubuntu (jammy, noble, resolute), Debian (trixie),
and EL 9/10 (RHEL/Rocky/Alma).

## Requirements

Ansible core >= 2.20. The `ansible.posix` and `community.general`
collections are required (declared in `requirements.yml`); install with:

```
ansible-galaxy collection install -r requirements.yml
```

## Supported Platforms

| OS     | Versions                                       |
|--------|------------------------------------------------|
| Ubuntu | jammy (22.04), noble (24.04), resolute (26.04) |
| Debian | trixie (13)                                    |
| EL     | 9, 10                                          |

## Role Variables

Variables in `defaults/main.yml` are user-overridable:

```yaml
bootstrap_packages: []         # packages to install (OS defaults loaded from vars/)
bootstrap_packages_extra: []   # extra packages to install alongside OS defaults
bootstrap_fqdn: "{{ bootstrap_hostname }}.{{ bootstrap_domainname }}"  # FQDN for /etc/hosts
sysctl_conf: {}                 # dict of sysctl key/value pairs to apply
```

Variables that must be set by the consumer (no defaults):

```yaml
bootstrap_hostname: "host0"
bootstrap_domainname: "domain.com"
bootstrap_timezone: "America/Chicago"
```

Optional variables:

```yaml
# Debian and Ubuntu only: written to /etc/default/locale as LANG. When unset
# the locale is left alone. The locale must already be generated on the host.
bootstrap_locale: "en_US.UTF-8"

bootstrap_etc_hosts:
  - hostname: "host1.domain.com"
    address: "192.168.100.1"

bootstrap_python_alternatives:
  name: python
  link: /usr/bin/python
  path: /usr/bin/python3
  priority: 50
```

### OS-specific package defaults (vars/)

OS-specific package lists are loaded at runtime via `include_vars` +
`first_found` from `vars/`. The lookup order is: distribution release
codename → distribution name → OS family → `main.yml` fallback. These
are not intended for user override — set `bootstrap_packages_extra` in
your inventory to add packages on top of the OS defaults. Setting
`bootstrap_packages` directly replaces the OS defaults entirely; don't
reference `bootstrap_packages` in its own definition (e.g.
`"{{ bootstrap_packages + [...] }}"`) — it causes infinite template
recursion since Ansible resolves the name against itself.

| File              | Loaded for                  |
|-------------------|-----------------------------|
| `vars/jammy.yml`  | Ubuntu 22.04 (Jammy)        |
| `vars/Ubuntu.yml` | All other Ubuntu releases   |
| `vars/Debian.yml` | All Debian releases         |
| `vars/RedHat.yml` | All EL releases             |
| `vars/main.yml`   | Fallback (empty)            |

## Task Flow

1. **Gather OS vars** — load OS-specific package lists from `vars/`, then
   merge in `bootstrap_packages_extra`
2. **Preflight** — assert Ansible >= 2.20, the OS family is Debian or
   RedHat, required variables are defined, and `bootstrap_etc_hosts`
   entries have `hostname` and `address` keys
3. **Set hostname** — via `ansible.builtin.hostname`
4. **OS family tasks** — `debian.yml` or `redhat.yml`; installs packages,
   handles cloud-init tweaks, sets the default locale when
   `bootstrap_locale` is set, sets python3 alternatives (Debian/Ubuntu),
   applies sysctl (Debian)
5. **Set timezone** — via `community.general.timezone`
6. **Update /etc/hosts** — adds the bootstrap host entry and any entries
   from `bootstrap_etc_hosts`

## Dependencies

None.

## Example Playbook

```yaml
- hosts: servers
  become: true
  roles:
    - role: realtime.bootstrap
      vars:
        bootstrap_hostname: "myhost"
        bootstrap_domainname: "example.com"
        bootstrap_timezone: "America/Chicago"
```

## License

MIT

## Author Information

[Bob Tanner](https://github.com/basictheprogram)
