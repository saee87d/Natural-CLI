"""
Command Assistant - AI-powered System Command Executor
Powered by Ollama + Qwen 2.5 14B
Multi-language support (English, Persian, and more)
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
import os
import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import re
import shutil
from dataclasses import dataclass, asdict
import requests
from urllib.parse import quote

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('command_assistant.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Command Assistant",
    description="AI-powered system command executor with Ollama",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Configuration ====================
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:14b")
TEMP_DIR = os.getenv("TEMP_DIR", os.path.expanduser("~\\AppData\\Local\\Temp"))
MAX_COMMAND_LENGTH = 500
COMMAND_TIMEOUT = 30  # seconds

# Security: Blacklisted commands (dangerous operations)
DANGEROUS_COMMANDS = {
    'format', 'diskpart', 'cipher', 'cipher /w', 'del /s /q',
    'rd /s /q', 'taskkill /f', 'reg delete', 'bcdedit',
    'bootrec', 'chkdsk /f', 'sfc /scannow'
}

# Allowed operations
ALLOWED_OPERATIONS = {
    'file_create', 'file_delete', 'file_search', 'file_rename',
    'folder_create', 'folder_delete', 'folder_list',
    'cleanup_temp', 'system_info', 'get_disk_space',
    'list_processes', 'get_environment'
}

# ==================== Data Models ====================
@dataclass
class ExecutionResult:
    success: bool
    output: str
    error: str = ""
    command_executed: str = ""
    execution_time: float = 0.0
    operation_type: str = ""

@dataclass
class CommandHistory:
    timestamp: str
    command: str
    natural_language: str
    result: bool
    output: str

# ==================== Ollama Integration ====================
class OllamaClient:
    def __init__(self, api_url: str = OLLAMA_API_URL, model: str = MODEL_NAME):
        self.api_url = api_url
        self.model = model
        self.health_checked = False
    
    async def check_health(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            response = requests.get(f"{self.api_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'].split(':')[0] for m in models]
                if 'qwen2.5' in model_names or self.model.split(':')[0] in model_names:
                    self.health_checked = True
                    logger.info(f"✓ Ollama is healthy and {self.model} is available")
                    return True
            logger.warning("Model not found in Ollama")
            return False
        except Exception as e:
            logger.error(f"✗ Ollama health check failed: {str(e)}")
            return False
    
    async def parse_natural_language(self, user_input: str) -> Dict[str, Any]:
        """
        Use Qwen 2.5 to parse natural language into structured command data
        Supports Persian, English, and other languages
        """
        if not self.health_checked:
            await self.check_health()
        
        prompt = f"""You are a command parser. Parse this user request into a structured command.
User input: {user_input}

Respond ONLY with valid JSON (no markdown, no extra text):
{{
  "operation": "one of: file_create, file_delete, file_search, file_rename, folder_create, folder_delete, folder_list, cleanup_temp, system_info, get_disk_space",
  "parameters": {{}},
  "description": "what the user wants to do",
  "confidence": 0.0-1.0,
  "warning": "any warnings if dangerous"
}}

