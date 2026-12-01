# ruff: noqa: E501
"""Process memory readings for the sizing step (ADR-0033 sections 7, 10.1 and 14).

What is measured, exactly (ADR-0033 section 10.1 names the API; `psutil` is not installed in the M0
environment):

* `phys_footprint_lifetime_max()`: `ri_lifetime_max_phys_footprint` of this process from macOS
  `proc_pid_rusage` (flavor RUSAGE_INFO_V4), through `ctypes` on `libproc`. It is the high-water mark
  of the process's physical footprint since the process started and it includes Metal allocations.
  It never goes down. This is the registered MEMORY reading.
* `phys_footprint_current()`: `ri_phys_footprint` from the same call, the footprint now.
* `torch.mps.*` allocator readings are recorded by sizing.py as extra information only.
* `free_memory()`: parsed from the system tool `vm_stat` (pages free, speculative, inactive, purgeable).

Self-checked code only.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import os
import re
import subprocess
from typing import Any

GIB = 1024**3
RUSAGE_INFO_V4 = 4


class _RUsageInfoV4(ctypes.Structure):
    # sys/resource.h, struct rusage_info_v4 (every field after the uuid is uint64_t).
    _fields_ = [("ri_uuid", ctypes.c_uint8 * 16)] + [
        (name, ctypes.c_uint64)
        for name in (
            "ri_user_time",
            "ri_system_time",
            "ri_pkg_idle_wkups",
            "ri_interrupt_wkups",
            "ri_pageins",
            "ri_wired_size",
            "ri_resident_size",
            "ri_phys_footprint",
            "ri_proc_start_abstime",
            "ri_proc_exit_abstime",
            "ri_child_user_time",
            "ri_child_system_time",
            "ri_child_pkg_idle_wkups",
            "ri_child_interrupt_wkups",
            "ri_child_pageins",
            "ri_child_elapsed_abstime",
            "ri_diskio_bytesread",
            "ri_diskio_byteswritten",
            "ri_cpu_time_qos_default",
            "ri_cpu_time_qos_maintenance",
            "ri_cpu_time_qos_background",
            "ri_cpu_time_qos_utility",
            "ri_cpu_time_qos_legacy",
            "ri_cpu_time_qos_user_initiated",
            "ri_cpu_time_qos_user_interactive",
            "ri_billed_system_time",
            "ri_serviced_system_time",
            "ri_logical_writes",
            "ri_lifetime_max_phys_footprint",
            "ri_instructions",
            "ri_cycles",
            "ri_billed_energy",
            "ri_serviced_energy",
            "ri_interval_max_phys_footprint",
            "ri_runnable_time",
        )
    ]


def _rusage() -> _RUsageInfoV4:
    path = ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib"
    lib = ctypes.CDLL(path, use_errno=True)
    lib.proc_pid_rusage.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    lib.proc_pid_rusage.restype = ctypes.c_int
    info = _RUsageInfoV4()
    rc = lib.proc_pid_rusage(os.getpid(), RUSAGE_INFO_V4, ctypes.byref(info))
    if rc != 0:
        raise OSError(ctypes.get_errno(), "proc_pid_rusage failed")
    return info


def phys_footprint_lifetime_max() -> int:
    """Bytes: `ri_lifetime_max_phys_footprint` of this process (the ADR-0033 section 10.1 reading)."""
    return int(_rusage().ri_lifetime_max_phys_footprint)


def phys_footprint_current() -> int:
    """Bytes: `ri_phys_footprint` of this process now."""
    return int(_rusage().ri_phys_footprint)


_PAGE_RE = re.compile(r"page size of (\d+) bytes")
_LINE_RE = re.compile(r"^(Pages [A-Za-z ]+?):\s+(\d+)\.?\s*$")


def parse_vm_stat(text: str) -> dict[str, Any]:
    """Parse `vm_stat` output. Returns page size and page counts by the tool's own labels."""
    m = _PAGE_RE.search(text)
    if not m:
        raise ValueError("no page size in vm_stat output")
    pages: dict[str, int] = {}
    for line in text.splitlines():
        mm = _LINE_RE.match(line.strip())
        if mm:
            pages[mm.group(1)] = int(mm.group(2))
    return {"page_size": int(m.group(1)), "pages": pages}


def free_memory_from_vm_stat(text: str) -> dict[str, Any]:
    """Free memory in bytes from vm_stat text.

    `strict_bytes` (the reading the sizing step enforces) is free + speculative pages only.
    `available_bytes` adds inactive and purgeable pages and is recorded for the lead's information.
    """
    parsed = parse_vm_stat(text)
    ps = parsed["page_size"]
    p = parsed["pages"]
    free = p.get("Pages free", 0)
    spec = p.get("Pages speculative", 0)
    inactive = p.get("Pages inactive", 0)
    purgeable = p.get("Pages purgeable", 0)
    return {
        "page_size": ps,
        "pages_free": free,
        "pages_speculative": spec,
        "pages_inactive": inactive,
        "pages_purgeable": purgeable,
        "strict_bytes": (free + spec) * ps,
        "available_bytes": (free + spec + inactive + purgeable) * ps,
    }


def free_memory() -> dict[str, Any]:
    out = subprocess.run(["/usr/bin/vm_stat"], capture_output=True, text=True, timeout=20, check=True)
    return free_memory_from_vm_stat(out.stdout)


def gib(n: int | float) -> float:
    return float(n) / GIB
