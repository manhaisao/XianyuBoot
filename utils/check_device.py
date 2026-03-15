"""
ADB 设备诊断工具
用于检测模拟器连接状态和可用端口
"""
import subprocess
import os
import re


def check_adb_status():
    """检查 ADB 状态"""
    print("=" * 60)
    print("ADB 设备诊断工具")
    print("=" * 60)
    
    # 1. 查找 ADB
    adb_paths_to_try = [
        r"G:\XianyuBoot\platform-tools\adb.exe",
        "adb"
    ]
    
    adb_path = None
    for path in adb_paths_to_try:
        try:
            if path == "adb":
                result = subprocess.run(
                    ["adb", "version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                if result.returncode == 0:
                    adb_path = "adb"
                    print(f"✓ 使用系统 ADB: {path}")
                    break
            else:
                if os.path.exists(path):
                    result = subprocess.run(
                        [path, "version"],
                        capture_output=True,
                        text=True,
                        timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    if result.returncode == 0:
                        adb_path = path
                        print(f"✓ 使用项目 ADB: {path}")
                        break
        except Exception as e:
            continue
    
    if not adb_path:
        print("✗ 未找到可用的 ADB")
        return
    
    print()
    
    # 2. 检查 ADB 版本
    try:
        result = subprocess.run(
            [adb_path, "version"],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        print("ADB 版本信息:")
        print(result.stdout)
    except Exception as e:
        print(f"✗ 获取 ADB 版本失败：{e}")
    
    print()
    
    # 3. 列出已连接设备
    print("当前已连接的设备:")
    try:
        result = subprocess.run(
            [adb_path, "devices"],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        print(result.stdout)
        
        # 分析设备列表
        lines = result.stdout.strip().split('\n')
        connected_devices = []
        for line in lines[1:]:  # 跳过标题行
            if '\tdevice' in line:
                device_id = line.split('\t')[0]
                connected_devices.append(device_id)
        
        if connected_devices:
            print(f"\n✓ 发现 {len(connected_devices)} 个已连接设备:")
            for device in connected_devices:
                print(f"  - {device}")
                
                # 如果是本地端口，尝试识别模拟器类型
                if '127.0.0.1:' in device or 'localhost:' in device:
                    port = device.split(':')[-1]
                    print(f"    端口：{port}")
                    
                    # 根据端口判断模拟器类型
                    if port.startswith('62'):
                        print(f"    类型：可能是夜神模拟器 (Nox)")
                    elif port.startswith('55'):
                        print(f"    类型：可能是雷电模拟器 (LDPlayer)")
                    elif port.startswith('75'):
                        print(f"    类型：可能是 MuMu 模拟器")
                    else:
                        print(f"    类型：未知")
        else:
            print("✗ 没有发现已连接的 Android 设备")
            
    except Exception as e:
        print(f"✗ 获取设备列表失败：{e}")
    
    print()
    
    # 4. 尝试连接常见模拟器端口
    common_nox_ports = ['62001', '62025', '62049', '62073']
    print("尝试连接常见夜神模拟器端口:")
    
    for port in common_nox_ports:
        host_port = f"127.0.0.1:{port}"
        try:
            print(f"\n  尝试连接 {host_port}...")
            result = subprocess.run(
                [adb_path, "connect", host_port],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            output = result.stdout + result.stderr
            if "connected" in output.lower() or "already connected" in output.lower():
                print(f"    ✓ 成功连接到 {host_port}")
            elif "refused" in output.lower() or "拒绝" in output.lower():
                print(f"    ✗ 连接被拒绝 (端口 {port} 未监听)")
            else:
                print(f"    ? 响应：{output.strip()}")
                
        except Exception as e:
            print(f"    ✗ 连接失败：{e}")
    
    print()
    print("=" * 60)
    print("诊断完成")
    print("=" * 60)
    print()
    print("建议:")
    print("1. 如果模拟器已启动但未连接，请在模拟器设置中开启 ADB 调试")
    print("2. 夜神模拟器通常在设置 > 开发者选项中开启 ADB")
    print("3. 如果端口不对，请确认模拟器实际使用的端口号")
    print("4. 可以尝试重启模拟器和 ADB 服务")


if __name__ == "__main__":
    check_adb_status()
