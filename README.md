# FUD Dropper v2.0

A fully undetectable (FUD) payload dropper tool that encrypts and delivers executables remotely.

Created by Mass Destruction

---

## 🚀 Features

- **Base64 Encoding/Decoding** - Convert EXE files to text format
- **Fernet Encryption** - Military-grade symmetric encryption
- **Remote Payload Delivery** - Downloads from Pastebin or other hosting services
- **Memory Execution** - Runs payloads directly from memory
- **Code Obfuscation** - Optional code bloat for AV evasion
- **Digital Signing** - Sign executables with certificates
- **Detailed Logging** - Comprehensive file-based logging system

---

## 📋 Requirements

- Python 3.7+
- Windows OS
- Virtual environment (recommended)

### Python Dependencies
```
cryptography
requests
colorama
pyinstaller
```

---

## 🛠️ Installation

1. **Clone or download** this repository

2. **Create virtual environment** (optional but recommended):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the tool**:
   ```powershell
   python FudDropper.py
   ```

---

## 📖 Usage Workflow

### Complete Workflow: EXE → Base64 → Encrypt → Upload → Generate Loader → Execute

### Step 1: Encode EXE to Base64
```
Option 1: Encode EXE to Base64
- Input: Your payload.exe
- Output: payload_base64.txt
```

### Step 2: Encrypt Base64 File
```
Option 3: Encrypt Base64 text file
- Input: payload_base64.txt
- Output: encrypted_payload.txt + encryption_key.txt
- Note: The output is ready for Pastebin/web upload
```

### Step 3: Upload to Pastebin
1. Go to https://pastebin.com or https://pastes.io
2. Upload the `encrypted_payload.txt` content
3. Get the **RAW URL** (e.g., `https://pastebin.com/raw/xxxxx`)

### Step 4: Generate Loader
```
Option 5: Generate Memory Loader
- Input: 
  - Pastebin RAW URL
  - encryption_key.txt
- Output: loader.py (standalone script)
- Optional: Compile to EXE
```

### Step 5: Deploy
- Share the compiled `loader.exe`
- When executed, it will:
  1. Download encrypted payload from URL
  2. Decrypt using embedded key
  3. Decode base64 to get original EXE
  4. Execute in memory

---

## 🔐 Menu Options

### 1. Encode EXE to Base64
Converts any executable to base64 text format for easy handling.

### 2. Decode Base64 to EXE (Testing)
Reverses the encoding process for verification.

### 3. Encrypt Base64 File
Encrypts the base64 text file using Fernet encryption. Output is base64-encoded and ready for web upload.

### 4. Decrypt File (Testing)
Decrypts an encrypted file for verification.

### 5. Generate Memory Loader
Creates a Python script that downloads, decrypts, and executes the payload remotely.

### 6. Add Code Bloat
*(Currently unavailable - under development)*

### 7. Sign Executable
Digitally sign your executable with a certificate (requires Windows SDK).

### 8. Exit
Close the application.

---

## 🔧 Technical Details

### Encryption Flow
```
Original EXE → Base64 Encode → Fernet Encrypt → Base64 Encode → Upload
```

### Decryption Flow (Loader)
```
Download → Base64 Decode → Fernet Decrypt → Base64 Decode → Execute
```

### Supported Hosting Services
- Pastebin (pastebin.com)
- Pastes.io (pastes.io)
- GitHub Gist
- Any raw text hosting service

---

## 📝 Logging

All operations are logged to `logs/fuddropper_YYYYMMDD_HHMMSS.log`

Logs include:
- Detailed error traces
- File operations
- User inputs
- System information

---

## ⚠️ Important Notes

### Headers for Pastebin
The loader uses enhanced browser-like headers to avoid 403 errors:
```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...',
    'Accept': 'text/html,application/xhtml+xml,...',
    'Accept-Language': 'en-US,en;q=0.5',
    'Referer': 'https://pastebin.com/'
}
```

### Architecture Compatibility
- The loader validates PE headers (MZ signature)
- Checks for 32-bit vs 64-bit compatibility
- Displays architecture information before execution

### Windows Defender
- Code obfuscation helps but is not guaranteed
- Test in isolated environment first
- Consider using packers/crypters for additional protection

---

## 🐛 Troubleshooting

### "Failed to download payload: 403"
- Pastebin may be blocking your IP
- Try using pastes.io or another service
- Add more browser-like headers
- Use a VPN or proxy

### "Not compatible with Windows version"
- Architecture mismatch (32-bit vs 64-bit)
- Verify your original payload matches target system
- Check PE header validation output

### "name 'add_code_bloat' is not defined"
- Code bloat feature is currently disabled
- Select "n" when asked about code bloat

### Duplicate log entries
- Fixed in latest version
- `setup_logging()` is now called only once

---

## 🔒 Legal Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**

This tool is designed for security research, penetration testing, and educational purposes only. 

**You must have explicit permission** to test on any system you do not own.

Unauthorized access to computer systems is illegal. The author is not responsible for any misuse or damage caused by this tool.

Use responsibly and ethically.

---

## 📞 Support

For issues, questions, or contributions:
- Check the logs folder for detailed error information
- Review this README for common solutions
- Ensure all dependencies are installed correctly

---

## 🎯 Roadmap

- [ ] Add code bloat/obfuscation feature
- [ ] Support for more hosting services
- [ ] GUI interface
- [ ] Process injection methods
- [ ] Anti-VM/Anti-Debug techniques
- [ ] Multiple encryption methods

---

## 📄 License

This project is provided as-is for educational purposes.

---

**Version:** 2.0  
**Last Updated:** November 7, 2025  
**Python Version:** 3.7+  
**Platform:** Windows
