import pytest
import yaml
from pathlib import Path
from easy_code.config import get_config, ConfigManager

@pytest.fixture(autouse=True)
def reset_singleton():
    """Reset the ConfigManager singleton before each test."""
    ConfigManager._instance = None
    ConfigManager._config_data = None
    ConfigManager._config_path = None
    yield

def test_get_config_single_key(tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({
            "model_name": "gpt-4",
            "api_key": "sk-12345"
        }, f)
        
    result = get_config("model_name", config_path=str(config_file))
    assert result == {"model_name": "gpt-4"}

def test_get_config_multiple_keys(tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({
            "model_name": "gpt-4",
            "api_base_url": "https://api.openai.com",
            "api_key": "sk-12345"
        }, f)
        
    result = get_config(["model_name", "api_key"], config_path=str(config_file))
    assert result == {
        "model_name": "gpt-4",
        "api_key": "sk-12345"
    }

def test_get_config_nested_keys(tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({
            "llm": {
                "name": "claude-3",
                "temperature": 0.7
            }
        }, f)
        
    result = get_config(["llm.name", "llm.temperature"], config_path=str(config_file))
    assert result == {
        "llm.name": "claude-3",
        "llm.temperature": 0.7
    }

def test_get_config_missing_key(tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({"exists": True}, f)
        
    result = get_config(["exists", "not_exists"], config_path=str(config_file))
    assert result == {
        "exists": True,
        "not_exists": None
    }

def test_get_config_singleton_reads_once(tmp_path, mocker):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({"key": "value1"}, f)
        
    # 第一次读取，应该加载文件
    result1 = get_config("key", config_path=str(config_file))
    assert result1["key"] == "value1"
    
    # 模拟外部修改文件
    with open(config_file, "w") as f:
        yaml.dump({"key": "value2"}, f)
        
    # 第二次读取，由于单例和缓存，不应该重新读取文件，结果应该还是 value1
    result2 = get_config("key")
    assert result2["key"] == "value1"
