# Development Guide - توسعه و ارتقا

## Project Architecture

```
Command Assistant
├── Backend (FastAPI)
│   ├── Ollama Integration (AI parsing)
│   ├── Command Execution Engine
│   ├── Security Layer
│   └── Logging System
│
├── Frontend (HTML/CSS/JS)
│   ├── Web Interface
│   ├── Real-time Updates
│   └── History Management
│
└── Configuration
    ├── Security Settings
    ├── Model Configuration
    └── API Endpoints
```

## Backend Structure (main.py)

### Core Components

#### 1. OllamaClient
Handles integration with Ollama and Qwen 2.5 model.

```python
class OllamaClient:
    async def check_health(self) -> bool
    async def parse_natural_language(self, user_input: str) -> Dict
```

**Usage:**
```python
client = OllamaClient()
parsed = await client.parse_natural_language("create a file")
# Returns: {"operation": "file_create", "parameters": {...}, ...}
```

#### 2. CommandExecutor
Executes parsed commands safely with validation.

```python
class CommandExecutor:
    async def execute_file_create(filename, directory, content)
    async def execute_file_delete(filename, search_from)
    async def execute_file_search(pattern, search_from, max_results)
    # ... more operations
```

**Usage:**
```python
executor = CommandExecutor()
result = await executor.execute_file_create("test.txt", "C:\\temp")
# Returns: ExecutionResult object
```

#### 3. ExecutionResult
Data class for command execution results.

```python
@dataclass
class ExecutionResult:
    success: bool
    output: str
    error: str
    command_executed: str
    execution_time: float
    operation_type: str
```

### API Endpoints

#### POST /api/execute
Main endpoint for executing commands.

**Request:**
```json
{
  "command": "create a file named test.txt"
}
```

