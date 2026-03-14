"""
咸鱼之王登录任务
自动识别并点击登录按钮
"""
from core.task_scheduler import Task
from utils.logger import logger
from utils.exception_handler import handle_exception, retry_on_exception
import os


class LoginTask(Task):
    """登录任务 - 自动点击登录按钮"""
    
    def __init__(self, device_manager, image_operator):
        super().__init__("login", "自动登录游戏")
        self.device_manager = device_manager
        self.image_operator = image_operator
        self.login_button_image = "images/login_button.png"
    
    @handle_exception(default_return=False)
    def execute(self):
        """执行登录任务"""
        try:
            logger.info("开始执行登录任务")
            
            # 检查设备连接
            if not self.device_manager.is_connected:
                raise Exception("设备未连接")
            
            # 等待一段时间让游戏加载完成
            from airtest.core.api import sleep
            sleep(3)
            logger.info("等待游戏加载...")
            
            # 方法 1: 尝试查找并点击登录按钮图像
            login_success = self._click_login_button()
            
            if not login_success:
                # 方法 2: 如果找不到登录按钮，尝试点击屏幕中心（可能是快速游戏）
                logger.warning("未找到登录按钮，尝试备用方案")
                login_success = self._try_alternative_login()
            
            if login_success:
                logger.info("登录操作完成")
                # 等待登录动画和加载
                sleep(5)
                return True
            else:
                logger.error("登录失败")
                return False
                
        except Exception as e:
            logger.error(f"登录任务执行异常：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _click_login_button(self) -> bool:
        """
        点击登录按钮
        :return: 是否成功点击
        """
        try:
            # 检查登录按钮图像是否存在
            if os.path.exists(self.login_button_image):
                logger.info(f"查找登录按钮：{self.login_button_image}")
                
                # 使用图像识别点击
                success = self.image_operator.click_image(
                    self.login_button_image, 
                    timeout=10,
                    threshold=0.7
                )
                
                if success:
                    logger.info("成功点击登录按钮（图像识别）")
                    return True
                else:
                    logger.warning("未找到登录按钮图像")
            
            # 如果没有图像文件，使用坐标点击（需要你先截图确定位置）
            logger.info("尝试使用坐标点击登录按钮")
            return self._click_login_by_position()
            
        except Exception as e:
            logger.error(f"点击登录按钮失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _click_login_by_position(self) -> bool:
        """
        通过坐标点击登录按钮
        注意：这需要根据实际模拟器分辨率调整
        :return: 是否成功点击
        """
        try:
            # 获取设备分辨率
            resolution = self.device_manager.get_resolution()
            if not resolution:
                return False
            
            width, height = resolution
            logger.info(f"设备分辨率：{width}x{height}")
            
            # 计算登录按钮的大致位置（常见位置）
            # 通常在屏幕下方中间位置
            # 你可以通过截图工具确定准确位置后修改这些值
            click_x = width * 0.5  # 水平居中
            click_y = height * 0.75  # 垂直 75% 位置
            
            logger.info(f"点击坐标：({click_x}, {click_y})")
            
            # 点击
            success = self.image_operator.click_position(click_x, click_y)
            
            if success:
                logger.info("成功点击登录按钮（坐标方式）")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"坐标点击失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _try_alternative_login(self) -> bool:
        """
        尝试备用登录方案
        （有些版本可能是快速游戏或其他形式）
        :return: 是否成功
        """
        try:
            resolution = self.device_manager.get_resolution()
            if not resolution:
                return False
            
            width, height = resolution
            
            # 尝试点击屏幕中心（可能是快速游戏入口）
            center_x = width * 0.5
            center_y = height * 0.5
            
            logger.info(f"尝试点击屏幕中心：({center_x}, {center_y})")
            self.image_operator.click_position(center_x, center_y)
            
            from airtest.core.api import sleep
            sleep(2)
            
            return True
            
        except Exception as e:
            logger.error(f"备用登录方案失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
