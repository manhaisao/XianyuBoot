"""
主界面 GUI 实现
"""
import customtkinter as ctk
from gui.gui_base import GUIBase
from utils.logger import logger
from core.adb_manager import AdbManager
from core.device_manager import DeviceManager
from core.image_operator import ImageOperator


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
        self.port_entry = ctk.CTkEntry(port_frame, width=100, placeholder_text="62001")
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
            port = "62001"  # 夜神模拟器默认端口
            self.port_entry.insert(0, port)
        
        host_port = f"127.0.0.1:{port}"
        logger.info(f"尝试连接设备：{host_port}")
        
        self.update_status(f"正在连接 {host_port}...")
        self.append_log(f"尝试连接设备：{host_port}")
        self.append_log(f"ADB 路径：{self.adb_manager.adb_path or '未找到'}")
        
        # 先查找 ADB
        if not self.adb_manager.adb_path:
            self.adb_manager.find_adb()
        
        # 尝试连接
        success = self.adb_manager.connect_device(host_port)
        
        if success:
            self.is_device_connected = True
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
                
                self._enable_task_buttons()
            else:
                self.append_log("✗ Airtest 设备初始化失败")
        else:
            self.is_device_connected = False
            self._update_connection_ui(False)
            
            # 构建详细的错误提示
            error_msg = (f"连接失败！\n\n"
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
            self.show_info_dialog("连接失败", error_msg)
            self.update_status("连接失败")
    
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
        else:
            self.append_log("断开连接失败")
    
    def _on_diagnose_device(self):
        """设备诊断按钮事件"""
        logger.info("开始设备诊断...")
        self.append_log("=" * 50)
        self.append_log("开始设备诊断...")
        self.append_log("=" * 50)
        
        # 1. 检查 ADB
        self.append_log("\n[1] 检查 ADB 工具...")
        if not self.adb_manager.adb_path:
            self.adb_manager.find_adb()
        
        if self.adb_manager.adb_path:
            self.append_log(f"✓ ADB 路径：{self.adb_manager.adb_path}")
            
            # 获取 ADB 版本
            try:
                version = self.adb_manager.get_adb_version()
                if version:
                    self.append_log(f"✓ ADB 版本：可用")
            except Exception as e:
                self.append_log(f"✗ ADB 版本检查失败：{e}")
        else:
            self.append_log("✗ 未找到 ADB 工具")
            self.append_log("请安装 ADB 平台工具或将 adb.exe 添加到 PATH")
            return
        
        # 2. 列出已连接设备
        self.append_log("\n[2] 当前已连接设备:")
        devices = self.adb_manager.list_devices()
        if devices:
            for device in devices:
                self.append_log(f"  ✓ {device}")
                
                # 识别模拟器类型
                if '127.0.0.1:' in device or 'localhost:' in device:
                    port = device.split(':')[-1]
                    self.append_log(f"    端口：{port}")
                    if port.startswith('62'):
                        self.append_log(f"    类型：夜神模拟器 (Nox)")
                    elif port.startswith('55'):
                        self.append_log(f"    类型：雷电模拟器 (LDPlayer)")
                    elif port.startswith('75'):
                        self.append_log(f"    类型：MuMu 模拟器")
        else:
            self.append_log("  ✗ 没有发现已连接的 Android 设备")
        
        # 3. 尝试连接常见端口
        self.append_log("\n[3] 尝试连接常见夜神模拟器端口:")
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
                    self.append_log(f"  ✓ {host_port} - 成功连接")
                elif "refused" in output.lower() or "拒绝" in output.lower():
                    self.append_log(f"  ✗ {host_port} - 连接被拒绝 (端口未监听)")
                else:
                    self.append_log(f"  ? {host_port} - {output.strip()}")
            except Exception as e:
                self.append_log(f"  ✗ {host_port} - 异常：{e}")
        
        # 4. 诊断结论和建议
        self.append_log("\n" + "=" * 50)
        self.append_log("诊断结论:")
        self.append_log("=" * 50)
        
        current_port = self.port_entry.get().strip() or "62001"
        target_host_port = f"127.0.0.1:{current_port}"
        
        if target_host_port in devices:
            self.append_log(f"✓ 目标设备 {target_host_port} 已连接")
            self.append_log("建议：可以直接点击'连接设备'按钮进行连接")
        else:
            self.append_log(f"✗ 目标设备 {target_host_port} 未连接")
            self.append_log("\n可能的原因:")
            self.append_log("1. 夜神模拟器未启动 - 请先启动模拟器")
            self.append_log("2. 端口号不匹配 - 模拟器可能使用了其他端口")
            self.append_log("3. 模拟器 ADB 调试未开启 - 在模拟器设置中开启")
            self.append_log("\n建议操作:")
            self.append_log("1. 启动夜神模拟器")
            self.append_log("2. 在模拟器设置 > 开发者选项中开启 ADB 调试")
            self.append_log("3. 查看模拟器实际使用的端口号")
            self.append_log("4. 使用上方检测到的端口进行连接")
        
        self.append_log("=" * 50)
    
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
        
        # 启动咸鱼之王 APP
        package_name = "org.cocos2dx.javascript"
        self.append_log(f"尝试启动应用：{package_name}")
        self.update_status(f"正在启动 {package_name}...")
        
        try:
            # 检查 APP 是否已经在前台运行
            is_running = self._check_app_running(package_name)
            
            if is_running:
                self.append_log(f"✓ 应用已在运行：{package_name}")
                self.show_info_dialog("提示", f"{package_name}\n\n应用已经在运行中！")
                self.update_status(f"应用已在运行")
            else:
                # 启动 APP
                success = self._start_app(package_name)
                if success:
                    self.append_log(f"✓ 成功启动应用：{package_name}")
                    self.update_status(f"已启动：{package_name}")
                else:
                    self.append_log(f"✗ 启动应用失败：{package_name}")
                    self.show_info_dialog("启动失败", f"无法启动应用：{package_name}\n\n请确保应用已安装到模拟器")
                    self.update_status("启动失败")
                    return
            
            # 启动后执行登录任务
            self.append_log("正在执行登录任务...")
            self.update_status("执行登录中...")
            self._execute_login_task()
            
        except Exception as e:
            logger.error(f"启动应用异常：{e}")
            self.append_log(f"✗ 启动应用异常：{str(e)}")
            self.update_status("启动异常")
    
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
        执行登录任务
        """
        try:
            from core.tasks.login_task import LoginTask
            
            # 再次检查 image_operator 是否存在
            if not hasattr(self, 'image_operator') or self.image_operator is None:
                logger.error("图像操作器未初始化")
                self.append_log("✗ 图像操作器未初始化")
                self.update_status("图像操作器异常")
                return
            
            # 创建登录任务
            login_task = LoginTask(
                self.device_manager,
                self.image_operator
            )
            
            # 执行任务
            success = login_task.execute()
            
            if success:
                self.append_log("✓ 登录成功！")
                self.update_status("登录完成，准备开始游戏")
                
                # 启用其他任务按钮（如果有的话）
                self._enable_task_buttons()
            else:
                self.append_log("✗ 登录失败")
                self.update_status("登录失败")
                
        except Exception as e:
            logger.error(f"登录任务执行异常：{e}")
            self.append_log(f"✗ 登录任务异常：{str(e)}")
            self.update_status("登录异常")
    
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
        # TODO: 实现设置界面
    
    def append_log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")
