"""Test that bootstrap_locale is generated and made the default."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from ._data import _REDHAT_DISTROS, BOOTSTRAP_LOCALE

if TYPE_CHECKING:
    from testinfra.host import Host


def _skip_on_redhat(host: Host) -> None:
    if host.system_info.distribution.lower() in _REDHAT_DISTROS:
        pytest.skip("bootstrap_locale is only applied on Debian and Ubuntu")


def test_default_locale(host: Host) -> None:
    """Assert /etc/default/locale sets LANG on Debian and Ubuntu hosts."""
    _skip_on_redhat(host)
    assert f"LANG={BOOTSTRAP_LOCALE}" in host.file("/etc/default/locale").content_string


def test_locale_generated(host: Host) -> None:
    """Assert the locale exists, not just that LANG names it."""
    _skip_on_redhat(host)
    # locale -a prints names normalized, e.g. en_US.UTF-8 becomes en_US.utf8
    name = BOOTSTRAP_LOCALE.replace("UTF-8", "utf8")
    assert name in host.check_output("locale -a").split()
