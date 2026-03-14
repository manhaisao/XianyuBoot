"""
线程控制工具类
负责任务的并发执行和线程管理
"""
import threading
from concurrent.futures import ThreadPoolExecutor, Future
from utils.logger import logger
from utils.config_manager import ConfigManager


class ThreadController:
    """线程控制器"""
    
    def __init__(self):
        self.config = ConfigManager()
        self.max_workers = self.config.get("threading.max_workers", 5)
        self.daemon = self.config.get("threading.daemon", True)
        self.executor = None
        self.running_tasks = {}
        self.lock = threading.Lock()
    
    def start(self):
        """启动线程池"""
        if self.executor is None:
            self.executor = ThreadPoolExecutor(
                max_workers=self.max_workers,
                thread_name_prefix="XianyuBoot"
            )
            logger.info(f"线程池已启动，最大工作线程数：{self.max_workers}")
    
    def stop(self, wait=True):
        """
        停止线程池
        :param wait: 是否等待任务完成
        """
        if self.executor:
            logger.info("正在关闭线程池...")
            self.executor.shutdown(wait=wait)
            self.executor = None
            logger.info("线程池已关闭")
    
    def submit_task(self, fn, *args, task_name=None, **kwargs):
        """
        提交任务到线程池
        :param fn: 要执行的函数
        :param args: 函数参数
        :param task_name: 任务名称
        :param kwargs: 关键字参数
        :return: Future 对象
        """
        if not self.executor:
            self.start()
        
        future = self.executor.submit(fn, *args, **kwargs)
        
        # 如果指定了任务名称，保存引用
        if task_name:
            with self.lock:
                self.running_tasks[task_name] = future
                logger.debug(f"任务已提交：{task_name}")
        
        return future
    
    def cancel_task(self, task_name):
        """
        取消任务
        :param task_name: 任务名称
        :return: 是否成功取消
        """
        with self.lock:
            if task_name in self.running_tasks:
                future = self.running_tasks[task_name]
                cancelled = future.cancel()
                if cancelled:
                    del self.running_tasks[task_name]
                    logger.info(f"任务已取消：{task_name}")
                else:
                    logger.warning(f"任务无法取消：{task_name}")
                return cancelled
            else:
                logger.warning(f"任务不存在：{task_name}")
                return False
    
    def get_task_status(self, task_name):
        """
        获取任务状态
        :param task_name: 任务名称
        :return: 任务状态信息
        """
        with self.lock:
            if task_name in self.running_tasks:
                future = self.running_tasks[task_name]
                return {
                    "done": future.done(),
                    "running": future.running(),
                    "cancelled": future.cancelled()
                }
            return None
    
    def wait_for_task(self, task_name, timeout=None):
        """
        等待任务完成
        :param task_name: 任务名称
        :param timeout: 超时时间（秒）
        :return: 任务执行结果
        """
        with self.lock:
            if task_name not in self.running_tasks:
                logger.error(f"任务不存在：{task_name}")
                return None
            future = self.running_tasks[task_name]
        
        try:
            result = future.result(timeout=timeout)
            
            # 任务完成后从列表中移除
            with self.lock:
                if task_name in self.running_tasks:
                    del self.running_tasks[task_name]
            
            return result
            
        except TimeoutError:
            logger.error(f"任务超时：{task_name}")
            return None
        except Exception as e:
            logger.error(f"任务执行失败：{task_name}, 错误：{e}")
            return None
    
    def cleanup_finished_tasks(self):
        """清理已完成的任务"""
        with self.lock:
            finished_tasks = []
            for task_name, future in self.running_tasks.items():
                if future.done():
                    finished_tasks.append(task_name)
            
            for task_name in finished_tasks:
                del self.running_tasks[task_name]
                logger.debug(f"清理已完成任务：{task_name}")
    
    def get_active_task_count(self):
        """获取活跃任务数量"""
        with self.lock:
            count = sum(1 for f in self.running_tasks.values() if not f.done())
            return count
    
    def create_daemon_thread(self, target, name=None, args=()):
        """
        创建守护线程
        :param target: 目标函数
        :param name: 线程名称
        :param args: 函数参数
        :return: 线程对象
        """
        thread = threading.Thread(target=target, args=args, daemon=self.daemon, name=name)
        logger.debug(f"创建守护线程：{name or '匿名'}")
        return thread


# 全局线程控制器实例
thread_controller = ThreadController()