**Response:**
```json
{
  "success": true,
  "message": "File created successfully",
  "operation": "file_create",
  "command_executed": "create_file(test.txt, C:\\temp)",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

#### GET /api/health
Check system and Ollama health.

**Response:**
```json
{
  "status": "healthy",
  "ollama": {
    "connected": true,
    "api_url": "http://localhost:11434",
    "model": "qwen2.5:14b"
  }
}
```

#### GET /api/history
Get command execution history.

**Response:**
```json
{
  "count": 42,
  "history": [
    {
      "timestamp": "2024-01-15T10:30:45",
      "command": "create_file(test.txt)",
      "natural_language": "create a file named test.txt",
      "result": true,
      "output": "File created successfully"
    }
  ]
}
```

#### DELETE /api/history
Clear command history.

#### WebSocket /ws/command
Real-time command execution with streaming.

**Message:**
```json
{"command": "create a file named test.txt"}
```

**Response (streaming):**
```json
{"status": "parsing", "message": "Parsing command..."}
{"status": "executing", "operation": "file_create"}
{"status": "complete", "success": true, "output": "..."}
```

## Frontend Structure

### JavaScript Functions

#### executeCommand()
Main function to send command to backend.

```javascript
async function executeCommand() {
    const input = document.getElementById('commandInput').value.trim();
    const response = await fetch(`${API_URL}/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: input })
    });
    const data = await response.json();
    // Handle response
}
```

#### checkHealth()
Monitor Ollama connection status.

```javascript
async function checkHealth() {
    const response = await fetch(`${API_URL}/health`);
    const data = await response.json();
    // Update UI based on connection status
}
```

#### refreshHistory()
Fetch and display command history.

```javascript
async function refreshHistory() {
    const response = await fetch(`${API_URL}/history`);
    const data = await response.json();
    // Populate history list
}
```

## Adding New Operations

### Step 1: Add to CommandExecutor

```python
async def execute_new_operation(self, param1: str, param2: str) -> ExecutionResult:
    """Description of the operation"""
    try:
        # Your implementation here
        result_output = "Success message"
        
        return ExecutionResult(
            success=True,
            output=result_output,
            command_executed=f"new_operation({param1}, {param2})",
            operation_type="new_operation"
        )
    except Exception as e:
        return ExecutionResult(success=False, error=str(e), output="")
```

### Step 2: Add to execute_command method

```python
elif operation == 'new_operation':
    result = await self.execute_new_operation(
        parameters.get('param1', ''),
        parameters.get('param2', '')
    )
```

### Step 3: Update Ollama Prompt

Update the system prompt in `parse_natural_language()` to recognize the new operation:

```python
prompt = f"""
...
"operation": "one of: file_create, file_delete, ..., new_operation",
...
Examples:
- "user request for new operation" -> {{"operation": "new_operation", ...}}
...
"""
```

### Step 4: Test

```python
# Test the operation
result = await executor.execute_new_operation("test_param1", "test_param2")
assert result.success == True
```

## Extending Language Support

The system uses Qwen 2.5's multi-language capabilities. To improve support:

### 1. Translate Prompts

Update the system prompt in `parse_natural_language()`:

```python
prompt = f"""
[Translate instructions to target language]

User input (in any language): {user_input}
Your language: [detected language]

Respond only with valid JSON...
"""
```

### 2. Add Language-Specific Tests

```python
async def test_persian_commands():
    inputs = [
        "یک فایل جدید بساز",
        "پوشه را حذف کن",
        "فایل‌ها را نشان بده"
    ]
    for cmd in inputs:
        result = await executor.execute_command(cmd)
        assert result.success == True
```

## Security Considerations

### 1. Command Validation

```python
def is_dangerous(self, command: str) -> bool:
    """Check against blacklist"""
    return any(dangerous in command.lower() 
               for dangerous in DANGEROUS_COMMANDS)
```

### 2. Path Validation

```python
# Always validate paths before operations
safe_path = os.path.abspath(user_path)
if not safe_path.startswith(allowed_base):
    raise SecurityError("Path outside allowed directory")
```

### 3. File Operation Limits

```python
# Limit search results
MAX_RESULTS = 100

# Limit operation size
MAX_FILE_SIZE = 1024 * 1024  # 1MB
```

## Performance Optimization

### 1. Model Caching

```python
# Qwen model is cached after first load
# First request: 5-10 seconds (model loading)
# Subsequent requests: 1-3 seconds
```

### 2. History Limit

```python
# Keep only recent history in memory
HISTORY_SIZE = 50  # Last 50 commands

# Archive old history to file
def archive_history():
    pass
```

### 3. Async Operations

```python
# Use async/await for I/O operations
async def execute_file_search(...):
    # Non-blocking file search
    pass
```

## Testing

### Unit Tests

```python
import pytest

@pytest.mark.asyncio
async def test_file_creation():
    executor = CommandExecutor()
    result = await executor.execute_file_create(
        "test.txt", "C:\\temp", "content"
    )
    assert result.success == True
    assert os.path.exists("C:\\temp\\test.txt")
    os.remove("C:\\temp\\test.txt")

@pytest.mark.asyncio
async def test_dangerous_command_blocked():
    executor = CommandExecutor()
    assert executor.is_dangerous("format C:") == True
```

### Integration Tests

```python
@pytest.mark.asyncio
async def test_end_to_end():
    # Test full command flow
    user_input = "create a file named integration_test.txt"
    parsed = await ollama_client.parse_natural_language(user_input)
    result = await executor.execute_command(parsed, user_input)
    assert result.success == True
```

### Performance Tests

```python
import time

@pytest.mark.asyncio
async def test_execution_speed():
    executor = CommandExecutor()
    start = time.time()
    result = await executor.execute_system_info()
    elapsed = time.time() - start
    assert elapsed < 2.0  # Should complete in under 2 seconds
```

## Debugging

### Enable Debug Logging

```python
logging.basicConfig(level=logging.DEBUG)
```

### Monitor Log File

```bash
# Real-time log viewing
Get-Content command_assistant.log -Tail 100 -Wait
```

### API Testing with cURL

```bash
# Test command execution
curl -X POST http://localhost:8000/api/execute \
  -H "Content-Type: application/json" \
  -d '{"command": "create a file named test.txt"}'

# Check health
curl http://localhost:8000/api/health

# Get history
curl http://localhost:8000/api/history
```

## Performance Profiling

```python
import cProfile
import pstats

# Profile command execution
profiler = cProfile.Profile()
profiler.enable()

# Run command
await executor.execute_command(parsed, user_input)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 slowest functions
```

## Deployment

### Docker Support (Planned)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

EXPOSE 8000
CMD ["python", "main.py"]
```

### Cloud Deployment

Considerations for cloud:
- Use environment variables for config
- Implement request rate limiting
- Add authentication layer
- Use persistent storage for history
- Enable CORS properly for your domain

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-operation`)
3. Write tests for your feature
4. Update documentation
5. Submit a pull request

## Code Style

- Use PEP 8 for Python
- Use meaningful variable names
- Add docstrings to functions
- Comment complex logic
- Keep functions focused and small

Example:
```python
async def execute_file_create(self, filename: str, directory: str = None, content: str = "") -> ExecutionResult:
    """
    Create a new file in the specified directory.
    
    Args:
        filename: Name of the file to create
        directory: Parent directory (defaults to current directory)
        content: Initial file content (defaults to empty)
    
    Returns:
        ExecutionResult with success status and output message
    
    Raises:
        Handles exceptions internally and returns error in ExecutionResult
    """
```

## API Rate Limiting (Future)

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/execute")
@limiter.limit("10/minute")
async def execute_command(request: Request):
    pass
```

## Authentication (Future)

```python
from fastapi.security import HTTPBearer, HTTPAuthCredentials

security = HTTPBearer()

@app.post("/api/execute")
async def execute_command(credentials: HTTPAuthCredentials = Depends(security)):
    # Verify token
    pass
```

## Version History

### v1.0.0 (Current)
- Initial release
- Basic file operations
- Folder management
- System information
- Command history
- Multi-language support

### v1.1.0 (Planned)
- WebSocket support
- Real-time streaming
- Advanced search features
- Custom operation plugins

### v2.0.0 (Planned)
- Docker support
- Authentication layer
- Database for history
- Advanced analytics
- REST API v2

---

For more information or questions, check the main README.md or create an issue.

Version: 1.0.0
Last Updated: 2024
