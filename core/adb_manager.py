"""
ADB 设备管理工具类
负责通过 ADB 连接和管理 Android 设备
"""
import subprocess
import os
import traceback
from pathlib import Path
from utils.logger import logger
from utils.config_manager import ConfigManager


class AdbManager:
    """ADB 管理器"""
    
    def __init__(self):
        self.config = ConfigManager()
        self.adb_path = None
        self.connected_devices = []
    
    def find_adb(self):
        """
        查找 ADB 可执行文件
        :return: ADB 路径，如果找不到返回 None
        """
        # 1. 优先使用项目中的 platform-tools 目录（完整的 ADB 平台工具）
        project_platform_tools = Path(__file__).parent.parent / "platform-tools"
        if project_platform_tools.exists():
            adb_exe = project_platform_tools / "adb.exe"
            if adb_exe.exists():
                logger.info(f"使用项目 platform-tools 中的 ADB: {adb_exe}")
                self.adb_path = str(adb_exe)
                return self.adb_path
        
        # 2. 尝试系统环境变量中的 adb (完整的 ADB 平台工具)
        try:
            result = subprocess.run(
                ["adb", "version"],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            if result.returncode == 0:
                logger.info("使用系统环境变量中的 ADB (推荐)")
                self.adb_path = "adb"
                return self.adb_path
        except Exception as e:
            logger.debug(f"系统 ADB 不可用：{e}")
        
        # 3. 尝试常见的夜神模拟器 ADB 路径 (模拟器自带的完整 ADB)
        common_adb_paths = [
            r"D:\ProgramFiles\Nox\Nox\bin\nox_adb.exe",
            r"C:\ProgramFiles\Nox\Nox\bin\nox_adb.exe",
            r"D:\Program Files\Nox\Nox\bin\nox_adb.exe",
            r"C:\Program Files\Nox\Nox\bin\nox_adb.exe",
            r"%USERPROFILE%\AppData\Local\Nox\Nox\bin\nox_adb.exe",
        ]
        
        for adb_path in common_adb_paths:
            expanded_path = Path(os.path.expandvars(adb_path))
            if expanded_path.exists():
                logger.info(f"找到夜神 ADB: {expanded_path}")
                self.adb_path = str(expanded_path)
                return self.adb_path
        
        # 4. 最后才尝试项目根目录的 adb.exe (可能不完整)
        project_adb = Path(__file__).parent.parent / "adb.exe"
        if project_adb.exists():
            logger.warning(f"项目根目录的 adb.exe 可能缺少依赖文件")
            self.adb_path = str(project_adb)
            return self.adb_path
        
        logger.error("未找到可用的 ADB 可执行文件")
        logger.error("请安装 ADB 平台工具或将 ADB 添加到系统 PATH")
        logger.error("下载地址：https://developer.android.com/studio/releases/platform-tools")
        return None
    
    def connect_device(self, host_port):
        """
        连接到模拟器
        :param host_port: 主机端口，如 "127.0.0.1:62001"
        :return: 是否连接成功
        """
        if not self.adb_path:
            if not self.find_adb():
                return False
        
        try:
            # 首先检查 ADB 服务状态
            logger.info("=" * 50)
            logger.info(f"开始连接设备：{host_port}")
            logger.info(f"ADB 路径：{self.adb_path}")
            
            # 检查 ADB 服务是否运行
            try:
                check_cmd = [self.adb_path, "version"]
                check_result = subprocess.run(
                    check_cmd,
                    capture_output=True,
                    text=True,
                    timeout=5,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )
                logger.info(f"ADB 版本检查：{check_result.returncode}")
            except Exception as e:
                logger.error(f"ADB 版本检查失败：{e}")
            
            # 构建连接命令
            cmd = [self.adb_path, "connect", host_port]
            
            logger.info(f"执行命令：{' '.join(cmd)}")
            logger.info(f"当前工作目录：{os.getcwd()}")
            
            # 第一次尝试（使用项目 ADB）
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                encoding='utf-8',
                errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            output = result.stdout + result.stderr
            logger.info(f"ADB 连接输出 (首次尝试): {output}")
            logger.info(f"返回码：{result.returncode}")
            
            if "connected" in output.lower() or "已连接" in output or result.returncode == 0:
                logger.info(f"成功连接到设备：{host_port}")
                self._update_connected_devices()
                return True
            
            # 如果失败且使用的是项目 ADB，尝试系统 ADB
            if self.adb_path != "adb" and not self.adb_path.endswith("nox_adb.exe"):
                logger.warning("首次尝试失败，分析可能原因...")
                
                # 检查是否有其他设备连接
                try:
                    devices_cmd = [self.adb_path, "devices"]
                    devices_result = subprocess.run(
                        devices_cmd,
                        capture_output=True,
                        text=True,
                        timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                    )
                    logger.info(f"当前已连接设备列表:\n{devices_result.stdout}")
                    
                    # 检查输出中是否有其他端口
                    if "127.0.0.1:" in devices_result.stdout:
                        import re
                        ports = re.findall(r'127\.0\.0\.1:(\d+)', devices_result.stdout)
                        if ports:
                            logger.warning(f"发现其他端口正在连接：{ports}")
                            logger.warning(f"请确认模拟器实际使用的端口号")
                except Exception as e:
                    logger.error(f"获取设备列表失败：{e}")
                
                logger.info("使用系统 ADB 重试...")
                self.adb_path = "adb"
                cmd = [self.adb_path, "connect", host_port]
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=10,
                    encoding='utf-8',
                    errors='replace',
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )
                
                output = result.stdout + result.stderr
                logger.info(f"ADB 连接输出 (系统 ADB): {output}")
                logger.info(f"返回码：{result.returncode}")
                
                if "connected" in output.lower() or "已连接" in output or result.returncode == 0:
                    logger.info(f"成功连接到设备：{host_port}")
                    self._update_connected_devices()
                    return True
            
            # 尝试夜神 ADB
            nox_adb_paths = [
                r"D:\ProgramFiles\Nox\Nox\bin\nox_adb.exe",
                r"C:\ProgramFiles\Nox\Nox\bin\nox_adb.exe",
                r"D:\Program Files\Nox\Nox\bin\nox_adb.exe",
                r"C:\Program Files\Nox\Nox\bin\nox_adb.exe",
            ]
            
            for adb_path in nox_adb_paths:
                if os.path.exists(adb_path):
                    logger.info(f"尝试使用夜神 ADB: {adb_path}")
                    cmd = [adb_path, "connect", host_port]
                    
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                        timeout=10,
                        encoding='utf-8',
                        errors='replace',
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                    )
                    
                    output = result.stdout + result.stderr
                    logger.info(f"ADB 连接输出 (夜神 ADB): {output}")
                    
                    if "connected" in output.lower() or "已连接" in output or result.returncode == 0:
                        self.adb_path = adb_path
                        logger.info(f"成功连接到设备：{host_port}")
                        self._update_connected_devices()
                        return True
            
            logger.error(f"所有尝试均失败，最后输出：{output}")
            return False
                
        except subprocess.TimeoutExpired:
            logger.error("ADB 连接超时")
            return False
        except Exception as e:
            logger.error(f"ADB 连接异常：{e}\n{traceback.format_exc()}")
            return False
    
    def disconnect_device(self, host_port=None):
        """
        断开设备连接
        :param host_port: 主机端口，如果不传则断开所有连接
        :return: 是否断开成功
        """
        if not self.adb_path:
            return False
        
        try:
            if host_port:
                cmd = [self.adb_path, "disconnect", host_port]
            else:
                cmd = [self.adb_path, "disconnect"]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            logger.info(f"断开连接：{result.stdout}")
            self._update_connected_devices()
            return True
            
        except Exception as e:
            logger.error(f"断开连接失败：{e}")
            return False
    
    def list_devices(self):
        """
        列出已连接的设备
        :return: 设备列表
        """
        if not self.adb_path:
            return []
        
        try:
            cmd = [self.adb_path, "devices"]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            devices = []
            lines = result.stdout.strip().split('\n')
            
            for line in lines[1:]:  # 跳过第一行标题
                if line.strip() and '\tdevice' in line:
                    device_id = line.split('\t')[0]
                    devices.append(device_id)
            
            self.connected_devices = devices
            logger.info(f"已连接设备：{devices}")
            return devices
            
        except Exception as e:
            logger.error(f"获取设备列表失败：{e}")
            return []
    
    def _update_connected_devices(self):
        """更新已连接设备列表"""
        self.list_devices()
    
    def is_device_connected(self, host_port):
        """
        检查设备是否已连接
        :param host_port: 主机端口
        :return: 是否已连接
        """
        self._update_connected_devices()
        return host_port in self.connected_devices
    
    def get_adb_version(self):
        """
        获取 ADB 版本
        :return: 版本信息字符串
        """
        if not self.adb_path:
            if not self.find_adb():
                return None
        
        try:
            cmd = [self.adb_path, "version"]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            version_info = result.stdout.strip()
            logger.info(f"ADB 版本：{version_info}")
            return version_info
            
        except Exception as e:
            logger.error(f"获取 ADB 版本失败：{e}")
            return None
