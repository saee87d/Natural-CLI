# Command Guide - دستورات و مثال‌ها

## Command Categories & Examples

### 1. FILE CREATION (ایجاد فایل)

#### English Examples:
```
"create a file named report.txt"
"create a new document called notes.md in my desktop"
"make a file test.py with python code"
"create file config.json in C:\Users\Public"
"new file backup.zip"
```

#### Persian Examples:
```
"یک فایل به نام گزارش.txt بساز"
"یک فایل جدید تحت عنوان یادداشت‌ها.md روی میز‌کار من بساز"
"یک فایل پایتون بساز"
"فایل تنظیمات.json رو بساز"
"فایل جدید پشتیبان.zip بساز"
```

#### Expected Output:
```
✓ File created successfully: C:\Users\YourName\Desktop\report.txt
```

---

### 2. FILE DELETION (حذف فایل)

#### English Examples:
```
"delete the report.txt file"
"remove old_backup.zip"
"delete test.log from my downloads folder"
"remove all temporary files"
```

#### Persian Examples:
```
"فایل گزارش.txt را حذف کن"
"پشتیبان_قدیمی.zip را حذف کن"
"فایل test.log را از پوشه دانلودها حذف کن"
"تمام فایل‌های موقتی را حذف کن"
```

#### Expected Output:
```
✓ File deleted successfully: C:\Users\YourName\Documents\report.txt
```

---

### 3. FILE SEARCH (جستجوی فایل)

#### English Examples:
```
"find all .log files on my computer"
"search for *.txt files"
"locate all pdf documents"
"search for backup files"
"find documents containing error"
```

#### Persian Examples:
```
"تمام فایل‌های .log را پیدا کن"
"تمام فایل‌های *.txt را جستجو کن"
"تمام اسناد PDF را پیدا کن"
"فایل‌های پشتیبان را جستجو کن"
```

#### Expected Output:
```
Found 5 file(s) matching '*.log':
C:\Users\YourName\AppData\Local\Temp\app.log
C:\Users\YourName\AppData\Local\Temp\error.log
C:\Windows\Logs\system.log
...
```

---

### 4. FILE RENAME (تغییر نام فایل)

#### English Examples:
```
"rename oldname.txt to newname.txt"
"change report_draft.doc to report_final.doc"
"rename backup.zip to backup_2024.zip"
```

#### Persian Examples:
```
"نام پوشه_قدیمی را به پوشه_جدید تغییر بده"
"فایل draft.txt را به final.txt تغییر نام بده"
"پشتیبان.zip را به پشتیبان_۱۴۰۳.zip تغییر بده"
```

#### Expected Output:
```
✓ File renamed successfully: oldname.txt -> newname.txt
```

---

### 5. FOLDER CREATION (ایجاد پوشه)

#### English Examples:
```
"create a new folder called Projects"
"make a folder named MyDocuments in desktop"
"create folder archive in C:\Users\Public"
"new folder backup"
"create directory named 2024"
```

#### Persian Examples:
```
"یک پوشه جدید به نام پروژه‌ها بساز"
"یک پوشه تحت عنوان اسناد_من روی میز‌کار بساز"
"یک پوشه بایگانی بساز"
"یک پوشه جدید تحت عنوان ۱۴۰۳ بساز"
```

#### Expected Output:
```
✓ Folder created successfully: C:\Users\YourName\Desktop\Projects
```

---

### 6. FOLDER DELETION (حذف پوشه)

#### English Examples:
```
"delete the Projects folder"
"remove old_backup folder"
"delete temp files folder"
"remove backup directory"
```

#### Persian Examples:
```
"پوشه پروژه‌ها را حذف کن"
"پوشه پشتیبان_قدیمی را حذف کن"
"پوشه فایل‌های موقتی را حذف کن"
```

#### Expected Output:
```
✓ Folder deleted successfully: C:\Users\YourName\Desktop\Projects
```

---

### 7. LIST FOLDER CONTENTS (نمایش محتوای پوشه)

#### English Examples:
```
"show contents of my documents folder"
"list files in C:\Users\Public"
"what's in desktop directory"
"show all files in current directory"
"list files and folders in downloads"
```

#### Persian Examples:
```
"محتوای پوشه اسناد را نشان بده"
"فایل‌های موجود در C:\Users\Public را نشان بده"
"محتوای پوشه میز‌کار چیه"
"تمام فایل‌ها و پوشه‌های دانلودها را نشان بده"
```

#### Expected Output:
```
Directory: C:\Users\YourName\Documents

📁 Folders (3):
  Projects
  Archive
  Backup

📄 Files (5):
  report.txt (2.3KB)
  notes.md (1.5KB)
  config.json (0.8KB)
  ...
```

---

### 8. CLEANUP TEMPORARY FILES (پاک کردن فایل‌های موقتی)

#### English Examples:
```
"clean up temp files"
"remove temporary files"
"cleanup disk space"
"delete temp folders"
"clear temporary directory"
```

#### Persian Examples:
```
"فایل‌های موقتی را پاک کن"
"فایل‌های temp را حذف کن"
"فضای دیسک را پاک کن"
```

