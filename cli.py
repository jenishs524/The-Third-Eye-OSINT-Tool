#!/usr/bin/env python3
"""
The Third Eye OSINT: Command Line Interface
Unified CLI for OSINT Intelligence
"""

import click
import json
import asyncio
import sys
from typing import Optional, List
from datetime import datetime
from pathlib import Path

from core import config, init_db, engine, classify_input
from core.database import get_session, Investigation, Case, Finding, Entity, Module


@click.group()
@click.version_option(version=config.app_version, prog_name=config.app_name)
def cli():
    """The Third Eye OSINT - Unified OSINT Intelligence Platform"""
    pass


@cli.group()
def investigate():
    """Investigation commands"""
    pass


@investigate.command()
@click.argument('target')
@click.option('--case-id', help='Associate with existing case')
@click.option('--tags', multiple=True, help='Add tags to investigation')
@click.option('--modules', multiple=True, help='Specific modules to run')
@click.option('--wait', is_flag=True, help='Wait for investigation to complete')
def start(target: str, case_id: Optional[str], tags: tuple, modules: tuple, wait: bool):
    """Start a new investigation
    
    Examples:
        third-eye investigate start john@example.com
        third-eye investigate start github.com --wait
        third-eye investigate start --tags="phishing,urgent"
    """
    try:
        # Classify input
        input_type = classify_input(target)
        click.echo(f"🎯 Target: {target} ({input_type})")
        
        # Start investigation
        investigation_id = asyncio.run(
            engine.start_investigation(
                target=target,
                case_id=case_id,
                modules=list(modules) if modules else None,
                tags=list(tags) if tags else None
            )
        )
        
        click.echo(f"✓ Investigation started: {investigation_id}")
        
        if wait:
            click.echo("⏳ Waiting for investigation to complete...")
            while True:
                status = engine.get_investigation_status(investigation_id)
                if status.get("status") == "completed":
                    click.echo(f"✓ Investigation completed")
                    break
                elif status.get("status") == "failed":
                    click.echo(f"✗ Investigation failed")
                    sys.exit(1)
                else:
                    click.echo(f"  Status: {status.get('status')}")
                    asyncio.run(asyncio.sleep(2))
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@investigate.command()
@click.argument('investigation_id')
def status(investigation_id: str):
    """Get investigation status"""
    try:
        db = get_session()
        inv = db.query(Investigation).filter_by(id=investigation_id).first()
        
        if not inv:
            click.echo(f"✗ Investigation not found: {investigation_id}", err=True)
            sys.exit(1)
        
        click.echo(f"Investigation: {investigation_id}")
        click.echo(f"  Target: {inv.seed_value} ({inv.input_type})")
        click.echo(f"  Status: {inv.status}")
        click.echo(f"  Created: {inv.created_at}")
        
        if inv.status == "completed":
            click.echo(f"  Duration: {inv.duration_seconds}s")
            click.echo(f"  Modules: {', '.join(inv.modules_executed or [])}")
            
            # Count findings
            findings_count = db.query(Finding).filter_by(investigation_id=investigation_id).count()
            entities_count = db.query(Entity).filter_by(investigation_id=investigation_id).count()
            
            click.echo(f"  Findings: {findings_count}")
            click.echo(f"  Entities: {entities_count}")
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@investigate.command()
@click.argument('investigation_id')
@click.option('--format', type=click.Choice(['json', 'csv', 'html', 'markdown', 'pdf']), default='json')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def report(investigation_id: str, format: str, output: Optional[str]):
    """Generate report for investigation"""
    try:
        db = get_session()
        inv = db.query(Investigation).filter_by(id=investigation_id).first()
        
        if not inv:
            click.echo(f"✗ Investigation not found: {investigation_id}", err=True)
            sys.exit(1)
        
        # Gather data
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
            "modules_executed": inv.modules_executed,
            "findings": [
                {
                    "type": f.finding_type,
                    "source": f.source,
                    "title": f.title,
                    "confidence": f.confidence,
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
        
        if format == "json":
            content = json.dumps(report_data, indent=2, default=str)
        elif format == "csv":
            # Simple CSV export of findings
            import csv
            from io import StringIO
            output_buffer = StringIO()
            writer = csv.DictWriter(output_buffer, fieldnames=['type', 'source', 'value', 'confidence'])
            writer.writeheader()
            
            for entity in entities:
                writer.writerow({
                    'type': entity.entity_type,
                    'source': 'entity',
                    'value': entity.value,
                    'confidence': '1.0'
                })
            
            for finding in findings:
                writer.writerow({
                    'type': finding.finding_type,
                    'source': finding.source,
                    'value': finding.title,
                    'confidence': finding.confidence
                })
            
            content = output_buffer.getvalue()
        elif format == "markdown":
            lines = [
                f"# The Third Eye OSINT Investigation Report",
                "",
                f"**Investigation ID:** {investigation_id}",
                f"**Target:** {inv.seed_value}",
                f"**Type:** {inv.input_type}",
                f"**Status:** {inv.status}",
                f"**Duration:** {inv.duration_seconds}s",
                "",
                "## Findings",
                "",
            ]

            if findings:
                for finding in findings:
                    lines.extend([
                        f"### {finding.title}",
                        f"- Source: {finding.source}",
                        f"- Type: {finding.finding_type}",
                        f"- Confidence: {finding.confidence}",
                        "",
                        "#### Raw Data",
                        "",
                        "```json",
                        json.dumps(finding.data, indent=2, default=str),
                        "```",
                        "",
                    ])
            else:
                lines.append("No findings were discovered.")
                lines.append("")

            lines.extend(["## Entities", ""])
            if entities:
                for entity in entities:
                    lines.append(f"- **{entity.entity_type}**: {entity.value}")
            else:
                lines.append("No entities were discovered.")
            
            content = "\n".join(lines)
        elif format == "pdf":
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib import colors

            if not output:
                output = f"investigation_{investigation_id}.pdf"

            doc = SimpleDocTemplate(output, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
            styles = {
                'heading': ParagraphStyle('heading', fontSize=18, leading=22, spaceAfter=12),
                'subheading': ParagraphStyle('subheading', fontSize=14, leading=18, spaceAfter=8),
                'body': ParagraphStyle('body', fontSize=10, leading=14),
            }
            elements = [
                Paragraph('The Third Eye OSINT Investigation Report', styles['heading']),
                Paragraph(f'Investigation ID: {investigation_id}', styles['body']),
                Paragraph(f'Target: {inv.seed_value}', styles['body']),
                Paragraph(f'Type: {inv.input_type}', styles['body']),
                Paragraph(f'Status: {inv.status}', styles['body']),
                Paragraph(f'Duration: {inv.duration_seconds}s', styles['body']),
                Spacer(1, 12),
                Paragraph('Findings', styles['subheading']),
            ]

            if findings:
                for finding in findings:
                    elements.append(Paragraph(f'<b>{finding.title}</b>', styles['body']))
                    table_data = [
                        ['Source', finding.source],
                        ['Type', finding.finding_type],
                        ['Confidence', str(finding.confidence)],
                        ['Severity', finding.severity],
                    ]
                    table = Table(table_data, hAlign='LEFT')
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                        ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 8))
            else:
                elements.append(Paragraph('No findings were discovered.', styles['body']))
                elements.append(Spacer(1, 8))

            elements.append(Paragraph('Entities', styles['subheading']))
            if entities:
                entity_rows = [[entity.entity_type, entity.value] for entity in entities]
                entity_table = Table([['Type', 'Value']] + entity_rows, hAlign='LEFT')
                entity_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                    ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ]))
                elements.append(entity_table)
            else:
                elements.append(Paragraph('No entities were discovered.', styles['body']))

            doc.build(elements)
            click.echo(f"✓ PDF report saved to {output}")
            return
        else:
            # HTML format
            content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>The Third Eye OSINT Report - {investigation_id}</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .header {{ background: #333; color: white; padding: 20px; }}
                    .section {{ margin: 20px 0; }}
                    table {{ border-collapse: collapse; width: 100%; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background: #f0f0f0; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>The Third Eye OSINT Investigation Report</h1>
                    <p>Investigation ID: {investigation_id}</p>
                </div>
                
                <div class="section">
                    <h2>Investigation Summary</h2>
                    <p><strong>Target:</strong> {inv.seed_value}</p>
                    <p><strong>Type:</strong> {inv.input_type}</p>
                    <p><strong>Status:</strong> {inv.status}</p>
                    <p><strong>Duration:</strong> {inv.duration_seconds}s</p>
                </div>
                
                <div class="section">
                    <h2>Findings ({len(findings)})</h2>
                    <table>
                        <tr><th>Source</th><th>Type</th><th>Title</th><th>Confidence</th></tr>
                        {"".join(f"<tr><td>{f.source}</td><td>{f.finding_type}</td><td>{f.title}</td><td>{f.confidence}</td></tr>" for f in findings)}
                    </table>
                </div>
                
                <div class="section">
                    <h2>Entities ({len(entities)})</h2>
                    <table>
                        <tr><th>Type</th><th>Value</th></tr>
                        {"".join(f"<tr><td>{e.entity_type}</td><td>{e.value}</td></tr>" for e in entities)}
                    </table>
                </div>
            </body>
            </html>
            """
        
        # Save or display
        if output:
            Path(output).write_text(content)
            click.echo(f"✓ Report saved to {output}")
        else:
            click.echo(content)
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.group()
def case():
    """Case management commands"""
    pass


@case.command()
@click.argument('name')
@click.option('--description', help='Case description')
@click.option('--priority', type=click.Choice(['low', 'medium', 'high', 'critical']), default='medium')
def create(name: str, description: Optional[str], priority: str):
    """Create a new case"""
    try:
        db = get_session()
        case_id = str(__import__('uuid').uuid4())
        
        new_case = Case(
            id=case_id,
            name=name,
            description=description,
            priority=priority
        )
        db.add(new_case)
        db.commit()
        
        click.echo(f"✓ Case created: {case_id}")
        click.echo(f"  Name: {name}")
        click.echo(f"  Priority: {priority}")
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@case.command()
def list():
    """List all cases"""
    try:
        db = get_session()
        cases = db.query(Case).all()
        
        if not cases:
            click.echo("No cases found")
            return
        
        click.echo(f"Found {len(cases)} cases:")
        for c in cases:
            click.echo(f"  {c.id}: {c.name} ({c.priority})")
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.group()
def modules():
    """Module management"""
    pass


@modules.command()
def list():
    """List available modules"""
    try:
        db = get_session()
        modules = db.query(Module).all()
        
        if not modules:
            click.echo("No modules found")
            return
        
        click.echo(f"Available modules ({len(modules)}):")
        for mod in modules:
            status = "✓" if mod.enabled else "✗"
            click.echo(f"  {status} {mod.name} (v{mod.version})")
            if mod.description:
                click.echo(f"     {mod.description}")
        
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def init_db_cmd():
    """Initialize database"""
    try:
        init_db()
        click.echo("✓ Database initialized")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def version():
    """Show version"""
    click.echo(f"{config.app_name} {config.app_version}")


if __name__ == "__main__":
    cli()
