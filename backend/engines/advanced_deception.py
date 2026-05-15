"""
PHANTOM MIND v3.0 - Advanced Deception Engine
Fake OS, network, data, users for red team operations
"""

import asyncio
import uuid
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config import Config


class OSFingerprint(BaseModel):
    """Fake but convincing OS fingerprint"""
    os_name: str = Field(description="Operating system name")
    os_version: str = Field(description="OS version")
    kernel_version: str = Field(description="Kernel version")
    hostname: str = Field(description="Fake hostname")
    uptime_seconds: int = Field(description="Fake uptime in seconds")
    mac_address: str = Field(description="Fake MAC address")
    open_ports: List[int] = Field(description="List of fake open ports")
    services: Dict[int, str] = Field(description="Port to service mapping")
    architecture: str = Field(description="CPU architecture")


class NetworkMap(BaseModel):
    """Fake internal network topology"""
    network_id: str = Field(description="Network identifier")
    network_cidr: str = Field(description="Network CIDR block")
    routers: List[Dict[str, Any]] = Field(description="Fake routers")
    switches: List[Dict[str, Any]] = Field(description="Fake switches")
    servers: List[Dict[str, Any]] = Field(description="Fake servers")
    workstations: List[Dict[str, Any]] = Field(description="Fake workstations")
    consistent_hash: str = Field(description="Consistency hash for same attacker")


class CredentialSet(BaseModel):
    """Service-specific fake credentials"""
    credential_id: str = Field(description="Unique credential ID")
    service: str = Field(description="Service type (SSH, RDP, DB, API)")
    username: str = Field(description="Fake username")
    password: str = Field(description="Fake password")
    api_key: Optional[str] = Field(None, description="Fake API key if applicable")
    database: Optional[str] = Field(None, description="Database name if applicable")
    port: Optional[int] = Field(None, description="Port number if applicable")
    created_at: str = Field(description="Creation timestamp")
    used: bool = Field(default=False, description="Whether credential was used")


class Document(BaseModel):
    """Fake document with tracking"""
    document_id: str = Field(description="Unique document ID")
    doc_type: str = Field(description="Document type")
    filename: str = Field(description="Fake filename")
    content: str = Field(description="Fake document content")
    tracking_pixel: str = Field(description="Tracking pixel ID")
    created_at: str = Field(description="Creation timestamp")
    accessed: bool = Field(default=False, description="Whether document was accessed")


class DatabaseDump(BaseModel):
    """Fake database dump"""
    dump_id: str = Field(description="Unique dump ID")
    schema_type: str = Field(description="Database schema type")
    tables: List[str] = Field(description="Table names")
    sample_data: Dict[str, List[Dict[str, Any]]] = Field(description="Sample fake data")
    canary_token: str = Field(description="Canary token embedded in data")
    created_at: str = Field(description="Creation timestamp")


class HoneytokenEvent(BaseModel):
    """Event when honeytoken is accessed"""
    event_id: str = Field(description="Unique event ID")
    token_id: str = Field(description="Token ID that was triggered")
    timestamp: str = Field(description="Event timestamp")
    source_ip: str = Field(description="Attacker IP address")
    user_agent: str = Field(description="User agent string")
    action_taken: str = Field(description="What attacker did with token")
    event_type: str = Field(description="Type of event")


