import os
import gc
import mlock
import ctypes
from typing import Any
import secrets

class SecureMemory:
    """Advanced memory protection for sensitive data"""
    
    def __init__(self):
        self.protected_regions = []
        self.canary_values = {}
        
    def allocate_secure(self, size: int) -> bytearray:
        """Allocate memory that can't be swapped to disk"""
        data = bytearray(size)
        try:
            # Lock memory to prevent swapping
            if hasattr(mlock, 'mlock'):
                mlock.mlock(data)
            self.protected_regions.append(data)
        except:
            pass
        return data
    
    def secure_zero(self, data: Any):
        """Securely zero memory"""
        if isinstance(data, (bytes, bytearray)):
            # Overwrite with random data first
            for i in range(len(data)):
                data[i] = secrets.randbits(8)
            # Then zero
            for i in range(len(data)):
                data[i] = 0
        elif isinstance(data, str):
            # For strings, try to overwrite the underlying buffer
            try:
                buffer = (ctypes.c_char * len(data)).from_address(id(data) + 20)
                for i in range(len(buffer)):
                    buffer[i] = b'\x00'
            except:
                pass
    
    def add_canary(self, obj_id: str) -> bytes:
        """Add canary value to detect memory corruption"""
        canary = secrets.token_bytes(8)
        self.canary_values[obj_id] = canary
        return canary
    
    def check_canary(self, obj_id: str, canary: bytes) -> bool:
        """Check if canary is intact"""
        return self.canary_values.get(obj_id) == canary
    
    def cleanup_all(self):
        """Cleanup all protected memory"""
        for region in self.protected_regions:
            self.secure_zero(region)
            try:
                if hasattr(mlock, 'munlock'):
                    mlock.munlock(region)
            except:
                pass
        
        self.protected_regions.clear()
        self.canary_values.clear()
        
        # Force garbage collection
        gc.collect()

class AntiDebug:
    """Anti-debugging and analysis protection"""
    
    @staticmethod
    def detect_debugger() -> bool:
        """Detect if debugger is attached"""
        try:
            # Windows specific
            if os.name == 'nt':
                kernel32 = ctypes.windll.kernel32
                return kernel32.IsDebuggerPresent()
            
            # Linux specific
            with open('/proc/self/status', 'r') as f:
                for line in f:
                    if line.startswith('TracerPid:'):
                        return int(line.split()[1]) != 0
        except:
            pass
        return False
    
    @staticmethod
    def detect_vm() -> bool:
        """Detect if running in virtual machine"""
        vm_indicators = [
            'VMware', 'VirtualBox', 'QEMU', 'Xen',
            'Microsoft Corporation', 'innotek GmbH'
        ]
        
        try:
            # Check system manufacturer
            if os.name == 'nt':
                import subprocess
                result = subprocess.check_output(
                    'wmic computersystem get manufacturer', 
                    shell=True, text=True
                )
                for indicator in vm_indicators:
                    if indicator.lower() in result.lower():
                        return True
        except:
            pass
        return False
    
    @staticmethod
    def obfuscate_execution():
        """Add execution obfuscation"""
        # Random delays
        import time
        time.sleep(secrets.randbelow(100) / 1000)
        
        # Dummy operations
        dummy = 0
        for i in range(secrets.randbelow(1000)):
            dummy += i * 2
        
        return dummy % 2 == 0