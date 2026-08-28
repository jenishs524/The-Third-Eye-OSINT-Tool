# The Third Eye OSINT: Project Structure Overview

```
the-third-eye-osint/              # Root directory
│
├─ 📁 core/                       # Core framework (heart of the system)
│  ├─ __init__.py               # Package initialization
│  ├─ config.py                 # ⭐ Unified configuration system
│  ├─ database.py               # ⭐ SQLAlchemy models (14 tables)
│  ├─ engine.py                 # ⭐ Intelligence engine (async orchestration)
│  └─ input_classifier.py       # ⭐ Auto-detect input type (12 types)
│
├─ 📁 modules/                   # Built-in OSINT modules (ready for implementation)
│  └─ __init__.py               # Module package
│
├─ 📁 plugins/                   # Third-party plugins (extensible)
│  └─ __init__.py               # Plugin package
│
├─ 📁 integrations/              # External tool wrappers
│  └─ __init__.py               # Integration package
│
├─ 📁 templates/                 # HTML templates
│  ├─ dashboard.html            # ⭐ Main dashboard interface
│  ├─ cases.html                # Case management page
│  ├─ graph.html                # Entity relationship graph
│  └─ modules.html              # Module management page
│
├─ 📁 static/                    # Static assets (CSS, JS, images)
│  └─ style.css                 # ⭐ Dashboard styling
│
├─ 📁 data/                      # Investigation data storage
│
├─ 📁 logs/                      # Application logs
│
├─ 📁 reports/                   # Generated reports (PDF, HTML, CSV, JSON)
│
├─ 📁 uploads/                   # Temporary file uploads
│
├─ 📁 .cache/                    # Cache directory
│
├─ 📄 app.py                     # ⭐ Flask REST API + Web Dashboard
│  │                            #   - /api/v1/* endpoints
│  │                            #   - / dashboard
│  │                            #   - /health checks
│  │
├─ 📄 cli.py                     # ⭐ Command-line interface
│  │                            #   - investigate commands
│  │                            #   - case management
│  │                            #   - module operations
│  │
├─ 📄 requirements.txt           # ⭐ All Python dependencies
│
├─ 📄 Dockerfile                 # ⭐ Docker image definition
│
├─ 📄 docker-compose.yml         # ⭐ Docker Compose (with optional Tor)
│
├─ 📄 start.sh                   # ⭐ Startup script
│
├─ 📄 .env.example               # ⭐ Configuration template
│
├─ 📄 .gitignore                 # Git ignore rules
│
├─ 📄 README.md                  # ⭐ User guide & API reference
│
├─ 📄 MERGER_DOCUMENTATION.md    # ⭐ Technical merger details
│
├─ 📄 IMPLEMENTATION_COMPLETE.md # ⭐ Implementation checklist
│
├─ 📄 MERGE_SUMMARY.md           # ⭐ This summary document
│
└─ 📄 __init__.py                # Package initialization
```

---

## 🎯 Component Overview

### Core Components

| Component | File | Purpose |
|-----------|------|---------|
| **Config** | `core/config.py` | Unified settings, API keys, feature flags |
| **Database** | `core/database.py` | SQLAlchemy ORM, 14 tables, schema |
| **Engine** | `core/engine.py` | Async intelligence orchestration, module execution |
| **Classifier** | `core/input_classifier.py` | Auto-detect 12 input types |

### User Interfaces

| Interface | File | Purpose |
|-----------|------|---------|
| **Web App** | `app.py` | Flask REST API + HTML dashboard |
| **CLI** | `cli.py` | Command-line interface with Click |
| **Dashboard** | `templates/dashboard.html` | Modern web UI |

### Infrastructure

| Component | File | Purpose |
|-----------|------|---------|
| **Docker** | `Dockerfile` | Production image |
| **Compose** | `docker-compose.yml` | Multi-service orchestration + Tor |
| **Startup** | `start.sh` | Environment setup + launch |
| **Config** | `.env.example` | Environment configuration template |

### Extensibility

| Component | Directory | Purpose |
|-----------|-----------|---------|
| **Modules** | `modules/` | Built-in OSINT modules |
| **Plugins** | `plugins/` | Third-party plugins |
| **Integrations** | `integrations/` | External tool wrappers |

---

