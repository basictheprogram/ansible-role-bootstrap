"""Test that OS-appropriate packages are installed by realtime.bootstrap."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from ._data import _REDHAT_DISTROS, DEBIAN_PACKAGES, EXTRA_PACKAGES, REDHAT_PACKAGES

if TYPE_CHECKING:
    from testinfra.host import Host


def _expected_packages(host: Host) -> frozenset[str]:
    distro = host.system_info.distribution.lower()
    if distro in _REDHAT_DISTROS:
        return REDHAT_PACKAGES
    return DEBIAN_PACKAGES


def _is_installed(host: Host, name: str) -> bool:
    """Return True if an installed package is called, or provides, ``name``.

    apt and dnf both install by a package's name or by a virtual name it
    provides (git-core on Debian, iptables on EL), and the package database
    only lists real names, so ``host.package(name)`` alone gives false
    negatives for those.
    """
    if host.system_info.distribution.lower() in _REDHAT_DISTROS:
        return host.run("rpm -q --whatprovides %s", name).rc == 0
    listing = host.check_output("dpkg-query -W -f='${db:Status-Abbrev} ${Package},${Provides}\\n'")
    for line in listing.splitlines():
        if line.startswith("ii") and name in re.findall(r"[a-z0-9][a-z0-9+.-]*", line[3:]):
            return True
    return False


@pytest.mark.parametrize("pkg", sorted(DEBIAN_PACKAGES | REDHAT_PACKAGES))
def test_package_installed(host: Host, pkg: str) -> None:
    """Assert that the OS-appropriate package is installed."""
    expected = _expected_packages(host)
    if pkg not in expected:
        pytest.skip(f"{pkg} not expected on {host.system_info.distribution}")
    assert _is_installed(host, pkg)


@pytest.mark.parametrize("pkg", sorted(EXTRA_PACKAGES))
def test_extra_package_installed(host: Host, pkg: str) -> None:
    """Assert bootstrap_packages_extra is merged in and installed on every host."""
    assert _is_installed(host, pkg)