#### Expected Output:
```
Cleanup completed!
Deleted 247 items
Freed space: 1.54 GB
```

---

### 9. SYSTEM INFORMATION (اطلاعات سیستم)

#### English Examples:
```
"show system information"
"what's my computer specs"
"display system details"
"show processor information"
"tell me about my system"
```

#### Persian Examples:
```
"اطلاعات سیستم را نشان بده"
"مشخصات کامپیوتر من چیه"
"جزئیات سیستم را نشان بده"
"اطلاعات پردازنده را نشان بده"
```

#### Expected Output:
```
System Information:
Platform: Windows
Platform Release: 10
Platform Version: 10.0.19044
Architecture: AMD64
Processor: Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz
CPU Cores: 8
CPU Usage: 45%
RAM Total: 16.00GB
RAM Used: 8.50GB
RAM Available: 7.50GB
```

---

### 10. DISK SPACE INFORMATION (اطلاعات فضای دیسک)

#### English Examples:
```
"show disk space for C drive"
"how much space is on my C drive"
"display disk usage"
"check disk space"
"show drive C information"
```

#### Persian Examples:
```
"فضای دیسک درایو C را نشان بده"
"درایو C چه فضایی دارد"
"استفاده از دیسک را نشان بده"
"فضای دیسک را بررسی کن"
```

#### Expected Output:
```
Disk Space (C:):
Total: 512.00 GB
Used: 256.50 GB
Free: 255.50 GB
Usage: 50.1%
```

---

## Advanced Usage Patterns

### Multi-language Support
The system automatically detects the language you use:

```
English: "create a file named test.txt"
Persian:  "یک فایل به نام تست.txt بساز"
French:   "créer un fichier nommé test.txt"
German:   "Erstelle eine Datei namens test.txt"
Spanish:  "crear un archivo llamado test.txt"
```

### Complex Paths
```
"create a file in C:\Users\John\Documents\Projects\2024"
"create folder at C:\Users\Public\Shared Files\Archive"
"delete file from C:\Program Files\MyApp\logs"
```

### Wildcards and Patterns
```
"search for *.log files"
"find all .bak files"
"locate *.tmp files"
"search for backup_*.zip files"
"find test_*.py files"
```

### Natural Language Variations
The system is flexible and understands variations:

```
"I want to create a file"
"Can you create a new file?"
"Please make a file for me"
"Would you create a file named test?"
"I need to create a file"

All understood as: Create file
```

---

## Tips & Tricks

### 1. Using Recent Commands
- Look at the History panel on the right
- Click any previous command to see its details
- Use similar commands for faster execution

### 2. Quick Operations
- Click on the operation cards (Create File, Delete File, etc.)
- They auto-fill with a suggestion you can modify

### 3. Large File Searches
- If you get many results, the search is limited to 100 files
- Be more specific with your pattern (e.g., *.log instead of *)

### 4. Special Characters
- Avoid special characters in filenames
- If you must use them, the system will handle them
- Examples: test_file.txt ✓, test-file.txt ✓, test(file).txt ?

### 5. Case Sensitivity
- Windows is case-insensitive
- "Test.txt" and "test.txt" are the same file
- The system handles this automatically

---

## Error Messages & Solutions

### "File already exists"
```
Problem: Trying to create a file that already exists
Solution: Delete the file first or use a different name
```

### "File not found"
```
Problem: File doesn't exist or path is wrong
Solution: Use search function to locate the file first
```

### "Permission denied"
```
Problem: Don't have permission to access the file
Solution: 
  1. Run as Administrator
  2. Check file permissions in Windows
```

### "Folder not found"
```
Problem: Path doesn't exist
Solution: Create the folder first, or verify the path
```

### "Command timed out"
```
Problem: Command took too long to execute
Solution: Try again, or close other applications
```

---

## Performance Tips

1. **First Command**: May take 5-10 seconds (model loads into memory)
2. **Subsequent Commands**: Usually 1-3 seconds
3. **Large Searches**: May take longer on large directories
4. **Keep Ollama Running**: Don't close Ollama if using commands frequently

---

## Supported Languages

✅ English (en)
✅ Persian/Farsi (fa)
✅ French (fr)
✅ German (de)
✅ Spanish (es)
✅ Italian (it)
✅ Portuguese (pt)
✅ Russian (ru)
✅ Chinese (zh)
✅ Japanese (ja)
✅ Korean (ko)

*Note: While Qwen 2.5 supports all these languages, command parsing is optimized for English and Persian.*

---

## API Examples

### Using cURL
```bash
curl -X POST http://localhost:8000/api/execute \
  -H "Content-Type: application/json" \
  -d '{"command": "create a file named test.txt"}'
```

### Using Python requests
```python
import requests

response = requests.post(
    "http://localhost:8000/api/execute",
    json={"command": "create a file named test.txt"}
)
print(response.json())
```

### Using JavaScript fetch
```javascript
fetch('http://localhost:8000/api/execute', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({command: 'create a file named test.txt'})
})
.then(r => r.json())
.then(data => console.log(data))
```

---

Version: 1.0.0
Last Updated: 2024
