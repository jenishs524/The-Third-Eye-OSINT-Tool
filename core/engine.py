"""
The Third Eye OSINT: Unified Intelligence Engine
Module orchestration and investigation engine
"""

import asyncio
import importlib
import logging
import threading
import uuid
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Union

from core.config import config
from core.database import (
    CacheEntry,
    Entity,
    EntityRelationship,
    Finding,
    Investigation,
    Module,
    get_session,
)
from core.input_classifier import classify_input

logger = logging.getLogger(__name__)


class InvestigationStatus(str, Enum):
    """Investigation status states"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class IntelligenceEngine:
    """
    Unified Intelligence Engine for The Third Eye OSINT

    Orchestrates:
    - Input classification and routing
    - Module/plugin execution
    - Result aggregation
    - Entity relationship mapping
    - Confidence scoring
    """

    def __init__(self):
        self.max_concurrent_tasks = config.max_concurrent_tasks
        self.investigation_timeout = config.investigation_timeout
        self.active_investigations: Dict[str, Dict] = {}
        self._active_lock = threading.Lock()
        self.project_root = Path(__file__).resolve().parent.parent
        if str(self.project_root) not in __import__("sys").path:
            __import__("sys").path.insert(0, str(self.project_root))

        self.loaded_modules = self._load_available_modules()
        self.module_map = self._build_module_map()
        self._register_modules()

    def _new_session(self):
        return get_session()

    async def start_investigation(
        self,
        target: str,
        case_id: Optional[str] = None,
        modules: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
    ) -> str:
        """
        Start a new investigation

        Args:
            target: The target to investigate (email, username, domain, IP, etc.)
            case_id: Optional case to associate with
            modules: Optional list of specific modules to run
            tags: Optional tags for organization

        Returns:
            Investigation ID
        """
        input_type = classify_input(target)

        db = self._new_session()
        investigation_id = str(uuid.uuid4())
        investigation = Investigation(
            id=investigation_id,
            seed_value=target,
            input_type=input_type,
            status=InvestigationStatus.PENDING.value,
            tags=tags or [],
            case_id=case_id,
            start_time=datetime.utcnow(),
        )
        db.add(investigation)
        db.commit()
        db.close()

        with self._active_lock:
            self.active_investigations[investigation_id] = {
                "status": InvestigationStatus.PENDING.value,
                "target": target,
                "input_type": input_type,
                "progress": 0,
                "started_at": datetime.utcnow(),
            }

        thread = threading.Thread(
            target=self._run_background_investigation,
            args=(investigation_id, target, input_type, modules),
            daemon=True,
        )
        thread.start()

        logger.info(f"Investigation started: {investigation_id} for {target}")
        return investigation_id

    def _run_background_investigation(
        self,
        investigation_id: str,
        target: str,
        input_type: str,
        modules: Optional[List[str]] = None,
    ):
        try:
            asyncio.run(self._run_investigation(investigation_id, target, input_type, modules))
        except Exception as exc:
            logger.exception("Background investigation failed: %s", exc)
            self._update_investigation_status(investigation_id, InvestigationStatus.FAILED.value)

    async def _run_investigation(
        self,
        investigation_id: str,
        target: str,
        input_type: str,
        modules: Optional[List[str]] = None,
    ):
        """Run investigation with selected modules"""
        try:
            self._update_investigation_status(investigation_id, InvestigationStatus.RUNNING.value)

            available_modules = self._get_modules_for_input_type(input_type, modules)
            tasks = [self._execute_module(investigation_id, target, module) for module in available_modules]

            semaphore = asyncio.Semaphore(self.max_concurrent_tasks)

            async def bounded_task(task):
                async with semaphore:
                    return await task

            results = await asyncio.gather(*[bounded_task(task) for task in tasks], return_exceptions=True)
            await self._process_investigation_results(investigation_id, results)

            db = self._new_session()
            investigation = db.query(Investigation).filter_by(id=investigation_id).first()
            if investigation:
                investigation.status = InvestigationStatus.COMPLETED.value
                investigation.end_time = datetime.utcnow()
                investigation.duration_seconds = int((investigation.end_time - investigation.start_time).total_seconds())
                investigation.modules_executed = [m["name"] if isinstance(m, dict) else m for m in available_modules]
                db.commit()
            db.close()

            self._update_investigation_status(investigation_id, InvestigationStatus.COMPLETED.value)
            logger.info(f"Investigation completed: {investigation_id}")

        except asyncio.TimeoutError:
            logger.error(f"Investigation timeout: {investigation_id}")
            self._update_investigation_status(investigation_id, InvestigationStatus.FAILED.value)
        except Exception as exc:
            logger.exception("Investigation error %s", exc)
            self._update_investigation_status(investigation_id, InvestigationStatus.FAILED.value)

    async def _execute_module(
        self,
        investigation_id: str,
        target: str,
        module: Union[str, Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Execute a single module or loaded integration"""
        module_name = module["name"] if isinstance(module, dict) else module
        logger.info(f"Executing module {module_name} for {target}")

        try:
            loaded_module = self._find_loaded_module(module_name)
            if loaded_module:
                return await self._execute_loaded_module(target, loaded_module)

            return await self._execute_fallback_module(target, module_name)

        except Exception as exc:
            logger.exception("Module error %s", exc)
            return {"module": module_name, "error": str(exc), "status": "failed", "confidence": 0.1}

    async def _execute_loaded_module(self, target: str, module: Dict[str, Any]) -> Dict[str, Any]:
        module_name = module["name"]
        cached = self._get_cached_module_result(module_name, target)
        if cached:
            logger.info(f"Cache hit for {module_name}:{target}")
            return cached

        run = module.get("run")
        if not callable(run):
            return {"module": module_name, "status": "not_implemented", "confidence": 0.0}

        if asyncio.iscoroutinefunction(run):
            result = await run(target, config)
        else:
            result = await asyncio.to_thread(run, target, config)

        if not isinstance(result, dict):
            result = {"module": module_name, "status": "success", "data": result, "confidence": 0.5}

        result.setdefault("module", module_name)
        result.setdefault("status", "success")
        result.setdefault("confidence", 0.5)

        self._cache_module_result(module_name, target, result)
        return result

    async def _execute_fallback_module(self, target: str, module_name: str) -> Dict[str, Any]:
        if module_name == "maigret":
            return await self._maigret_module(target)
        if module_name == "holehe":
            return await self._holehe_module(target)
        if module_name == "image_osint":
            return await self._image_osint_module(target)
        if module_name == "breach_check":
            return await self._breach_check_module(target)
        if module_name == "whois":
            return await self._whois_module(target)
        if module_name == "dns":
            return await self._dns_module(target)

        return {"module": module_name, "status": "not_implemented", "confidence": 0.0}

    def _get_modules_for_input_type(self, input_type: str, selected_modules: Optional[List[str]] = None) -> List[Union[str, Dict[str, Any]]]:
        module_map = {
            "email": ["holehe", "breach_check", "sherlock", "haveibeenpwned"],
            "username": ["maigret", "sherlock", "image_osint"],
            "domain": ["whois", "dns", "assetfinder", "amass", "virustotal", "censys"],
            "ip": ["whois", "shodan", "assetfinder", "virustotal", "censys"],
            "phone": ["holehe", "breach_check"],
            "image": ["image_osint", "reverse_image_search"],
            "url": ["web_scan", "dns", "virustotal", "censys"],
            "hash": ["virustotal", "hash_lookup"],
            "company": ["assetfinder", "amass", "whois"],
            "wallet": ["blockchain_lookup"],
            "name": ["maigret", "sherlock"],
            "darkweb": ["darkweb_search", "tor_browse"],
        }

        if selected_modules:
            modules = []
            for name in selected_modules:
                loaded = self._find_loaded_module(name)
                modules.append(loaded if loaded else name)
            return modules

        loaded = self.module_map.get(input_type, [])
        if loaded:
            return loaded

        return [m for m in module_map.get(input_type, [])]

    async def _process_investigation_results(self, investigation_id: str, results: List[Dict]):
        """Process and aggregate results from all modules"""
        db = self._new_session()
        investigation = db.query(Investigation).filter_by(id=investigation_id).first()
        if not investigation:
            db.close()
            return

        entities_found: Set[str] = set()
        all_results: Dict[str, Any] = {}

        for result in results:
            if isinstance(result, Exception):
                logger.error("Result processing error: %s", result)
                continue

            module_name = result.get("module", "unknown")
            data = result.get("data", {})
            confidence = result.get("confidence", 0.5)
            result_type = result.get("type", module_name)

            severity, risk_score = self._score_finding_risk(module_name, data, confidence)

            all_results[module_name] = {
                "status": result.get("status", "unknown"),
                "data": data,
                "confidence": confidence,
                "severity": severity,
                "risk_score": risk_score,
            }

            for entity_value in self._extract_entities(data):
                entities_found.add(entity_value)
                entity = Entity(
                    id=str(uuid.uuid4()),
                    investigation_id=investigation_id,
                    entity_type=result.get("entity_type", "unknown"),
                    value=entity_value,
                    properties=data,
                )
                db.add(entity)

            if data:
                finding = Finding(
                    id=str(uuid.uuid4()),
                    investigation_id=investigation_id,
                    finding_type=result_type,
                    source=module_name,
                    data=data,
                    confidence=confidence,
                    severity=severity,
                    title=f"Result from {module_name}",
                )
                db.add(finding)

        investigation.results = all_results
        db.commit()
        self._link_entity_matches(db, investigation_id, entities_found)
        db.close()

    def _extract_entities(self, data: Dict) -> Set[str]:
        """Extract unique entities from module results"""
        entities: Set[str] = set()

        def extract_recursive(obj: Any) -> None:
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key in ["email", "username", "domain", "url", "phone"]:
                        if isinstance(value, str):
                            entities.add(value)
                        elif isinstance(value, list):
                            entities.update([v for v in value if isinstance(v, str)])
                    extract_recursive(value)
            elif isinstance(obj, list):
                for item in obj:
                    extract_recursive(item)

        extract_recursive(data)
        return entities

    def _update_investigation_status(self, investigation_id: str, status: str):
        """Update investigation status in active tracking"""
        with self._active_lock:
            if investigation_id in self.active_investigations:
                self.active_investigations[investigation_id]["status"] = status

    def get_investigation_status(self, investigation_id: str) -> Dict:
        """Get investigation status and progress"""
        with self._active_lock:
            return self.active_investigations.get(investigation_id, {})

    def _load_available_modules(self) -> List[Dict[str, Any]]:
        modules = []
        search_dirs = [config.integrations_dir, config.modules_dir, config.plugin_dir]

        for path_str in search_dirs:
            path = Path(path_str)
            if not path.is_dir():
                continue

            for module_path in path.glob("*.py"):
                if module_path.name.startswith("_") or module_path.name == "__init__.py":
                    continue

                module_name = module_path.stem
                package_name = path.name
                import_path = f"{package_name}.{module_name}"

                try:
                    module = importlib.import_module(import_path)
                except Exception as exc:
                    logger.warning("Failed to import module %s: %s", import_path, exc)
                    continue

                if not getattr(module, "ENABLED", True):
                    continue

                modules.append(
                    {
                        "name": getattr(module, "MODULE_NAME", module_name),
                        "module_path": import_path,
                        "package": package_name,
                        "run": getattr(module, "run", None),
                        "supported_input_types": getattr(module, "SUPPORTED_INPUT_TYPES", []),
                        "enabled": getattr(module, "ENABLED", True),
                        "description": getattr(module, "DESCRIPTION", ""),
                        "version": getattr(module, "VERSION", "1.0"),
                        "is_plugin": package_name == "plugins",
                    }
                )

        return modules

    def _build_module_map(self) -> Dict[str, List[Dict[str, Any]]]:
        module_map: Dict[str, List[Dict[str, Any]]] = {}
        for module in self.loaded_modules:
            for input_type in module.get("supported_input_types", []):
                module_map.setdefault(input_type, []).append(module)
        return module_map

    def _find_loaded_module(self, name: str) -> Optional[Dict[str, Any]]:
        for module in self.loaded_modules:
            if module["name"] == name or module["module_path"].endswith(f".{name}"):
                return module
        return None

    def _register_modules(self) -> None:
        db = self._new_session()
        for module in self.loaded_modules:
            existing = db.query(Module).filter_by(name=module["name"]).first()
            if existing:
                existing.version = module.get("version", existing.version)
                existing.description = module.get("description", existing.description)
                existing.enabled = module.get("enabled", existing.enabled)
                existing.config = existing.config or {}
                existing.last_execution = existing.last_execution
            else:
                existing = Module(
                    id=str(uuid.uuid4()),
                    name=module["name"],
                    version=module.get("version", "1.0"),
                    description=module.get("description", ""),
                    enabled=module.get("enabled", True),
                    is_plugin=module.get("is_plugin", False),
                    config={},
                )
                db.add(existing)
        db.commit()
        db.close()

    def _get_cached_module_result(self, module_name: str, target: str) -> Optional[Dict[str, Any]]:
        db = self._new_session()
        cache_key = f"{module_name}:{target}"
        entry = (
            db.query(CacheEntry)
            .filter(CacheEntry.cache_key == cache_key)
            .filter(CacheEntry.expires_at > datetime.utcnow())
            .first()
        )
        if entry:
            entry.hit_count += 1
            db.commit()
            db.close()
            return entry.data
        db.close()
        return None

    def _cache_module_result(self, module_name: str, target: str, result: Dict[str, Any]) -> None:
        db = self._new_session()
        cache_key = f"{module_name}:{target}"
        expires_at = datetime.utcnow() + timedelta(seconds=config.cache_ttl)
        entry = CacheEntry(
            id=str(uuid.uuid4()),
            cache_key=cache_key,
            data=result,
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            module_name=module_name,
            hit_count=0,
        )
        db.add(entry)
        db.commit()
        db.close()

    def _link_entity_matches(self, db, investigation_id: str, entity_values: Set[str]) -> None:
        for value in entity_values:
            existing_entities = (
                db.query(Entity)
                .filter(Entity.value == value)
                .filter(Entity.investigation_id != investigation_id)
                .all()
            )
            current_entities = (
                db.query(Entity)
                .filter(Entity.value == value)
                .filter(Entity.investigation_id == investigation_id)
                .all()
            )

            for current in current_entities:
                for existing in existing_entities:
                    if current.id == existing.id:
                        continue
                    rel = (
                        db.query(EntityRelationship)
                        .filter_by(
                            source_entity_id=current.id,
                            target_entity_id=existing.id,
                            relationship_type="same_entity",
                        )
                        .first()
                    )
                    if rel:
                        continue
                    db.add(
                        EntityRelationship(
                            id=str(uuid.uuid4()),
                            source_entity_id=current.id,
                            target_entity_id=existing.id,
                            relationship_type="same_entity",
                            confidence=0.8,
                            source_module="entity_linker",
                        )
                    )
        db.commit()

    def _score_finding_risk(self, module_name: str, data: Dict[str, Any], confidence: float) -> (str, float):
        severity = data.get("severity") or "info"
        risk_score = confidence

        if module_name in {"virustotal", "shodan", "haveibeenpwned", "censys"}:
            severity = "high" if severity in {"info", "low"} else severity
            risk_score = max(risk_score, 0.7)

        if severity == "critical":
            risk_score = max(risk_score, 0.9)
        elif severity == "high":
            risk_score = max(risk_score, 0.75)
        elif severity == "medium":
            risk_score = max(risk_score, 0.5)

        risk_score = min(max(risk_score, 0.0), 1.0)
        return severity, risk_score

    # Placeholder module implementations
    async def _maigret_module(self, target: str) -> Dict[str, Any]:
        return {"module": "maigret", "status": "pending", "data": {}, "confidence": 0.7}

    async def _holehe_module(self, target: str) -> Dict[str, Any]:
        return {"module": "holehe", "status": "pending", "data": {}, "confidence": 0.8}

    async def _image_osint_module(self, target: str) -> Dict[str, Any]:
        return {"module": "image_osint", "status": "pending", "data": {}, "confidence": 0.6}

    async def _breach_check_module(self, target: str) -> Dict[str, Any]:
        return {"module": "breach_check", "status": "pending", "data": {}, "confidence": 0.9}

    async def _whois_module(self, target: str) -> Dict[str, Any]:
        return {"module": "whois", "status": "pending", "data": {}, "confidence": 0.85}

    async def _dns_module(self, target: str) -> Dict[str, Any]:
        return {"module": "dns", "status": "pending", "data": {}, "confidence": 0.75}


# Global engine instance
engine = IntelligenceEngine()

__all__ = ["IntelligenceEngine", "InvestigationStatus", "engine"]
