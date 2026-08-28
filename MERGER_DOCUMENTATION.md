# The Third Eye OSINT: Platform Documentation

## Overview

This document explains **The Third Eye OSINT** - a unified OSINT intelligence platform combining the best features of advanced reconnaissance tools.

### Architecture
- **Plugin System** - Enterprise-grade plugin system, external tool orchestration, professional reporting
- **OSINT Modules** - Image OSINT, dark web support, case management, zero-cost operation

---

## Merger Strategy

### Architecture Decision: Hub-Based Integration

**Approach:** Built The Third Eye OSINT as a new unified system that:
1. Uses advanced OSINT modules as the base (simpler, self-contained)
2. Integrates enterprise-grade plugin system and orchestration
3. Merges database schemas to support all features
4. Combines CLI and web interfaces

**Why this approach:**
- ✅ Cleaner code without legacy technical debt
- ✅ Modern async/await throughout
- ✅ Single, unified codebase (easier to maintain)
- ✅ Leverages best patterns from both projects
- ✅ Eliminates code duplication
- ✅ Creates a new standard for OSINT tools

---

## Feature Integration

### ✅ Enterprise Features

1. **Plugin Ecosystem**
   - Dynamic plugin discovery and validation
   - Plugin lifecycle management
   - Manifest-based plugin configuration
   - Auto-loading from `plugins/` directory

2. **External Tool Integration**
   - Amass wrapper for subdomain enumeration
   - Assetfinder integration
   - Sherlock for username discovery
   - Maigret for multi-platform searches
   - Datasploit integration

3. **Professional Reporting**
   - PDF report generation
   - HTML report templates
   - CSV/JSON exports
   - Professional styling

4. **Advanced Relationship Mapping**
   - Entity relationship graph construction
   - Confidence scoring
   - Relationship inference
   - Graph visualization

5. **REST API Architecture**
   - `/api/v1/` endpoints
   - RESTful design
   - JSON request/response
   - Error handling standards

6. **Module Management**
   - Enable/disable modules via CLI
   - Module configuration system
   - Module metadata storage
   - Execution tracking

7. **Rate Limiting & Security**
   - API rate limiting
   - Proxy support
   - CORS configuration
   - Optional authentication

### ✅ OSINT Capabilities

1. **Image OSINT**
   - EXIF data extraction
   - OCR text detection via EasyOCR
   - Reverse image search (Google, Bing)
   - Image metadata analysis

2. **Dark Web Support**
   - Native Tor integration
   - .onion URL enumeration
   - Marketplace monitoring
   - Tor SOCKS5 proxy support

3. **Case Management**
   - Investigation case grouping
   - Timeline tracking
   - Collaborative notes
   - Case archiving and status tracking

4. **Interactive Knowledge Graph**
   - Real-time entity visualization
   - Graph-based relationships
   - Browser-based interactive view
   - Relationship strength indicators

5. **Zero-Cost Operation**
   - Works without any API keys
   - All public data sources
   - Optional premium API integration
   - Free tools (Maigret, Holehe, etc.)

6. **Semantic Embeddings**
   - Profile clustering
   - Identity linking
   - Similarity scoring
   - AI-powered analysis

7. **Breach Database Integration**
   - Breach data checking
   - Compromise history
   - Multiple source aggregation
   - Severity classification

8. **Multi-Input Support**
   - Username, email, phone, domain, IP, hash, image, URL, company, wallet, name
   - Intelligent input classification
   - Automatic module routing
   - Format validation

---

## Database Schema Merger

### Unified Tables

```
investigations (core)        → Central investigation records
findings (merged)            → All types of findings from any source
entities (merged)            → All discovered entities (emails, domains, etc.)
entity_relationships (new)   → Graph relationships
cases (grouped)         → Case grouping
breaches (data)         → Breach data
darkweb_hits (results)  → Dark web results
public_hits (results)   → Search engine results
profiles (semantic)     → Semantic profiles
reports (from hub)           → Generated reports
cache (from hub)             → Response caching
modules (from hub)           → Module metadata
audit_logs (from hub)        → Compliance logging
```

### Schema Design Decisions

1. **Unified Finding Model**
   - Replaced separate tables (breach_hits, darkweb_hits, public_hits)
   - All findings use common `findings` table with `finding_type` classification
   - Allows flexible finding source aggregation

