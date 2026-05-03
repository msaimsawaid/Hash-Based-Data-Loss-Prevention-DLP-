"""
Cryptographic Core Module for Hash-Based DLP
Implements SHA-3 hashing for sensitive data detection
"""

import hashlib
import json
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class HashResult:
    """Data class for hash operation results"""
    algorithm: str
    hash_value: str
    input_length: int
    timestamp: str


class SHA3DLP:
    """
    SHA-3 based Data Loss Prevention cryptographic core
    Implements SHA-3 (Keccak) for secure hashing of sensitive data
    """
    
    def __init__(self, variant: str = "sha3_256"):
        """
        Initialize SHA-3 DLP core
        
        Args:
            variant: SHA-3 variant (sha3_224, sha3_256, sha3_384, sha3_512)
        """
        self.supported_variants = {
            "sha3_224": hashlib.sha3_224,
            "sha3_256": hashlib.sha3_256,
            "sha3_384": hashlib.sha3_384,
            "sha3_512": hashlib.sha3_512
        }
        
        if variant not in self.supported_variants:
            raise ValueError(f"Unsupported variant. Use one of: {list(self.supported_variants.keys())}")
        
        self.variant = variant
        self.hash_func = self.supported_variants[variant]
    
    def hash_data(self, data: bytes) -> HashResult:
        """
        Hash data using SHA-3
        
        Args:
            data: Raw bytes to hash
            
        Returns:
            HashResult object containing hash and metadata
        """
        import time
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        hasher = self.hash_func()
        hasher.update(data)
        hash_hex = hasher.hexdigest()
        
        return HashResult(
            algorithm=self.variant,
            hash_value=hash_hex,
            input_length=len(data),
            timestamp=timestamp
        )
    
    def hash_string(self, text: str) -> HashResult:
        """
        Hash string data using SHA-3
        
        Args:
            text: String to hash
            
        Returns:
            HashResult object
        """
        data = text.encode('utf-8')
        return self.hash_data(data)
    
    def hash_file(self, file_path: str, chunk_size: int = 8192) -> HashResult:
        """
        Hash file contents using SHA-3
        
        Args:
            file_path: Path to file
            chunk_size: Size of chunks to read
            
        Returns:
            HashResult object
        """
        import time
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        hasher = self.hash_func()
        total_length = 0
        
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
                total_length += len(chunk)
        
        return HashResult(
            algorithm=self.variant,
            hash_value=hasher.hexdigest(),
            input_length=total_length,
            timestamp=timestamp
        )
    
    def compare_hashes(self, hash1: str, hash2: str) -> bool:
        """
        Compare two hash values (constant-time comparison)
        
        Args:
            hash1: First hash value
            hash2: Second hash value
            
        Returns:
            True if hashes match, False otherwise
        """
        import hmac
        
        # Constant-time comparison to prevent timing attacks
        return hmac.compare_digest(hash1, hash2)
    
    def generate_fingerprint(self, data: bytes, salt: Optional[bytes] = None) -> str:
        """
        Generate a fingerprint with optional salt for enhanced security
        
        Args:
            data: Data to fingerprint
            salt: Optional salt value
            
        Returns:
            Hex-encoded fingerprint
        """
        hasher = self.hash_func()
        
        if salt:
            hasher.update(salt)
        
        hasher.update(data)
        return hasher.hexdigest()


class KeyManager:
    """
    Manages cryptographic keys and salts for the DLP system
    """
    
    @staticmethod
    def generate_salt(length: int = 32) -> bytes:
        """
        Generate a cryptographically secure random salt
        
        Args:
            length: Length of salt in bytes
            
        Returns:
            Random salt bytes
        """
        import secrets
        return secrets.token_bytes(length)
    
    @staticmethod
    def generate_master_key() -> bytes:
        """
        Generate a master key for the DLP system
        
        Returns:
            256-bit master key
        """
        import secrets
        return secrets.token_bytes(32)
    
    @staticmethod
    def derive_key(password: str, salt: bytes, iterations: int = 100000) -> bytes:
        """
        Derive a key from password using PBKDF2
        
        Args:
            password: Password string
            salt: Salt bytes
            iterations: Number of iterations
            
        Returns:
            Derived key bytes
        """
        import hashlib
        
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            iterations,
            dklen=32
        )
