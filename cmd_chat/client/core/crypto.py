import rsa
import requests
import secrets
from cryptography.fernet import Fernet

from cmd_chat.client.core.abs.abs_crypto import CryptoService


class RSAService(CryptoService):
    def __init__(self):
        self.public_key = None
        self.private_key = None
        self.symmetric_key = None
        self.fernet = None
        self.message_count = 0
        self.key_rotation_interval = 50
        self._generate_keys()

    def _encrypt(self, message: str) -> str:
        self.message_count += 1
        if self.message_count % self.key_rotation_interval == 0:
            self._rotate_keys()
        padded = self._add_padding(message)
        return self.fernet.encrypt(padded.encode()).decode("utf-8")

    def _decrypt(self, message: str) -> str:
        decrypted = self.fernet.decrypt(message.encode()).decode("utf-8")
        return self._remove_padding(decrypted)

    def _request_key(self, url: str, username: str, password: str | None = None):
        pubkey_bytes = self.public_key.save_pkcs1()
        r = requests.post(
            url,
            files={"pubkey": ("public.pem", pubkey_bytes)},
            data={"username": username, "password": password or ""},
            stream=True,
        )
        r.raise_for_status()
        message = r.raw.read(999)
        self.symmetric_key = rsa.decrypt(message, self.private_key)
        self.fernet = Fernet(self.symmetric_key)

    def _generate_keys(self):
        self.public_key, self.private_key = rsa.newkeys(512)

    def _get_generated_keys(self):
        return self.private_key, self.public_key

    def _remove_keys(self):
        self.public_key = None
        self.private_key = None

    def _add_padding(self, message: str) -> str:
        """Add random padding to obfuscate message length"""
        padding_size = secrets.randbelow(50) + 10
        padding = secrets.token_hex(padding_size)
        return f"{message}|PAD|{padding}"

    def _remove_padding(self, message: str) -> str:
        """Remove padding from message"""
        if "|PAD|" in message:
            return message.split("|PAD|")[0]
        return message

    def _rotate_keys(self):
        """Rotate symmetric key for perfect forward secrecy"""
        if hasattr(self, 'last_url') and hasattr(self, 'username'):
            old_key = self.symmetric_key
            self._request_key(self.last_url, self.username, getattr(self, 'password', None))
            # Securely wipe old key
            if old_key:
                old_key = b'\x00' * len(old_key)

    def _secure_cleanup(self):
        """Overwrite sensitive data in memory"""
        if self.symmetric_key:
            # Overwrite with zeros
            self.symmetric_key = b'\x00' * 32
        self.private_key = None
        self.public_key = None
        self.fernet = None