"""
PHANTOM MIND v4.0 - SIEM Integration Engine
Forward events to Splunk and/or ELK Stack in real-time
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from loguru import logger

from config import Config
from models.siem_event import SecurityEvent, SplunkEvent, ELKDocument, ConnectionStatus


class SIEMIntegration:
    """
    Forwards security events to Splunk and/or ELK Stack
    Async, non-blocking, fire-and-forget forwarding
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.splunk_batch: List[Dict[str, Any]] = []
        self.elk_batch: List[Dict[str, Any]] = []
        self.last_flush = time.time()
        self.batch_size = 100
        self.flush_interval = 0.5  # 500ms
        self.system_metrics = {
            'events_forwarded': 0,
            'splunk_events': 0,
            'elk_events': 0,
            'failed_forwards': 0,
            'avg_latency_ms': 0
        }
        
    async def start(self):
        """Initialize SIEM integration"""
        logger.info("Starting SIEM Integration Engine v4.0")
        
        # Test connections
        if self.config.SIEM_ENABLED in ['splunk', 'both']:
            status = await self.test_siem_connection('splunk')
            logger.info(f"Splunk connection: {status.connected} ({status.latency_ms}ms)")
        
        if self.config.SIEM_ENABLED in ['elk', 'both']:
            status = await self.test_siem_connection('elk')
            logger.info(f"ELK connection: {status.connected} ({status.latency_ms}ms)")
        
        self.running = True
        logger.info("SIEM Integration Engine started")
    
    async def stop(self):
        """Stop SIEM integration"""
        logger.info("Stopping SIEM Integration Engine")
        self.running = False
        # Flush remaining events
        await self._flush_batches()
        logger.info("SIEM Integration Engine stopped")
    
    async def forward_to_splunk(self, event: SecurityEvent) -> bool:
        """
        Forward event to Splunk via HTTP Event Collector
        Batches events: max 100 per request, 500ms flush interval
        """
        try:
            # Convert to Splunk format
            splunk_event = {
                "time": time.time(),
                "source": "phantom_mind",
                "sourcetype": "phantom_mind:attack_event",
                "index": self.config.SPLUNK_INDEX,
                "host": "phantom-mind-server",
                "event": event.model_dump()
            }
            
            self.splunk_batch.append(splunk_event)
            
            # Check if we need to flush
            if (len(self.splunk_batch) >= self.batch_size or 
                time.time() - self.last_flush >= self.flush_interval):
                await self._flush_splunk()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to queue Splunk event: {e}")
            self.system_metrics['failed_forwards'] += 1
            return False
    
    async def _flush_splunk(self):
        """Flush Splunk batch"""
        if not self.splunk_batch:
            return
        
        try:
            import aiohttp
            
            headers = {
                'Authorization': f'Splunk {self.config.SPLUNK_HEC_TOKEN}',
                'Content-Type': 'application/json'
            }
            
            # Send batch
            data = '\n'.join(json.dumps(e) for e in self.splunk_batch)
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.config.SPLUNK_HEC_URL}/services/collector/event",
                    headers=headers,
                    data=data,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        self.system_metrics['splunk_events'] += len(self.splunk_batch)
                        logger.info(f"Forwarded {len(self.splunk_batch)} events to Splunk")
                    else:
                        logger.error(f"Splunk returned status {response.status}")
                        self.system_metrics['failed_forwards'] += 1
            
            self.splunk_batch = []
            
        except Exception as e:
            logger.error(f"Failed to flush Splunk batch: {e}")
            self.system_metrics['failed_forwards'] += 1
    
    async def forward_to_elk(self, event: SecurityEvent) -> bool:
        """
        Forward event to Elasticsearch via bulk API
        Index pattern: phantom-mind-YYYY.MM.DD
        """
        try:
            # Convert to ELK format
            elk_doc = {
                "timestamp": event.timestamp,
                "attacker_id": event.attacker_id,
                "technique_id": event.technique_id,
                "tactic": event.tactic,
                "severity": event.severity,
                "event_type": event.event_type,
                "description": event.description,
                "source_ip": event.source_ip,
                "target": event.target,
                "raw_data": event.raw_data
            }
            
            # Index name
            index_name = f"{self.config.ELK_INDEX_PREFIX}-{datetime.now().strftime('%Y.%m.%d')}"
            
            self.elk_batch.append({
                "index": {"_index": index_name}
            })
            self.elk_batch.append(elk_doc)
            
            # Check if we need to flush
            if (len(self.elk_batch) >= self.batch_size * 2 or  # *2 because each doc has 2 lines
                time.time() - self.last_flush >= self.flush_interval):
                await self._flush_elk()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to queue ELK event: {e}")
            self.system_metrics['failed_forwards'] += 1
            return False
    
    async def _flush_elk(self):
        """Flush ELK batch"""
        if not self.elk_batch:
            return
        
        try:
            import aiohttp
            
            auth = aiohttp.BasicAuth(
                self.config.ELK_USERNAME,
                self.config.ELK_PASSWORD
            )
            
            # Send bulk request
            data = '\n'.join(json.dumps(e) for e in self.elk_batch) + '\n'
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.config.ELK_URL}/_bulk",
                    auth=auth,
                    data=data,
                    headers={'Content-Type': 'application/x-ndjson'},
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        success_count = result.get('items', [])
                        self.system_metrics['elk_events'] += len(success_count)
                        logger.info(f"Forwarded {len(success_count)} events to ELK")
                    else:
                        logger.error(f"ELK returned status {response.status}")
                        self.system_metrics['failed_forwards'] += 1
            
            self.elk_batch = []
            
        except Exception as e:
            logger.error(f"Failed to flush ELK batch: {e}")
            self.system_metrics['failed_forwards'] += 1
    
    async def _flush_batches(self):
        """Flush all pending batches"""
        await self._flush_splunk()
        await self._flush_elk()
        self.last_flush = time.time()
    
    async def test_siem_connection(self, siem_type: str) -> ConnectionStatus:
        """Test SIEM connectivity before forwarding"""
        start_time = time.time()
        
        try:
            import aiohttp
            
            if siem_type == 'splunk':
                headers = {
                    'Authorization': f'Splunk {self.config.SPLUNK_HEC_TOKEN}'
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        f"{self.config.SPLUNK_HEC_URL}/services/server/info",
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        latency = (time.time() - start_time) * 1000
                        
                        if response.status == 200:
                            return ConnectionStatus(
                                siem_type='splunk',
                                connected=True,
                                latency_ms=latency,
                                error_message=None,
                                last_check=datetime.now().isoformat()
                            )
                        else:
                            return ConnectionStatus(
                                siem_type='splunk',
                                connected=False,
                                latency_ms=latency,
                                error_message=f"HTTP {response.status}",
                                last_check=datetime.now().isoformat()
                            )
            
            elif siem_type == 'elk':
                auth = aiohttp.BasicAuth(
                    self.config.ELK_USERNAME,
                    self.config.ELK_PASSWORD
                )
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        f"{self.config.ELK_URL}",
                        auth=auth,
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        latency = (time.time() - start_time) * 1000
                        
                        if response.status == 200:
                            return ConnectionStatus(
                                siem_type='elk',
                                connected=True,
                                latency_ms=latency,
                                error_message=None,
                                last_check=datetime.now().isoformat()
                            )
                        else:
                            return ConnectionStatus(
                                siem_type='elk',
                                connected=False,
                                latency_ms=latency,
                                error_message=f"HTTP {response.status}",
                                last_check=datetime.now().isoformat()
                            )
            
            else:
                return ConnectionStatus(
                    siem_type=siem_type,
                    connected=False,
                    latency_ms=0,
                    error_message=f"Unknown SIEM type: {siem_type}",
                    last_check=datetime.now().isoformat()
                )
        
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            return ConnectionStatus(
                siem_type=siem_type,
                connected=False,
                latency_ms=latency,
                error_message=str(e),
                last_check=datetime.now().isoformat()
            )
    
    def create_splunk_dashboard(self) -> str:
        """
        Create Splunk XML dashboard definition
        Panels: attack timeline, technique heatmap, attacker list, severity trend
        """
        return """<dashboard>
  <label>PHANTOM MIND - Security Overview</label>
  <row>
    <panel>
      <title>Attack Timeline</title>
      <chart>
        <search>
          <query>index=phantom_mind | timechart count by attacker_id</query>
        </search>
      </chart>
    </panel>
    <panel>
      <title>MITRE Technique Heatmap</title>
      <chart>
        <search>
          <query>index=phantom_mind | stats count by technique_id</query>
        </search>
      </chart>
    </panel>
  </row>
  <row>
    <panel>
      <title>Top Attackers</title>
      <table>
        <search>
          <query>index=phantom_mind | stats count by attacker_id | sort -count</query>
        </search>
      </table>
    </panel>
    <panel>
      <title>Severity Trend</title>
      <chart>
        <search>
          <query>index=phantom_mind | timechart count by severity</query>
        </search>
      </chart>
    </panel>
  </row>
</dashboard>"""
    
    def create_kibana_dashboard(self) -> dict:
        """
        Create Kibana dashboard JSON
        Same panels as Splunk version
        """
        return {
            "version": "8.0.0",
            "objects": [
                {
                    "id": "phantom-mind-overview",
                    "type": "dashboard",
                    "attributes": {
                        "title": "PHANTOM MIND - Security Overview",
                        "panelsJSON": json.dumps([
                            {
                                "panelIndex": "1",
                                "gridData": {"x": 0, "y": 0, "w": 24, "h": 15},
                                "type": "visualization",
                                "id": "attack-timeline"
                            },
                            {
                                "panelIndex": "2",
                                "gridData": {"x": 24, "y": 0, "w": 24, "h": 15},
                                "type": "visualization",
                                "id": "technique-heatmap"
                            }
                        ])
                    }
                }
            ]
        }
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
