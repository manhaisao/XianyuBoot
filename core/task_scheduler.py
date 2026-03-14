"""
任务调度器
负责任务的编排、调度和执行
"""
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from utils.logger import logger
from utils.config_manager import ConfigManager
from core.thread_controller import thread_controller


class Task(ABC):
    """任务基类"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.is_running = False
        self.is_paused = False
        self.max_retry = 3
        self.retry_count = 0
    
    @abstractmethod
    def execute(self):
        """执行任务（由子类实现）"""
        pass
    
    def on_start(self):
        """任务开始回调"""
        logger.info(f"任务开始：{self.name}")
        self.is_running = True
        self.is_paused = False
    
    def on_complete(self):
        """任务完成回调"""
        logger.info(f"任务完成：{self.name}")
        self.is_running = False
    
    def on_error(self, error):
        """任务错误回调"""
        logger.error(f"任务错误：{self.name}, {error}")
        self.is_running = False
    
    def pause(self):
        """暂停任务"""
        self.is_paused = True
        logger.info(f"任务已暂停：{self.name}")
    
    def resume(self):
        """恢复任务"""
        self.is_paused = False
        logger.info(f"任务已恢复：{self.name}")
    
    def stop(self):
        """停止任务"""
        self.is_running = False
        logger.info(f"任务已停止：{self.name}")


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self):
        self.config = ConfigManager()
        self.tasks: List[Task] = []
        self.current_task: Optional[Task] = None
        self.is_running = False
        self.interval = self.config.get("task.interval_between_tasks", 2.0)
    
    def add_task(self, task: Task):
        """
        添加任务到调度列表
        :param task: 任务对象
        """
        self.tasks.append(task)
        logger.info(f"添加任务：{task.name}")
    
    def remove_task(self, task_name: str):
        """
        移除任务
        :param task_name: 任务名称
        """
        for i, task in enumerate(self.tasks):
            if task.name == task_name:
                self.tasks.pop(i)
                logger.info(f"移除任务：{task_name}")
                return True
        
        logger.warning(f"任务不存在：{task_name}")
        return False
    
    def clear_tasks(self):
        """清空所有任务"""
        self.tasks.clear()
        logger.info("已清空所有任务")
    
    def start(self, async_mode=False):
        """
        启动任务调度
        :param async_mode: 是否异步执行
        """
        if not self.tasks:
            logger.warning("没有任务可执行")
            return
        
        if async_mode:
            # 异步执行
            thread_controller.submit_task(self._run_tasks, task_name="scheduler")
        else:
            # 同步执行
            self._run_tasks()
    
    def _run_tasks(self):
        """运行所有任务"""
        self.is_running = True
        logger.info(f"开始执行任务队列，共 {len(self.tasks)} 个任务")
        
        for task in self.tasks:
            if not self.is_running:
                logger.info("任务调度已停止")
                break
            
            self.current_task = task
            
            try:
                # 任务开始前检查
                task.on_start()
                
                # 执行任务（带重试机制）
                success = self._execute_with_retry(task)
                
                if success:
                    task.on_complete()
                else:
                    task.on_error("任务执行失败，超过最大重试次数")
                
            except Exception as e:
                task.on_error(str(e))
            
            # 任务间隔
            if task != self.tasks[-1] and self.is_running:
                logger.debug(f"等待 {self.interval} 秒后执行下一个任务")
                time.sleep(self.interval)
        
        self.current_task = None
        self.is_running = False
        logger.info("任务队列执行完毕")
    
    def _execute_with_retry(self, task: Task) -> bool:
        """
        带重试机制的任务执行
        :param task: 任务对象
        :return: 是否执行成功
        """
        max_retry = self.config.get("task.max_retry", 3)
        
        while task.retry_count < max_retry and task.is_running:
            try:
                # 检查是否暂停
                while task.is_paused and task.is_running:
                    time.sleep(0.5)
                
                # 执行任务
                task.execute()
                return True
                
            except Exception as e:
                task.retry_count += 1
                logger.error(f"任务执行失败 (第{task.retry_count}次): {task.name}, 错误：{e}")
                
                if task.retry_count >= max_retry:
                    return False
                
                # 重试前等待
                time.sleep(1.0)
        
        return False
    
    def stop(self):
        """停止任务调度"""
        logger.info("正在停止任务调度...")
        self.is_running = False
        
        if self.current_task:
            self.current_task.stop()
    
    def pause_current(self):
        """暂停当前任务"""
        if self.current_task:
            self.current_task.pause()
    
    def resume_current(self):
        """恢复当前任务"""
        if self.current_task:
            self.current_task.resume()
    
    def get_status(self) -> Dict:
        """获取调度器状态"""
        return {
            "is_running": self.is_running,
            "current_task": self.current_task.name if self.current_task else None,
            "total_tasks": len(self.tasks),
            "tasks": [task.name for task in self.tasks]
        }
