"""
日志工具类
提供统一的日志记录功能，支持控制台和文件输出
"""
import logging
import os
from datetime import datetime
from pathlib import Path


class Logger:
    """日志记录器 - 单例模式"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.logger = logging.getLogger("XianyuBoot")
            self.logger.setLevel(logging.DEBUG)
            self.handlers = []
            Logger._initialized = True
    
    def setup(self, log_file=None, level=logging.INFO):
        """
        设置日志配置
        :param log_file: 日志文件路径
        :param level: 日志级别
        """
        # 清除现有处理器
        for handler in self.handlers:
            self.logger.removeHandler(handler)
        self.handlers.clear()
        
        # 设置日志级别
        self.logger.setLevel(level)
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 添加控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        self.handlers.append(console_handler)
        
        # 添加文件处理器（如果指定了文件）
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            self.handlers.append(file_handler)
    
    def get_logger(self):
        """获取 logger 实例"""
        return self.logger
    
    def debug(self, message):
        """调试日志"""
        self.logger.debug(message)
    
    def info(self, message):
        """信息日志"""
        self.logger.info(message)
    
    def warning(self, message):
        """警告日志"""
        self.logger.warning(message)
    
    def error(self, message):
        """错误日志"""
        self.logger.error(message)
    
    def critical(self, message):
        """严重错误日志"""
        self.logger.critical(message)
    
    def exception(self, message):
        """异常日志"""
        self.logger.exception(message)


# 全局日志实例
logger = Logger()
