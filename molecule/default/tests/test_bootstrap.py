"""Test core bootstrap outcomes: hostname, timezone, /etc/hosts."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._data import BOOTSTRAP_FQDN, BOOTSTRAP_HOSTNAME

if TYPE_CHECKING:
    from testinfra.host import Host


def test_hostname(host: Host) -> None:
    """Assert the short hostname matches what was set in converge.yml."""
    assert host.check_output("hostname -s") == BOOTSTRAP_HOSTNAME


def test_etc_hosts_exists(host: Host) -> None:
    """Assert /etc/hosts exists."""
    assert host.file("/etc/hosts").exists


def test_etc_hosts_contains_fqdn(host: Host) -> None:
    """Assert /etc/hosts contains an entry for the bootstrap FQDN."""
    assert BOOTSTRAP_FQDN in host.file("/etc/hosts").content_string


def test_etc_hosts_contains_hostname(host: Host) -> None:
    """Assert /etc/hosts contains an entry for the short hostname."""
    assert BOOTSTRAP_HOSTNAME in host.file("/etc/hosts").content_string


def test_root_permissions(host: Host) -> None:
    """Assert / is owned by root with mode 0755."""
    root = host.file("/")
    assert root.user == "root"
    assert root.group == "root"
    assert root.mode == 0o755
