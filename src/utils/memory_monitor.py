# -*- coding: utf-8 -*-
import ctypes
from ctypes import wintypes

# 定义 Windows API 结构体
class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ('cb', wintypes.DWORD),
        ('PageFaultCount', wintypes.DWORD),
        ('PeakWorkingSetSize', ctypes.c_size_t),
        ('WorkingSetSize', ctypes.c_size_t),
        ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
        ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
        ('PagefileUsage', ctypes.c_size_t),
        ('PeakPagefileUsage', ctypes.c_size_t),
    ]

# 加载 Windows 库
try:
    psapi = ctypes.WinDLL('psapi.dll')
    kernel32 = ctypes.WinDLL('kernel32.dll')
    
    # 设置函数参数类型，避免 64 位下参数传递错误
    psapi.GetProcessMemoryInfo.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
        wintypes.DWORD
    ]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
except Exception:
    psapi = None
    kernel32 = None

def get_memory_usage() -> str:
    """获取当前进程内存占用（MB）"""
    if not psapi or not kernel32:
        return "N/A"

    # 获取当前进程句柄
    # GetCurrentProcess 返回的是一个伪句柄 (0xFFFFFFFFFFFFFFFF)，不需要 CloseHandle
    process = kernel32.GetCurrentProcess()
    
    counters = PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)

    # 获取内存信息
    if psapi.GetProcessMemoryInfo(process, ctypes.byref(counters), counters.cb):
        # WorkingSetSize 是当前占用的物理内存 (字节)
        memory_mb = counters.WorkingSetSize / (1024 * 1024)
        return f"{memory_mb:.2f} MB"
    
    # 如果失败，获取错误码（可选调试用）
    # err = kernel32.GetLastError()
    # return f"Error({err})"
    return "Error"
