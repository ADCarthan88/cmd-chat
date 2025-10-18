import random
import time
import requests
from typing import List, Tuple

class OnionRouter:
    """Multi-hop proxy chain for enhanced anonymity"""
    
    def __init__(self):
        self.proxy_chains = [
            # Tor nodes
            [('127.0.0.1', 9050)],
            # I2P nodes (if available)
            [('127.0.0.1', 4444)],
            # Custom proxy chains
            [('proxy1.example.com', 1080), ('proxy2.example.com', 1080)],
        ]
        self.current_chain = None
        self.rotation_interval = 100
        self.request_count = 0
    
    def get_proxy_chain(self) -> List[Tuple[str, int]]:
        """Get current proxy chain, rotate if needed"""
        self.request_count += 1
        
        if (self.request_count % self.rotation_interval == 0 or 
            self.current_chain is None):
            self._rotate_chain()
        
        return self.current_chain
    
    def _rotate_chain(self):
        """Rotate to a different proxy chain"""
        available_chains = [chain for chain in self.proxy_chains 
                          if self._test_chain(chain)]
        
        if available_chains:
            self.current_chain = random.choice(available_chains)
        else:
            # Fallback to Tor
            self.current_chain = [('127.0.0.1', 9050)]
    
    def _test_chain(self, chain: List[Tuple[str, int]]) -> bool:
        """Test if proxy chain is working"""
        try:
            # Quick connectivity test
            import socket
            for host, port in chain:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((host, port))
                sock.close()
                if result != 0:
                    return False
            return True
        except:
            return False
    
    def setup_session_proxy(self, session: requests.Session):
        """Setup proxy for requests session"""
        chain = self.get_proxy_chain()
        if chain:
            proxy_url = f"socks5://{chain[0][0]}:{chain[0][1]}"
            session.proxies = {
                'http': proxy_url,
                'https': proxy_url
            }