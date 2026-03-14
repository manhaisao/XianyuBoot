"""
CustomTkinter GUI 基类
提供 GUI 应用程序的基础框架
"""
import customtkinter as ctk
from utils.logger import logger
from utils.config_manager import ConfigManager


class GUIBase(ctk.CTk):
    """GUI 基类"""
    
    def __init__(self):
        super().__init__()
        
        self.config = ConfigManager()
        
        # 窗口配置
        self._setup_window()
        
        # 主题配置
        self._setup_theme()
        
        # 布局配置
        self._setup_layout()
        
        # 状态栏
        self.status_bar = None
        self._create_status_bar()
        
        logger.info("GUI 初始化完成")
    
    def _setup_window(self):
        """设置窗口属性"""
        width = self.config.get("gui.width", 1200)
        height = self.config.get("gui.height", 800)
        always_on_top = self.config.get("gui.always_on_top", False)
        
        self.title("闲鱼 Boot - 游戏自动化助手")
        self.geometry(f"{width}x{height}")
        
        if always_on_top:
            self.attributes('-topmost', True)
        
        # 设置窗口关闭协议
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _setup_theme(self):
        """设置主题"""
        theme = self.config.get("gui.theme", "blue")
        ctk.set_appearance_mode("System")  # "Dark", "Light", "System"
        ctk.set_default_color_theme(theme)  # "blue", "green", "dark-blue"
    
    def _setup_layout(self):
        """设置布局"""
        # 主容器
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 配置网格权重
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.status_bar = ctk.CTkFrame(self.main_frame, height=30)
        self.status_bar.pack(side="bottom", fill="x", pady=(5, 0))
        
        self.status_label = ctk.CTkLabel(
            self.status_bar, 
            text="就绪", 
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="left", padx=10, pady=5)
    
    def update_status(self, message):
        """
        更新状态栏信息
        :param message: 状态消息
        """
        if self.status_label:
            self.status_label.configure(text=message)
            logger.debug(f"状态更新：{message}")
    
    def _on_closing(self):
        """窗口关闭事件处理"""
        logger.info("窗口正在关闭...")
        # 可以在这里执行清理操作
        self.destroy()
    
    def run(self):
        """运行应用程序"""
        logger.info("启动 GUI 应用程序")
        self.mainloop()
    
    def show_info_dialog(self, title, message):
        """显示信息对话框"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        label = ctk.CTkLabel(dialog, text=message, wraplength=350)
        label.pack(padx=20, pady=20)
        
        button = ctk.CTkButton(dialog, text="确定", command=dialog.destroy)
        button.pack(pady=10)
        
        # 居中显示
        dialog.transient(self)
        dialog.grab_set()
    
    def show_confirm_dialog(self, title, message):
        """显示确认对话框"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        label = ctk.CTkLabel(dialog, text=message, wraplength=350)
        label.pack(padx=20, pady=20)
        
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=10)
        
        result = {"confirmed": False}
        
        def on_confirm():
            result["confirmed"] = True
            dialog.destroy()
        
        confirm_btn = ctk.CTkButton(button_frame, text="确定", command=on_confirm)
        confirm_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(button_frame, text="取消", command=dialog.destroy)
        cancel_btn.pack(side="left", padx=10)
        
        dialog.transient(self)
        dialog.grab_set()
        self.wait_window(dialog)
        
        return result["confirmed"]
