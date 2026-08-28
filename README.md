# The Third Eye Osint: Unified OSINT Intelligence Platform

# Overview

**The Third Eye Osint** is a next-generation OSINT (Open Source Intelligence) platform that unifies the best features from two powerful projects:
- **The Third Eye Osint**: Enterprise-grade plugin system and external tool orchestration
- **The Third Eye Osint**: Self-contained image OSINT, dark web support, and interactive analysis

### Key Features

#### 🎯 **Comprehensive Intelligence Gathering**
- Multi-format input support: email, username, domain, IP, phone, hash, image, URL, company, wallet, name, dark web
- Automatic input classification and intelligent module routing
- Parallel module execution for fast results

#### 🖼️ **Image OSINT (from The Third Eye Osint)**
- EXIF data extraction
- OCR text detection
- Reverse image search (Google, Bing)
- Image analysis and metadata

#### 🌐 **Dark Web Capability (from The Third Eye Osint)**
- Native Tor support via SOCKS proxy
- .onion address enumeration
- Marketplace monitoring
- Darkweb-specific findings

#### 🔌 **Plugin Ecosystem (from The Third Eye Osint**
- Dynamic plugin discovery and loading
- External tool integration (Amass, assetfinder, sherlock, maigret, etc.)
- Custom module development support
- Plugin lifecycle management

#### 📊 **Intelligence Features**
- Real-time entity relationship mapping
- Confidence scoring on all results
- Finding aggregation and deduplication
- AI-powered profile clustering
- Semantic embeddings for identity linking

#### 📋 **Case Management (from The Third Eye Osint)**
- Investigation case grouping
- Timeline tracking
- Collaborative notes
- Investigation archiving

#### 📈 **Professional Reporting (from The Third Eye Osint)**
- Multi-format exports (JSON, CSV, HTML, PDF)
- Graph visualization
- Professional report generation
- Data export for further analysis

#### 🤖 **AI Capabilities**
- AI-powered hypothesis clustering
- Semantic similarity analysis
- Entity relationship inference
- Automated entity discovery patterns

---

## Quick Start

### Installation

```bash
# Clone or navigate to The Third Eye Osint
cd The Third Eye Osint

# Install dependencies
pip install -r requirements.txt

# Initialize database
python cli.py init-db
```

### Basic Usage

#### Web Dashboard
```bash
python app.py
# Visit http://localhost:5000
```

#### Command Line
```bash
# Start investigation
python cli.py investigate start john@example.com

# With options
python cli.py investigate start github.com --wait --tags="research"

# Get status
python cli.py investigate status <investigation_id>

# Generate report
python cli.py investigate report <investigation_id> --format=pdf --output=report.pdf
```

#### REST API
```bash
# Create investigation
curl -X POST http://localhost:5000/api/v1/investigations \
  -H "Content-Type: application/json" \
  -d '{"target": "john@example.com"}'

# Get investigation status
curl http://localhost:5000/api/v1/investigations/<investigation_id>/status

# Get report
curl http://localhost:5000/api/v1/investigations/<investigation_id>/report?format=json
```

---

## Architecture

### Core Components

```
The Third Eye Osint/
├── core/
│   ├── config.py          # Unified configuration system
│   ├── database.py        # SQLAlchemy models (merged schemas)
│   ├── engine.py          # Intelligence engine + orchestration
│   ├── input_classifier.py # Input type detection
│   └── __init__.py
├── modules/               # Built-in OSINT modules
├── plugins/               # Third-party plugins
├── integrations/          # External tool wrappers
├── web/                   # Web interface components
├── templates/             # HTML templates
├── static/                # CSS, JS, assets
├── app.py                 # Flask web application
├── cli.py                 # Command-line interface
└── requirements.txt       # Dependencies
```

### Database Schema (Unified)

**Primary Tables:**
- `investigations` - Investigation records with results
- `findings` - Individual findings from modules/sources
- `entities` - Discovered entities (emails, usernames, IPs, etc.)
- `entity_relationships` - Relationships between entities
- `cases` - Investigation case grouping
- `breaches` - Breach data findings
- `darkweb_hits` - Dark web search results
- `public_hits` - Public search results
- `profiles` - Aggregated user profiles with embeddings
- `reports` - Generated reports
- `cache` - API response caching
- `modules` - Module metadata and configuration
- `audit_logs` - Compliance and audit trail

---

## Configuration

### Environment Variables

Create `.env` file:
```env
# Web Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key

# API Keys (optional, for enhanced features)
SHODAN_API_KEY=your-shodan-key
VIRUSTOTAL_API_KEY=your-vt-key
TWITTER_API_KEY=your-twitter-key
OPENAI_API_KEY=your-openai-key

# Proxy Configuration
PROXY_URL=http://proxy:8080
TOR_SOCKS_PROXY=socks5://127.0.0.1:9050

# Logging
LOG_LEVEL=INFO
ENVIRONMENT=production
```

### Configuration File (config.py)

Key settings:
```python
config.database.db_path         # SQLite database location
config.web.port                 # Web server port (default: 5000)
config.features.enable_image_osint  # Enable image analysis
config.features.enable_dark_web     # Enable Tor support
config.investigation_timeout    # Investigation timeout (seconds)
config.max_concurrent_tasks     # Parallel task limit
```

---

## Supported Input Types

