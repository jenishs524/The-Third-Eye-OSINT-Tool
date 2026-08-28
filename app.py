#!/usr/bin/env python3
"""
The Third Eye OSINT: Unified Web Interface
Unified OSINT Intelligence Platform
"""

import asyncio
import json
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
import uuid
import logging

from core import config, init_db, engine, classify_input
from core.database import get_session, Investigation, Case, Finding, Entity, Report

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.logging.level),
    format=config.logging.format
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
           template_folder='templates',
           static_folder='static')

app.config['SECRET_KEY'] = config.web.secret_key
app.config['MAX_CONTENT_LENGTH'] = config.web.max_content_length

# Enable CORS
CORS(app, origins=config.security.cors_origins)

# Initialize database on startup
with app.app_context():
    try:
        init_db()
    except Exception as e:
        logger.warning(f"Database initialization: {e}")


# ============================================================================
# WEB INTERFACE ROUTES (Dashboard)
# ============================================================================

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('dashboard.html', app_name=config.app_name, version=config.app_version)


@app.route('/dashboard')
def dashboard():
    """Investigation dashboard"""
    return render_template('dashboard.html')


@app.route('/cases')
def cases_page():
    """Cases management page"""
    return render_template('cases.html')


@app.route('/graph/<investigation_id>')
def graph(investigation_id: str):
    """Interactive entity graph"""
    return render_template('graph.html', investigation_id=investigation_id)


@app.route('/modules')
def modules_page():
    """Modules management page"""
    return render_template('modules.html')


# ============================================================================
# REST API ROUTES
# ============================================================================

@app.route('/api/v1/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "app": config.app_name,
        "version": config.app_version,
        "timestamp": datetime.utcnow().isoformat()
    })


