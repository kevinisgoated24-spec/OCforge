import pytest

from ocforge.media import write


@pytest.mark.parametrize("dev, part1", [
    ("/dev/sdb", "/dev/sdb1"),
    ("/dev/sdab", "/dev/sdab1"),
    ("/dev/nvme0n1", "/dev/nvme0n1p1"),
    ("/dev/mmcblk0", "/dev/mmcblk0p1"),
])
def test_linux_partition_names(dev, part1):
    assert write._linux_part(dev, 1) == part1


@pytest.mark.parametrize("dev", ["/dev/sdb", "/dev/nvme0n1", "/dev/mmcblk0"])
def test_linux_disk_check_accepts_whole_disks(dev):
    write._linux_disk_check(dev)


@pytest.mark.parametrize("dev", [
    "/dev/sdb1",          # a partition, not a whole disk
    "/dev/sd",            # no disk letter
    "/dev/sd1",           # digits are never a disk name here
    "/dev/nvme0n1p1",
    "/dev/sda; rm -rf /",
    "/tmp/sdb",
    "sdb",
    "",
])
def test_linux_disk_check_refuses_everything_else(dev):
    with pytest.raises(write.MediaError, match="refusing"):
        write._linux_disk_check(dev)


def test_unmount_dual_uses_nvme_partition_names(monkeypatch):
    calls = []
    monkeypatch.setattr(write.sys, "platform", "linux")
    monkeypatch.setattr(write.subprocess, "run", lambda argv, **kw: calls.append(argv))
    write.unmount_dual("/dev/nvme0n1")
    assert calls == [["umount", "/dev/nvme0n1p1"], ["umount", "/dev/nvme0n1p2"]]
