import json
import unittest
from unittest.mock import patch, MagicMock

from processing.extraction.otel_message_extraction import extract_messages_from_otel_attr
from processing.common.llm_message import LLMMessage


class TestOtelMessageExtraction(unittest.TestCase):
    """Test cases for OtelMessageExtraction functionality."""

    def test_extract_messages_simple_list(self):
        """Test extraction with simple list format."""
        # Test data with simple list format
        test_data = {
            "inputs": {
                "messages": [
                    {"content": "Hello, how are you?", "type": "human"},
                    {"content": "I'm doing well, thank you!", "type": "ai"},
                    {"content": "System configuration", "type": "system"}
                ]
            }
        }
        
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        expected = [
            LLMMessage(content="Hello, how are you?", type="human"),
            LLMMessage(content="I'm doing well, thank you!", type="ai"),
            LLMMessage(content="System configuration", type="system")
        ]
        
        self.assertEqual(result, expected)

    def test_extract_messages_langchain_constructors(self):
        """Test extraction with LangChain constructor format."""
        # Test data with LangChain constructor format
        test_data = {
            "inputs": {
                "messages": [
                    [
                        {
                            "id": ["langchain", "schema", "messages", "HumanMessage"],
                            "kwargs": {"content": "What's the weather like?"}
                        },
                        {
                            "id": ["langchain", "schema", "messages", "AIMessage"],
                            "kwargs": {"content": "It's sunny today!"}
                        }
                    ]
                ]
            }
        }
        
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        expected = [
            LLMMessage(content="What's the weather like?", type="human"),
            LLMMessage(content="It's sunny today!", type="ai")
        ]
        
        self.assertEqual(result, expected)

    def test_extract_messages_double_encoded(self):
        """Test extraction with double-encoded JSON string."""
        # Inner data
        inner_data = {
            "messages": [
                {"content": "Double encoded test", "type": "human"},
                {"content": "Response to double encoded", "type": "ai"}
            ]
        }
        
        # Double encode: first encode the inner data, then encode the outer structure
        inner_json = json.dumps(inner_data)
        outer_data = {"inputs": inner_json}
        raw_json = json.dumps(outer_data)
        
        result = extract_messages_from_otel_attr(raw_json)
        
        expected = [
            LLMMessage(content="Double encoded test", type="human"),
            LLMMessage(content="Response to double encoded", type="ai")
        ]
        
        self.assertEqual(result, expected)

    def test_extract_messages_complex_content(self):
        """Test extraction with complex content (list/dict)."""
        test_data = {
            "inputs": {
                "messages": [
                    {
                        "content": [
                            {"type": "text", "text": "Hello"},
                            {"type": "image", "url": "image.jpg"}
                        ],
                        "type": "human"
                    },
                    {
                        "content": {"response": "Complex response", "metadata": {"key": "value"}},
                        "type": "ai"
                    }
                ]
            }
        }
        
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        # Expected: complex content should be normalized to strings
        expected = [
            LLMMessage(content="Hello\n{\"type\": \"image\", \"url\": \"image.jpg\"}", type="human"),
            LLMMessage(content="{\"response\": \"Complex response\", \"metadata\": {\"key\": \"value\"}}", type="ai")
        ]
        
        self.assertEqual(result, expected)

    def test_extract_messages_no_inputs(self):
        """Test extraction when 'inputs' key is missing."""
        test_data = {"other_key": "some_value"}
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_no_messages(self):
        """Test extraction when 'messages' key is missing from inputs."""
        test_data = {"inputs": {"other_key": "some_value"}}
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_invalid_json(self):
        """Test extraction with invalid JSON string."""
        invalid_json = "invalid json string"
        result = extract_messages_from_otel_attr(invalid_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_inputs_not_dict(self):
        """Test extraction when inputs is not a dictionary."""
        test_data = {"inputs": "not_a_dict"}
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_inputs_string_invalid_json(self):
        """Test extraction when inputs is a string but invalid JSON."""
        test_data = {"inputs": "invalid inner json"}
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_empty_messages(self):
        """Test extraction with empty messages list."""
        test_data = {"inputs": {"messages": []}}
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        self.assertEqual(result, [])

    def test_extract_messages_missing_content(self):
        """Test extraction with messages missing content field."""
        test_data = {
            "inputs": {
                "messages": [
                    {"type": "human"},
                    {"content": "Valid message", "type": "ai"}
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        # Should only return messages with content
        expected = [LLMMessage(content="Valid message", type="ai")]
        self.assertEqual(result, expected)

    def test_extract_messages_none_content(self):
        """Test extraction with None content."""
        test_data = {
            "inputs": {
                "messages": [
                    {"content": None, "type": "human"},
                    {"content": "Valid content", "type": "ai"}
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        expected = [
            LLMMessage(content="", type="human"),
            LLMMessage(content="Valid content", type="ai")
        ]
        self.assertEqual(result, expected)

    def test_extract_messages_mixed_formats(self):
        """Test extraction with mixed message formats."""
        test_data = {
            "inputs": {
                "messages": [
                    {"content": "Simple message", "type": "human"},
                    {
                        "id": ["langchain", "schema", "messages", "AIMessage"],
                        "kwargs": {"content": "LangChain message"}
                    }
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        # Should prefer simple list format and only return messages that match that format
        expected = [LLMMessage(content="Simple message", type="human")]
        self.assertEqual(result, expected)

    def test_extract_messages_with_tool_messages(self):
        """Test extraction with tool messages."""
        test_data = {
            "inputs": {
                "messages": [
                    {"content": "User query", "type": "human"},
                    {"content": "Tool result", "type": "tool"},
                    {"content": "AI response", "type": "ai"}
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        expected = [
            LLMMessage(content="User query", type="human"),
            LLMMessage(content="Tool result", type="tool"),
            LLMMessage(content="AI response", type="ai")
        ]
        self.assertEqual(result, expected)

    def test_extract_messages_langchain_with_type_override(self):
        """Test LangChain constructors with explicit type override."""
        test_data = {
            "inputs": {
                "messages": [
                    [
                        {
                            "id": ["langchain", "schema", "messages", "HumanMessage"],
                            "kwargs": {"content": "Message", "type": "custom_type"}
                        }
                    ]
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        # Should use explicit type over inferred type
        expected = [LLMMessage(content="Message", type="custom_type")]
        self.assertEqual(result, expected)

    def test_extract_messages_langchain_no_type(self):
        """Test LangChain constructors without explicit type."""
        test_data = {
            "inputs": {
                "messages": [
                    [
                        {
                            "id": ["langchain", "schema", "messages", "SystemMessage"],
                            "kwargs": {"content": "System message"}
                        }
                    ]
                ]
            }
        }
        raw_json = json.dumps(test_data)
        result = extract_messages_from_otel_attr(raw_json)
        
        # Should infer type from ID
        expected = [LLMMessage(content="System message", type="system")]
        self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()
