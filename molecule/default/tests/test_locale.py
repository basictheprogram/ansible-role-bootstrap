"""Test that bootstrap_locale is written to /etc/default/locale."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from ._data import _REDHAT_DISTROS, BOOTSTRAP_LOCALE

if TYPE_CHECKING:
    from testinfra.host import Host


def test_default_locale(host: Host) -> None:
    """Assert /etc/default/locale sets LANG on Debian and Ubuntu hosts."""
    if host.system_info.distribution.lower() in _REDHAT_DISTROS:
        pytest.skip("/etc/default/locale is only managed on Debian and Ubuntu")
    assert f"LANG={BOOTSTRAP_LOCALE}" in host.file("/etc/default/locale").content_string