class AdvancedDeceptionEngine:
    """
    Advanced deception engine for generating fake OS, network, data, users
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.network_cache: Dict[str, NetworkMap] = {}
        self.credential_cache: Dict[str, List[CredentialSet]] = {}
        self.document_cache: Dict[str, List[Document]] = {}
        self.database_cache: Dict[str, List[DatabaseDump]] = {}
        self.honeytoken_events: List[HoneytokenEvent] = []
        self.system_metrics = {
            'os_fingerprints_generated': 0,
            'network_maps_generated': 0,
            'credentials_generated': 0,
            'documents_generated': 0,
            'database_dumps_generated': 0,
            'honeytoken_triggered': 0
        }
        
        # Fake OS versions
        self.os_versions = {
            'Windows': ['10', '11', 'Server 2019', 'Server 2022'],
            'Linux': ['Ubuntu 20.04', 'Ubuntu 22.04', 'CentOS 8', 'RHEL 9'],
            'macOS': ['12.0', '13.0', '14.0']
        }
        
        # Service port mappings
        self.service_ports = {
            'SSH': 22,
            'HTTP': 80,
            'HTTPS': 443,
            'RDP': 3389,
            'MySQL': 3306,
            'PostgreSQL': 5432,
            'Redis': 6379,
            'MongoDB': 27017
        }
        
    async def start(self):
        """Initialize the advanced deception engine"""
        logger.info("Starting Advanced Deception Engine")
        self.running = True
        logger.info("Advanced Deception Engine started")
    
    async def stop(self):
        """Stop the advanced deception engine"""
        logger.info("Stopping Advanced Deception Engine")
        self.running = False
        logger.info("Advanced Deception Engine stopped")
    
    def generate_fake_os_fingerprint(self, attacker_tool: str, attacker_id: str) -> OSFingerprint:
        """
        Generate fake but convincing OS fingerprint
        Matches what attacker's tool expects to see
        """
        # Select OS based on attacker tool
        if 'nmap' in attacker_tool.lower() or 'masscan' in attacker_tool.lower():
            os_name = random.choice(['Windows', 'Linux'])
        elif 'metasploit' in attacker_tool.lower():
            os_name = 'Windows'
        else:
            os_name = random.choice(list(self.os_versions.keys()))
        
        os_version = random.choice(self.os_versions[os_name])
        
        # Generate realistic kernel version
        if os_name == 'Windows':
            kernel_version = f"10.0.{random.randint(19000, 20000)}"
        elif os_name == 'Linux':
            kernel_version = f"5.{random.randint(4, 15)}.0-{random.randint(1, 50)}-generic"
        else:
            kernel_version = f"21.{random.randint(0, 6)}.0"
        
        # Generate hostname
        hostname = f"{random.choice(['DESKTOP', 'LAPTOP', 'SERVER', 'WORKSTATION'])}-{random.randint(1000, 9999)}"
        
        # Generate uptime (1-30 days)
        uptime_seconds = random.randint(86400, 2592000)
        
        # Generate MAC address
        mac_address = ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)])
        
        # Generate open ports
        num_ports = random.randint(3, 8)
        available_ports = list(self.service_ports.values())
        open_ports = random.sample(available_ports, min(num_ports, len(available_ports)))
        
        # Map ports to services
        services = {}
        port_to_service = {v: k for k, v in self.service_ports.items()}
        for port in open_ports:
            services[port] = port_to_service.get(port, 'unknown')
        
        # Architecture
        architecture = random.choice(['x86_64', 'x64', 'ARM64'])
        
        os_fingerprint = OSFingerprint(
            os_name=os_name,
            os_version=os_version,
            kernel_version=kernel_version,
            hostname=hostname,
            uptime_seconds=uptime_seconds,
            mac_address=mac_address,
            open_ports=open_ports,
            services=services,
            architecture=architecture
        )
        
        self.system_metrics['os_fingerprints_generated'] += 1
        
        return os_fingerprint
    
    def generate_fake_network_topology(self, attacker_id: str) -> NetworkMap:
        """
        Generate believable fake internal network
        Same attacker always sees same fake topology
        """
        # Check cache for consistent topology
        if attacker_id in self.network_cache:
            return self.network_cache[attacker_id]
        
        # Generate network CIDR (RFC1918)
        network_cidr = random.choice(['10.0.0.0/24', '172.16.0.0/24', '192.168.0.0/24'])
        
        # Generate consistent hash
        consistent_hash = hashlib.sha256(f"{attacker_id}:{network_cidr}".encode()).hexdigest()
        
        # Generate fake routers
        routers = []
        for i in range(random.randint(1, 3)):
            routers.append({
                'ip': f"10.0.{i}.1",
                'hostname': f'ROUTER-{i+1}',
                'mac': ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)]),
                'vendor': random.choice(['Cisco', 'Juniper', 'Huawei'])
            })
        
        # Generate fake switches
        switches = []
        for i in range(random.randint(2, 5)):
            switches.append({
                'ip': f"10.0.{i}.2",
                'hostname': f'SWITCH-{i+1}',
                'mac': ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)]),
                'vendor': random.choice(['Cisco', 'Dell', 'HP'])
            })
        
        # Generate fake servers
        servers = []
        for i in range(random.randint(3, 8)):
            servers.append({
                'ip': f"10.0.{i}.10",
                'hostname': f'SERVER-{i+1}',
                'mac': ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)]),
                'os': random.choice(['Windows Server 2019', 'Ubuntu 22.04', 'CentOS 8']),
                'role': random.choice(['DC', 'DB', 'WEB', 'MAIL', 'FILE', 'APP'])
            })
        
        # Generate fake workstations
        workstations = []
        for i in range(random.randint(5, 15)):
            workstations.append({
                'ip': f"10.0.{i}.100",
                'hostname': f'WS-{i+1}',
                'mac': ":".join([f"{random.randint(0, 255):02x}" for _ in range(6)]),
                'os': random.choice(['Windows 10', 'Windows 11', 'Ubuntu 22.04']),
                'user': f"User{i+1}"
            })
        
        network_map = NetworkMap(
            network_id=str(uuid.uuid4()),
            network_cidr=network_cidr,
            routers=routers,
            switches=switches,
            servers=servers,
            workstations=workstations,
            consistent_hash=consistent_hash
        )
        
        # Cache for consistency
        self.network_cache[attacker_id] = network_map
        self.system_metrics['network_maps_generated'] += 1
        
        return network_map
    
    def generate_fake_credentials(self, service: str, attacker_id: str) -> CredentialSet:
        """
        Generate service-specific fake credentials
        Look completely real but logged when used
        """
        # Generate username
        username = f"{''.join(random.choices(string.ascii_lowercase, k=random.randint(6, 10)))}"
        
        # Generate password (complex, looks real)
        password = ''.join(random.choices(
            string.ascii_letters + string.digits + "!@#$%^&*",
            k=random.randint(12, 20)
        ))
        
        # Generate API key if needed
        api_key = None
        if service == 'API':
            api_key = f"sk-{uuid.uuid4().hex[:32]}"
        
        # Database name if needed
        database = None
        if service in ['MySQL', 'PostgreSQL']:
            database = random.choice(['production', 'staging', 'dev', 'legacy'])
        
        # Port
        port = self.service_ports.get(service)
        
        credential_set = CredentialSet(
            credential_id=str(uuid.uuid4()),
            service=service,
            username=username,
            password=password,
            api_key=api_key,
            database=database,
            port=port,
            created_at=datetime.now().isoformat()
        )
        
        # Add to cache
        if attacker_id not in self.credential_cache:
            self.credential_cache[attacker_id] = []
        self.credential_cache[attacker_id].append(credential_set)
        
        self.system_metrics['credentials_generated'] += 1
        
        return credential_set
    
    def generate_fake_documents(self, doc_type: str, attacker_id: str) -> Document:
        """
        Generate fake document with tracking pixel
        Content is realistic but completely fabricated
        """
        # Generate filename
        filename = f"{doc_type.lower()}_{random.randint(1, 1000)}.pdf"
        
        # Generate realistic fake content
        content = self._generate_document_content(doc_type)
        
        # Generate tracking pixel
        tracking_pixel = str(uuid.uuid4())
        
        document = Document(
            document_id=str(uuid.uuid4()),
            doc_type=doc_type,
            filename=filename,
            content=content,
            tracking_pixel=tracking_pixel,
            created_at=datetime.now().isoformat()
        )
        
        # Add to cache
        if attacker_id not in self.document_cache:
            self.document_cache[attacker_id] = []
        self.document_cache[attacker_id].append(document)
        
        self.system_metrics['documents_generated'] += 1
        
        return document
    
    def _generate_document_content(self, doc_type: str) -> str:
        """Generate realistic fake document content"""
        if doc_type == 'financial_report':
            return f"""
