"""
XianyuBoot - 游戏自动化助手
基于 Airtest Project + CustomTkinter + Threading + PyInstaller
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.logger import logger
from utils.config_manager import ConfigManager
from utils.exception_handler import handle_exception
from core.device_manager import DeviceManager
from core.image_operator import ImageOperator
from core.thread_controller import thread_controller
from gui.main_window import MainWindow


class XianyuBootApp:
    """应用程序主类"""
    
    def __init__(self):
        # 初始化工具类
        self.config = ConfigManager()
        self.device_manager = DeviceManager()
        self.image_operator = None
        self.gui = None
        
        # 设置日志
        log_level = self.config.get("task.log_level", "INFO")
        level_map = {
            "DEBUG": 10,
            "INFO": 20,
            "WARNING": 30,
            "ERROR": 40
        }
        logger.setup(log_file="logs/xianyu_boot.log", level=level_map.get(log_level, 20))
        
        logger.info("=" * 50)
        logger.info("XianyuBoot 应用程序初始化")
        logger.info("=" * 50)
    
    @handle_exception(default_return=False)
    def connect_device(self, device_serial=None):
        """
        连接设备
        :param device_serial: 设备序列号
        :return: 是否连接成功
        """
        if self.device_manager.connect(device_serial):
            self.image_operator = ImageOperator(self.device_manager)
            return True
        return False
    
    def disconnect_device(self):
        """断开设备连接"""
        self.device_manager.disconnect()
    
    def start_gui(self):
        """启动 GUI"""
        self.gui = MainWindow()
        self.gui.run()
    
    def cleanup(self):
        """清理资源"""
        logger.info("正在清理资源...")
        
        # 断开设备连接
        self.disconnect_device()
        
        # 关闭线程池
        thread_controller.stop(wait=False)
        
        logger.info("资源清理完成")
    
    def run(self):
        """运行应用程序"""
        try:
            logger.info("启动应用程序...")
            self.start_gui()
        except KeyboardInterrupt:
            logger.info("用户中断")
        except Exception as e:
            logger.error(f"应用程序异常：{e}")
        finally:
            self.cleanup()


def main():
    """主函数"""
    app = XianyuBootApp()
    app.run()


if __name__ == "__main__":
    main()
