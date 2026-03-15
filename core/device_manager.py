"""
Airtest 设备管理工具类
负责设备的连接、初始化和基础操作
"""
from airtest.core.api import connect_device, device, touch, swipe, keyevent, text, sleep
from utils.logger import logger
from utils.config_manager import ConfigManager


class DeviceManager:
    """设备管理器"""
    
    def __init__(self):
        self.device = None
        self.config = ConfigManager()
        self.is_connected = False
    
    def connect(self, device_serial=None):
        """
        连接设备
        :param device_serial: 设备序列号，如果不传则使用配置中的值
        :return: 是否连接成功
        """
        try:
            serial_no = device_serial or self.config.get("device.serial_no")
            
            if not serial_no:
                logger.error("未指定设备序列号")
                return False
            
            # 连接 Android 设备
            connection_string = f"Android:///{serial_no}"
            connect_device(connection_string)
            
            self.device = device()
            self.is_connected = True
            
            logger.info(f"成功连接到设备：{serial_no}")
            
            # 获取设备信息
            self._log_device_info()
            
            return True
            
        except Exception as e:
            logger.error(f"连接设备失败：{e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """断开设备连接"""
        try:
            if self.device:
                self.device = None
            self.is_connected = False
            logger.info("已断开设备连接")
        except Exception as e:
            logger.error(f"断开连接失败：{e}")
    
    def _log_device_info(self):
        """记录设备信息"""
        try:
            if self.device:
                resolution = self.device.get_render_resolution()
                logger.info(f"设备分辨率：{resolution}")
                logger.info(f"设备 DPI: {self.config.get('device.dpi', '未知')}")
        except Exception as e:
            logger.warning(f"获取设备信息失败：{e}")
    
    def get_resolution(self):
        """获取设备分辨率"""
        if not self.is_connected:
            logger.error("设备未连接，无法获取分辨率")
            return None
        
        try:
            resolution = self.device.get_render_resolution()
            logger.info(f"get_render_resolution 返回值：{resolution}, 类型：{type(resolution)}")
            
            if resolution is None:
                logger.error("get_render_resolution 返回 None")
                return None
            
            # 处理返回值：可能是 4 个值 (x_offset, y_offset, width, height) 或 2 个值 (width, height)
            try:
                if len(resolution) == 4:
                    # 4 个值的情况：(x_offset, y_offset, width, height)
                    x_offset, y_offset, width, height = resolution
                    logger.info(f"设备分辨率（4 值）：{width}x{height}, 偏移：({x_offset}, {y_offset})")
                    return (int(width), int(height))
                elif len(resolution) == 2:
                    # 2 个值的情况：(width, height)
                    width, height = resolution
                    logger.info(f"设备分辨率（2 值）：{width}x{height}")
                    return (width, height)
                else:
                    logger.error(f"未知的分辨率格式：{resolution}")
                    return None
            except (TypeError, ValueError) as unpack_error:
                logger.error(f"解包分辨率失败：{unpack_error}, 返回值：{resolution}")
                return None
                
        except Exception as e:
            logger.error(f"获取分辨率失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def take_screenshot(self, filename=None):
        """
        截取屏幕截图
        :param filename: 保存文件名，如果不传则自动生成
        :return: 截图路径
        """
        if not self.is_connected:
            logger.error("设备未连接")
            return None
        
        try:
            if filename:
                path = self.device.snapshot(filename=filename)
            else:
                path = self.device.snapshot()
            
            logger.info(f"截图已保存：{path}")
            return path
            
        except Exception as e:
            logger.error(f"截图失败：{e}")
            return None
    
    def check_connection(self):
        """检查设备连接状态"""
        if not self.device:
            return False
        
        try:
            # 尝试获取设备状态
            self.device.get_render_resolution()
            return True
        except:
            self.is_connected = False
            return False
    
    def wait_for_device(self, timeout=30):
        """
        等待设备可用
        :param timeout: 超时时间（秒）
        :return: 是否成功等待设备可用
        """
        import time
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if self.check_connection():
                return True
            sleep(1)
        
        logger.error("等待设备超时")
        return False
