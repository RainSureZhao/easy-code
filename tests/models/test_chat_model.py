import pytest
import yaml
from unittest.mock import patch, MagicMock
from easy_code.models import ChatModel
from easy_code.config import ConfigManager

@pytest.fixture(autouse=True)
def reset_config_singleton():
    """Reset the ConfigManager singleton before each test."""
    ConfigManager._instance = None
    ConfigManager._config_data = None
    ConfigManager._config_path = None
    yield

def test_chat_model_initialization(tmp_path):
    # Setup mock config
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({
            "llm": {
                "api_key": "test-key-123",
                "api_base_url": "https://api.test.com/v1",
                "model_name": "test-model-turbo",
                "timeout": 30.5,
                "max_retries": 5
            }
        }, f)
        
    model = ChatModel(config_path=str(config_file))
    
    assert model.api_key == "test-key-123"
    assert model.api_base_url == "https://api.test.com/v1"
    assert model.model_name == "test-model-turbo"
    assert model.timeout == 30.5
    assert model.max_retries == 5
    
    # Assert client properties
    assert model.client.api_key == "test-key-123"
    assert str(model.client.base_url) == "https://api.test.com/v1/"
    assert model.client.timeout == 30.5
    assert model.client.max_retries == 5

def test_chat_model_default_values(tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({
            "llm": {
                "api_key": "just-key"
                # Missing other fields to test defaults
            }
        }, f)
        
    model = ChatModel(config_path=str(config_file))
    
    assert model.model_name == "gpt-3.5-turbo"
    assert model.timeout == 60.0
    assert model.max_retries == 3

@patch('openai.resources.chat.completions.Completions.create')
def test_chat_method(mock_create, tmp_path):
    # Setup config
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({"llm": {"api_key": "test-key"}}, f)
        
    # Setup mock response
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "Hello, world!"
    mock_create.return_value = mock_response
    
    model = ChatModel(config_path=str(config_file))
    messages = [{"role": "user", "content": "Hi"}]
    
    result = model.chat(messages, temperature=0.5)
    
    assert result == "Hello, world!"
    mock_create.assert_called_once_with(
        model="gpt-3.5-turbo",
        messages=messages,
        temperature=0.5
    )

@patch('openai.resources.chat.completions.Completions.create')
def test_stream_chat_method(mock_create, tmp_path):
    config_file = tmp_path / "config.yaml"
    with open(config_file, "w") as f:
        yaml.dump({"llm": {"api_key": "test-key"}}, f)
        
    # Create mock chunks
    chunk1 = MagicMock()
    chunk1.choices = [MagicMock()]
    chunk1.choices[0].delta.content = "Hello"
    
    chunk2 = MagicMock()
    chunk2.choices = [MagicMock()]
    chunk2.choices[0].delta.content = " there!"
    
    chunk3 = MagicMock()
    chunk3.choices = [MagicMock()]
    chunk3.choices[0].delta.content = None # End of stream
    
    mock_create.return_value = [chunk1, chunk2, chunk3]
    
    model = ChatModel(config_path=str(config_file))
    messages = [{"role": "user", "content": "Hi"}]
    
    chunks = list(model.stream_chat(messages))
    
    assert len(chunks) == 2
    assert chunks[0] == "Hello"
    assert chunks[1] == " there!"
    mock_create.assert_called_once_with(
        model="gpt-3.5-turbo",
        messages=messages,
        temperature=0.7,
        stream=True
    )
