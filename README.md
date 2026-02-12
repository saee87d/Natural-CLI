# Command Assistant - Setup Guide 🚀

## English Setup Instructions

### Prerequisites
- Python 3.8+
- Ollama installed ([download](https://ollama.ai))
- Windows 10/11 (for this version)

### Step 1: Install Ollama
1. Download Ollama from https://ollama.ai
2. Install and run it
3. Pull Qwen 2.5 14B model:
   ```bash
   ollama pull qwen2.5:14b
   ```
   This may take 5-10 minutes depending on your internet speed.

### Step 2: Setup Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
# Make sure Ollama is running (it should be in background)
# Then run:
python main.py
```

The application will start at: `http://localhost:8000`

### Step 4: Access the Web Interface
Open your browser and go to: **http://localhost:8000**

You should see:
- ✓ Connection status (should show "Connected - Ready")
- Command input box
- History panel
- Quick operation buttons

### Available Commands

#### File Operations
- "create a file named test.txt in C:\Users\Desktop"
- "delete test.txt"
- "search for all .log files"
- "rename oldname.txt to newname.txt"

#### Folder Operations
- "create a folder named MyProject"
- "delete the MyProject folder"
- "list contents of C:\Users\Desktop"

#### System Operations
- "clean temporary files"
- "show system information"
- "show disk space for C drive"

#### Persian (فارسی)
- "یک فایل به نام تست.txt بساز"
- "فایل تست.txt رو حذف کن"
- "تمام فایل‌های .log رو پیدا کن"
- "یک پوشه به نام پروژه‌ام بساز"
- "فایل‌های موقتی رو پاک کن"
- "اطلاعات سیستم رو نشون بده"

### Troubleshooting

**Issue: "Ollama Offline" status**
- Make sure Ollama is running (check system tray)
- Try running: `ollama serve`
- Check if port 11434 is not blocked

**Issue: Model not found**
- Run: `ollama pull qwen2.5:14b`
- Check available models: `ollama list`

**Issue: Port 8000 already in use**
- Change port in main.py: `uvicorn.run(app, host="0.0.0.0", port=8001, ...)`

**Issue: Permission denied when creating/deleting files**
- Run PowerShell as Administrator
- Or adjust file/folder permissions in Windows

### Project Structure
```
command-assistant/
├── main.py              # FastAPI backend
├── frontend.html        # Web interface (all-in-one)
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── command_assistant.log # Log file (created on first run)
```

### Features
✅ Multi-language support (English, Persian, and more)
✅ AI-powered command parsing with Qwen 2.5
✅ File and folder management
✅ System information
✅ Command history tracking
✅ Real-time status monitoring
✅ Responsive web interface
✅ Security: Dangerous commands blocked
✅ Comprehensive logging

### Configuration
Edit these in main.py if needed:
- `OLLAMA_API_URL`: Default "http://localhost:11434"
- `MODEL_NAME`: Default "qwen2.5:14b"
- `TEMP_DIR`: Default Windows temp directory
- `MAX_COMMAND_LENGTH`: Default 500 characters

### Performance Notes
- First command may take 5-10 seconds (model initialization)
- Subsequent commands are faster (1-3 seconds)
- File search on large directories may take time
- System is optimized for Qwen 2.5 14B model

### Security Information
- Dangerous commands are automatically blocked (format, diskpart, etc.)
- All commands are logged
- File operations are validated
- Only supported operations are allowed

---

## دستورالعمل نصب فارسی

### پیش‌نیازها
- Python 3.8+
- Ollama نصب‌شده ([دانلود](https://ollama.ai))
- Windows 10/11

### مرحله ۱: نصب Ollama
1. Ollama را از https://ollama.ai دانلود کنید
2. نصب کنید و اجرا کنید
3. مدل Qwen 2.5 14B را دانلود کنید:
   ```bash
   ollama pull qwen2.5:14b
   ```
   این فرآیند ۵-۱۰ دقیقه طول می‌کشد.

### مرحله ۲: تنظیم محیط Python
```bash
# ایجاد virtual environment
python -m venv venv

# فعال کردن virtual environment
venv\Scripts\activate

# نصب dependencies
pip install -r requirements.txt
```

### مرحله ۳: اجرای برنامه
```bash
# مطمئن شوید Ollama در حال اجرا است
# سپس اجرا کنید:
python main.py
```

برنامه در: `http://localhost:8000` شروع خواهد شد

### مرحله ۴: دسترسی به رابط وب
مرورگر را باز کنید و به اینجا بروید: **http://localhost:8000**

باید ببینید:
- ✓ وضعیت اتصال (باید "Connected - Ready" نشان دهد)
- کادر ورودی دستور
- پنل تاریخچه
- دکمه‌های عملیات سریع

### دستورات موجود (فارسی)

#### عملیات فایل
- "یک فایل به نام تست.txt در C:\Users\Desktop بساز"
- "فایل تست.txt را حذف کن"
- "تمام فایل‌های .log را پیدا کن"
- "فایل oldname.txt را به newname.txt تغییر نام بده"

#### عملیات پوشه
- "یک پوشه به نام پروژه‌ام بساز"
- "پوشه پروژه‌ام را حذف کن"
- "محتوای C:\Users\Desktop را نشان بده"

#### عملیات سیستم
- "فایل‌های موقتی را پاک کن"
- "اطلاعات سیستم را نشان بده"
- "فضای دیسک درایو C را نشان بده"

### حل مشکلات

**مشکل: وضعیت "Ollama Offline"**
- مطمئن شوید Ollama در حال اجرا است (بررسی سینی سیستم)
- سعی کنید: `ollama serve`
- بررسی کنید که پورت 11434 مسدود نباشد

**مشکل: مدل پیدا نشد**
- اجرا کنید: `ollama pull qwen2.5:14b`
- مدل‌های موجود را بررسی کنید: `ollama list`

**مشکل: پورت 8000 قبلاً استفاده شده است**
- پورت را در main.py تغییر دهید: `uvicorn.run(app, host="0.0.0.0", port=8001, ...)`

**مشکل: رفع اختیار هنگام ایجاد/حذف فایل**
- PowerShell را به عنوان Administrator اجرا کنید
- یا مجوزهای فایل/پوشه را در Windows تنظیم کنید

### ویژگی‌ها
✅ پشتیبانی چند زبانه (انگلیسی، فارسی و غیره)
✅ تجزیه دستور با هوش مصنوعی (Qwen 2.5)
✅ مدیریت فایل و پوشه
✅ اطلاعات سیستم
✅ ردیابی تاریخچه دستورات
✅ نظارت وضعیت بلادرنگ
✅ رابط وب واکنش‌شناس
✅ امنیت: دستورات خطرناک مسدود‌شده
✅ ثبت جامع رویدادها

### تنظیمات
در main.py این موارد را در صورت نیاز ویرایش کنید:
- `OLLAMA_API_URL`: پیش‌فرض "http://localhost:11434"
- `MODEL_NAME`: پیش‌فرض "qwen2.5:14b"
- `TEMP_DIR`: پوشه موقتی Windows پیش‌فرض
- `MAX_COMMAND_LENGTH`: پیش‌فرض ۵۰۰ کاراکتر

### نکات کارایی
- اولین دستور ممکن است ۵-۱۰ ثانیه طول بکشد (مقداردهی مدل)
- دستورات بعدی سریع‌تر هستند (۱-۳ ثانیه)
- جستجوی فایل در فهرست‌های بزرگ ممکن است زمان بیشتری ببرد
- سیستم برای مدل Qwen 2.5 14B بهینه‌شده است

### اطلاعات امنیتی
- دستورات خطرناک به طور خودکار مسدود می‌شوند
- تمام دستورات ثبت می‌شوند
- عملیات فایل تأیید می‌شوند
- فقط عملیات پشتیبانی‌شده مجاز هستند

---

## Advanced Configuration

### Environment Variables
```bash
set OLLAMA_API_URL=http://localhost:11434
set MODEL_NAME=qwen2.5:14b
set TEMP_DIR=C:\Users\YourUsername\AppData\Local\Temp
```

### Custom Port
To run on a different port:
```bash
python main.py --port 8001
# Or modify in main.py:
# uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Logging
All activities are logged to `command_assistant.log`
View logs:
```bash
# Real-time log viewing
Get-Content command_assistant.log -Tail 50 -Wait
```

---

## API Documentation

### POST /api/execute
Execute a natural language command
```json
{
  "command": "create a file named test.txt"
}
```

Response:
```json
{
  "success": true,
  "message": "File created successfully: test.txt",
  "operation": "file_create",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### GET /api/history
Get command execution history
Returns last 50 commands with timestamps and results

### DELETE /api/history
Clear all command history

### GET /api/health
Check system and Ollama health status

### GET /api/system-info
Get detailed system information

---

## Support & Feedback

If you encounter issues:
1. Check the log file: `command_assistant.log`
2. Ensure Ollama is running: `ollama list`
3. Verify Python version: `python --version`
4. Check port availability: Port 8000 and 11434

For more information visit:
- Ollama: https://ollama.ai
- FastAPI: https://fastapi.tiangolo.com
- Qwen Models: https://github.com/QwenLM/Qwen2.5

---

Version: 1.0.0
Last Updated: 2024
License: MIT
