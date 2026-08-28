"""
The Third Eye OSINT: Input Classification
Classify target input type and route to appropriate modules
"""

import re
from typing import Optional
from enum import Enum


class InputType(str, Enum):
    """Supported input types"""
    EMAIL = "email"
    USERNAME = "username"
    PHONE = "phone"
    DOMAIN = "domain"
    IP = "ip"
    HASH = "hash"
    IMAGE = "image"
    URL = "url"
    COMPANY = "company"
    WALLET = "wallet"
    NAME = "name"
    DARKWEB = "darkweb"
    UNKNOWN = "unknown"


def classify_input(target: str) -> str:
    """
    Classify input target and return its type
    
    Args:
        target: The target string to classify
        
    Returns:
        InputType as string
    """
    target = target.strip().lower()
    
    # Email
    if is_email(target):
        return InputType.EMAIL.value
    
    # Domain
    if is_domain(target):
        return InputType.DOMAIN.value
    
    # IP Address (IPv4 or IPv6)
    if is_ip(target):
        return InputType.IP.value
    
    # Phone Number
    if is_phone(target):
        return InputType.PHONE.value
    
    # Hash (MD5, SHA1, SHA256, SHA512)
    if is_hash(target):
        return InputType.HASH.value
    
    # URL
    if is_url(target):
        return InputType.URL.value
    
    # Cryptocurrency Wallet
    if is_wallet(target):
        return InputType.WALLET.value
    
    # Image file path
    if is_image(target):
        return InputType.IMAGE.value
    
    # Dark web URL
    if is_darkweb(target):
        return InputType.DARKWEB.value
    
    # Username (alphanumeric, underscores, hyphens)
    if is_username(target):
        return InputType.USERNAME.value
    
    # Default to name for text input
    return InputType.NAME.value


def is_email(target: str) -> bool:
    """Check if target is an email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, target))


def is_domain(target: str) -> bool:
    """Check if target is a domain (no protocol, not an IP)"""
    # Exclude IP addresses and URLs with protocol
    if "://" in target or target.replace('.', '').isdigit():
        return False
    
    # Check domain pattern
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    return bool(re.match(pattern, target))


def is_ip(target: str) -> bool:
    """Check if target is an IP address (IPv4 or IPv6)"""
    # IPv4
    ipv4_pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
    if re.match(ipv4_pattern, target):
        return True
    
    # IPv6
    ipv6_pattern = r'^(([0-9a-fA-F]{1,4}:){7,7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4})$'
    if re.match(ipv6_pattern, target):
        return True
    
    return False


def is_phone(target: str) -> bool:
    """Check if target is a phone number"""
    # Remove common formatting characters
    cleaned = re.sub(r'[\s\-\(\)\+]', '', target)
    
    # Check if it's mostly digits with at least 8 digits
    if len(cleaned) >= 8 and cleaned.isdigit():
        return True
    
    # Check international format
    if target.startswith('+') and len(cleaned) >= 11:
        return True
    
    return False


def is_hash(target: str) -> bool:
    """Check if target is a hash (MD5, SHA1, SHA256, SHA512)"""
    target = target.lower()
    
    # MD5 (32 hex chars)
    if len(target) == 32 and all(c in '0123456789abcdef' for c in target):
        return True
    
    # SHA1 (40 hex chars)
    if len(target) == 40 and all(c in '0123456789abcdef' for c in target):
        return True
    
    # SHA256 (64 hex chars)
    if len(target) == 64 and all(c in '0123456789abcdef' for c in target):
        return True
    
    # SHA512 (128 hex chars)
    if len(target) == 128 and all(c in '0123456789abcdef' for c in target):
        return True
    
    return False


def is_url(target: str) -> bool:
    """Check if target is a URL"""
    pattern = r'^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$'
    return bool(re.match(pattern, target))


def is_wallet(target: str) -> bool:
    """Check if target is a cryptocurrency wallet address"""
    target = target.lower()
    
    # Bitcoin (26-35 alphanumeric chars, starts with 1, 3, or bc1)
    if (len(target) >= 26 and target[0] in '13' and target.isalnum()) or target.startswith('bc1'):
        return True
    
    # Ethereum (42 chars, starts with 0x)
    if target.startswith('0x') and len(target) == 42 and all(c in '0123456789abcdef' for c in target[2:]):
        return True
    
    return False


def is_image(target: str) -> bool:
    """Check if target is an image file path"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg'}
    return any(target.lower().endswith(ext) for ext in image_extensions)


def is_darkweb(target: str) -> bool:
    """Check if target is a Tor/dark web URL"""
    # .onion addresses
    if target.endswith('.onion') or '.onion/' in target:
        return True
    
    # i2p addresses
    if target.endswith('.i2p') or '.i2p/' in target:
        return True
    
    # Zeronet
    if 'zeronet' in target.lower():
        return True
    
    return False


def is_username(target: str) -> bool:
    """Check if target is a valid username"""
    # Allow alphanumeric, underscores, hyphens, dots
    pattern = r'^[a-zA-Z0-9._-]{3,32}$'
    return bool(re.match(pattern, target))


__all__ = [
    "InputType", "classify_input", "is_email", "is_domain", "is_ip",
    "is_phone", "is_hash", "is_url", "is_wallet", "is_image",
    "is_darkweb", "is_username"
]
