#######################################################################################################################
# Title: proc_guard.py
# Written by: Jesse Harris (with Claude assistance)
# Version: shared; copied unchanged from IBR_Test_Tool\proc_guard.py (via MOD_PSSE 04_GUI_V1)
# Purpose: Tie run_suite worker subprocesses to the GUI's lifetime.
# Notes:   A worker that outlives the GUI keeps PSS®E's handles on the staged DYR/PLB
#          files in MODELs\_temp open, so every later run fails with PermissionError
#          when it tries to rewrite them.  Popen children are independent on Windows,
#          so this module (a) puts each worker in a Job Object marked
#          KILL_ON_JOB_CLOSE, which makes the OS kill them if the GUI dies for any
#          reason -- including Task Manager or a crash -- and (b) exposes
#          terminate_all() so a wedged run can be aborted in place.
#          Both Test Runners use it (each gui/app.py registers its workers).
#          PSLF app: PSLF is the worker's child, so it is in the job too; runs that leave PSLF open for you
#          (Inspect Case, State Estimation with Leave PSLF open) are not registered (gui/app.py).
#######################################################################################################################
import ctypes
import os
from ctypes import wintypes

_IS_WINDOWS = os.name == "nt"

JobObjectExtendedLimitInformation = 9
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
PROCESS_TERMINATE = 0x0001
PROCESS_SET_QUOTA = 0x0100

_workers = []   # Popen objects from this session
_job = None     # job handle, kept open for the life of the process
_job_failed = False


class _IO_COUNTERS(ctypes.Structure):
    _fields_ = [("ReadOperationCount", ctypes.c_ulonglong),
                ("WriteOperationCount", ctypes.c_ulonglong),
                ("OtherOperationCount", ctypes.c_ulonglong),
                ("ReadTransferCount", ctypes.c_ulonglong),
                ("WriteTransferCount", ctypes.c_ulonglong),
                ("OtherTransferCount", ctypes.c_ulonglong)]


class _JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD)]


class _JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", _IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


def _get_job():
    """Create (once) a job object whose closure kills every process assigned to it."""
    global _job, _job_failed
    if _job is not None or _job_failed:
        return _job

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    handle = k32.CreateJobObjectW(None, None)
    if not handle:
        _job_failed = True
        print(f"[proc_guard] Warning: CreateJobObject failed ({ctypes.get_last_error()}); "
              f"workers will only be reaped on a clean GUI close.")
        return None

    info = _JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not k32.SetInformationJobObject(handle, JobObjectExtendedLimitInformation,
                                       ctypes.byref(info), ctypes.sizeof(info)):
        err = ctypes.get_last_error()
        k32.CloseHandle(handle)
        _job_failed = True
        print(f"[proc_guard] Warning: SetInformationJobObject failed ({err}); "
              f"workers will only be reaped on a clean GUI close.")
        return None

    _job = handle
    return _job


def register(proc):
    """Track a worker subprocess and bind its lifetime to this process."""
    _workers[:] = [p for p in _workers if p.poll() is None]
    _workers.append(proc)

    if not _IS_WINDOWS:
        return
    job = _get_job()
    if job is None:
        return

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = wintypes.HANDLE
    hproc = k32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_TERMINATE, False, proc.pid)
    if not hproc:
        print(f"[proc_guard] Warning: could not open worker {proc.pid} to bind it "
              f"({ctypes.get_last_error()}).")
        return
    try:
        if not k32.AssignProcessToJobObject(job, hproc):
            print(f"[proc_guard] Warning: could not bind worker {proc.pid} to job "
                  f"({ctypes.get_last_error()}).")
    finally:
        k32.CloseHandle(hproc)


def any_alive():
    """True if a worker from this session is still running."""
    return any(p.poll() is None for p in _workers)


def terminate_all(timeout=5):
    """Kill any worker still running, so it releases its DYR/PLB handles.
    Returns the number of workers that were actually terminated."""
    killed = 0
    for proc in list(_workers):
        if proc.poll() is not None:
            continue
        print(f"[proc_guard] Terminating worker {proc.pid}...")
        try:
            proc.terminate()
            proc.wait(timeout=timeout)
            killed += 1
        except Exception:
            try:
                proc.kill()
                killed += 1
            except Exception as e:
                print(f"[proc_guard] Warning: could not kill worker {proc.pid}: {e}")
    _workers[:] = [p for p in _workers if p.poll() is None]
    return killed
