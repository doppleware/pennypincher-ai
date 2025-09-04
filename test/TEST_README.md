# OtelMessageExtraction Tests

This directory contains comprehensive tests for the `OtelMessageExtraction` functionality.

## Test Files

- `test_otel_message_extraction.py` - Main test suite for the `extract_messages_from_otel_attr` function
- `run_tests.py` - Simple test runner script

## Test Coverage

The test suite covers the following scenarios:

### Basic Functionality
- **Simple List Format**: Tests extraction from standard message lists with `content` and `type` fields
- **LangChain Constructors**: Tests extraction from LangChain constructor format messages
- **Double-encoded JSON**: Tests handling of double-encoded JSON strings

### Complex Content Handling
- **Complex Content**: Tests extraction of messages with complex content (lists, dictionaries)
- **Mixed Content Types**: Tests handling of different content types (text, images, etc.)

### Edge Cases and Error Handling
- **Missing Keys**: Tests behavior when `inputs` or `messages` keys are missing
- **Invalid JSON**: Tests handling of malformed JSON input
- **Empty Messages**: Tests behavior with empty message lists
- **Missing Content**: Tests handling of messages without content fields
- **None Content**: Tests handling of null content values

### Message Type Handling
- **Tool Messages**: Tests extraction of tool-type messages
- **Type Overrides**: Tests explicit type overrides in LangChain constructors
- **Type Inference**: Tests automatic type inference from LangChain message IDs

## Running Tests

### Using pytest (recommended)
```bash
python3 -m pytest test_otel_message_extraction.py -v
```

### Using the test runner
```bash
python3 run_tests.py
```

### Using unittest directly
```bash
python3 -m unittest test_otel_message_extraction -v
```

## Test Data

All tests use dummy data that simulates real-world scenarios:

1. **Simple message lists**: Standard format with content and type fields
2. **LangChain constructors**: LangChain-specific message format
3. **Complex nested structures**: Messages with nested content structures
4. **Error conditions**: Invalid or malformed data

## Expected Behavior

The `extract_messages_from_otel_attr` function:

1. **Prefers simple list format**: When both simple list and LangChain constructor formats are present, it prioritizes simple list format
2. **Handles double-encoding**: Correctly processes JSON strings that are double-encoded
3. **Normalizes content**: Converts complex content (lists, dicts) to string representations
4. **Graceful error handling**: Returns empty list for invalid inputs rather than raising exceptions
5. **Type inference**: Automatically infers message types from LangChain message IDs when explicit types are not provided

## Dependencies

The tests depend on:
- `processing.extraction.otel_message_extraction`
- `processing.common.llm_message`
- `processing.extraction.common`
- `processing.extraction.langsmith_message_extraction`
