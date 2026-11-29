import errno
import subprocess

import pytest

from ocforge.build import smbios


def test_macserial_exec_failure_gives_clear_error(monkeypatch):
    def fake_run(*args, **kwargs):
        raise OSError(errno.ENOEXEC, "Exec format error", "/opt/macserial.linux")

    monkeypatch.setattr(smbios.subprocess, "run", fake_run)
    with pytest.raises(RuntimeError, match="couldn't run macserial.*x86-64"):
        smbios._run_macserial("/opt/macserial.linux", "iMac18,3")


def test_macserial_parses_output(monkeypatch):
    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout="C02ABCDEF123 | C02ABCDEF123FGH45\n", stderr="")

    monkeypatch.setattr(smbios.subprocess, "run", fake_run)
    assert smbios._run_macserial("macserial", "iMac18,3") == ("C02ABCDEF123", "C02ABCDEF123FGH45")
