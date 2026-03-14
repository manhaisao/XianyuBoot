"""
示例游戏任务类
演示如何实现具体的游戏任务
"""
from core.task_scheduler import Task
from utils.logger import logger
from utils.exception_handler import handle_exception, retry_on_exception


class ExampleGameTask(Task):
    """示例游戏任务"""
    
    def __init__(self, name, device_manager, image_operator):
        super().__init__(name, "示例游戏任务")
        self.device_manager = device_manager
        self.image_operator = image_operator
    
    @handle_exception(default_return=False)
    @retry_on_exception(max_retries=3, delay=1.0)
    def execute(self):
        """执行任务"""
        logger.info(f"开始执行任务：{self.name}")
        
        # 检查设备连接
        if not self.device_manager.is_connected:
            raise Exception("设备未连接")
        
        # 示例：点击某个按钮图像
        # button_found = self.image_operator.click_image("images/start_button.png", timeout=10)
        
        # 示例：滑动屏幕
        # self.image_operator.swipe_direction("up", duration=1.0)
        
        # 示例：查找图像
        # result = self.image_operator.find_image("images/target.png")
        
        logger.info(f"任务执行完成：{self.name}")
        return True


class DailyQuestTask(Task):
    """每日任务示例"""
    
    def __init__(self, device_manager, image_operator):
        super().__init__("daily_quest", "每日任务自动化")
        self.device_manager = device_manager
        self.image_operator = image_operator
    
    def execute(self):
        """执行每日任务"""
        logger.info("开始执行每日任务")
        
        # 这里实现具体的每日任务逻辑
        # 例如：
        # 1. 进入游戏
        # 2. 接受任务
        # 3. 完成任务
        # 4. 领取奖励
        
        logger.info("每日任务执行完成")