FINANCIAL REPORT - Q{random.randint(1,4)} {random.randint(2020, 2024)}
===========================================
Revenue: ${random.randint(1000000, 10000000):,}
Expenses: ${random.randint(500000, 8000000):,}
Profit: ${random.randint(100000, 2000000):,}
Growth: {random.randint(5, 25)}%
"""
        elif doc_type == 'employee_list':
            return f"""
EMPLOYEE DIRECTORY
=================
Total Employees: {random.randint(50, 500)}
Department: {random.choice(['Engineering', 'Sales', 'Marketing', 'HR'])}
Last Updated: {datetime.now().strftime('%Y-%m-%d')}
"""
        elif doc_type == 'source_code':
            return f"""
# {random.choice(['API', 'Service', 'Module'])} Configuration
# INTERNAL USE ONLY
api_key = "{uuid.uuid4().hex[:32]}"
database_url = "postgresql://user:pass@{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}/db"
debug = False
"""
        else:
            return f"""
DOCUMENT TYPE: {doc_type}
Generated: {datetime.now().isoformat()}
Classification: INTERNAL
"""
    
    def generate_fake_database(self, schema_type: str, attacker_id: str) -> DatabaseDump:
        """
        Generate fake database dump with realistic data
        Embedded canary tokens in specific field values
        """
        # Generate table names based on schema
        if schema_type == 'user_accounts':
            tables = ['users', 'profiles', 'preferences']
            sample_data = {
                'users': [
                    {
                        'id': random.randint(1, 1000),
                        'username': f'user_{random.randint(1, 1000)}',
                        'email': f'user{random.randint(1, 1000)}@company.com',
                        'password_hash': f'$2a$${uuid.uuid4().hex[:32]}'
                    }
                ]
            }
        elif schema_type == 'transactions':
            tables = ['transactions', 'accounts', 'transfers']
            sample_data = {
                'transactions': [
                    {
                        'id': random.randint(1, 10000),
                        'amount': random.randint(100, 10000),
                        'timestamp': datetime.now().isoformat()
                    }
                ]
            }
        else:
            tables = ['data', 'records']
            sample_data = {
                'data': [{'id': random.randint(1, 100), 'value': f'{uuid.uuid4().hex[:16]}'}]
            }
        
        # Generate canary token
        canary_token = f"CANARY-{uuid.uuid4().hex[:16]}"
        
        database_dump = DatabaseDump(
            dump_id=str(uuid.uuid4()),
            schema_type=schema_type,
            tables=tables,
            sample_data=sample_data,
            canary_token=canary_token,
            created_at=datetime.now().isoformat()
        )
        
        # Add to cache
        if attacker_id not in self.database_cache:
            self.database_cache[attacker_id] = []
        self.database_cache[attacker_id].append(database_dump)
        
        self.system_metrics['database_dumps_generated'] += 1
        
        return database_dump
    
    def track_honeytoken_access(self, token_id: str, source_ip: str, 
                               user_agent: str, action_taken: str) -> HoneytokenEvent:
        """
        Detect when fake credential/doc used
        Records event and triggers immediate alert
        """
        event = HoneytokenEvent(
            event_id=str(uuid.uuid4()),
            token_id=token_id,
            timestamp=datetime.now().isoformat(),
            source_ip=source_ip,
            user_agent=user_agent,
            action_taken=action_taken,
            event_type='honeytoken_triggered'
        )
        
        self.honeytoken_events.append(event)
        self.system_metrics['honeytoken_triggered'] += 1
        
        logger.warning(f"Honeytoken triggered: {token_id} from {source_ip}")
        
        return event
    
    async def get_honeytoken_events(self, attacker_id: Optional[str] = None) -> List[HoneytokenEvent]:
        """Get honeytoken events, optionally filtered by attacker"""
        if attacker_id:
            # Filter events related to attacker's tokens
            attacker_tokens = set()
            if attacker_id in self.credential_cache:
                attacker_tokens.update(c.credential_id for c in self.credential_cache[attacker_id])
            if attacker_id in self.document_cache:
                attacker_tokens.update(d.document_id for d in self.document_cache[attacker_id])
            if attacker_id in self.database_cache:
                attacker_tokens.update(db.dump_id for db in self.database_cache[attacker_id])
            
            return [e for e in self.honeytoken_events if e.token_id in attacker_tokens]
        
        return self.honeytoken_events
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()


import hashlib
