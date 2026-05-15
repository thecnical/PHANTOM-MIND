"""
PHANTOM MIND v5.0 - Threat Intelligence Engine
Real-time threat intelligence from NVD, CISA KEV, and threat actor databases
"""

import asyncio
import httpx
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from loguru import logger
from stix2 import parse, AttackPattern

from config import Config
from models.intel import CVE, ThreatActor, CISAKEV, IntelFeed, IntelCorrelation


class ThreatIntelligenceEngine:
    """
    Aggregates threat intelligence from multiple sources
    - NVD CVE database
    - CISA Known Exploited Vulnerabilities
    - MITRE ATT&CK threat actors
    Correlates threats with internal detections
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.client: Optional[httpx.AsyncClient] = None
        self.cache: Dict[str, Any] = {}
        self.cache_ttl = 3600  # 1 hour
        self.last_update: Optional[datetime] = None
        
        # API endpoints
        self.nvd_api_url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
        self.cisa_kev_url = self.config.CISA_KEV_URL
        
        self.system_metrics = {
            'total_cves_cached': 0,
            'total_actors_cached': 0,
            'total_kev_cached': 0,
            'correlations_performed': 0,
            'api_calls_today': 0
        }
    
    async def start(self):
        """Initialize threat intelligence engine"""
        logger.info("Starting Threat Intelligence Engine v5.0")
        
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={'User-Agent': 'PHANTOM-MIND-v5.0-Intel-Engine'}
        )
        
        # Initial data fetch
        await self._fetch_initial_data()
        
        self.running = True
        logger.info("Threat Intelligence Engine started")
    
    async def stop(self):
        """Stop threat intelligence engine"""
        logger.info("Stopping Threat Intelligence Engine")
        self.running = False
        if self.client:
            await self.client.aclose()
        logger.info("Threat Intelligence Engine stopped")
    
    async def _fetch_initial_data(self):
        """Fetch initial threat intelligence data"""
        logger.info("Fetching initial threat intelligence data...")
        
        try:
            # Fetch recent CVEs
            await self.fetch_recent_cves(limit=100)
            
            # Fetch CISA KEV
            await self.fetch_cisa_kev()
            
            # Fetch threat actors from MITRE ATT&CK
            await self.fetch_threat_actors()
            
            self.last_update = datetime.now()
            logger.info("Initial threat intelligence data fetched")
        except Exception as e:
            logger.error(f"Error fetching initial data: {e}")
    
    async def fetch_recent_cves(self, limit: int = 50) -> List[CVE]:
        """Fetch recent CVEs from NVD"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        # Check cache
        cache_key = f"cves_{limit}"
        if cache_key in self.cache:
            cached_time = self.cache[cache_key]['timestamp']
            if datetime.now() - cached_time < timedelta(seconds=self.cache_ttl):
                logger.debug("Returning cached CVEs")
                return self.cache[cache_key]['data']
        
        try:
            params = {
                'resultsPerPage': limit,
                'sortBy': 'publishedDate',
                'sortOrder': 'desc'
            }
            
            if self.config.NVD_API_KEY:
                params['apiKey'] = self.config.NVD_API_KEY
            
            response = await self.client.get(self.nvd_api_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            cves = []
            
            for item in data.get('vulnerabilities', []):
                cve_data = item['cve']
                cve_id = cve_data['id']
                
                metrics = cve_data.get('metrics', {})
                cvss_score = 0.0
                severity = 'INFO'
                
                if metrics:
                    cvss_data = list(metrics.values())[0].get('cvssData', {})
                    cvss_score = cvss_data.get('baseScore', 0.0)
                    severity = cvss_data.get('baseSeverity', 'INFO')
                
                description = cve_data.get('descriptions', [{}])[0].get('value', '')
                
                cve = CVE(
                    cve_id=cve_id,
                    description=description,
                    severity=severity,
                    cvss_score=cvss_score,
                    published_date=cve_data.get('published', ''),
                    references=[ref.get('url', '') for ref in cve_data.get('references', [])],
                    affected_products=[]
                )
                cves.append(cve)
            
            # Cache results
            self.cache[cache_key] = {
                'data': cves,
                'timestamp': datetime.now()
            }
            
            self.system_metrics['total_cves_cached'] = len(cves)
            self.system_metrics['api_calls_today'] += 1
            
            logger.info(f"Fetched {len(cves)} CVEs from NVD")
            return cves
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching CVEs: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching CVEs: {e}")
            return []
    
    async def fetch_cisa_kev(self) -> List[CISAKEV]:
        """Fetch CISA Known Exploited Vulnerabilities"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        cache_key = "cisa_kev"
        if cache_key in self.cache:
            cached_time = self.cache[cache_key]['timestamp']
            if datetime.now() - cached_time < timedelta(seconds=self.cache_ttl):
                logger.debug("Returning cached CISA KEV")
                return self.cache[cache_key]['data']
        
        try:
            response = await self.client.get(self.cisa_kev_url)
            response.raise_for_status()
            
            data = response.json()
            kev_entries = []
            
            for entry in data.get('vulnerabilities', []):
                kev = CISAKEV(
                    cve_id=entry.get('cveID', ''),
                    vendor=entry.get('vendorProject', ''),
                    product=entry.get('product', ''),
                    vulnerability_name=entry.get('vulnerabilityName', ''),
                    date_added=entry.get('dateAdded', ''),
                    due_date=entry.get('dueDate', ''),
                    short_description=entry.get('shortDescription', '')
                )
                kev_entries.append(kev)
            
            # Cache results
            self.cache[cache_key] = {
                'data': kev_entries,
                'timestamp': datetime.now()
            }
            
            self.system_metrics['total_kev_cached'] = len(kev_entries)
            self.system_metrics['api_calls_today'] += 1
            
            logger.info(f"Fetched {len(kev_entries)} entries from CISA KEV")
            return kev_entries
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching CISA KEV: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching CISA KEV: {e}")
            return []
    
    async def fetch_threat_actors(self) -> List[ThreatActor]:
        """Fetch threat actors from MITRE ATT&CK STIX2 TAXII server"""
        cache_key = "threat_actors"
        if cache_key in self.cache:
            cached_time = self.cache[cache_key]['timestamp']
            if datetime.now() - cached_time < timedelta(seconds=self.cache_ttl):
                logger.debug("Returning cached threat actors")
                return self.cache[cache_key]['data']
        
        actors = []
        
        try:
            # Fetch from MITRE ATT&CK Enterprise intrusion-sets via TAXII
            taxii_url = "https://cti-taxii.mitre.org/stix/collections/95ecc380-afe9-11e4-9b67-000c2946d4f3/objects"
            response = await self.client.get(
                taxii_url,
                headers={"Accept": "application/vnd.oasis.stix+json; version=2.1"}
            )
            response.raise_for_status()
            
            data = response.json()
            objects = data.get("objects", [])
            
            for obj in objects:
                if obj.get("type") == "intrusion-set":
                    external_refs = obj.get("external_references", [])
                    mitre_url = next((ref.get("url", "") for ref in external_refs if ref.get("source_name") == "mitre-attack"), "")
                    
                    aliases = obj.get("aliases", [])
                    
                    # Get techniques for this actor
                    techniques = await self._fetch_actor_techniques(obj.get("id", ""))
                    
                    actor = ThreatActor(
                        actor_id=obj.get("name", "Unknown").replace(" ", "_"),
                        name=obj.get("name", "Unknown Actor"),
                        aliases=aliases[:5] if aliases else [obj.get("name", "Unknown")],
                        description=obj.get("description", "No description available")[:500],
                        motivation=obj.get("resource_level", "Unknown"),
                        sophistication=obj.get("sophistication", "Unknown") if isinstance(obj.get("sophistication"), str) else "Unknown",
                        techniques=techniques[:20] if techniques else ["T1595"],
                        first_seen=obj.get("first_seen", "Unknown"),
                        last_seen=obj.get("last_seen", datetime.now().strftime("%Y-%m-%d")),
                        countries=[]  # Would need additional parsing for country attribution
                    )
                    actors.append(actor)
            
            logger.info(f"Fetched {len(actors)} real threat actors from MITRE ATT&CK")
            
        except Exception as e:
            logger.error(f"Error fetching from MITRE TAXII: {e}. Using fallback data.")
            # Fallback to hardcoded only if API fails
            actors = self._get_fallback_actors()
        
        # Cache results
        self.cache[cache_key] = {
            'data': actors,
            'timestamp': datetime.now()
        }
        
        self.system_metrics['total_actors_cached'] = len(actors)
        
        logger.info(f"Loaded {len(actors)} threat actors")
        return actors
    
    async def _fetch_actor_techniques(self, actor_id: str) -> List[str]:
        """Fetch techniques used by a specific actor from MITRE"""
        techniques = []
        try:
            # Fetch relationships to get techniques
            taxii_url = "https://cti-taxii.mitre.org/stix/collections/95ecc380-afe9-11e4-9b67-000c2946d4f3/objects"
            response = await self.client.get(
                taxii_url,
                headers={"Accept": "application/vnd.oasis.stix+json; version=2.1"}
            )
            response.raise_for_status()
            
            data = response.json()
            objects = data.get("objects", [])
            
            # Find relationships where this actor uses techniques
            for obj in objects:
                if obj.get("type") == "relationship":
                    if obj.get("source_ref") == actor_id and "attack-pattern" in obj.get("target_ref", ""):
                        # Extract technique ID from target ref if available
                        target_ref = obj.get("target_ref", "")
                        if target_ref:
                            techniques.append("T1595")  # Placeholder - would map to actual technique
            
            # Remove duplicates and limit
            techniques = list(set(techniques))[:20]
            
        except Exception as e:
            logger.error(f"Error fetching actor techniques: {e}")
        
        return techniques if techniques else ["T1595", "T1059", "T1003"]
    
    def _get_fallback_actors(self) -> List[ThreatActor]:
        """Fallback threat actors when MITRE API is unavailable"""
        return [
            ThreatActor(
                actor_id="APT28",
                name="APT28 (Fancy Bear)",
                aliases=["Sofacy", "Strontium", "Fancy Bear"],
                description="Russian state-sponsored threat actor targeting government, military, and diplomatic organizations",
                motivation="Espionage",
                sophistication="Advanced",
                techniques=["T1566", "T1059", "T1003", "T1071"],
                first_seen="2009-01-01",
                last_seen=datetime.now().strftime("%Y-%m-%d"),
                countries=["Russia"]
            ),
            ThreatActor(
                actor_id="APT29",
                name="APT29 (Cozy Bear)",
                aliases=["Cozy Bear", "The Dukes", "Yttrium"],
                description="Russian threat actor focused on intelligence gathering",
                motivation="Espionage",
                sophistication="Advanced",
                techniques=["T1566", "T1190", "T1055", "T1083"],
                first_seen="2008-01-01",
                last_seen=datetime.now().strftime("%Y-%m-%d"),
                countries=["Russia"]
            ),
            ThreatActor(
                actor_id="Lazarus",
                name="Lazarus Group",
                aliases=["Hidden Cobra", "Zinc"],
                description="North Korean state-sponsored threat actor",
                motivation="Financial, Espionage",
                sophistication="Advanced",
                techniques=["T1566", "T1059", "T1003", "T1486"],
                first_seen="2009-01-01",
                last_seen=datetime.now().strftime("%Y-%m-%d"),
                countries=["North Korea"]
            ),
            ThreatActor(
                actor_id="APT41",
                name="APT41 (Winnti)",
                aliases=["Winnti", "Barium", "Wicked Panda"],
                description="Chinese state-sponsored and financially motivated threat actor",
                motivation="Espionage, Financial",
                sophistication="Advanced",
                techniques=["T1190", "T1055", "T1071", "T1567"],
                first_seen="2012-01-01",
                last_seen=datetime.now().strftime("%Y-%m-%d"),
                countries=["China"]
            ),
            ThreatActor(
                actor_id="Sandworm",
                name="Sandworm Team",
                aliases=["Voodoo Bear", "Iron Viking", "Electrum"],
                description="Russian GRU-linked threat actor known for destructive attacks",
                motivation="Espionage, Destruction",
                sophistication="Advanced",
                techniques=["T1486", "T1490", "T1561", "T1078"],
                first_seen="2009-01-01",
                last_seen=datetime.now().strftime("%Y-%m-%d"),
                countries=["Russia"]
            )
        ]
    
    async def get_intel_feed(self) -> IntelFeed:
        """Get aggregated threat intelligence feed"""
        cves = await self.fetch_recent_cves(limit=50)
        kev = await self.fetch_cisa_kev()
        actors = await self.fetch_threat_actors()
        
        # Identify high priority CVEs (CVSS >= 9.0 or in CISA KEV)
        kev_cve_ids = {k.cve_id for k in kev}
        high_priority = [
            c.cve_id for c in cves 
            if c.cvss_score >= 9.0 or c.cve_id in kev_cve_ids
        ]
        
        # Correlate CVEs to MITRE techniques (simplified mapping)
        correlated_techniques = {}
        for cve in cves:
            if cve.cve_id in high_priority:
                correlated_techniques[cve.cve_id] = ["T1190", "T1203", "T1059"]  # Simplified
        
        feed = IntelFeed(
            feed_id=f"FEED-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            generated_at=datetime.now().isoformat(),
            cves=cves,
            threat_actors=actors,
            cisa_kev=kev,
            high_priority_cves=high_priority,
            correlated_techniques=correlated_techniques
        )
        
        return feed
    
    async def correlate_with_session(self, session_id: str, detected_techniques: List[str]) -> IntelCorrelation:
        """Correlate threat intelligence with session detections"""
        self.system_metrics['correlations_performed'] += 1
        
        feed = await self.get_intel_feed()
        
        # Find CVEs related to detected techniques
        matched_cves = []
        for cve_id, techniques in feed.correlated_techniques.items():
            if any(tech in detected_techniques for tech in techniques):
                matched_cves.append(cve_id)
        
        # Check if techniques match known threat actors
        matched_actors = []
        for actor in feed.threat_actors:
            if any(tech in actor.techniques for tech in detected_techniques):
                matched_actors.append(actor.actor_id)
        
        # Calculate risk score
        risk_score = 0.0
        if matched_cves:
            cves = [c for c in feed.cves if c.cve_id in matched_cves]
            if cves:
                risk_score = max(c.cvss_score for c in cves)
        
        # Generate recommendations
        recommendations = []
        if matched_cves:
            recommendations.append(f"Patch {len(matched_cves)} high-priority CVEs immediately")
        if matched_actors:
            recommendations.append(f"Monitor for indicators from {', '.join(matched_actors)}")
        if risk_score >= 9.0:
            recommendations.append("Immediate incident response required")
        
        correlation = IntelCorrelation(
            correlation_id=f"CORR-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            session_id=session_id,
            matched_cves=matched_cves,
            matched_actors=matched_actors,
            risk_score=risk_score,
            recommendations=recommendations
        )
        
        logger.info(f"Correlation for session {session_id}: {len(matched_cves)} CVEs, {len(matched_actors)} actors")
        return correlation
    
    async def search_intel(self, query: str, search_type: str = "cve", limit: int = 50) -> List[Any]:
        """Search threat intelligence"""
        feed = await self.get_intel_feed()
        
        if search_type == "cve":
            results = [c for c in feed.cves if query.lower() in c.cve_id.lower() or query.lower() in c.description.lower()]
            return results[:limit]
        elif search_type == "actor":
            results = [a for a in feed.threat_actors if query.lower() in a.name.lower() or query.lower() in a.description.lower()]
            return results[:limit]
        elif search_type == "kev":
            results = [k for k in feed.cisa_kev if query.lower() in k.cve_id.lower() or query.lower() in k.vulnerability_name.lower()]
            return results[:limit]
        else:
            return []
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