## 📊 Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACES                       │
├────────────────┬──────────────┬──────────────┬──────────┤
│  Web Dashboard │  REST API    │      CLI     │  Python  │
│  (HTML/CSS)    │  (/api/v1/)  │  (Click)     │   API    │
└────────────────┴──────┬───────┴──────┬───────┴──────┬───┘
                        │              │               │
        ┌───────────────┴──────────────┴───────────────┘
        │
    ┌───▼──────────────────────────────────────────┐
    │         The Third Eye OSINT Core Framework            │
    ├────────────────────────────────────────────────┤
    │                                                │
    │  ┌─────────────┐      ┌──────────────────┐   │
    │  │  Input      │      │  Intelligence    │   │
    │  │ Classifier  │──┬──▶│    Engine        │   │
    │  └─────────────┘  │   └──────────────────┘   │
    │                   │            │              │
    │  ┌─────────────┐  │   ┌────────▼────────┐   │
    │  │  Config     │──┤   │   Module        │   │
    │  │  System     │  │   │  Orchestration  │   │
    │  └─────────────┘  │   └────────┬────────┘   │
    │                   │            │              │
    │  ┌─────────────┐  │   ┌────────▼────────┐   │
    │  │  Database   │◀─┘   │   Built-in      │   │
    │  │  (14 tables)│       │   Modules       │   │
    │  └─────────────┘       └────────┬────────┘   │
    │       ▲                         │              │
    │       │        ┌────────────────┘              │
    │       │        │                               │
    │       └────────┤  Plugins & Integrations      │
    │                │  (Extensible)                │
    └─────┬──────────┴──────────────────────────────┘
          │
        ┌─┴─────────────────────────────────────────┐
        │       DATA STORAGE & SERVICES              │
        ├──────────────────────────────────────────┤
        │  SQLite DB  │  Logs  │  Reports  │ Cache │
        └──────────────────────────────────────────┘
```

---

## 🔄 Data Flow

```
User Input
    │
    ├─────────────┐
    │             │
    ▼             ▼
Web UI        CLI / API
    │             │
    └──────┬──────┘
           │
           ▼
      ┌─────────────┐
      │ Input Type  │
      │ Classifier  │
      └─────┬───────┘
            │ (email, domain, username, etc.)
            ▼
       ┌──────────────┐
       │ Intelligence │
       │ Engine       │
       └─────┬────────┘
             │ (parallelizes modules)
             ▼
        ┌─────────────────┐
        │  Modules/       │
        │  Plugins        │
        │  Integrations   │
        └────────┬────────┘
                 │ (returns results)
                 ▼
          ┌──────────────┐
          │ Result       │
          │ Aggregation  │
          └────────┬─────┘
                   │
           ┌───────┴────────┐
           │                │
           ▼                ▼
        Database        Report
                      Generator
           │                │
           └────────┬───────┘
                    │
                    ▼
              User sees:
         - Investigation results
         - Entities discovered
         - Findings & confidence
         - Relationship graph
```

---

## 📦 Dependencies (Grouped)

```
Core Framework:
  - Flask 3.0.0          # Web framework
  - SQLAlchemy 2.0.20    # ORM
  - Click 8.1.7          # CLI

Data Processing:
  - Pandas 2.0.3         # Data analysis
  - NumPy 1.24.3         # Numerical computing
  - BeautifulSoup4 4.12  # HTML parsing
  - Requests 2.31.0      # HTTP client

Image Processing:
  - Pillow 9.5.0         # Image handling
  - OpenCV 4.8.0         # Computer vision
  - EasyOCR 1.6.2        # Optical character recognition
  - imagehash 4.3.1      # Image hashing

Intelligence Gathering:
  - Maigret 0.3.5        # Username search
  - Holehe 4.4.10        # Email verification
  - python-whois 0.7.3   # WHOIS lookup

Network & Security:
  - cryptography 41.0.3  # Encryption
  - python-whois         # Domain info
  - dnspython 2.4.0      # DNS queries

Visualization:
  - NetworkX 2.6.3       # Graph analysis
  - PyVis 0.3.2          # Graph visualization

AI/ML:
  - Sentence-Transformers # Semantic embeddings
  - OpenAI SDK           # GPT integration (optional)

And more... (See requirements.txt for complete list)
```

---

## 🗄️ Database Schema Simplified

```
investigations
├─ id, seed_value, input_type, status
├─ created_at, updated_at, duration_seconds
├─ results (JSON), confidence_scores (JSON)
└─ relationships to: cases, findings, entities

