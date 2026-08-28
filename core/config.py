"""
The Third Eye OSINT: Unified Configuration System
Unified configuration for all platform components
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"
CACHE_DIR = BASE_DIR / ".cache"


@dataclass
class DatabaseConfig:
    """Database configuration for unified OSINT platform"""
    # SQLite for investigations, cases, and metadata
    db_path: str = str(BASE_DIR / "third_eye_osint.db")
    cache_db_path: str = str(BASE_DIR / "third_eye_osint_cache.db")
    echo: bool = False  # SQL logging
    pool_size: int = 10
    max_overflow: int = 20


@dataclass
class WebConfig:
    """Web server configuration"""
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    secret_key: str = os.getenv("SECRET_KEY", "third-eye-dev-key-change-in-production")
    max_content_length: int = 50 * 1024 * 1024  # 50MB for file uploads


@dataclass
class APIConfig:
    """API Keys and external service configuration"""
    # Shodan
    shodan_api_key: Optional[str] = os.getenv("SHODAN_API_KEY")
    
    # VirusTotal
    virustotal_api_key: Optional[str] = os.getenv("VIRUSTOTAL_API_KEY")
    
    # Twitter/X
    twitter_api_key: Optional[str] = os.getenv("TWITTER_API_KEY")
    twitter_api_secret: Optional[str] = os.getenv("TWITTER_API_SECRET")
    
    # OpenAI (for AI clustering)
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")

    # Google Cloud (for reverse image search)
    google_api_key: Optional[str] = os.getenv("GOOGLE_API_KEY")

    # Have I Been Pwned
    haveibeenpwned_api_key: Optional[str] = os.getenv("HIBP_API_KEY")

    # Censys
    censys_api_id: Optional[str] = os.getenv("CENSYS_API_ID")
    censys_api_secret: Optional[str] = os.getenv("CENSYS_API_SECRET")

    # Proxies
    proxy_url: Optional[str] = os.getenv("PROXY_URL")
    tor_socks_proxy: str = "socks5://127.0.0.1:9050"


@dataclass
class FeatureConfig:
    """Feature flags for OSINT capabilities"""
    # Image OSINT modules
    enable_image_osint: bool = True
    enable_ocr: bool = True
    enable_reverse_image_search: bool = True
    enable_exif_extraction: bool = True
    
    # Dark Web OSINT modules
    enable_dark_web: bool = True
    enable_tor: bool = True
    
    # External Tools integration
    enable_amass: bool = True
    enable_assetfinder: bool = True
    enable_sherlock: bool = True
    enable_maigret: bool = True
    
    # AI Features
    enable_ai_clustering: bool = True
    enable_embeddings: bool = True
    ai_provider: str = "ollama"  # ollama, openai, huggingface
    
    # Case Management modules
    enable_cases: bool = True
    enable_timeline: bool = True
    
    # Reports & Visualization
    enable_pdf_reports: bool = True
    enable_graph_visualization: bool = True
    enable_html_reports: bool = True
    
    # Rate Limiting
    enable_rate_limiting: bool = True
    requests_per_minute: int = 60


@dataclass
class SecurityConfig:
    """Security and authentication settings"""
    # Authentication
    enable_authentication: bool = False
    enable_oauth: bool = False
    
    # HTTPS
    use_https: bool = False
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None
    
    # CORS
    cors_origins: list = None
    
    # Rate Limiting
    enable_api_rate_limiting: bool = True
    api_rate_limit: str = "100 per hour"


@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = os.getenv("LOG_LEVEL", "INFO")
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file: str = str(LOGS_DIR / "third-eye.log")
    max_bytes: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
    use_json_logging: bool = True


@dataclass
class ThirdEyeOSINTConfig:
    """Master configuration for The Third Eye OSINT"""
    # Core settings
    app_name: str = "The Third Eye OSINT"
    app_version: str = "2.0.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # Sub-configurations
    database: DatabaseConfig = None
    web: WebConfig = None
    api: APIConfig = None
    features: FeatureConfig = None
    security: SecurityConfig = None
    logging: LoggingConfig = None
    
    # Input types supported (unified from both projects)
    supported_input_types: list = None
    
    # Module/Plugin configuration
    enable_plugins: bool = True
    plugin_dir: str = str(BASE_DIR.parent / "plugins")
    modules_dir: str = str(BASE_DIR.parent / "modules")
    integrations_dir: str = str(BASE_DIR.parent / "integrations")
    
    # Investigation defaults
    investigation_timeout: int = 600  # seconds
    max_concurrent_tasks: int = 10
    cache_ttl: int = 86400  # 24 hours
    
    def __post_init__(self):
        """Initialize sub-configurations"""
        if self.database is None:
            self.database = DatabaseConfig()
        if self.web is None:
            self.web = WebConfig()
        if self.api is None:
            self.api = APIConfig()
        if self.features is None:
            self.features = FeatureConfig()
        if self.security is None:
            self.security = SecurityConfig()
        if self.logging is None:
            self.logging = LoggingConfig()
        
        if self.supported_input_types is None:
            self.supported_input_types = [
                "username",
                "email",
                "phone",
                "domain",
                "ip",
                "hash",
                "image",
                "url",
                "company",
                "wallet",
                "name",
                "darkweb"
            ]
        
        if self.security.cors_origins is None:
            if self.environment == "production":
                self.security.cors_origins = ["https://yourdomain.com"]
            else:
                self.security.cors_origins = ["*"]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert config to JSON string"""
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    @staticmethod
    def from_json(json_str: str) -> "ThirdEyeOSINTConfig":
        """Load config from JSON string"""
        data = json.loads(json_str)
        return ThirdEyeOSINTConfig(**data)


# Create config file directories
for directory in [DATA_DIR, UPLOADS_DIR, REPORTS_DIR, LOGS_DIR, CACHE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Global config instance
config = ThirdEyeOSINTConfig()

# Export configuration
__all__ = ["config", "ThirdEyeOSINTConfig", "DatabaseConfig", "WebConfig", "APIConfig"]
