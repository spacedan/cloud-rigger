from typing import Dict, Any, Optional, Union
from .base import CloudProvider, KubernetesCluster, AccountConfig, NetworkConfig, KubernetesConfig
from ..providers.aws import AWSProvider
from ..providers.azure import AzureProvider


class ClusterManager:
    """High-level interface for managing Kubernetes clusters across cloud providers"""
    
    def __init__(self):
        self.providers: Dict[str, CloudProvider] = {}
        self.clusters: Dict[str, KubernetesCluster] = {}
    
    def add_provider(self, provider_name: str, provider_type: str, 
                    account_config: AccountConfig, network_config: NetworkConfig) -> CloudProvider:
        """Add a cloud provider configuration"""
        if provider_type.lower() == "aws":
            provider = AWSProvider(account_config, network_config)
        elif provider_type.lower() == "azure":
            provider = AzureProvider(account_config, network_config)
        else:
            raise ValueError(f"Unsupported provider type: {provider_type}")
        
        if not provider.validate_config():
            raise ValueError(f"Invalid configuration for {provider_type} provider")
        
        self.providers[provider_name] = provider
        return provider
    
    def create_infrastructure(self, provider_name: str) -> Dict[str, Any]:
        """Create network infrastructure for a provider"""
        if provider_name not in self.providers:
            raise ValueError(f"Provider {provider_name} not found")
        
        provider = self.providers[provider_name]
        return provider.create_network_infrastructure()
    
    def create_cluster(self, provider_name: str, cluster_name: str,
                      k8s_config: KubernetesConfig) -> KubernetesCluster:
        """Create a Kubernetes cluster on the specified provider"""
        if provider_name not in self.providers:
            raise ValueError(f"Provider {provider_name} not found")
        
        provider = self.providers[provider_name]
        cluster = provider.create_kubernetes_cluster(k8s_config)
        
        cluster_key = f"{provider_name}-{cluster_name}"
        self.clusters[cluster_key] = cluster
        
        return cluster
    
    def get_cluster(self, provider_name: str, cluster_name: str) -> Optional[KubernetesCluster]:
        """Get a Kubernetes cluster by provider and name"""
        cluster_key = f"{provider_name}-{cluster_name}"
        return self.clusters.get(cluster_key)
    
    def list_clusters(self) -> Dict[str, KubernetesCluster]:
        """List all managed clusters"""
        return self.clusters.copy()
    
    def get_kubeconfig(self, provider_name: str, cluster_name: str) -> str:
        """Get kubeconfig for a specific cluster"""
        cluster = self.get_cluster(provider_name, cluster_name)
        if not cluster:
            raise ValueError(f"Cluster {cluster_name} not found on provider {provider_name}")
        
        return cluster.get_kubeconfig()
    
    def migrate_workload(self, source_provider: str, source_cluster: str,
                        target_provider: str, target_cluster: str) -> Dict[str, Any]:
        """Migrate workloads between clusters (placeholder for future implementation)"""
        source = self.get_cluster(source_provider, source_cluster)
        target = self.get_cluster(target_provider, target_cluster)
        
        if not source or not target:
            raise ValueError("Both source and target clusters must exist")
        
        # This is a placeholder for the migration logic
        # In a full implementation, this would:
        # 1. Export resources from source cluster
        # 2. Transform resources for target provider
        # 3. Apply resources to target cluster
        # 4. Verify migration success
        
        return {
            "status": "planned",
            "source": f"{source_provider}/{source_cluster}",
            "target": f"{target_provider}/{target_cluster}",
            "message": "Migration functionality will be implemented in future versions"
        }