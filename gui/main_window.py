"""
主界面 GUI 实现
"""
import os
import customtkinter as ctk
from gui.gui_base import GUIBase
from utils.logger import logger
from core.adb_manager import AdbManager
from core.device_manager import DeviceManager
from core.image_operator import ImageOperator
from core.thread_controller import thread_controller
from core.global_ad_checker import global_ad_checker


class MainWindow(GUIBase):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        # 设备管理器引用
        self.device_manager = None
        self.image_operator = None
        self.adb_manager = AdbManager()
        self.is_device_connected = False
        
        # 创建主界面组件
        self._create_main_components()
    
    def _create_main_components(self):
        """创建主界面组件"""
        # 左侧控制面板
        self.control_panel = ctk.CTkFrame(self.main_frame, width=250)
        self.control_panel.pack(side="left", fill="y", padx=(0, 10))
        self.control_panel.pack_propagate(False)
        
        # 右侧显示区域
        self.display_area = ctk.CTkFrame(self.main_frame)
        self.display_area.pack(side="left", fill="both", expand=True)
        
        # 创建控制面板内容
        self._create_control_panel()
        
        # 创建显示区域内容
        self._create_display_area()
    
    def _create_control_panel(self):
        """创建控制面板"""
        # 标题
        title_label = ctk.CTkLabel(
            self.control_panel, 
            text="控制面板", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # ADB 连接区域
        adb_frame = ctk.CTkFrame(self.control_panel)
        adb_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(adb_frame, text="ADB 连接", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        # 端口输入
        port_frame = ctk.CTkFrame(adb_frame)
        port_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(port_frame, text="端口:").pack(side="left", padx=5)
        self.port_entry = ctk.CTkEntry(port_frame, width=100, placeholder_text="62025")
        self.port_entry.pack(side="left", padx=5)
        
        # 连接按钮
        self.connect_btn = ctk.CTkButton(
            adb_frame, 
            text="连接设备", 
            command=self._on_connect_device,
            fg_color="#28a745"
        )
        self.connect_btn.pack(pady=5, fill="x", padx=5)
        
        # 断开按钮
        self.disconnect_btn = ctk.CTkButton(
            adb_frame, 
            text="断开连接", 
            command=self._on_disconnect_device,
            state="disabled",
            fg_color="#dc3545"
        )
        self.disconnect_btn.pack(pady=5, fill="x", padx=5)
        
        # 诊断按钮
        self.diagnose_btn = ctk.CTkButton(
            adb_frame, 
            text="设备诊断", 
            command=self._on_diagnose_device,
            fg_color="#ffc107",
            hover_color="#ff9800"
        )
        self.diagnose_btn.pack(pady=5, fill="x", padx=5)
        
        # 设备状态显示
        self.status_frame = ctk.CTkFrame(adb_frame)
        self.status_frame.pack(fill="x", pady=5)
        
        self.status_indicator = ctk.CTkLabel(
            self.status_frame, 
            text="●", 
            text_color="gray",
            font=ctk.CTkFont(size=14)
        )
        self.status_indicator.pack(side="left", padx=5)
        
        self.connection_status_label = ctk.CTkLabel(
            self.status_frame, 
            text="未连接", 
            font=ctk.CTkFont(size=12)
        )
        self.connection_status_label.pack(side="left", padx=5)
        
        # 任务控制区域
        task_frame = ctk.CTkFrame(self.control_panel)
        task_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(task_frame, text="任务控制", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        self.start_task_btn = ctk.CTkButton(
            task_frame, 
            text="开始任务", 
            command=self._on_start_task,
            state="disabled"
        )
        self.start_task_btn.pack(pady=5, fill="x", padx=5)
        
        self.pause_task_btn = ctk.CTkButton(
            task_frame, 
            text="暂停任务", 
            command=self._on_pause_task,
            state="disabled"
        )
        self.pause_task_btn.pack(pady=5, fill="x", padx=5)
        
        self.stop_task_btn = ctk.CTkButton(
            task_frame, 
            text="停止任务", 
            command=self._on_stop_task,
            state="disabled"
        )
        self.stop_task_btn.pack(pady=5, fill="x", padx=5)
        
        # 设置区域
        settings_frame = ctk.CTkFrame(self.control_panel)
        settings_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(settings_frame, text="设置", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        
        settings_btn = ctk.CTkButton(
            settings_frame, 
            text="配置设置", 
            command=self._on_open_settings
        )
        settings_btn.pack(pady=5, fill="x", padx=5)
    
    def _create_display_area(self):
        """创建显示区域"""
        # 日志显示区域
        log_label = ctk.CTkLabel(
            self.display_area, 
            text="运行日志", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        log_label.pack(pady=10)
        
        # 文本框显示日志
        self.log_textbox = ctk.CTkTextbox(self.display_area, state="disabled")
        self.log_textbox.pack(fill="both", expand=True, padx=10, pady=10)
    
    def _on_connect_device(self):
        """连接设备按钮事件"""
        port = self.port_entry.get().strip()
        
        if not port:
            port = "62025"  # 夜神模拟器默认端口
            self.port_entry.insert(0, port)
        
        host_port = f"127.0.0.1:{port}"
        logger.info(f"尝试连接设备：{host_port}")
        
        self.update_status(f"正在连接 {host_port}...")
        self.append_log(f"尝试连接设备：{host_port}")
        self.append_log(f"ADB 路径：{self.adb_manager.adb_path or '未找到'}")
        
        # 禁用连接按钮，防止重复点击
        self.connect_btn.configure(state="disabled")
        
        # 异步执行连接操作
        thread_controller.submit_task(
            self._connect_device_async,
            host_port,
            task_name="connect_device"
        )
    
    def _connect_device_async(self, host_port):
        """异步连接设备（在线程中执行）"""
        try:
            # 先查找 ADB
            if not self.adb_manager.adb_path:
                self.adb_manager.find_adb()
            
            # 尝试连接
            success = self.adb_manager.connect_device(host_port)
            
            if success:
                self.is_device_connected = True
                
                # 更新 UI（需要在主线程中执行）
                self.after(0, lambda: self._on_connect_success(host_port))
            else:
                self.is_device_connected = False
                # 更新 UI（需要在主线程中执行）
                self.after(0, lambda: self._on_connect_failure(host_port))
                
        except Exception as e:
            logger.error(f"连接设备异常：{e}")
            self.after(0, lambda: self._on_connect_failure(host_port, str(e)))
    
    def _on_connect_success(self, host_port):
        """连接成功后的处理（在主线程中执行）"""
        self._update_connection_ui(True, host_port)
        self.append_log(f"✓ 成功连接到设备：{host_port}")
        self.update_status(f"已连接：{host_port}")
        
        # 初始化 Airtest 设备管理器
        self.device_manager = DeviceManager()
        serial_no = host_port
        if self.device_manager.connect(serial_no):
            self.append_log(f"✓ Airtest 设备初始化成功")
            
            # 初始化图像操作器
            self.image_operator = ImageOperator(self.device_manager)
            self.append_log(f"✓ 图像操作器初始化成功")
            
            # 初始化全局广告检测器
            global_ad_checker.initialize(self.device_manager, self.image_operator)
            self.append_log(f"✓ 全局广告检测器已初始化")
            
            # 启动全局广告检测任务（每 30 秒检测一次）
            global_ad_checker.start(check_interval=30)
            self.append_log(f"✓ 全局广告检测任务已启动，每 30 秒检测一次")
            
            self._enable_task_buttons()
        else:
            self.append_log("✗ Airtest 设备初始化失败")
        
        # 恢复连接按钮状态
        self.connect_btn.configure(state="normal")
    
    def _on_connect_failure(self, host_port, error_msg=None):
        """连接失败后的处理（在主线程中执行）"""
        self._update_connection_ui(False)
        
        # 构建详细的错误提示
        if error_msg:
            detailed_error = f"连接失败！\n\n错误信息：{error_msg}\n\n"
        else:
            detailed_error = (f"连接失败！\n\n"
                            f"可能原因:\n"
                            f"1. 夜神模拟器未启动 - 请先启动模拟器\n"
                            f"2. 端口号错误 - 在模拟器设置中查看实际端口\n"
                            f"3. ADB 工具不完整 - 项目中的 adb.exe 缺少依赖文件\n\n"
                            f"解决方案:\n"
                            f"方案 1: 安装完整 ADB 平台工具\n"
                            f"   下载：https://developer.android.com/studio/releases/platform-tools\n"
                            f"   解压后将 adb.exe 所在目录添加到系统 PATH\n\n"
                            f"方案 2: 使用夜神自带的 ADB\n"
                            f"   确保夜神模拟器安装在默认路径\n\n"
                            f"常见端口：62001, 62025, 62026 等")
        
        self.append_log(f"✗ 连接失败：{host_port}")
        self.show_info_dialog("连接失败", detailed_error)
        self.update_status("连接失败")
        
        # 恢复连接按钮状态
        self.connect_btn.configure(state="normal")
    
    def _on_disconnect_device(self):
        """断开设备按钮事件"""
        port = self.port_entry.get().strip()
        if not port:
            port = "62001"
        
        host_port = f"127.0.0.1:{port}"
        logger.info(f"断开设备：{host_port}")
        
        success = self.adb_manager.disconnect_device(host_port)
        
        if success:
            self.is_device_connected = False
            self._update_connection_ui(False)
            self._disable_task_buttons()
            self.append_log(f"已断开设备：{host_port}")
            self.update_status("已断开连接")
            
            if self.device_manager:
                self.device_manager.disconnect()
                self.device_manager = None
                self.image_operator = None
            
            # 停止全局广告检测任务
            global_ad_checker.stop()
        else:
            self.append_log("断开连接失败")
    
    def _on_diagnose_device(self):
        """设备诊断按钮事件"""
        logger.info("开始设备诊断...")
        self.append_log("=" * 50)
        self.append_log("开始设备诊断...")
        self.append_log("=" * 50)
        
        # 禁用诊断按钮
        self.diagnose_btn.configure(state="disabled")
        
        # 异步执行诊断
        thread_controller.submit_task(
            self._diagnose_device_async,
            task_name="diagnose_device"
        )
    
    def _diagnose_device_async(self):
        """异步设备诊断（在线程中执行）"""
        try:
            # 1. 检查 ADB
            self.after(0, lambda: self.append_log("\n[1] 检查 ADB 工具..."))
            if not self.adb_manager.adb_path:
                self.adb_manager.find_adb()
            
            if self.adb_manager.adb_path:
                self.after(0, lambda: self.append_log(f"✓ ADB 路径：{self.adb_manager.adb_path}"))
                
                # 获取 ADB 版本
                try:
                    version = self.adb_manager.get_adb_version()
                    if version:
                        self.after(0, lambda: self.append_log(f"✓ ADB 版本：可用"))
                except Exception as e:
                    self.after(0, lambda: self.append_log(f"✗ ADB 版本检查失败：{e}"))
            else:
                self.after(0, lambda: self.append_log("✗ 未找到 ADB 工具"))
                self.after(0, lambda: self.append_log("请安装 ADB 平台工具或将 adb.exe 添加到 PATH"))
                self.after(0, lambda: self.diagnose_btn.configure(state="normal"))
                return
            
            # 2. 列出已连接设备
            self.after(0, lambda: self.append_log("\n[2] 当前已连接设备:"))
            devices = self.adb_manager.list_devices()
            if devices:
                for device in devices:
                    self.after(0, lambda d=device: self.append_log(f"  ✓ {d}"))
                    
                    # 识别模拟器类型
                    if '127.0.0.1:' in device or 'localhost:' in device:
                        port = device.split(':')[-1]
                        self.after(0, lambda p=port: self.append_log(f"    端口：{p}"))
                        
                        def check_emulator_type(p):
                            """检查模拟器类型"""
                            if p.startswith('62'):
                                self.after(0, lambda: self.append_log(f"    类型：夜神模拟器 (Nox)"))
                            elif p.startswith('55'):
                                self.after(0, lambda: self.append_log(f"    类型：雷电模拟器 (LDPlayer)"))
                            elif p.startswith('75'):
                                self.after(0, lambda: self.append_log(f"    类型：MuMu 模拟器"))
                        
                        check_emulator_type(port)
            else:
                self.after(0, lambda: self.append_log("  ✗ 没有发现已连接的 Android 设备"))
            
            # 3. 尝试连接常见端口
            self.after(0, lambda: self.append_log("\n[3] 尝试连接常见夜神模拟器端口:"))
            common_ports = ['62001', '62025', '62049', '62073']
            
            import subprocess
            for port in common_ports:
                host_port = f"127.0.0.1:{port}"
                try:
                    result = subprocess.run(
                        [self.adb_manager.adb_path, "connect", host_port],
                        capture_output=True,
                        text=True,
                        timeout=3,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    
                    output = result.stdout + result.stderr
                    if "connected" in output.lower() or "already connected" in output.lower():
                        self.after(0, lambda h=host_port: self.append_log(f"  ✓ {h} - 成功连接"))
                    elif "refused" in output.lower() or "拒绝" in output.lower():
                        self.after(0, lambda h=host_port: self.append_log(f"  ✗ {h} - 连接被拒绝 (端口未监听)"))
                    else:
                        self.after(0, lambda h=host_port, o=output.strip(): self.append_log(f"  ? {h} - {o}"))
                except Exception as e:
                    self.after(0, lambda h=host_port, err=str(e): self.append_log(f"  ✗ {h} - 异常：{err}"))
            
            # 4. 诊断结论和建议
            self.after(0, lambda: self.append_log("\n" + "=" * 50))
            self.after(0, lambda: self.append_log("诊断结论:"))
            self.after(0, lambda: self.append_log("=" * 50))
            
            current_port = self.port_entry.get().strip() or "62001"
            target_host_port = f"127.0.0.1:{current_port}"
            
            if target_host_port in devices:
                self.after(0, lambda: self.append_log(f"✓ 目标设备 {target_host_port} 已连接"))
                self.after(0, lambda: self.append_log("建议：可以直接点击'连接设备'按钮进行连接"))
            else:
                self.after(0, lambda: self.append_log(f"✗ 目标设备 {target_host_port} 未连接"))
                self.after(0, lambda: self.append_log("\n可能的原因:"))
                self.after(0, lambda: self.append_log("1. 夜神模拟器未启动 - 请先启动模拟器"))
                self.after(0, lambda: self.append_log("2. 端口号不匹配 - 模拟器可能使用了其他端口"))
                self.after(0, lambda: self.append_log("3. 模拟器 ADB 调试未开启 - 在模拟器设置中开启"))
                self.after(0, lambda: self.append_log("\n建议操作:"))
                self.after(0, lambda: self.append_log("1. 启动夜神模拟器"))
                self.after(0, lambda: self.append_log("2. 在模拟器设置 > 开发者选项中开启 ADB 调试"))
                self.after(0, lambda: self.append_log("3. 查看模拟器实际使用的端口号"))
                self.after(0, lambda: self.append_log("4. 使用上方检测到的端口进行连接"))
            
            self.after(0, lambda: self.append_log("=" * 50))
            
        except Exception as e:
            logger.error(f"设备诊断异常：{e}")
            self.after(0, lambda: self.append_log(f"✗ 设备诊断异常：{str(e)}"))
        finally:
            # 恢复诊断按钮状态
            self.after(0, lambda: self.diagnose_btn.configure(state="normal"))
    
    def _update_connection_ui(self, connected, host_port=None):
        """更新连接状态 UI"""
        if connected:
            self.status_indicator.configure(text_color="#28a745")  # 绿色
            self.connection_status_label.configure(text=f"已连接：{host_port}")
            self.connect_btn.configure(state="disabled")
            self.disconnect_btn.configure(state="normal")
        else:
            self.status_indicator.configure(text_color="gray")
            self.connection_status_label.configure(text="未连接")
            self.connect_btn.configure(state="normal")
            self.disconnect_btn.configure(state="disabled")
    
    def _enable_task_buttons(self):
        """启用任务按钮"""
        self.start_task_btn.configure(state="normal")
    
    def _disable_task_buttons(self):
        """禁用任务按钮"""
        self.start_task_btn.configure(state="disabled")
        self.pause_task_btn.configure(state="disabled")
        self.stop_task_btn.configure(state="disabled")
    
    def _on_start_task(self):
        """开始任务按钮事件"""
        logger.info("开始执行任务")
        
        # 检查设备连接
        if not self.is_device_connected:
            self.show_info_dialog("错误", "请先连接设备！")
            return
        
        # 检查 image_operator 是否已初始化
        if not hasattr(self, 'image_operator') or self.image_operator is None:
            logger.error("图像操作器未初始化")
            self.append_log("✗ 图像操作器未初始化，请重新连接设备")
            self.show_info_dialog("错误", "图像操作器未初始化！\n\n请断开设备后重新连接。")
            return
        
        # 禁用开始按钮，防止重复点击
        self.start_task_btn.configure(state="disabled")
        self.update_status("正在启动任务...")
        
        # 异步执行任务
        thread_controller.submit_task(
            self._execute_task_async,
            task_name="start_task"
        )
    
    def _execute_task_async(self):
        """异步执行任务（在线程中执行）"""
        try:
            package_name = "org.cocos2dx.javascript"
            self.after(0, lambda: self.append_log(f"尝试启动应用：{package_name}"))
            self.after(0, lambda: self.update_status(f"正在启动 {package_name}..."))
            
            # 检查 APP 是否已经在前台运行
            is_running = self._check_app_running(package_name)
            
            if is_running:
                self.after(0, lambda: self.append_log(f"✓ 应用已在运行：{package_name}"))
                self.after(0, lambda: self.show_info_dialog("提示", f"{package_name}\n\n应用已经在运行中！"))
                self.after(0, lambda: self.update_status(f"应用已在运行"))
                self.after(0, self._enable_task_buttons)
            else:
                # 启动 APP
                success = self._start_app(package_name)
                if success:
                    self.after(0, lambda: self.append_log(f"✓ 成功启动应用：{package_name}"))
                    self.after(0, lambda: self.update_status(f"已启动：{package_name}"))
                    # 启动后执行登录任务
                    self.after(0, lambda: self.append_log("正在执行登录任务..."))
                    self.after(0, lambda: self.update_status("执行登录中..."))
                    self._execute_login_task()
                else:
                    self.after(0, lambda: self.append_log(f"✗ 启动应用失败：{package_name}"))
                    self.after(0, lambda: self.show_info_dialog("启动失败", f"无法启动应用：{package_name}\n\n请确保应用已安装到模拟器"))
                    self.after(0, lambda: self.update_status("启动失败"))
                    self.after(0, self._enable_task_buttons)
        except Exception as e:
            logger.error(f"启动应用异常：{e}")
            self.after(0, lambda: self.append_log(f"✗ 启动应用异常：{str(e)}"))
            self.after(0, lambda: self.update_status("启动异常"))
            self.after(0, self._enable_task_buttons)
    
    def _check_app_running(self, package_name: str) -> bool:
        """
        检查 APP 是否正在运行
        :param package_name: 包名
        :return: 是否正在运行
        """
        if not self.device_manager or not self.device_manager.is_connected:
            return False
        
        try:
            from airtest.core.api import device
            dev = device()
            
            # 获取当前前台应用的包名
            # 注意：snapshot() 返回的是截图 (numpy.ndarray)，不是设备对象
            # 应该直接使用 dev.app_current_activity()
            current_activity = dev.app_current_activity()
            
            if current_activity and package_name in str(current_activity):
                return True
            
            # 备用方法：通过 ADB 命令检查
            import subprocess
            # 使用动态端口号
            port = self.port_entry.get().strip() or "62001"
            host_port = f"127.0.0.1:{port}"
            
            cmd = [self.adb_manager.adb_path, "-s", host_port, "shell", "dumpsys", "window", "windows"]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            if package_name in result.stdout:
                return True
            
            return False
            
        except Exception as e:
            logger.warning(f"检查应用运行状态失败：{e}")
            return False
    
    def _start_app(self, package_name: str) -> bool:
        """
        启动 APP
        :param package_name: 包名
        :return: 是否启动成功
        """
        if not self.device_manager or not self.device_manager.is_connected:
            return False
        
        try:
            # 方法 1: 先尝试使用 Airtest 的 start_app
            from airtest.core.api import start_app
            try:
                start_app(package_name)
                logger.info(f"成功启动应用 (Airtest): {package_name}")
                return True
            except Exception as e:
                logger.warning(f"Airtest start_app 失败，尝试使用 ADB 命令：{e}")
                # 如果失败，使用 ADB monkey 命令
                pass
            
            # 方法 2: 使用 ADB monkey 命令（更可靠）
            import subprocess
            port = self.port_entry.get().strip() or "62001"
            host_port = f"127.0.0.1:{port}"
            
            # 构建 monkey 命令
            cmd = [
                self.adb_manager.adb_path,
                "-s", host_port,
                "shell", "monkey",
                "-p", package_name,
                "-c", "android.intent.category.LAUNCHER",
                "1"
            ]
            
            logger.info(f"执行命令：{' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            output = result.stdout + result.stderr
            logger.info(f"ADB monkey 输出：{output}")
            
            # 检查是否成功
            if "No activities found" in output or result.returncode != 0:
                logger.error(f"启动应用失败：{output}")
                return False
            else:
                logger.info(f"成功启动应用 (ADB): {package_name}")
                return True
                
        except Exception as e:
            logger.error(f"启动应用异常：{e}")
            return False
    
    def _execute_login_task(self):
        """
        执行登录任务（在线程中执行）
        """
        try:
            from core.tasks.login_task import LoginTask
            
            # 再次检查 image_operator 是否存在
            if not hasattr(self, 'image_operator') or self.image_operator is None:
                logger.error("图像操作器未初始化")
                self.after(0, lambda: self.append_log("✗ 图像操作器未初始化"))
                self.after(0, lambda: self.update_status("图像操作器异常"))
                self.after(0, self._enable_task_buttons)
                return
            
            # 创建登录任务
            login_task = LoginTask(
                self.device_manager,
                self.image_operator
            )
            
            # 执行任务
            success = login_task.execute()
            
            if success:
                self.after(0, lambda: self.append_log("✓ 登录成功！"))
                self.after(0, lambda: self.update_status("登录完成，准备开始游戏"))
                
                # 登录后处理其他任务
                self._execute_post_login_tasks()
            else:
                self.after(0, lambda: self.append_log("✗ 登录失败"))
                self.after(0, lambda: self.update_status("登录失败"))
                self.after(0, self._enable_task_buttons)
                
        except Exception as e:
            logger.error(f"登录任务执行异常：{e}")
            self.after(0, lambda: self.append_log(f"✗ 登录任务异常：{str(e)}"))
            self.after(0, lambda: self.update_status("登录异常"))
            self.after(0, self._enable_task_buttons)
    
    def _execute_post_login_tasks(self):
        """
        执行登录后的其他任务（根据配置）
        注意：此方法会在异步线程中执行，避免阻塞 GUI
        """
        try:
            # 从配置中读取任务选项
            tower_enabled = self.config.get("task.tower", False)
            
            logger.info(f"爬塔任务配置：{'启用' if tower_enabled else '禁用'}")
            
            if tower_enabled:
                # 执行爬塔任务
                self.after(0, lambda: self.append_log("正在执行爬塔任务..."))
                self.after(0, lambda: self.update_status("执行爬塔任务中..."))
                
                from core.tasks.tower_task import TowerTask
                
                # 创建爬塔任务
                tower_task = TowerTask(
                    self.device_manager,
                    self.image_operator
                )
                
                # 执行爬塔任务（在线程中执行，避免阻塞 GUI）
                thread_controller.submit_task(
                    self._execute_tower_task_async,
                    tower_task,
                    task_name="tower_task"
                )
            else:
                logger.info("爬塔任务未启用，跳过")
                self.after(0, lambda: self.append_log("爬塔任务未启用，已跳过"))
                # 启用其他任务按钮
                self.after(0, self._enable_task_buttons)
            
        except Exception as e:
            logger.error(f"执行后续任务异常：{e}")
            self.after(0, lambda: self.append_log(f"✗ 执行后续任务异常：{str(e)}"))
            self.after(0, lambda: self.update_status("任务异常"))
            self.after(0, self._enable_task_buttons)
    
    def _execute_tower_task_async(self, tower_task):
        """
        异步执行爬塔任务（在线程中执行）
        :param tower_task: 爬塔任务对象
        """
        try:
            # 执行爬塔任务
            tower_success = tower_task.execute()
            
            if tower_success:
                self.after(0, lambda: self.append_log("✓ 爬塔任务完成！"))
                self.after(0, lambda: self.update_status("爬塔任务已完成"))
            else:
                self.after(0, lambda: self.append_log("✗ 爬塔任务失败"))
                self.after(0, lambda: self.update_status("爬塔任务失败"))
        except Exception as e:
            logger.error(f"爬塔任务执行异常：{e}")
            self.after(0, lambda: self.append_log(f"✗ 爬塔任务异常：{str(e)}"))
            self.after(0, lambda: self.update_status("爬塔异常"))
        finally:
            # 启用其他任务按钮
            self.after(0, self._enable_task_buttons)
    
    def _on_pause_task(self):
        """暂停任务按钮事件"""
        logger.info("暂停任务")
        # TODO: 实现任务暂停逻辑
    
    def _on_stop_task(self):
        """停止任务按钮事件"""
        logger.info("停止任务")
        # TODO: 实现任务停止逻辑
    
    def _on_open_settings(self):
        """打开设置按钮事件"""
        logger.info("打开设置")
        self._open_settings_dialog()
    
    def _open_settings_dialog(self):
        """打开设置对话框"""
        # 创建顶层窗口
        settings_dialog = ctk.CTkToplevel(self)
        settings_dialog.title("设置")
        settings_dialog.geometry("400x300")
        settings_dialog.resizable(False, False)
        
        # 居中显示
        settings_dialog.transient(self)
        settings_dialog.grab_set()
        
        # 标题
        title_label = ctk.CTkLabel(
            settings_dialog,
            text="任务配置",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=15)
        
        # 任务选项框架
        options_frame = ctk.CTkFrame(settings_dialog)
        options_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # 从配置文件加载已保存的选项
        main_story_enabled = self.config.get("task.main_story", True)
        tower_enabled = self.config.get("task.tower", False)
        tempering_enabled = self.config.get("task.tempering", False)
        
        # 创建复选框
        self.main_story_var = ctk.BooleanVar(value=main_story_enabled)
        self.tower_var = ctk.BooleanVar(value=tower_enabled)
        self.tempering_var = ctk.BooleanVar(value=tempering_enabled)
        
        main_story_cb = ctk.CTkCheckBox(
            options_frame,
            text="主线任务",
            variable=self.main_story_var,
            font=ctk.CTkFont(size=14)
        )
        main_story_cb.pack(anchor="w", padx=20, pady=10)
        
        tower_cb = ctk.CTkCheckBox(
            options_frame,
            text="爬塔",
            variable=self.tower_var,
            font=ctk.CTkFont(size=14)
        )
        tower_cb.pack(anchor="w", padx=20, pady=10)
        
        tempering_cb = ctk.CTkCheckBox(
            options_frame,
            text="淬炼任务",
            variable=self.tempering_var,
            font=ctk.CTkFont(size=14)
        )
        tempering_cb.pack(anchor="w", padx=20, pady=10)
        
        # 按钮框架
        button_frame = ctk.CTkFrame(settings_dialog)
        button_frame.pack(pady=15)
        
        # 保存按钮
        save_btn = ctk.CTkButton(
            button_frame,
            text="保存",
            command=lambda: self._save_settings(settings_dialog),
            fg_color="#28a745",
            hover_color="#218838"
        )
        save_btn.pack(side="left", padx=10)
        
        # 取消按钮
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="取消",
            command=settings_dialog.destroy,
            fg_color="#6c757d",
            hover_color="#5a6268"
        )
        cancel_btn.pack(side="left", padx=10)
    
    def _save_settings(self, dialog):
        """保存设置"""
        try:
            # 获取复选框状态
            main_story = self.main_story_var.get()
            tower = self.tower_var.get()
            tempering = self.tempering_var.get()
            
            # 保存到配置文件
            self.config.set("task.main_story", main_story)
            self.config.set("task.tower", tower)
            self.config.set("task.tempering", tempering)
            
            # 保存配置到文件
            self.config.save_config()
            
            logger.info(f"设置已保存：主线任务={main_story}, 爬塔={tower}, 淬炼任务={tempering}")
            
            # 关闭对话框
            dialog.destroy()
            
            # 显示成功提示
            self.append_log("✓ 任务配置已保存")
            
        except Exception as e:
            logger.error(f"保存设置失败：{e}")
            self.show_info_dialog("保存失败", f"保存设置时发生错误：{str(e)}")
    
    def append_log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")