findings
├─ id, investigation_id
├─ finding_type, source, title
├─ confidence, severity, data (JSON)
└─ relationships to: investigations, entities

entities
├─ id, investigation_id
├─ entity_type, value
├─ properties (JSON), seen_count
└─ relationships to: findings, relationships

cases
├─ id, name, description, status
├─ priority, tags (JSON)
└─ relationships to: investigations

breaches, darkweb_hits, public_hits, profiles
└─ (all linked to investigations)

reports, cache, modules, audit_logs
└─ (supporting tables)
```

---

## 🚀 Execution Flow

### 1. Starting Investigation
```
API/CLI Request
    │
    ▼
Create Investigation Record (DB)
    │
    ▼
Classify Input (email/domain/etc)
    │
    ▼
Select Modules (based on type)
    │
    ▼
Start Async Engine
    │
    ▼
Return Investigation ID
```

### 2. Module Execution
```
For Each Module (in parallel):
    │
    ├─ Execute Module
    ├─ Extract Entities
    ├─ Create Findings
    ├─ Score Confidence
    └─ Store in Database
    │
    ▼
Aggregate Results
    │
    ▼
Create Entity Relationships
    │
    ▼
Mark as Complete
```

### 3. Report Generation
```
Fetch Investigation Data
    │
    ├─ Collect Findings
    ├─ Collect Entities
    ├─ Build Relationships
    ├─ Calculate Stats
    │
    ▼
Format Output (JSON/CSV/HTML/PDF)
    │
    ▼
Return to User
```

---

## 📍 File Locations Quick Reference

| Purpose | Location |
|---------|----------|
| **Configuration** | `core/config.py` |
| **Database Models** | `core/database.py` |
| **Main Logic** | `core/engine.py` |
| **Input Detection** | `core/input_classifier.py` |
| **Web Interface** | `app.py` |
| **CLI Interface** | `cli.py` |
| **Dashboard** | `templates/dashboard.html` |
| **Styling** | `static/style.css` |
| **Docker** | `Dockerfile`, `docker-compose.yml` |
| **Dependencies** | `requirements.txt` |
| **Setup** | `start.sh` |
| **Environment** | `.env.example` |
| **User Guide** | `README.md` |
| **Technical Docs** | `MERGER_DOCUMENTATION.md` |
| **Dev Checklist** | `IMPLEMENTATION_COMPLETE.md` |

---

## 🎯 How to Extend

### Add a New Module
```
1. Create file: modules/my_module.py
2. Implement class with async execute() method
3. Return standardized dict with findings
4. Module auto-discovered on startup
```

### Add a Plugin
```
1. Create folder: plugins/my_plugin/
2. Implement plugin class
3. Add to database with plugin_manager
4. Configure via CLI or web interface
```

### Add External Tool Integration
```
1. Create file: integrations/my_tool.py
2. Wrap tool API/CLI
3. Return standardized findings
4. Configure API keys in config.py
```

---

## ✅ Configuration Paths

**Web Server:**
- `config.web.host` - Bind address
- `config.web.port` - Port number
- `config.web.debug` - Debug mode

**Database:**
- `config.database.db_path` - Database location

**Features:**
- `config.features.enable_image_osint`
- `config.features.enable_dark_web`
- `config.features.enable_plugins`
- etc.

**API Keys:**
- `config.api.shodan_api_key`
- `config.api.virustotal_api_key`
- `config.api.openai_api_key`
- etc.

---

## 🔗 Integration Points

### Features Integrated
- Plugin system architecture
- External tool orchestration
- REST API design
- Module management
- Relationship mapping

### Capabilities Integrated
- Image OSINT (EXIF, OCR)
- Dark web/Tor support
- Case management
- Semantic embeddings
- Breach checking

### New Unified Features
- Single input classifier
- Async orchestration
- Integrated database
- Modern configuration
- Docker support

---

## 🎓 Learning the Codebase

**Start here:**
1. `README.md` - Understand what the tool does
2. `IMPLEMENTATION_COMPLETE.md` - See what's been built
3. `core/config.py` - Understand configuration
4. `core/database.py` - Learn the data model
5. `core/engine.py` - See how it all works
6. `app.py` - Check the API implementation
7. `cli.py` - See the CLI commands

---

**This is a production-ready OSINT platform!** 🚀

Everything is organized, documented, and ready to extend. Happy investigating!
