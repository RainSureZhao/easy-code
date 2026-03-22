import os
import yaml
from pathlib import Path
from typing import Union, List, Dict, Any, Optional

class ConfigManager:
    _instance = None
    _config_data = None
    _config_path = None

    def __new__(cls, config_path: Optional[str] = None):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            # 默认查找项目根目录下的 config.yaml
            if config_path:
                cls._config_path = Path(config_path).expanduser().resolve()
            else:
                # 假设此文件在 src/easy_code/config/config.py，项目根目录在上上上层
                current_dir = Path(__file__).parent
                # 尝试在根目录找 config.yaml
                project_root = current_dir.parent.parent.parent
                cls._config_path = project_root / "config.yaml"
            
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """只读取一次 config.yaml 文件"""
        if self._config_data is None:
            if self._config_path and self._config_path.exists():
                try:
                    with open(self._config_path, "r", encoding="utf-8") as f:
                        self._config_data = yaml.safe_load(f) or {}
                except Exception as e:
                    print(f"Warning: Failed to load config from {self._config_path}: {e}")
                    self._config_data = {}
            else:
                print(f"Warning: Config file not found at {self._config_path}")
                self._config_data = {}

    def get_config(self, keys: Union[str, List[str]]) -> Dict[str, Any]:
        """
        根据给定的一个或多个 key 获取配置值。
        
        Args:
            keys: 单个字符串 key 或包含多个 key 的列表
            
        Returns:
            包含对应 key-value 的字典。如果 key 不存在，其值为 None。
        """
        if isinstance(keys, str):
            keys = [keys]
            
        result = {}
        for key in keys:
            # 支持点分层级访问，例如 'model.api_key'
            value = self._config_data
            for part in key.split('.'):
                if isinstance(value, dict) and part in value:
                    value = value[part]
                else:
                    value = None
                    break
            result[key] = value
            
        return result

# 封装一个方便调用的全局函数
def get_config(keys: Union[str, List[str]], config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    便捷函数：输入一个或多个 key，返回对应的值映射。
    只在首次调用时读取并解析 config.yaml。
    """
    manager = ConfigManager(config_path)
    return manager.get_config(keys)