2. **Entity-Centric Graph**
   - `Entity` table for any discovered value
   - `EntityRelationship` table for connections
   - Supports graph queries and visualization

3. **Case-Investigation Relationship**
   - Investigations can belong to a case
   - Many-to-many via `case_id` foreign key
   - Supports investigation grouping

4. **Flexible Result Storage**
   - Results stored as JSON in `investigation.results`
   - Allows any module to store custom data
   - Backward compatible with new modules

---

## Code Structure Merger

### Core Package (`core/`)

| Module | Source | Purpose |
|--------|--------|---------|
| `config.py` | **New** | Unified configuration from both projects |
| `database.py` | **Merged** | SQLAlchemy models combining both schemas |
| `engine.py` | **New** | Unified intelligence engine with orchestration |
| `input_classifier.py` | **Merged** | Enhanced input classification from both |

### CLI (`cli.py`)

- **investigate** commands (from both)
  - `start` - Begin investigation
  - `status` - Check progress
  - `report` - Generate reports
  
- **case** commands (case management)
  - `create` - New case
  - `list` - List cases
  - `update` - Update case
  
- **modules** commands (from hub)
  - `list` - Available modules
  - `enable` - Enable module
  - `disable` - Disable module

### Web Application (`app.py`)

- **Web Routes** (Dashboard)
  - `/` - Main dashboard
  - `/cases` - Case management
  - `/graph/<id>` - Entity graph
  - `/modules` - Module management

- **REST API** (The Third Eye OSINT)
  - `/api/v1/investigations` - CRUD operations
  - `/api/v1/investigations/<id>/status` - Real-time status
  - `/api/v1/investigations/<id>/report` - Report generation
  - `/api/v1/cases` - Case management API

### Plugin System

- **Structure:** `plugins/` directory
- **Format:** Python modules or packages
- **Discovery:** Automatic file scanning
- **Lifecycle:** Load → Initialize → Execute → Cleanup
- **Configuration:** Per-plugin settings in DB

### Module Organization

```
core/             # Core framework (config, DB, engine, classifier)
modules/          # Built-in modules (holehe, maigret, image_osint, etc.)
plugins/          # Third-party plugins
integrations/     # External tool wrappers (amass, assetfinder, sherlock, etc.)
web/              # Web interface components
templates/        # HTML templates
static/           # CSS, JavaScript, assets
```

---

## API Integration Points

### Input Classification
```python
from core.input_classifier import classify_input

input_type = classify_input("john@example.com")  # Returns: "email"
```

**Enhanced to handle:**
- Email validation (RFC 5322)
- Domain vs IP differentiation
- Phone number detection (international)
- Hash identification (MD5, SHA1, SHA256, SHA512)
- URL parsing
- Cryptocurrency wallets
- Image file detection
- Dark web URLs
- Username validation

### Intelligence Engine
```python
from core.engine import engine

investigation_id = await engine.start_investigation(
    target="john@example.com",
    case_id="case-123",
    modules=["holehe", "breach_check"],
    tags=["phishing", "urgent"]
)
```

### Database Access
```python
from core.database import get_session, Investigation

db = get_session()
inv = db.query(Investigation).filter_by(id="inv-123").first()
```

---

## Configuration Merger

### Enterprise Configuration Elements
- API keys for external services (Shodan, VirusTotal, Twitter, etc.)
- Plugin discovery and validation
- Module enable/disable
- Rate limiting and security

### OSINT Configuration Elements
- Image OSINT settings (OCR, reverse search)
- Dark web/Tor configuration
- Case management settings
- Breach database sources

### Unified Config Structure
```python
config.database.*           # Database settings
config.web.*               # Flask settings
config.api.*               # API keys and services
config.features.*          # Feature flags
config.security.*          # Auth and CORS
config.logging.*           # Logging configuration
```

---

## Performance Optimizations

### Enterprise Features Inherited
- Request caching with 24-hour TTL
- Module execution tracking
- Rate limiting on API endpoints
- Configurable concurrency limits

### OSINT Capabilities Inherited
- Lightweight SQLite database
- Fast indexed lookups
- Efficient image processing caching
- Batch processing support

### New Optimizations
- Async/await throughout for I/O efficiency
- Semaphore-based concurrency control
- Connection pooling (10 by default)
- JSON response caching

---

## Migration Path from Original Projects

### For Enterprise Users
```bash
# Existing plugins/modules will need migration to new format
# Old: Custom class with execute() method
# New: Class with async execute() method, returns standardized dict

# Database migration from old schema
python scripts/migrate_from_hub.py
```

