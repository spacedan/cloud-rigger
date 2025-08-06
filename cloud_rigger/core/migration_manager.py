from typing import Dict, List, Optional, Any
from .base import (
    CloudEnvironment, ManagedKubernetesCluster, CloudProviderType, 
    AccountConfig, NetworkConfig, ClusterConfig, Workload
)
from .workload_manager import WorkloadMigrator, WorkloadDiscovery
from ..providers.aws import AWSEnvironment, AWSManagedKubernetesCluster
from ..providers.azure import AzureEnvironment, AzureManagedKubernetesCluster


class MigrationManager:
    """Central manager for workload migration across cloud environments"""
    
    def __init__(self):
        self.environments: Dict[str, CloudEnvironment] = {}
        self.migrator = WorkloadMigrator()
    
    def add_environment(self, name: str, provider_type: CloudProviderType,
                       account_config: AccountConfig, network_config: NetworkConfig) -> CloudEnvironment:
        """Add a cloud environment (existing account + network)"""
        
        environment = CloudEnvironment(name, provider_type, account_config, network_config)
        
        # Validate the environment
        issues = environment.validate_environment()
        if issues:
            raise ValueError(f"Invalid environment configuration: {issues}")
        
        self.environments[name] = environment
        return environment
    
    def add_cluster(self, environment_name: str, cluster_name: str, 
                   cluster_config: Optional[ClusterConfig] = None,
                   existing_cluster_endpoint: Optional[str] = None,
                   kubeconfig_path: Optional[str] = None) -> ManagedKubernetesCluster:
        """Add a managed Kubernetes cluster to an environment"""
        
        if environment_name not in self.environments:
            raise ValueError(f"Environment '{environment_name}' not found")
        
        environment = self.environments[environment_name]
        
        # Create cluster instance based on provider type
        if environment.provider_type == CloudProviderType.AWS:
            cluster = AWSManagedKubernetesCluster(
                name=cluster_name,
                config=cluster_config,
                environment=environment,
                existing_endpoint=existing_cluster_endpoint,
                kubeconfig_path=kubeconfig_path
            )
        elif environment.provider_type == CloudProviderType.AZURE:
            cluster = AzureManagedKubernetesCluster(
                name=cluster_name,
                config=cluster_config,
                environment=environment,
                existing_endpoint=existing_cluster_endpoint,
                kubeconfig_path=kubeconfig_path
            )
        else:
            raise ValueError(f"Unsupported provider type: {environment.provider_type}")
        
        environment.add_cluster(cluster)
        return cluster
    
    def get_cluster(self, environment_name: str, cluster_name: str) -> Optional[ManagedKubernetesCluster]:
        """Get a cluster by environment and name"""
        if environment_name not in self.environments:
            return None
        
        return self.environments[environment_name].get_cluster(cluster_name)
    
    def list_environments(self) -> Dict[str, CloudEnvironment]:
        """List all registered environments"""
        return self.environments.copy()
    
    def list_all_clusters(self) -> Dict[str, Dict[str, ManagedKubernetesCluster]]:
        """List all clusters across all environments"""
        all_clusters = {}
        for env_name, environment in self.environments.items():
            all_clusters[env_name] = environment.list_clusters()
        return all_clusters
    
    def discover_workload(self, environment_name: str, cluster_name: str,
                         workload_name: str, namespace: str = "default",
                         label_selector: Optional[str] = None) -> Workload:
        """Discover a workload in a specific cluster"""
        
        cluster = self.get_cluster(environment_name, cluster_name)
        if not cluster:
            raise ValueError(f"Cluster '{cluster_name}' not found in environment '{environment_name}'")
        
        return cluster.extract_workload(workload_name, namespace)
    
    def migrate_workload(self, workload_name: str, namespace: str,
                        source_environment: str, source_cluster: str,
                        target_environment: str, target_cluster: str,
                        dry_run: bool = False) -> Dict[str, Any]:
        """Migrate a workload between clusters"""
        
        source = self.get_cluster(source_environment, source_cluster)
        target = self.get_cluster(target_environment, target_cluster)
        
        if not source:
            raise ValueError(f"Source cluster '{source_cluster}' not found in environment '{source_environment}'")
        
        if not target:
            raise ValueError(f"Target cluster '{target_cluster}' not found in environment '{target_environment}'")
        
        return self.migrator.migrate_workload(
            workload_name=workload_name,
            namespace=namespace,
            source_cluster=source,
            target_cluster=target,
            dry_run=dry_run
        )
    
    def batch_migrate_workloads(self, workloads: List[Dict[str, str]],
                               source_environment: str, source_cluster: str,
                               target_environment: str, target_cluster: str,
                               dry_run: bool = False) -> List[Dict[str, Any]]:
        """Migrate multiple workloads in batch"""
        
        results = []
        
        for workload_info in workloads:
            try:
                result = self.migrate_workload(
                    workload_name=workload_info["name"],
                    namespace=workload_info.get("namespace", "default"),
                    source_environment=source_environment,
                    source_cluster=source_cluster,
                    target_environment=target_environment,
                    target_cluster=target_cluster,
                    dry_run=dry_run
                )
                results.append(result)
            except Exception as e:
                results.append({
                    "workload_name": workload_info["name"],
                    "namespace": workload_info.get("namespace", "default"),
                    "status": "failed",
                    "error": str(e)
                })
        
        return results
    
    def validate_migration_path(self, source_environment: str, source_cluster: str,
                               target_environment: str, target_cluster: str) -> Dict[str, Any]:
        """Validate that a migration path is possible"""
        
        validation_result = {
            "valid": False,
            "issues": [],
            "source_info": {},
            "target_info": {}
        }
        
        # Check source cluster
        source = self.get_cluster(source_environment, source_cluster)
        if not source:
            validation_result["issues"].append(f"Source cluster '{source_cluster}' not found")
            return validation_result
        
        validation_result["source_info"] = {
            "environment": source_environment,
            "cluster": source_cluster,
            "provider": source.provider_type.value
        }
        
        # Check target cluster
        target = self.get_cluster(target_environment, target_cluster)
        if not target:
            validation_result["issues"].append(f"Target cluster '{target_cluster}' not found")
            return validation_result
        
        validation_result["target_info"] = {
            "environment": target_environment,
            "cluster": target_cluster,
            "provider": target.provider_type.value
        }
        
        # Check if transformation is supported
        transformation_key = (source.provider_type, target.provider_type)
        supported_transformations = [
            (CloudProviderType.AWS, CloudProviderType.AWS),
            (CloudProviderType.AWS, CloudProviderType.AZURE),
            (CloudProviderType.AZURE, CloudProviderType.AWS),
            (CloudProviderType.AZURE, CloudProviderType.AZURE)
        ]
        
        if transformation_key not in supported_transformations:
            validation_result["issues"].append(
                f"Migration from {source.provider_type.value} to {target.provider_type.value} not supported"
            )
            return validation_result
        
        validation_result["valid"] = True
        validation_result["cross_provider"] = source.provider_type != target.provider_type
        
        return validation_result
    
    def get_migration_summary(self) -> Dict[str, Any]:
        """Get a summary of all environments and clusters"""
        
        summary = {
            "environments": {},
            "total_clusters": 0,
            "provider_distribution": {}
        }
        
        for env_name, environment in self.environments.items():
            clusters = environment.list_clusters()
            summary["environments"][env_name] = {
                "provider": environment.provider_type.value,
                "region": environment.account_config.region,
                "clusters": list(clusters.keys()),
                "cluster_count": len(clusters)
            }
            
            summary["total_clusters"] += len(clusters)
            
            provider = environment.provider_type.value
            if provider not in summary["provider_distribution"]:
                summary["provider_distribution"][provider] = 0
            summary["provider_distribution"][provider] += len(clusters)
        
        return summary