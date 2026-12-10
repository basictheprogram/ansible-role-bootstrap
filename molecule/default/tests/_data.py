"""Shared test constants for realtime.bootstrap molecule tests."""

from __future__ import annotations

# Hostname and domain set in converge.yml
BOOTSTRAP_HOSTNAME = "bootstrap"
BOOTSTRAP_DOMAINNAME = "molecule.test"
BOOTSTRAP_FQDN = f"{BOOTSTRAP_HOSTNAME}.{BOOTSTRAP_DOMAINNAME}"
BOOTSTRAP_TIMEZONE = "America/Chicago"
BOOTSTRAP_LOCALE = "en_US.UTF-8"

# Packages expected on Debian/Ubuntu hosts
DEBIAN_PACKAGES = frozenset(
    [
        "git-core",
        "iptables",
        "ssh",
    ]
)

# Packages expected on RedHat/EL hosts
REDHAT_PACKAGES = frozenset(
    [
        "git-core",
        "iptables",
        "openssh-server",
    ]
)

# Packages set via bootstrap_packages_extra in converge.yml; expected on
# every host regardless of OS family
EXTRA_PACKAGES = frozenset(
    [
        "tmux",
    ]
)

_REDHAT_DISTROS = frozenset(
    [
        "rocky",
        "almalinux",
        "rhel",
        "centos",
    ]
)
