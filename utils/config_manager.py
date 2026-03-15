"""
配置管理工具类
用于加载、保存和管理应用程序配置
"""
import json
import os
from pathlib import Path


class ConfigManager:
    """配置管理器 - 单例模式"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.config_file = Path("config/settings.json")
            self.config = {}
            self.load_config()
            ConfigManager._initialized = True
    
    def load_config(self):
        """加载配置文件"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                # 创建默认配置
                self.config = self._get_default_config()
                self.save_config()
        except Exception as e:
            print(f"加载配置失败：{e}")
            self.config = self._get_default_config()
    
    def save_config(self):
        """保存配置文件"""
        try:
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存配置失败：{e}")
    
    def _get_default_config(self):
        """获取默认配置"""
        return {
            "device": {
                "type": "Android",
                "serial_no": "",
                "resolution": [1920, 1080],
                "dpi": 320
            },
            "airtest": {
                "threshold": 0.8,
                "timeout": 30,
                "click_delay": 0.5,
                "swipe_duration": 1.0
            },
            "task": {
                "max_retry": 3,
                "interval_between_tasks": 2.0,
                "enable_logging": True,
                "log_level": "INFO",
                "main_story": True,
                "tower": False,
                "tempering": False
            },
            "threading": {
                "max_workers": 5,
                "daemon": True
            },
            "gui": {
                "theme": "blue",
                "width": 1200,
                "height": 800,
                "always_on_top": False
            }
        }
    
    def get(self, key_path, default=None):
        """
        获取配置值
        :param key_path: 键路径，如 "device.serial_no"
        :param default: 默认值
        :return: 配置值
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path, value):
        """
        设置配置值
        :param key_path: 键路径，如 "device.serial_no"
        :param value: 配置值
        """
        keys = key_path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
        self.save_config()
    
    def update_config(self, new_config):
        """批量更新配置"""
        self._deep_update(self.config, new_config)
        self.save_config()
    
    def _deep_update(self, base_dict, update_dict):
        """深度更新字典"""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def reset_to_default(self):
        """重置为默认配置"""
        self.config = self._get_default_config()
        self.save_config()
    
    def get_all_config(self):
        """获取所有配置"""
        return self.config.copy()
