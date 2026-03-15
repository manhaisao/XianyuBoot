"""
爬塔任务模块
负责自动爬塔功能的实现
"""
from core.task_scheduler import Task
from utils.logger import logger
import os
from airtest.core.api import sleep


class TowerTask(Task):
    """爬塔任务类"""
    
    def __init__(self, device_manager, image_operator):
        """
        初始化爬塔任务
        :param device_manager: 设备管理器
        :param image_operator: 图像操作器
        """
        super().__init__(name="TowerTask", description="自动爬塔任务")
        self.device_manager = device_manager
        self.image_operator = image_operator
    
    def execute(self):
        """
        执行爬塔任务
        :return: 是否执行成功
        """
        try:
            logger.info("=" * 50)
            logger.info("开始执行爬塔任务...")
            logger.info("=" * 50)
            
            # 1. 进入爬塔界面
            if not self.enter_tower_tab():
                logger.error("进入爬塔界面失败")
                return False
            
            logger.info("成功进入爬塔界面")
            
            # 2. 进入闲将塔页面
            if not self.enter_xianjiang_tower():
                logger.error("进入闲将塔页面失败")
                return False
            
            logger.info("成功进入闲将塔页面")
            
            # TODO: 后续爬塔逻辑待实现
            # 3. 开始挑战
            # 4. 战斗过程处理
            # 5. 领取奖励
            # 6. 重复挑战
            
            logger.info("爬塔任务逻辑待实现...")
            
            return True
            
        except Exception as e:
            logger.error(f"爬塔任务执行失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def enter_tower_tab(self, timeout=30) -> bool:
        """
        进入副本tab
        通过点击fuben_1.png，检测是否切换到 fuben_2.png
        :param timeout: 等待 fuben_2.png 出现的超时时间（秒）
        :return: 是否进入成功
        """
        try:
            logger.info("开始进入副本tab...")
            
            # 图像路径
            fuben_1_path = os.path.join("images", "fuben_1.png")
            fuben_2_path = os.path.join("images", "fuben_2.png")
            
            # 检查图像文件是否存在
            if not os.path.exists(fuben_1_path):
                logger.error(f"副本按钮图像不存在：{fuben_1_path}")
                return False
            
            if not os.path.exists(fuben_2_path):
                logger.error(f"爬塔界面图像不存在：{fuben_2_path}")
                return False
            
            # 点击fuben_1.png
            logger.info(f"点击fuben_1.png 进入副本tab")
            click_success = self.image_operator.click_image(fuben_1_path, timeout=10)
            
            if not click_success:
                logger.error("未找到 fuben_1.png，点击失败")
                return False
            
            logger.info("已点击fuben_1.png，等待界面切换...")
            
            # 等待界面切换
            sleep(1)  # 等待 1 秒让界面完成切换
            
            # 检测 fuben_2.png 是否出现，判断是否切换成功
            logger.info(f"检测 fuben_2.png 是否出现")
            is_displayed = self.image_operator.is_image_displayed(fuben_2_path)
            
            if is_displayed:
                logger.info("✓ 检测到 fuben_2.png，副本tab 切换成功！")
                return True
            else:
                logger.warning(f"✗ 在 {timeout} 秒内未检测到 fuben_2.png，切换可能失败")
                return False
                
        except Exception as e:
            logger.error(f"进入副本tab 失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def enter_xianjiang_tower(self, timeout=30) -> bool:
        """
        进入闲将塔页面
        通过点击 pata_item.png，进入闲将塔
        :param timeout: 等待超时时间（秒）
        :return: 是否进入成功
        """
        try:
            logger.info("开始进入闲将塔页面...")
            
            # 图像路径
            pata_item_path = os.path.join("images", "pata_item.png")
            xianjiangta_path = os.path.join("images", "xianjiangta.png")
            
            # 检查图像文件是否存在
            if not os.path.exists(pata_item_path):
                logger.error(f"闲将塔图标图像不存在：{pata_item_path}")
                return False
            
            if not os.path.exists(xianjiangta_path):
                logger.error(f"闲将塔页面标识图像不存在：{xianjiangta_path}")
                return False
            
            # 点击 pata_item.png
            logger.info(f"点击 pata_item.png 进入闲将塔")
            click_success = self.image_operator.click_image(pata_item_path, timeout=10)
            
            if not click_success:
                logger.error("未找到 pata_item.png，点击失败")
                return False
            
            logger.info("已点击 pata_item.png，等待界面切换...")
            
            # 等待界面切换
            sleep(1)  # 等待 1 秒让界面完成切换
            
            # 验证是否成功进入闲将塔页面
            logger.info(f"验证闲将塔页面是否加载成功，超时时间：{timeout}秒")
            is_displayed = self._verify_xianjiang_tower_page(xianjiangta_path, timeout)
            
            if is_displayed:
                logger.info("✓ 已进入闲将塔页面")
                return True
            else:
                logger.warning(f"✗ 在 {timeout} 秒内未检测到闲将塔页面标识")
                return False
                
        except Exception as e:
            logger.error(f"进入闲将塔页面失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _verify_xianjiang_tower_page(self, xianjiangta_path, timeout=30) -> bool:
        """
        验证闲将塔页面是否加载成功
        通过检测 xianjiangta.png 来判断页面是否加载成功
        :param xianjiangta_path: 闲将塔页面标识图像路径
        :param timeout: 超时时间（秒）
        :return: 是否验证成功
        """
        try:
            from airtest.core.api import sleep
            import time
            
            start_time = time.time()
            check_interval = 1  # 每 1 秒检测一次
            
            while time.time() - start_time < timeout:
                elapsed = int(time.time() - start_time)
                logger.debug(f"验证中... ({elapsed}/{timeout}秒)")
                
                # 检测闲将塔页面标识
                is_displayed = self.image_operator.is_image_displayed(xianjiangta_path, threshold=0.7)
                
                if is_displayed:
                    logger.info("✓ 检测到闲将塔页面标识，验证成功")
                    return True
                
                sleep(check_interval)
            
            logger.warning(f"⚠ {timeout}秒内未检测到闲将塔页面标识")
            return False
                
        except Exception as e:
            logger.error(f"验证闲将塔页面失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
