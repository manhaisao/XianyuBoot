"""
爬塔任务模块
负责自动爬塔功能的实现
"""
from core.task_scheduler import Task
from utils.logger import logger
import os
from airtest.core.api import sleep
import time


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
            
            # 3. 开始无限循环挑战
            return self.loop_challenge()
            
        except Exception as e:
            logger.error(f"爬塔任务执行失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def start_challenge(self, timeout=30) -> bool:
        """
        开始挑战
        通过检测 tiaozhanye.png 确认页面加载，然后点击 tiaozhan_btn.png 开始挑战
        :param timeout: 等待超时时间（秒）
        :return: 是否挑战成功
        """
        try:
            logger.info("开始挑战...")
            
            # 图像路径
            tiaozhanye_path = os.path.join("images", "tiaozhanye.png")
            tiaozhan_btn_path = os.path.join("images", "tiaozhan_btn.png")
            
            # 检查图像文件是否存在
            if not os.path.exists(tiaozhanye_path):
                logger.error(f"挑战页面图像不存在：{tiaozhanye_path}")
                return False
            
            if not os.path.exists(tiaozhan_btn_path):
                logger.error(f"挑战按钮图像不存在：{tiaozhan_btn_path}")
                return False
            
            # 验证是否成功进入挑战页面
            logger.info(f"验证挑战页面是否加载成功，超时时间：{timeout}秒")
            is_displayed = self._verify_challenge_page(tiaozhanye_path, timeout)
            
            if is_displayed:
                logger.info("✓ 已进入挑战页面，准备开始挑战")
                
                # 点击挑战按钮
                logger.info(f"点击挑战按钮 tiaozhan_btn.png")
                click_success = self.image_operator.click_image(tiaozhan_btn_path, timeout=10)
                
                if not click_success:
                    logger.error("未找到挑战按钮，点击失败")
                    return False
                
                logger.info("✓ 成功点击挑战按钮")
                return True
            else:
                logger.warning(f"✗ 在 {timeout} 秒内未检测到挑战页面")
                return False
                
        except Exception as e:
            logger.error(f"开始挑战失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _verify_challenge_page(self, tiaozhanye_path, timeout=30) -> bool:
        """
        验证挑战页面是否加载成功
        通过检测 tiaozhanye.png 来判断页面是否加载成功
        :param tiaozhanye_path: 挑战页面标识图像路径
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
                
                # 检测挑战页面标识
                is_displayed = self.image_operator.is_image_displayed(tiaozhanye_path, threshold=0.7)
                
                if is_displayed:
                    logger.info("✓ 检测到挑战页面标识，验证成功")
                    return True
                
                sleep(check_interval)
            
            logger.warning(f"⚠ {timeout}秒内未检测到挑战页面标识")
            return False
                
        except Exception as e:
            logger.error(f"验证挑战页面失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False

    def handle_battle_process(self, timeout=60) -> bool:
       """
       处理战斗过程
       检测是否有跳过按钮，如果有则点击跳过
       :param timeout: 等待超时时间（秒）
       :return: 是否处理成功
       """
       try:
           logger.info("开始处理战斗过程...")
               
           # 图像路径
           tiaoguo_path = os.path.join("images", "tiaoguo.png")
               
           # 检查图像文件是否存在
           if not os.path.exists(tiaoguo_path):
               logger.error(f"跳过按钮图像不存在：{tiaoguo_path}")
               return False
               
           # 等待战斗过程，检测是否出现跳过按钮
           start_time = time.time()
           check_interval = 1  # 每 1 秒检测一次
               
           while time.time() - start_time < timeout:
               elapsed = int(time.time() - start_time)
               logger.debug(f"等待战斗中... ({elapsed}/{timeout}秒)")
                   
               # 检测跳过按钮
               is_displayed = self.image_operator.is_image_displayed(tiaoguo_path, threshold=0.7)
                   
               if is_displayed:
                   logger.info("✓ 检测到跳过按钮，准备点击")
                       
                   # 点击跳过按钮
                   click_success = self.image_operator.click_image(tiaoguo_path, timeout=5)
                   if click_success:
                       logger.info("✓ 成功点击跳过按钮")
                       sleep(2)  # 等待跳过动画
                       return True
                   else:
                       logger.error("✗ 点击跳过按钮失败")
                       return False
                   
               sleep(check_interval)
               
           logger.info("未检测到跳过按钮，继续等待战斗结束")
           return True
                   
       except Exception as e:
           logger.error(f"处理战斗过程失败：{e}")
           import traceback
           logger.error(traceback.format_exc())
           return False
       
    def claim_rewards(self, timeout=30) -> bool:
       """
       领取奖励
       进入结算页面后，自动领取奖励
       :param timeout: 等待超时时间（秒）
       :return: 是否领取成功
       """
       try:
           logger.info("开始领取奖励...")
               
           # 图像路径
           tiaozhan_success_path = os.path.join("images", "tiaozhan_success.png")
               
           # 检查图像文件是否存在
           if not os.path.exists(tiaozhan_success_path):
               logger.error(f"结算页面图像不存在：{tiaozhan_success_path}")
               return False
               
           # 等待进入结算页面
           logger.info(f"等待进入结算页面，超时时间：{timeout}秒")
           is_displayed = self._verify_settlement_page(tiaozhan_success_path, timeout)
               
           if is_displayed:
               logger.info("✓ 已进入结算页面")
               return True
           else:
               logger.warning(f"✗ 在 {timeout} 秒内未检测到结算页面")
               return False
                   
       except Exception as e:
           logger.error(f"领取奖励失败：{e}")
           import traceback
           logger.error(traceback.format_exc())
           return False
       
    def _verify_settlement_page(self, tiaozhan_success_path, timeout=30) -> bool:
       """
       验证结算页面是否加载成功
       通过检测 tiaozhan_success.png 来判断页面是否加载成功
       :param tiaozhan_success_path: 结算页面标识图像路径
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
                   
               # 检测结算页面标识
               is_displayed = self.image_operator.is_image_displayed(tiaozhan_success_path, threshold=0.7)
                   
               if is_displayed:
                   logger.info("✓ 检测到结算页面标识，验证成功")
                   return True
                   
               sleep(check_interval)
               
           logger.warning(f"⚠ {timeout}秒内未检测到结算页面标识")
           return False
                   
       except Exception as e:
           logger.error(f"验证结算页面失败：{e}")
           import traceback
           logger.error(traceback.format_exc())
           return False
       
    def repeat_challenge(self, max_floors=10) -> bool:
       """
       重复挑战
       点击下一页按钮，进入下一层挑战
       :param max_floors: 最大挑战层数
       :return: 是否继续挑战
       """
       try:
           logger.info("开始重复挑战...")
               
           # 图像路径
           next_page_path = os.path.join("images", "next_page.png")
               
           # 检查图像文件是否存在
           if not os.path.exists(next_page_path):
               logger.error(f"下一页按钮图像不存在：{next_page_path}")
               return False
               
           # 获取当前已挑战的层数
           current_floor = 1
               
           while current_floor < max_floors:
               logger.info(f"准备挑战第 {current_floor + 1} 层")
                   
               # 点击下一页按钮
               click_success = self.image_operator.click_image(next_page_path, timeout=5)
                   
               if not click_success:
                   logger.warning("未找到下一页按钮，可能已达到最大层数或任务完成")
                   break
                   
               logger.info(f"✓ 成功点击下一页按钮，进入第 {current_floor + 1} 层")
                   
               # 等待页面切换
               sleep(2)
                   
               # 开始新的挑战
               if not self.start_challenge():
                   logger.error("开始新挑战失败")
                   return False
                   
               # 处理战斗过程
               if not self.handle_battle_process():
                   logger.error("战斗过程处理失败")
                   return False
                   
               # 领取奖励
               if not self.claim_rewards():
                   logger.error("领取奖励失败")
                   return False
                   
               current_floor += 1
                   
           logger.info(f"已完成 {current_floor} 层挑战")
           return True
                   
       except Exception as e:
           logger.error(f"重复挑战失败：{e}")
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
    
    def loop_challenge(self, max_floors=10) -> bool:
        """
        无限循环挑战
        持续检查是否有跳过按钮或挑战成功页面，并自动处理
        :param max_floors: 最大挑战层数
        :return: 是否继续挑战
        """
        try:
            logger.info("开始无限循环挑战...")
            
            current_floor = 1
            
            while current_floor <= max_floors:
                logger.info(f"第 {current_floor} 层挑战")
                
                # 开始挑战
                if not self.start_challenge():
                    logger.error("开始挑战失败")
                    return False
                
                # 处理战斗过程（包括检测跳过按钮）
                if not self.handle_battle_process():
                    logger.error("战斗过程处理失败")
                    return False
                
                # 领取奖励（检测挑战成功页面）
                if not self.claim_rewards():
                    logger.error("领取奖励失败")
                    return False
                
                # 点击下一页进入下一层
                next_page_path = os.path.join("images", "next_page.png")
                click_success = self.image_operator.click_image(next_page_path, timeout=5)
                
                if not click_success:
                    logger.warning("未找到下一页按钮，可能已达到最大层数或任务完成")
                    break
                
                logger.info(f"✓ 成功点击下一页按钮，进入第 {current_floor + 1} 层")
                
                # 等待页面切换并验证
                sleep(2)
                
                # 验证是否成功进入下一层
                if not self._verify_next_floor():
                    logger.warning("页面切换未完成，等待重试")
                    sleep(3)  # 多等几秒重试
                
                current_floor += 1
            
            logger.info(f"已完成 {current_floor - 1} 层挑战")
            return True
                
        except Exception as e:
            logger.error(f"循环挑战失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False

    def _verify_next_floor(self, timeout=10) -> bool:
        """
        验证是否成功进入下一层
        检查是否已经成功切换到下一层挑战页面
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
                logger.debug(f"验证页面切换... ({elapsed}/{timeout}秒)")
                
                # 检查是否已经离开结算页面
                tiaozhan_success_path = os.path.join("images", "tiaozhan_success.png")
                is_still_in_settlement = self.image_operator.is_image_displayed(tiaozhan_success_path, threshold=0.7)
                
                if not is_still_in_settlement:
                    logger.info("✓ 已离开结算页面，准备开始新挑战")
                    return True
                
                sleep(check_interval)
            
            logger.warning(f"⚠ {timeout}秒内仍未离开结算页面")
            return False
                
        except Exception as e:
            logger.error(f"验证页面切换失败：{e}")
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
