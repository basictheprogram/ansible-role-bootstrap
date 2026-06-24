"""Test that OS-appropriate packages are installed by realtime.bootstrap."""

from __future__ import annotations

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


@pytest.mark.parametrize("pkg", sorted(DEBIAN_PACKAGES | REDHAT_PACKAGES))
def test_package_installed(host: Host, pkg: str) -> None:
    """Assert that the OS-appropriate package is installed."""
    expected = _expected_packages(host)
    if pkg not in expected:
        pytest.skip(f"{pkg} not expected on {host.system_info.distribution}")
    assert host.package(pkg).is_installed


@pytest.mark.parametrize("pkg", sorted(EXTRA_PACKAGES))
def test_extra_package_installed(host: Host, pkg: str) -> None:
    """Assert bootstrap_packages_extra is merged in and installed on every host."""
    assert host.package(pkg).is_installed
