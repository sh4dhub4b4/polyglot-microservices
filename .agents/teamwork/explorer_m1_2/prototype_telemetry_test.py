import sys
import subprocess
import tempfile
import time
from pathlib import Path
from dataclasses import dataclass

@dataclass
class ExecResult:
    stdout: str = ""
    stderr: str = ""
    returncode: int = -1
    memory_usage_kb: float = 0.0

def measure_process_memory_kb(proc: subprocess.Popen) -> float:
    """Measure peak process memory in KB across Windows, POSIX, or fallback."""
    if sys.platform == "win32":
        try:
            import ctypes
            import ctypes.wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ('cb', ctypes.wintypes.DWORD),
                    ('PageFaultCount', ctypes.wintypes.DWORD),
                    ('PeakWorkingSetSize', ctypes.c_size_t),
                    ('WorkingSetSize', ctypes.c_size_t),
                    ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
                    ('QuotaPagedPoolUsage', ctypes.c_size_t),
                    ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
                    ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                    ('PagefileUsage', ctypes.c_size_t),
                    ('PeakPagefileUsage', ctypes.c_size_t),
                ]

            pmc = PROCESS_MEMORY_COUNTERS()
            pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
            if hasattr(proc, "_handle") and proc._handle:
                res = ctypes.windll.psapi.GetProcessMemoryInfo(int(proc._handle), ctypes.byref(pmc), pmc.cb)
                if res and pmc.PeakWorkingSetSize > 0:
                    return round(pmc.PeakWorkingSetSize / 1024.0, 2)
        except Exception:
            pass
    else:
        try:
            import resource
            ru = resource.getrusage(resource.RUSAGE_CHILDREN)
            if ru.ru_maxrss > 0:
                scale = 1024.0 if sys.platform == "darwin" else 1.0
                return round(ru.ru_maxrss / scale, 2)
        except Exception:
            pass

    return 0.0

def run_proc(*args, stdin_input: str = "", timeout: int = 10) -> ExecResult:
    extra = {}
    if sys.platform == "win32":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        extra["startupinfo"] = si
        extra["creationflags"] = subprocess.CREATE_NO_WINDOW

    proc = subprocess.Popen(
        args,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        **extra,
    )
    try:
        stdout, stderr = proc.communicate(input=stdin_input, timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise

    mem_kb = measure_process_memory_kb(proc)
    return ExecResult(
        stdout=stdout or "",
        stderr=stderr or "",
        returncode=proc.returncode if proc.returncode is not None else -1,
        memory_usage_kb=mem_kb,
    )

def test_telemetry():
    print("[*] Testing Python execution telemetry...")
    py_code = "import sys\nx = [0] * 500000\nprint(len(x))"
    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "test.py"
        src.write_text(py_code)
        res = run_proc("python", str(src))
        print(f"    Python output: {res.stdout.strip()}, rc: {res.returncode}, memory_kb: {res.memory_usage_kb} KB")
        assert res.returncode == 0
        assert res.memory_usage_kb > 1000.0, "Expected memory > 1MB"

    print("[*] Testing C++ execution telemetry...")
    cpp_code = "#include <iostream>\n#include <vector>\nint main(){ std::vector<int> v(200000, 1); std::cout << v.size(); return 0; }"
    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "test.cpp"
        exe = Path(tmpdir) / "test.exe"
        src.write_text(cpp_code)
        c_res = run_proc("g++", "-std=c++17", "-O2", "-o", str(exe), str(src))
        assert c_res.returncode == 0
        r_res = run_proc(str(exe))
        print(f"    C++ output: {r_res.stdout.strip()}, rc: {r_res.returncode}, memory_kb: {r_res.memory_usage_kb} KB")
        assert r_res.returncode == 0
        assert r_res.memory_usage_kb > 500.0, "Expected memory > 500KB"

    print("[+] All execution telemetry tests passed successfully!")

if __name__ == "__main__":
    test_telemetry()