Examples:
- "create a file named test.txt in C:\\Users\\Desktop" -> {{"operation": "file_create", "parameters": {{"filename": "test.txt", "directory": "C:\\\\Users\\\\Desktop"}}, ...}}
- "delete temp files" -> {{"operation": "cleanup_temp", "parameters": {{}}, ...}}
- "find all .log files" -> {{"operation": "file_search", "parameters": {{"pattern": "*.log"}}, ...}}
- "پوشه جدید بهنام project بساز" -> {{"operation": "folder_create", "parameters": {{"folder_name": "project"}}, ...}}
"""
        
        try:
            response = requests.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.3,  # Lower for more consistent parsing
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result_text = response.json().get('response', '')
                
                # Extract JSON from response
                json_match = re.search(r'\{[\s\S]*\}', result_text)
                if json_match:
                    try:
                        parsed = json.loads(json_match.group())
                        logger.info(f"Parsed command: {parsed}")
                        return parsed
                    except json.JSONDecodeError:
                        logger.error(f"Failed to parse JSON: {json_match.group()}")
                        return {"operation": "error", "error": "Failed to parse response"}
            
            return {"operation": "error", "error": f"Ollama API error: {response.status_code}"}
        
        except Exception as e:
            logger.error(f"Ollama parsing error: {str(e)}")
            return {"operation": "error", "error": str(e)}

ollama_client = OllamaClient()

# ==================== Command Execution ====================
class CommandExecutor:
    """Safe command executor with security checks"""
    
    def __init__(self):
        self.history: List[CommandHistory] = []
    
    def is_dangerous(self, command: str) -> bool:
        """Check if command is in blacklist"""
        command_lower = command.lower()
        return any(dangerous in command_lower for dangerous in DANGEROUS_COMMANDS)
    
    async def execute_file_create(self, filename: str, directory: str = None, content: str = "") -> ExecutionResult:
        """Create a new file"""
        try:
            if directory is None:
                directory = os.getcwd()
            
            # Sanitize filename
            filename = os.path.basename(filename)
            if not filename:
                return ExecutionResult(success=False, error="Invalid filename", output="")
            
            file_path = os.path.join(directory, filename)
            
            # Check if file exists
            if os.path.exists(file_path):
                return ExecutionResult(
                    success=False,
                    error=f"File already exists: {file_path}",
                    output="",
                    operation_type="file_create"
                )
            
            # Create file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"File created: {file_path}")
            return ExecutionResult(
                success=True,
                output=f"File created successfully: {file_path}",
                command_executed=f"create_file({filename}, {directory})",
                operation_type="file_create"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="file_create")
    
    async def execute_file_delete(self, filename: str, search_from: str = None) -> ExecutionResult:
        """Delete a file"""
        try:
            if search_from is None:
                search_from = os.path.expanduser("~")
            
            # Search for file
            found_files = []
            for root, dirs, files in os.walk(search_from):
                if filename in files:
                    found_files.append(os.path.join(root, filename))
            
            if not found_files:
                return ExecutionResult(
                    success=False,
                    error=f"File not found: {filename}",
                    output="",
                    operation_type="file_delete"
                )
            
            if len(found_files) > 1:
                return ExecutionResult(
                    success=False,
                    error=f"Multiple files found. Please specify path.\nFound:\n" + "\n".join(found_files),
                    output="",
                    operation_type="file_delete"
                )
            
            file_path = found_files[0]
            os.remove(file_path)
            logger.info(f"File deleted: {file_path}")
            
            return ExecutionResult(
                success=True,
                output=f"File deleted successfully: {file_path}",
                command_executed=f"delete_file({file_path})",
                operation_type="file_delete"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="file_delete")
    
    async def execute_file_search(self, pattern: str, search_from: str = None, max_results: int = 20) -> ExecutionResult:
        """Search for files matching pattern"""
        try:
            if search_from is None:
                search_from = os.path.expanduser("~")
            
            found_files = []
            import fnmatch
            
            for root, dirs, files in os.walk(search_from):
                # Skip system directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['$Recycle.Bin', 'System Volume Information']]
                
                for file in files:
                    if fnmatch.fnmatch(file, pattern):
                        found_files.append(os.path.join(root, file))
                        if len(found_files) >= max_results:
                            break
                if len(found_files) >= max_results:
                    break
            
            if not found_files:
                return ExecutionResult(
                    success=True,
                    output=f"No files found matching pattern: {pattern}",
                    operation_type="file_search"
                )
            
            output = f"Found {len(found_files)} file(s) matching '{pattern}':\n" + "\n".join(found_files)
            return ExecutionResult(
                success=True,
                output=output,
                command_executed=f"search_files({pattern})",
                operation_type="file_search"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="file_search")
    
    async def execute_file_rename(self, old_name: str, new_name: str, directory: str = None) -> ExecutionResult:
        """Rename a file"""
        try:
            if directory is None:
                directory = os.getcwd()
            
            old_path = os.path.join(directory, old_name)
            new_path = os.path.join(directory, new_name)
            
            if not os.path.exists(old_path):
                return ExecutionResult(success=False, error=f"File not found: {old_path}", output="", operation_type="file_rename")
            
            if os.path.exists(new_path):
                return ExecutionResult(success=False, error=f"File already exists: {new_path}", output="", operation_type="file_rename")
            
            os.rename(old_path, new_path)
            logger.info(f"File renamed: {old_path} -> {new_path}")
            
            return ExecutionResult(
                success=True,
                output=f"File renamed successfully: {old_name} -> {new_name}",
                command_executed=f"rename_file({old_name}, {new_name})",
                operation_type="file_rename"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="file_rename")
    
    async def execute_folder_create(self, folder_name: str, parent_directory: str = None) -> ExecutionResult:
        """Create a new folder"""
        try:
            if parent_directory is None:
                parent_directory = os.getcwd()
            
            folder_path = os.path.join(parent_directory, folder_name)
            
            if os.path.exists(folder_path):
                return ExecutionResult(
                    success=False,
                    error=f"Folder already exists: {folder_path}",
                    output="",
                    operation_type="folder_create"
                )
            
            os.makedirs(folder_path)
            logger.info(f"Folder created: {folder_path}")
            
            return ExecutionResult(
                success=True,
                output=f"Folder created successfully: {folder_path}",
                command_executed=f"create_folder({folder_name})",
                operation_type="folder_create"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="folder_create")
    
    async def execute_folder_delete(self, folder_name: str, parent_directory: str = None) -> ExecutionResult:
        """Delete a folder (with contents)"""
        try:
            if parent_directory is None:
                parent_directory = os.getcwd()
            
            folder_path = os.path.join(parent_directory, folder_name)
            
            if not os.path.exists(folder_path):
                return ExecutionResult(success=False, error=f"Folder not found: {folder_path}", output="", operation_type="folder_delete")
            
            shutil.rmtree(folder_path)
            logger.info(f"Folder deleted: {folder_path}")
            
            return ExecutionResult(
                success=True,
                output=f"Folder deleted successfully: {folder_path}",
                command_executed=f"delete_folder({folder_name})",
                operation_type="folder_delete"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="folder_delete")
    
    async def execute_folder_list(self, directory: str = None, show_hidden: bool = False) -> ExecutionResult:
        """List contents of a folder"""
        try:
            if directory is None:
                directory = os.getcwd()
            
            if not os.path.isdir(directory):
                return ExecutionResult(success=False, error=f"Not a directory: {directory}", output="", operation_type="folder_list")
            
            items = os.listdir(directory)
            if not show_hidden:
                items = [i for i in items if not i.startswith('.')]
            
            folders = []
            files = []
            
            for item in items:
                path = os.path.join(directory, item)
                if os.path.isdir(path):
                    folders.append(item)
                else:
                    size = os.path.getsize(path)
                    size_str = f"{size/1024:.1f}KB" if size >= 1024 else f"{size}B"
                    files.append(f"{item} ({size_str})")
            
            output = f"Directory: {directory}\n\n"
            output += f"📁 Folders ({len(folders)}):\n" + "\n".join(folders) if folders else "📁 Folders: (empty)"
            output += f"\n\n📄 Files ({len(files)}):\n" + "\n".join(files) if files else "\n\n📄 Files: (empty)"
            
            return ExecutionResult(
                success=True,
                output=output,
                command_executed=f"list_folder({directory})",
                operation_type="folder_list"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="folder_list")
    
    async def execute_cleanup_temp(self) -> ExecutionResult:
        """Clean up temporary files"""
        try:
            deleted_count = 0
            total_size = 0
            
            temp_dirs = [
                TEMP_DIR,
                os.path.expanduser("~\\AppData\\Local\\Temp"),
                "C:\\Windows\\Temp"
            ]
            
            for temp_dir in temp_dirs:
                if not os.path.exists(temp_dir):
                    continue
                
                try:
                    for item in os.listdir(temp_dir):
                        item_path = os.path.join(temp_dir, item)
                        try:
                            if os.path.isfile(item_path):
                                size = os.path.getsize(item_path)
                                os.remove(item_path)
                                deleted_count += 1
                                total_size += size
                            elif os.path.isdir(item_path):
                                size = sum(f.stat().st_size for f in Path(item_path).rglob('*'))
                                shutil.rmtree(item_path)
                                deleted_count += 1
                                total_size += size
                        except:
                            pass
                except:
                    pass
            
            size_mb = total_size / (1024 * 1024)
            output = f"Cleanup completed!\nDeleted {deleted_count} items\nFreed space: {size_mb:.2f} MB"
            logger.info(f"Temp cleanup: {output}")
            
            return ExecutionResult(
                success=True,
                output=output,
                command_executed="cleanup_temp()",
                operation_type="cleanup_temp"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="cleanup_temp")
    
    async def execute_system_info(self) -> ExecutionResult:
        """Get system information"""
        try:
            import platform
            import psutil
            
            info = {
                "Platform": platform.system(),
                "Platform Release": platform.release(),
                "Platform Version": platform.version(),
                "Architecture": platform.machine(),
                "Processor": platform.processor(),
                "CPU Cores": psutil.cpu_count(),
                "CPU Usage": f"{psutil.cpu_percent()}%",
                "RAM Total": f"{psutil.virtual_memory().total / (1024**3):.2f}GB",
                "RAM Used": f"{psutil.virtual_memory().used / (1024**3):.2f}GB",
                "RAM Available": f"{psutil.virtual_memory().available / (1024**3):.2f}GB",
            }
            
            output = "System Information:\n" + "\n".join(f"{k}: {v}" for k, v in info.items())
            
            return ExecutionResult(
                success=True,
                output=output,
                command_executed="system_info()",
                operation_type="system_info"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="system_info")
    
    async def execute_get_disk_space(self, drive: str = "C:") -> ExecutionResult:
        """Get disk space information"""
        try:
            import shutil
            
            usage = shutil.disk_usage(drive)
            total_gb = usage.total / (1024**3)
            used_gb = usage.used / (1024**3)
            free_gb = usage.free / (1024**3)
            percent = (usage.used / usage.total) * 100
            
            output = f"Disk Space ({drive}):\n"
            output += f"Total: {total_gb:.2f} GB\n"
            output += f"Used: {used_gb:.2f} GB\n"
            output += f"Free: {free_gb:.2f} GB\n"
            output += f"Usage: {percent:.1f}%"
            
            return ExecutionResult(
                success=True,
                output=output,
                command_executed=f"get_disk_space({drive})",
                operation_type="get_disk_space"
            )
        except Exception as e:
            return ExecutionResult(success=False, error=str(e), output="", operation_type="get_disk_space")
    
    async def execute_command(self, parsed_command: Dict[str, Any], user_input: str) -> ExecutionResult:
        """Execute parsed command"""
        operation = parsed_command.get('operation', 'error')
        parameters = parsed_command.get('parameters', {})
        
        logger.info(f"Executing operation: {operation} with params: {parameters}")
        
        # Check for warnings
        if parsed_command.get('warning'):
            logger.warning(f"Warning: {parsed_command['warning']}")
        
        try:
            if operation == 'file_create':
                result = await self.execute_file_create(
                    parameters.get('filename', ''),
                    parameters.get('directory'),
                    parameters.get('content', '')
                )
            elif operation == 'file_delete':
                result = await self.execute_file_delete(
                    parameters.get('filename', ''),
                    parameters.get('search_from')
                )
            elif operation == 'file_search':
                result = await self.execute_file_search(
                    parameters.get('pattern', '*'),
                    parameters.get('search_from'),
                    parameters.get('max_results', 20)
                )
            elif operation == 'file_rename':
                result = await self.execute_file_rename(
                    parameters.get('old_name', ''),
                    parameters.get('new_name', ''),
                    parameters.get('directory')
                )
            elif operation == 'folder_create':
                result = await self.execute_folder_create(
                    parameters.get('folder_name', ''),
                    parameters.get('parent_directory')
                )
            elif operation == 'folder_delete':
                result = await self.execute_folder_delete(
                    parameters.get('folder_name', ''),
                    parameters.get('parent_directory')
                )
            elif operation == 'folder_list':
                result = await self.execute_folder_list(
                    parameters.get('directory'),
                    parameters.get('show_hidden', False)
                )
            elif operation == 'cleanup_temp':
                result = await self.execute_cleanup_temp()
            elif operation == 'system_info':
                result = await self.execute_system_info()
            elif operation == 'get_disk_space':
                result = await self.execute_get_disk_space(parameters.get('drive', 'C:'))
            else:
                result = ExecutionResult(
                    success=False,
                    error=f"Unknown operation: {operation}",
                    output=""
                )
            
            # Add to history
            self.history.append(CommandHistory(
                timestamp=datetime.now().isoformat(),
                command=result.command_executed,
                natural_language=user_input,
                result=result.success,
                output=result.output[:200]  # Store first 200 chars
            ))
            
            return result
        
        except Exception as e:
            logger.error(f"Command execution error: {str(e)}")
            return ExecutionResult(success=False, error=str(e), output="")

executor = CommandExecutor()

# ==================== API Routes ====================

@app.get("/", response_class=HTMLResponse)
async def get_frontend():
    """Serve the frontend HTML"""
    with open('frontend.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.get("/api/health")
async def health_check():
    """Check system and Ollama health"""
    ollama_health = await ollama_client.check_health()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ollama": {
            "connected": ollama_health,
            "api_url": OLLAMA_API_URL,
            "model": MODEL_NAME
        },
        "system": {
            "platform": sys.platform,
            "python_version": sys.version.split()[0]
        }
    }

@app.post("/api/execute")
async def execute_command(request: Dict[str, str]):
    """
    Execute a command from natural language input
    Supports multiple languages: English, Persian, etc.
    """
    user_input = request.get('command', '').strip()
    
    if not user_input:
        raise HTTPException(status_code=400, detail="Command cannot be empty")
    
    if len(user_input) > MAX_COMMAND_LENGTH:
        raise HTTPException(status_code=400, detail=f"Command too long (max {MAX_COMMAND_LENGTH} chars)")
    
    logger.info(f"Received user input: {user_input}")
    
    # Parse natural language using Ollama
    parsed = await ollama_client.parse_natural_language(user_input)
    
    if parsed.get('operation') == 'error':
        raise HTTPException(status_code=500, detail=f"Parse error: {parsed.get('error', 'Unknown')}")
    
    # Execute command
    result = await executor.execute_command(parsed, user_input)
    
    return {
        "success": result.success,
        "message": result.output if result.success else result.error,
        "operation": result.operation_type,
        "command_executed": result.command_executed,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/history")
async def get_command_history():
    """Get command execution history"""
    return {
        "count": len(executor.history),
        "history": [asdict(h) for h in executor.history[-50:]]  # Last 50 commands
    }

@app.delete("/api/history")
async def clear_history():
    """Clear command history"""
    executor.history.clear()
    return {"message": "History cleared"}

@app.get("/api/system-info")
async def get_system_information():
    """Get detailed system information"""
    result = await executor.execute_system_info()
    return {"success": result.success, "data": result.output, "error": result.error}

@app.get("/api/disk-space/{drive}")
async def get_disk_info(drive: str = "C"):
    """Get disk space information"""
    result = await executor.execute_get_disk_space(f"{drive}:")
    return {"success": result.success, "data": result.output, "error": result.error}

@app.websocket("/ws/command")
async def websocket_command(websocket: WebSocket):
    """WebSocket endpoint for real-time command execution with streaming"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            command_data = json.loads(data)
            user_input = command_data.get('command', '').strip()
            
            if not user_input:
                await websocket.send_json({"error": "Empty command"})
                continue
            
            # Send status
            await websocket.send_json({"status": "parsing", "message": "Parsing command..."})
            
            # Parse
            parsed = await ollama_client.parse_natural_language(user_input)
            
            if parsed.get('operation') == 'error':
                await websocket.send_json({
                    "error": parsed.get('error', 'Parse failed'),
                    "status": "error"
                })
                continue
            
            # Send parsed info
            await websocket.send_json({
                "status": "executing",
                "operation": parsed.get('operation'),
                "message": f"Executing: {parsed.get('description', 'Unknown operation')}"
            })
            
            # Execute
            result = await executor.execute_command(parsed, user_input)
            
            # Send result
            await websocket.send_json({
                "status": "complete",
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "operation": result.operation_type
            })
    
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        try:
            await websocket.send_json({"error": str(e), "status": "error"})
        except:
            pass

# ==================== Startup ====================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("=" * 50)
    logger.info("Command Assistant Starting Up")
    logger.info("=" * 50)
    
    # Check Ollama
    health = await ollama_client.check_health()
    if health:
        logger.info("✓ Ollama connection successful")
    else:
        logger.error("✗ Cannot connect to Ollama. Make sure it's running!")
        logger.error(f"  Try: ollama run {MODEL_NAME}")
    
    logger.info(f"✓ API running at http://localhost:8000")
    logger.info(f"✓ Supported operations: {', '.join(ALLOWED_OPERATIONS)}")
    logger.info(f"✓ Multi-language support: English, Persian, and more")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
