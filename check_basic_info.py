
import sys
import subprocess
import platform
import os
import shutil
from datetime import datetime
import socket

def run_cmd(cmd, timeout=5):
    """运行命令并返回输出"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result.stdout.strip() if result.returncode == 0 else None
    except:
        return None

def check_network(host, port=443, timeout=3):
    """检查网络连通性"""
    try:
        socket.create_connection((host, port), timeout=timeout)
        return True
    except:
        return False

print("=" * 60)
print("环境检查")
print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 60)

# 系统信息
print(f"\n[系统]")
print(f"OS: {platform.system()} {platform.release()}")
print(f"架构: {platform.machine()}")
print(f"Python: {sys.version.split()[0]}")

# 编译器
print(f"\n[编译器]")
gcc = run_cmd("gcc --version | head -1")
nvcc = run_cmd("nvcc --version | tail -1")
print(f"GCC: {gcc or '未找到'}")
print(f"NVCC: {nvcc or '未找到'}")

# 路径
print(f"\n[路径]")
print(f"Conda: {run_cmd('which conda') or '未找到'}")
print(f"Docker: {run_cmd('which docker') or '未找到'}")
print(f"HF_HOME: {os.environ.get('HF_HOME', '未设置')} (默认: ~/.cache/huggingface)")
print(f"缓存: ~/.cache")

# 磁盘空间
print(f"\n[磁盘]")
total, used, free = shutil.disk_usage("/")
print(f"根目录: {free // (2**30)}G 可用 / {total // (2**30)}G 总计")
home_cache = os.path.expanduser("~/.cache")
if os.path.exists(home_cache):
    cache_size = run_cmd(f"du -sh {home_cache} 2>/dev/null | cut -f1") or "未知"
    print(f"缓存占用: {cache_size}")

# Python包
print(f"\n[Python包]")
for pkg, imp in [("torch", "torch"), ("flash-attn", "flash_attn"), ("vllm", "vllm")]:
    try:
        m = __import__(imp)
        ver = getattr(m, "__version__", "未知")
        print(f"{pkg}: {ver}")
    except:
        print(f"{pkg}: 未安装")

# GPU
print(f"\n[GPU]")
try:
    import torch
    cuda_avail = torch.cuda.is_available()
    print(f"CUDA可用: {cuda_avail}")
    if cuda_avail:
        print(f"CUDA版本: {torch.version.cuda}")
        print(f"GPU数量: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            total_mem = props.total_memory / (1024**3)
            print(f"  GPU{i}: {props.name}, {total_mem:.1f}G显存")
except Exception as e:
    print(f"PyTorch未安装或检查失败")

# 网络
print(f"\n[网络]")
print(f"GitHub: {'✓' if check_network('github.com') else '✗'}")
print(f"HuggingFace: {'✓' if check_network('huggingface.co') else '✗'}")
print(f"Google: {'✓' if check_network('google.com') else '✗'}")
