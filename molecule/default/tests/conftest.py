"""Pytest configuration and shared fixtures for realtime.bootstrap tests."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from testinfra.host import Host


@pytest.fixture(scope="session")
def host_facts(host: Host) -> dict:
    """Return a dict of basic host facts used across test modules."""
    return {
        "distro": host.system_info.distribution.lower(),
        "hostname": host.check_output("hostname -s"),
        "timezone": host.check_output("cat /etc/timezone").strip(),
    }
