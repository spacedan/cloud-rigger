"""
Cloud Rigger - Multi-cloud workload migration with Pulumi
"""

__version__ = "0.1.0"
__author__ = "Cloud Rigger Team"

from .core.base import (
    CloudEnvironment, ManagedKubernetesCluster, Workload, WorkloadResource,
    NetworkConfig, AccountConfig, ClusterConfig, CloudProviderType, WorkloadType
)
from .core.migration_manager import MigrationManager
from .core.workload_manager import WorkloadMigrator, WorkloadDiscovery, WorkloadTransformer
from .providers.aws import AWSEnvironment, AWSManagedKubernetesCluster
from .providers.azure import AzureEnvironment, AzureManagedKubernetesCluster

__all__ = [
    # Core abstractions
    "CloudEnvironment",
    "ManagedKubernetesCluster",
    "Workload",
    "WorkloadResource",
    "NetworkConfig",
    "AccountConfig", 
    "ClusterConfig",
    "CloudProviderType",
    "WorkloadType",
    
    # Management classes
    "MigrationManager",
    "WorkloadMigrator",
    "WorkloadDiscovery",
    "WorkloadTransformer",
    
    # Provider implementations
    "AWSEnvironment",
    "AWSManagedKubernetesCluster",
    "AzureEnvironment", 
    "AzureManagedKubernetesCluster",
]