@app.route('/api/v1/investigations', methods=['GET'])
def get_investigations():
    """Get all investigations"""
    try:
        db = get_session()
        
        # Query parameters
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        status = request.args.get('status')
        input_type = request.args.get('input_type')
        
        query = db.query(Investigation)
        
        if status:
            query = query.filter_by(status=status)
        if input_type:
            query = query.filter_by(input_type=input_type)
        
        total = query.count()
        investigations = query.order_by(Investigation.created_at.desc()).offset(offset).limit(limit).all()
        
        return jsonify({
            "status": "success",
            "total": total,
            "limit": limit,
            "offset": offset,
            "data": [
                {
                    "id": inv.id,
                    "target": inv.seed_value,
                    "input_type": inv.input_type,
                    "status": inv.status,
                    "created_at": inv.created_at.isoformat(),
                    "duration_seconds": inv.duration_seconds,
                    "findings_count": len(inv.findings),
                    "entities_count": len(inv.entities)
                } for inv in investigations
            ]
        })
    except Exception as e:
        logger.error(f"Error fetching investigations: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/v1/investigations', methods=['POST'])
def create_investigation():
    """Create new investigation"""
    try:
        data = request.get_json()
        target = data.get('target')
        case_id = data.get('case_id')
        modules = data.get('modules')
        tags = data.get('tags', [])
        
        if not target:
            return jsonify({"status": "error", "message": "Target is required"}), 400
        
        # Start investigation asynchronously
        investigation_id = asyncio.run(
            engine.start_investigation(
                target=target,
                case_id=case_id,
                modules=modules,
                tags=tags
            )
        )
        
        return jsonify({
            "status": "success",
            "investigation_id": investigation_id,
            "message": f"Investigation started for {target}"
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating investigation: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/v1/investigations/<investigation_id>', methods=['GET'])
def get_investigation(investigation_id: str):
    """Get investigation details"""
    try:
        db = get_session()
        inv = db.query(Investigation).filter_by(id=investigation_id).first()
        
        if not inv:
            return jsonify({"status": "error", "message": "Investigation not found"}), 404
        
        findings = db.query(Finding).filter_by(investigation_id=investigation_id).all()
        entities = db.query(Entity).filter_by(investigation_id=investigation_id).all()
        
        return jsonify({
            "status": "success",
            "data": {
                "id": inv.id,
                "target": inv.seed_value,
                "input_type": inv.input_type,
                "status": inv.status,
                "created_at": inv.created_at.isoformat(),
                "completed_at": inv.end_time.isoformat() if inv.end_time else None,
                "duration_seconds": inv.duration_seconds,
                "modules_executed": inv.modules_executed or [],
                "findings": [
                    {
                        "id": f.id,
                        "type": f.finding_type,
                        "source": f.source,
                        "title": f.title,
                        "confidence": f.confidence,
                        "severity": f.severity
                    } for f in findings
                ],
                "entities": [
                    {
                        "id": e.id,
                        "type": e.entity_type,
                        "value": e.value,
                        "seen_count": e.seen_count
                    } for e in entities
                ],
                "results": inv.results or {}
            }
        })
    except Exception as e:
        logger.error(f"Error fetching investigation: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/v1/investigations/<investigation_id>/status', methods=['GET'])
def get_investigation_status(investigation_id: str):
    """Get investigation status (real-time)"""
    try:
        status = engine.get_investigation_status(investigation_id)
        return jsonify({
            "status": "success",
            "investigation_id": investigation_id,
            "data": status
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/v1/investigations/<investigation_id>/report', methods=['GET'])
def get_investigation_report(investigation_id: str):
    """Get investigation report"""
    try:
        db = get_session()
        
        format = request.args.get('format', 'json').lower()
        
        inv = db.query(Investigation).filter_by(id=investigation_id).first()
        if not inv:
            return jsonify({"status": "error", "message": "Investigation not found"}), 404
        
        findings = db.query(Finding).filter_by(investigation_id=investigation_id).all()
        entities = db.query(Entity).filter_by(investigation_id=investigation_id).all()
        
        report_data = {
            "investigation_id": investigation_id,
            "target": inv.seed_value,
            "input_type": inv.input_type,
            "status": inv.status,
            "created_at": inv.created_at.isoformat(),
            "completed_at": inv.end_time.isoformat() if inv.end_time else None,
            "duration_seconds": inv.duration_seconds,
            "findings_count": len(findings),
            "entities_count": len(entities),
            "findings": [
                {
                    "type": f.finding_type,
                    "source": f.source,
                    "title": f.title,
                    "confidence": f.confidence,
                    "severity": f.severity,
                    "data": f.data
                } for f in findings
            ],
            "entities": [
                {
                    "type": e.entity_type,
                    "value": e.value,
                    "properties": e.properties
                } for e in entities
            ]
        }
        
        if format == 'json':
            return jsonify({"status": "success", "data": report_data})
        elif format == 'csv':
            import csv
            from io import StringIO
            from flask import make_response
            
            output = StringIO()
            writer = csv.DictWriter(output, fieldnames=['type', 'value', 'source', 'confidence'])
            writer.writeheader()
            
            for entity in entities:
                writer.writerow({
                    'type': entity.entity_type,
                    'value': entity.value,
                    'source': 'entity',
                    'confidence': '1.0'
                })
            
            for finding in findings:
                writer.writerow({
                    'type': finding.finding_type,
                    'value': finding.title,
                    'source': finding.source,
                    'confidence': finding.confidence
                })
            
            response = make_response(output.getvalue())
            response.headers['Content-Disposition'] = f'attachment; filename=report-{investigation_id}.csv'
            response.headers['Content-Type'] = 'text/csv'
            return response
        else:
            return jsonify({"status": "error", "message": "Unsupported format"}), 400
            
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


# Cases API
@app.route('/api/v1/cases', methods=['GET'])
def get_cases():
    """Get all cases"""
    try:
        db = get_session()
        cases = db.query(Case).order_by(Case.created_at.desc()).all()
        
        return jsonify({
            "status": "success",
            "data": [
                {
                    "id": c.id,
                    "name": c.name,
                    "status": c.status,
                    "priority": c.priority,
                    "created_at": c.created_at.isoformat(),
                    "investigations_count": len(c.investigations)
                } for c in cases
            ]
        })
    except Exception as e:
        logger.error(f"Error fetching cases: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/v1/cases', methods=['POST'])
def create_case():
    """Create new case"""
    try:
        data = request.get_json()
        case_id = str(uuid.uuid4())
        
        new_case = Case(
            id=case_id,
            name=data.get('name'),
            description=data.get('description'),
            priority=data.get('priority', 'medium')
        )
        
        db = get_session()
        db.add(new_case)
        db.commit()
        
        return jsonify({
            "status": "success",
            "case_id": case_id,
            "message": "Case created successfully"
        }), 201
    except Exception as e:
        logger.error(f"Error creating case: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"status": "error", "message": "Not found"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"status": "error", "message": "Internal server error"}), 500


if __name__ == '__main__':
    app.run(
        host=config.web.host,
        port=config.web.port,
        debug=config.web.debug
    )