| Type | Example | Primary Modules |
|------|---------|-----------------|
| **Email** | john@example.com | holehe, breach_check, sherlock |
| **Username** | @johndoe | maigret, sherlock, image_osint |
| **Domain** | example.com | whois, dns, assetfinder, amass |
| **IP Address** | 192.168.1.1 | whois, shodan, assetfinder |
| **Phone** | +1-555-1234 | holehe, breach_check |
| **Hash** | abc123def456... | virustotal, hash_lookup |
| **Image** | /path/to/image.jpg | image_osint, reverse_search |
| **URL** | https://example.com | web_scan, dns |
| **Company** | Acme Inc | assetfinder, amass, whois |
| **Wallet** | 1A1z7a... | blockchain_lookup |
| **Name** | John Doe | maigret, sherlock |
| **Dark Web** | example.onion | darkweb_search, tor_browse |

---

## API Reference

### Investigations

#### Create Investigation
```
POST /api/v1/investigations
Content-Type: application/json

{
  "target": "john@example.com",
  "case_id": "optional-case-id",
  "modules": ["maigret", "breach_check"],
  "tags": ["phishing", "urgent"]
}

Response:
{
  "status": "success",
  "investigation_id": "uuid-here",
  "message": "Investigation started"
}
```

#### Get Investigation
```
GET /api/v1/investigations/<investigation_id>

Response:
{
  "status": "success",
  "data": {
    "id": "uuid",
    "target": "john@example.com",
    "input_type": "email",
    "status": "completed",
    "findings": [...],
    "entities": [...],
    "results": {...}
  }
}
```

#### List Investigations
```
GET /api/v1/investigations?limit=50&offset=0&status=completed&input_type=email
```

#### Get Report
```
GET /api/v1/investigations/<investigation_id>/report?format=json|csv|html|pdf
```

### Cases

#### Create Case
```
POST /api/v1/cases

{
  "name": "Investigation Name",
  "description": "Optional description",
  "priority": "high"
}
```

#### Get Cases
```
GET /api/v1/cases
```

---

## Module Development

### Creating a Custom Module

```python
# modules/custom_module.py
from core.database import get_session, Finding, Entity

class CustomModule:
    """Custom OSINT module"""
    
    name = "custom_module"
    version = "1.0.0"
    supported_types = ["email", "username", "domain"]
    
    async def execute(self, target: str, investigation_id: str):
        """Run the module
        
        Args:
            target: The investigation target
            investigation_id: Associated investigation ID
            
        Returns:
            dict with findings and entities
        """
        
        # Your logic here
        results = await self._search(target)
        
        # Save findings
        db = get_session()
        for result in results:
            finding = Finding(
                id=str(uuid.uuid4()),
                investigation_id=investigation_id,
                finding_type="discovery",
                source=self.name,
                data=result,
                confidence=0.8
            )
            db.add(finding)
        db.commit()
        
        return {
            "module": self.name,
            "status": "completed",
            "data": results,
            "confidence": 0.8
        }
    
    async def _search(self, target: str):
        """Implementation-specific search"""
        pass
```

---

## Docker Deployment

### Build
```bash
docker build -t the-third-eye-osint .
```

### Run
```bash
docker run -p 5000:5000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-secret \
  -v ./data:/app/data \
  the-third-eye-osint
```

### Docker Compose
```bash
docker-compose up -d
```

---

## Performance Optimization

### Database Indexing
The database is optimized with indexes on:
- `investigation_id` (for fast lookup)
- `seed_value` (for target search)
- `input_type` (for filtering)
- `cache_key` (for cache hits)

### Caching
- API response caching (24-hour TTL default)
- Module result caching
- Image OSINT cache for repeated searches

### Concurrency
- Configurable parallel task execution (default: 10)
- Semaphore-based rate limiting
- Async/await throughout

---

## Security Considerations

### API Key Management
- Never commit API keys to version control
- Use environment variables or `.env` files
- Support for proxy authentication

### Database Security
- SQLite with file-level permissions
- Optional HTTPS support
- Rate limiting on API endpoints

### Authentication (Optional)
- Enable in `config.features.enable_authentication`
- OAuth2 support available
- User audit logging

---

## Troubleshooting

### Common Issues

**Investigation not completing:**
- Check `config.investigation_timeout` value
- Verify module configurations
- Review logs: `tail -f logs/third-eye.log`

**Slow image OSINT:**
- Ensure EasyOCR models are cached
- Check internet connection for reverse image search
- Verify image file is valid

**Module not executing:**
- Verify module is enabled: `python cli.py modules list`
- Check input type matches module support
- Review module configuration

### Debug Logging
```python
# In config.py
config.logging.level = "DEBUG"
```

---

## Roadmap

### Phase 1 (Current)
- ✅ Core engine and database
- ✅ CLI and REST API
- ✅ Web dashboard
- ✅ Basic modules (OSINT sources)

### Phase 2
- [ ] Advanced module system
- [ ] Graph database support (Neo4j)
- [ ] Real-time WebSocket updates
- [ ] Advanced AI clustering
- [ ] Mobile app support

### Phase 3
- [ ] Distributed deployment
- [ ] Enterprise authentication
- [ ] Advanced reporting
- [ ] Machine learning models
- [ ] Marketplace integration

---

## Contributing

Contributions are welcome! Areas for contribution:
- New OSINT modules
- Bug fixes and optimizations
- Documentation improvements
- UI/UX enhancements
- Language translations

---

## Support

- 📧 Email: jenishs524@gmail.com
- 📚 Documentation: See `/docs` folder
- 🐛 Bug Reports: GitHub Issues
- 💬 Discussions: GitHub Discussions

---

## Credits

**The Third Eye Osint** merges and improves upon:
- **The Third Eye Osint* - Enterprise-grade plugin system
- **The Third Eye Osint** - Advanced image OSINT and dark web capabilities

Special thanks to the OSINT community and all contributors.

---

**Version:** 2.0.0  
**Last Updated:** June 2026  
**Status:** Production Ready
