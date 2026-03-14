"""
图像识别操作工具类
基于 Airtest 封装图像识别和点击等操作
"""
from airtest.core.api import touch, exists, find_all, wait, swipe, sleep
from utils.logger import logger
from utils.config_manager import ConfigManager


class ImageOperator:
    """图像操作器"""
    
    def __init__(self, device_manager):
        self.device_manager = device_manager
        self.config = ConfigManager()
    
    def click_image(self, image_path, timeout=30, threshold=None, interval=0.5):
        """
        点击图像
        :param image_path: 图像路径
        :param timeout: 超时时间（秒）
        :param threshold: 相似度阈值，默认使用配置值
        :param interval: 尝试间隔（秒）
        :return: 是否点击成功
        """
        try:
            if not self.device_manager.is_connected:
                logger.error("设备未连接")
                return False
            
            threshold = threshold or self.config.get("airtest.threshold", 0.8)
            
            # 等待图像出现
            result = wait(image_path, timeout=timeout, interval=interval)
            
            if result:
                # 点击图像
                touch(result, record=False)
                logger.info(f"成功点击图像：{image_path}")
                
                # 点击延迟
                click_delay = self.config.get("airtest.click_delay", 0.5)
                sleep(click_delay)
                
                return True
            else:
                logger.warning(f"未找到图像：{image_path}")
                return False
                
        except Exception as e:
            logger.error(f"点击图像失败：{e}")
            return False
    
    def find_image(self, image_path, threshold=None):
        """
        查找图像
        :param image_path: 图像路径
        :param threshold: 相似度阈值
        :return: 找到的图像位置，未找到返回 None
        """
        try:
            if not self.device_manager.is_connected:
                return None
            
            threshold = threshold or self.config.get("airtest.threshold", 0.8)
            result = exists(image_path, threshold=threshold)
            
            if result:
                logger.debug(f"找到图像：{image_path}, 位置：{result}")
                return result
            else:
                logger.debug(f"未找到图像：{image_path}")
                return None
                
        except Exception as e:
            logger.error(f"查找图像失败：{e}")
            return None
    
    def find_all_images(self, image_path, threshold=None):
        """
        查找所有匹配的图像
        :param image_path: 图像路径
        :param threshold: 相似度阈值
        :return: 所有匹配的图像位置列表
        """
        try:
            if not self.device_manager.is_connected:
                return []
            
            threshold = threshold or self.config.get("airtest.threshold", 0.8)
            results = find_all(image_path, threshold=threshold)
            
            logger.debug(f"找到 {len(results)} 个匹配图像：{image_path}")
            return results
            
        except Exception as e:
            logger.error(f"查找所有图像失败：{e}")
            return []
    
    def swipe_direction(self, direction="up", duration=None):
        """
        滑动屏幕
        :param direction: 方向 (up, down, left, right)
        :param duration: 滑动持续时间（秒）
        :return: 是否滑动成功
        """
        try:
            if not self.device_manager.is_connected:
                logger.error("设备未连接")
                return False
            
            resolution = self.device_manager.get_resolution()
            if not resolution:
                return False
            
            width, height = resolution
            duration = duration or self.config.get("airtest.swipe_duration", 1.0)
            
            # 定义起始点和结束点
            if direction == "up":
                start_x = width / 2
                start_y = height * 0.7
                end_x = width / 2
                end_y = height * 0.3
            elif direction == "down":
                start_x = width / 2
                start_y = height * 0.3
                end_x = width / 2
                end_y = height * 0.7
            elif direction == "left":
                start_x = width * 0.7
                start_y = height / 2
                end_x = width * 0.3
                end_y = height / 2
            elif direction == "right":
                start_x = width * 0.3
                start_y = height / 2
                end_x = width * 0.7
                end_y = height / 2
            else:
                logger.error(f"未知的滑动方向：{direction}")
                return False
            
            swipe((start_x, start_y), (end_x, end_y), duration=duration)
            logger.info(f"执行滑动：{direction}")
            return True
            
        except Exception as e:
            logger.error(f"滑动失败：{e}")
            return False
    
    def click_position(self, x, y):
        """
        点击指定坐标
        :param x: X 坐标
        :param y: Y 坐标
        :return: 是否点击成功
        """
        try:
            if not self.device_manager.is_connected:
                logger.error("设备未连接")
                return False
            
            touch((x, y), record=False)
            logger.info(f"点击坐标：({x}, {y})")
            
            click_delay = self.config.get("airtest.click_delay", 0.5)
            sleep(click_delay)
            
            return True
            
        except Exception as e:
            logger.error(f"点击坐标失败：{e}")
            return False
    
    def is_image_displayed(self, image_path, threshold=None):
        """
        判断图像是否显示
        :param image_path: 图像路径
        :param threshold: 相似度阈值
        :return: 是否显示
        """
        result = self.find_image(image_path, threshold)
        return result is not None
