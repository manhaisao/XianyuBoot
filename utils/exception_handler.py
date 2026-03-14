"""
异常处理工具类
提供统一的异常捕获和处理机制
"""
import traceback
from functools import wraps
from utils.logger import logger


class BusinessException(Exception):
    """业务异常基类"""
    
    def __init__(self, message: str, code: int = 1000):
        self.message = message
        self.code = code
        super().__init__(self.message)


class DeviceNotConnectedError(BusinessException):
    """设备未连接异常"""
    
    def __init__(self, message="设备未连接"):
        super().__init__(message, code=1001)


class ImageNotFoundError(BusinessException):
    """图像未找到异常"""
    
    def __init__(self, image_path: str, message=None):
        msg = message or f"未找到图像：{image_path}"
        super().__init__(msg, code=1002)


class TaskExecutionError(BusinessException):
    """任务执行异常"""
    
    def __init__(self, task_name: str, message=None):
        msg = message or f"任务执行失败：{task_name}"
        super().__init__(msg, code=1003)


class ConfigurationError(BusinessException):
    """配置错误异常"""
    
    def __init__(self, message: str):
        super().__init__(message, code=1004)


def handle_exception(default_return=None):
    """
    异常处理装饰器
    :param default_return: 异常时的默认返回值
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except BusinessException as e:
                logger.error(f"业务异常 [{e.code}]: {e.message}")
                return default_return
            except Exception as e:
                error_msg = f"未知异常：{str(e)}\n{traceback.format_exc()}"
                logger.error(error_msg)
                return default_return
        
        return wrapper
    return decorator


def retry_on_exception(max_retries=3, delay=1.0, exceptions=(Exception,)):
    """
    重试装饰器
    :param max_retries: 最大重试次数
    :param delay: 重试间隔（秒）
    :param exceptions: 需要重试的异常类型
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"执行失败，{delay}秒后重试 (第{attempt + 1}/{max_retries}次): {e}"
                        )
                        import time
                        time.sleep(delay)
                    else:
                        logger.error(f"执行失败，已达最大重试次数：{e}")
            
            raise last_exception
        
        return wrapper
    return decorator


def log_exceptions(func):
    """
    记录异常的装饰器
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"函数 {func.__name__} 发生异常：{e}\n{traceback.format_exc()}")
            raise
    
    return wrapper