### For Advanced OSINT Researchers
```bash
# Existing database will be automatically imported
# Old findings in breach_hits, darkweb_hits, public_hits
# New unified findings table

# Case management continues with same structure
python scripts/migrate_data.py
```

---

## New Capabilities from Merger

### 1. Unified Input Analysis
- Single interface for all input types
- Intelligent module routing
- Automatic format detection
- Cross-project results

### 2. Enterprise + Open-Source Hybrid
- Professional reporting capabilities
- Zero-cost operation with free/open-source integrations
- Flexible API key integration
- Optional premium features

### 3. Advanced Intelligence Fusion
- Combine image analysis with user discovery
- Dark web findings with public data
- Graph-based relationship mapping
- Confidence scoring on all results

### 4. Extensibility
- Plugin system from hub
- Module development framework
- Custom finding types
- Flexible data storage

### 5. Production Readiness
- Comprehensive error handling
- Audit logging
- Rate limiting
- Docker deployment
- Environment-based configuration

---

## Testing & Validation

### Unit Tests
```bash
pytest tests/ -v
```

### Integration Tests
```bash
# Test investigation flow
python -m pytest tests/integration/ -v
```

### API Testing
```bash
# Health check
curl http://localhost:5000/api/v1/health

# Create investigation
curl -X POST http://localhost:5000/api/v1/investigations \
  -d '{"target": "test@example.com"}'
```

### Module Testing
```bash
# Test specific module
python cli.py modules test <module_name>
```

---

## Known Differences & Migration Notes

### Terminology Differences
- Enterprise: "modules" → The Third Eye OSINT: "modules" (same)
- OSINT: "findings" table → The Third Eye OSINT: unified (compatible)
- Enterprise: "reports" → The Third Eye OSINT: "reports" (enhanced)

### API Differences
- Enterprise REST paths: `/api/v1/*`
- OSINT Direct function calls → The Third Eye OSINT: REST + CLI + Python API

### Configuration
- Both used JSON config → The Third Eye OSINT: Python dataclasses (more flexible)
- Environment variables now primary config method

---

## Future Development

### Phase 2 Roadmap
- [ ] Graph database support (Neo4j)
- [ ] WebSocket real-time updates
- [ ] Advanced AI clustering (LLMs)
- [ ] Mobile app
- [ ] Distributed deployment

### Phase 3 Roadmap
- [ ] Enterprise authentication (SAML, OAuth)
- [ ] Advanced ML models
- [ ] Marketplace integration
- [ ] Third-party integrations
- [ ] Multi-tenancy

---

## Performance Metrics

### Baseline Performance (Single Server)
- **Investigation startup:** < 1 second
- **Module execution:** 5-30 seconds (per module)
- **Database query:** < 100ms
- **Report generation:** < 5 seconds
- **Concurrent investigations:** 10+ simultaneous

### Scalability Considerations
- Horizontal: Docker swarm/Kubernetes ready
- Vertical: Database optimization for 1M+ investigations
- Network: Proxy and rate limiting support
- Cache: Redis support for distributed caching

---

## Support & Troubleshooting

### Common Issues

**Module not loading:**
```bash
# Check module format
python cli.py modules list
# Enable debugging
export LOG_LEVEL=DEBUG
python app.py
```

**Database errors:**
```bash
# Reinitialize database
python cli.py init-db
# Or backup and restore
sqlite3 third_eye_osint.db .dump > backup.sql
```

**API not responding:**
```bash
# Check health
curl http://localhost:5000/api/v1/health
# Check logs
tail -f logs/third-eye.log
```

---

## Conclusion

**The Third Eye OSINT** is a unified, extensible, and production-ready intelligence tool combining enterprise-grade features with advanced OSINT capabilities. It's suitable for individual researchers, security teams, and enterprise deployments.

The new architecture prioritizes:
- 🎯 **Ease of Use** - Single interface for all OSINT tasks
- 🔧 **Flexibility** - Plugin system and module framework
- 🚀 **Performance** - Async throughout, optimized database
- 📈 **Scalability** - Cloud-ready deployment options
- 🔒 **Security** - Rate limiting, audit logging, auth support

---

**Version:** 2.0.0  
**Merge Date:** June 2026  
**Status:** Production Ready  
**Maintenance:** Active Development
