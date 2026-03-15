"""
全局广告检测器
独立于登录任务的后台广告检测功能
每隔指定时间检测广告，如果发现就点击关闭（只执行一次）
"""
from utils.logger import logger
from utils.config_manager import ConfigManager
import os
import threading
from airtest.core.api import sleep


class GlobalAdChecker:
    """全局广告检测器 - 单例模式"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.device_manager = None
            self.image_operator = None
            self.is_running = False
            self.check_interval = 30  # 默认 30 秒检测一次
            self.ad_image_path = "images/home_ad.png"
            GlobalAdChecker._initialized = True
    
    def initialize(self, device_manager, image_operator):
        """
        初始化广告检测器
        :param device_manager: 设备管理器
        :param image_operator: 图像操作器
        """
        self.device_manager = device_manager
        self.image_operator = image_operator
        logger.info("全局广告检测器已初始化")
    
    def start(self, check_interval=30):
        """
        启动后台广告检测任务
        :param check_interval: 检测间隔（秒），默认 30 秒
        """
        if self.is_running:
            logger.warning("全局广告检测任务已在运行中")
            return
        
        if not self.device_manager or not self.image_operator:
            logger.error("全局广告检测器未初始化，无法启动")
            return
        
        self.check_interval = check_interval
        
        try:
            logger.info(f"启动全局广告检测任务，检测间隔：{check_interval}秒")
            
            # 创建并启动守护线程
            checker_thread = threading.Thread(
                target=self._ad_check_loop,
                args=(check_interval,),
                name="GlobalAdChecker",
                daemon=True
            )
            
            checker_thread.start()
            self.is_running = True
            logger.info("全局广告检测任务已启动")
                
        except Exception as e:
            logger.error(f"启动全局广告检测任务失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            self.is_running = False
    
    def stop(self):
        """停止广告检测任务"""
        self.is_running = False
        logger.info("全局广告检测任务已停止")
    
    def _ad_check_loop(self, check_interval=30):
        """
        广告检测循环（在线程中运行）
        每隔指定时间检测广告，发现广告就点击关闭（只执行一次，不循环判断）
        :param check_interval: 检测间隔（秒）
        """
        try:
            from airtest.core.api import sleep
            import time
            
            logger.info(f"[全局广告检测] 任务启动，检测间隔：{check_interval}秒")
            
            resolution = self.device_manager.get_resolution()
            if not resolution:
                logger.error("[全局广告检测] 无法获取设备分辨率，任务退出")
                self.is_running = False
                return
            
            width, height = resolution
            
            # 持续运行，直到程序结束或手动停止
            while self.is_running:
                try:
                    # 等待检测间隔
                    sleep(check_interval)
                    
                    # 检查设备连接状态
                    if not self.device_manager.is_connected:
                        logger.warning("[全局广告检测] 设备未连接，跳过本次检测")
                        continue
                    
                    logger.info(f"[全局广告检测] 开始检测广告...")
                    
                    # 检测广告是否存在
                    ad_detected = False
                    if os.path.exists(self.ad_image_path):
                        ad_detected = self.image_operator.is_image_displayed(self.ad_image_path, threshold=0.7)
                        logger.info(f"[全局广告检测] 检测结果：{'⚠ 发现广告' if ad_detected else '✓ 无广告'}")
                    else:
                        logger.warning(f"[全局广告检测] 广告图像文件不存在：{self.ad_image_path}")
                    
                    if ad_detected:
                        logger.info("[全局广告检测] 发现广告弹窗，执行关闭操作...")
                        
                        # 尝试关闭广告（只执行一次，不循环判断是否成功）
                        click_x = width * 0.2
                        click_y = height * 0.85
                        
                        logger.info(f"[全局广告检测] 点击位置：({click_x}, {click_y})")
                        success = self.image_operator.click_position(click_x, click_y)
                        
                        if not success:
                            logger.warning("[全局广告检测] 首次点击失败，尝试右下角")
                            click_x = width * 0.8
                            click_y = height * 0.85
                            logger.info(f"[全局广告检测] 尝试点击右下角：({click_x}, {click_y})")
                            self.image_operator.click_position(click_x, click_y)
                        
                        logger.info("[全局广告检测] 已执行关闭操作，继续下一轮检测...")
                    else:
                        logger.debug("[全局广告检测] 未发现广告，继续下一轮检测...")
                        
                except Exception as e:
                    logger.error(f"[全局广告检测] 单次检测异常：{e}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # 即使单次检测失败，也继续下一轮
                    continue
            
            logger.info("[全局广告检测] 任务已停止")
            
        except Exception as e:
            logger.error(f"[全局广告检测] 任务异常：{e}")
            import traceback
            logger.error(traceback.format_exc())
            self.is_running = False


# 全局广告检测器实例
global_ad_checker = GlobalAdChecker()
