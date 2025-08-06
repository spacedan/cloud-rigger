from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from pydantic import BaseModel
from enum import Enum
import pulumi


class CloudProviderType(str, Enum):
    """Supported cloud provider types"""
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"  # Future
    OCI = "oci"  # Future


class WorkloadType(str, Enum):
    """Types of workloads that can be migrated"""
    DEPLOYMENT = "deployment"
    STATEFULSET = "statefulset"
    DAEMONSET = "daemonset"
    JOB = "job"
    CRONJOB = "cronjob"
    SERVICE = "service"
    CONFIGMAP = "configmap"
    SECRET = "secret"
    INGRESS = "ingress"
    PERSISTENTVOLUMECLAIM = "persistentvolumeclaim"


class AccountConfig(BaseModel):
    """Configuration for cloud provider account/subscription"""
    account_id: str
    region: str
    credentials: Optional[Dict[str, Any]] = None


class NetworkConfig(BaseModel):
    """Network configuration for existing cloud resources"""
    vpc_id: str  # Existing VPC/VNet ID
    subnet_ids: List[str]  # Existing subnet IDs
    security_group_ids: Optional[List[str]] = None  # Existing security groups
    availability_zones: Optional[List[str]] = None


class ClusterConfig(BaseModel):
    """Configuration for Kubernetes cluster"""
    cluster_name: str
    node_count: int = 3
    node_instance_type: str
    kubernetes_version: Optional[str] = None
    enable_autoscaling: bool = True
    min_nodes: int = 1
    max_nodes: int = 10


class WorkloadResource(BaseModel):
    """Represents a Kubernetes resource that is part of a workload"""
    name: str
    namespace: str
    resource_type: WorkloadType
    manifest: Dict[str, Any]
    dependencies: List[str] = []
    provider_specific_annotations: Dict[str, Any] = {}


class Workload(BaseModel):
    """Represents a collection of Kubernetes resources that form a workload"""
    name: str
    namespace: str
    resources: List[WorkloadResource]
    labels: Dict[str, str] = {}
    annotations: Dict[str, str] = {}
    source_cluster: Optional[str] = None
    
    def get_resources_by_type(self, resource_type: WorkloadType) -> List[WorkloadResource]:
        """Get all resources of a specific type"""
        return [r for r in self.resources if r.resource_type == resource_type]
    
    def get_dependencies(self) -> List[str]:
        """Get all dependencies for this workload"""
        deps = []
        for resource in self.resources:
            deps.extend(resource.dependencies)
        return list(set(deps))


class CloudEnvironment:
    """Represents an existing cloud environment (account + network combination)"""
    
    def __init__(self, name: str, provider_type: CloudProviderType, 
                 account_config: AccountConfig, network_config: NetworkConfig):
        self.name = name
        self.provider_type = provider_type
        self.account_config = account_config
        self.network_config = network_config
        self._clusters: Dict[str, 'ManagedKubernetesCluster'] = {}
    
    def validate_environment(self) -> List[str]:
        """Validate that the environment (account + network) exists and is accessible"""
        issues = []
        
        if not self.account_config.account_id:
            issues.append("Account ID is required")
        
        if not self.account_config.region:
            issues.append("Region is required")
        
        if not self.network_config.vpc_id:
            issues.append("VPC/VNet ID is required")
        
        if not self.network_config.subnet_ids:
            issues.append("At least one subnet ID is required")
        
        return issues
    
    def add_cluster(self, cluster: 'ManagedKubernetesCluster') -> None:
        """Add a cluster to this environment"""
        self._clusters[cluster.name] = cluster
    
    def get_cluster(self, name: str) -> Optional['ManagedKubernetesCluster']:
        """Get a cluster by name"""
        return self._clusters.get(name)
    
    def list_clusters(self) -> Dict[str, 'ManagedKubernetesCluster']:
        """List all clusters in this environment"""
        return self._clusters.copy()
    
    def can_create_cluster(self) -> bool:
        """Check if this environment can support creating new clusters"""
        return len(self.validate_environment()) == 0


class ManagedKubernetesCluster(ABC):
    """Abstract base class for managed Kubernetes cluster implementations"""
    
    def __init__(self, name: str, config: ClusterConfig, environment: CloudEnvironment):
        self.name = name
        self.config = config
        self.environment = environment
        self._cluster = None
        self._node_group = None
    
    @abstractmethod
    def create_cluster(self) -> pulumi.Output:
        """Create the Kubernetes cluster"""
        pass
    
    @abstractmethod
    def get_kubeconfig(self) -> pulumi.Output:
        """Get the kubeconfig for the cluster"""
        pass
    
    @abstractmethod
    def deploy_workload(self, workload: Workload) -> Dict[str, Any]:
        """Deploy a workload to this cluster"""
        pass
    
    @abstractmethod
    def extract_workload(self, workload_name: str, namespace: str = "default") -> Workload:
        """Extract a workload from this cluster"""
        pass
    
    @abstractmethod
    def delete_workload(self, workload_name: str, namespace: str = "default") -> bool:
        """Delete a workload from this cluster"""
        pass
    
    @abstractmethod
    def list_workloads(self, namespace: Optional[str] = None) -> List[str]:
        """List workloads in the cluster"""
        pass
    
    @abstractmethod
    def validate_workload_compatibility(self, workload: Workload) -> List[str]:
        """Validate if a workload can be deployed to this cluster, return list of issues"""
        pass
    
    @property
    @abstractmethod
    def cluster_endpoint(self) -> pulumi.Output:
        """Get the cluster endpoint URL"""
        pass
    
    @property
    @abstractmethod
    def provider_type(self) -> CloudProviderType:
        """Get the cloud provider type for this cluster"""
        pass