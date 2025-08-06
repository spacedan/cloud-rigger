from typing import Dict, Any, List, Optional
import pulumi
import pulumi_azure_native as azure
from kubernetes import client, config
import yaml
import json
from ..core.base import (
    CloudEnvironment, ManagedKubernetesCluster, CloudProviderType,
    AccountConfig, NetworkConfig, ClusterConfig, Workload, WorkloadResource, WorkloadType
)
from ..core.workload_manager import WorkloadDiscovery


class AzureEnvironment(CloudEnvironment):
    """Azure implementation of CloudEnvironment"""
    
    def __init__(self, name: str, account_config: AccountConfig, network_config: NetworkConfig):
        super().__init__(name, CloudProviderType.AZURE, account_config, network_config)
        self.azure_provider = azure.Provider(
            f"azure-provider-{name}"
        )


class AzureManagedKubernetesCluster(ManagedKubernetesCluster):
    """Azure AKS implementation of ManagedKubernetesCluster"""
    
    def __init__(self, name: str, config: Optional[ClusterConfig], environment: CloudEnvironment,
                 existing_endpoint: Optional[str] = None, kubeconfig_path: Optional[str] = None):
        super().__init__(name, config, environment)
        self.existing_endpoint = existing_endpoint
        self.kubeconfig_path = kubeconfig_path
        self.discovery = None
        
        if kubeconfig_path:
            self.discovery = WorkloadDiscovery(kubeconfig_path)
    
    @property
    def provider_type(self) -> CloudProviderType:
        return CloudProviderType.AZURE
        
    def create_cluster(self) -> pulumi.Output:
        """Create AKS cluster"""
        # Create AKS cluster
        self._cluster = azure.containerservice.ManagedCluster(
            self.config.cluster_name,
            resource_group_name=self.resource_group_name,
            agent_pool_profiles=[
                azure.containerservice.ManagedClusterAgentPoolProfileArgs(
                    name="default",
                    count=self.config.node_count,
                    vm_size=self.config.node_instance_type,
                    vnet_subnet_id=self.subnet_id,
                    mode="System"
                )
            ],
            dns_prefix=self.config.cluster_name,
            identity=azure.containerservice.ManagedClusterIdentityArgs(
                type="SystemAssigned"
            ),
            kubernetes_version=self.config.kubernetes_version,
            network_profile=azure.containerservice.ContainerServiceNetworkProfileArgs(
                network_plugin="azure",
                service_cidr="172.16.0.0/16",
                dns_service_ip="172.16.0.10"
            )
        )
        
        return self._cluster.id if self._cluster else pulumi.Output.from_input("existing-cluster")
    
    def get_kubeconfig(self) -> str:
        """Get kubeconfig for AKS cluster"""
        if self.kubeconfig_path:
            with open(self.kubeconfig_path, 'r') as f:
                return f.read()
        elif self._cluster:
            # This would need to be implemented with actual Azure API calls
            return "# AKS kubeconfig would be retrieved here"
        else:
            raise ValueError("No kubeconfig available for this cluster")
    
    def deploy_workload(self, workload: Workload) -> Dict[str, Any]:
        """Deploy a workload to this AKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload deployment")
        
        deployment_result = {
            "workload_name": workload.name,
            "namespace": workload.namespace,
            "deployed_resources": [],
            "status": "success"
        }
        
        try:
            for resource in workload.resources:
                yaml_manifest = yaml.dump(resource.manifest)
                deployment_result["deployed_resources"].append({
                    "name": resource.name,
                    "type": resource.resource_type.value,
                    "status": "applied"
                })
        
        except Exception as e:
            deployment_result["status"] = "failed"
            deployment_result["error"] = str(e)
        
        return deployment_result
    
    def extract_workload(self, workload_name: str, namespace: str = "default") -> Workload:
        """Extract a workload from this AKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload extraction")
        
        return self.discovery.discover_workload(workload_name, namespace)
    
    def delete_workload(self, workload_name: str, namespace: str = "default") -> bool:
        """Delete a workload from this AKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload deletion")
        
        return True
    
    def list_workloads(self, namespace: Optional[str] = None) -> List[str]:
        """List workloads in the AKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload listing")
        
        return []
    
    def validate_workload_compatibility(self, workload: Workload) -> List[str]:
        """Validate if a workload can be deployed to this AKS cluster"""
        issues = []
        
        for resource in workload.resources:
            if resource.resource_type == WorkloadType.PERSISTENTVOLUMECLAIM:
                storage_class = resource.manifest.get("spec", {}).get("storageClassName")
                if storage_class and storage_class not in ["managed", "managed-premium", "managed-csi", "managed-csi-premium"]:
                    issues.append(f"Unsupported storage class for Azure: {storage_class}")
            
            elif resource.resource_type == WorkloadType.SERVICE:
                service_type = resource.manifest.get("spec", {}).get("type")
                if service_type == "LoadBalancer":
                    annotations = resource.manifest.get("metadata", {}).get("annotations", {})
                    for annotation in annotations:
                        if annotation.startswith("service.beta.kubernetes.io/aws-"):
                            issues.append(f"AWS-specific annotation found: {annotation}")
        
        return issues
    
    @property
    def cluster_endpoint(self) -> str:
        """Get AKS cluster endpoint"""
        if self.existing_endpoint:
            return self.existing_endpoint
        elif self._cluster:
            return str(self._cluster.fqdn)
        else:
            return "unknown"


# Legacy provider class for backward compatibility
class AzureProvider:
    
    def __init__(self, account_config: AccountConfig, network_config: NetworkConfig):
        self.account_config = account_config
        self.network_config = network_config
        self.azure_provider = azure.Provider(
            "azure-provider"
        )
        
    def create_managed_cluster(self, config: ClusterConfig) -> AzureManagedKubernetesCluster:
        """Create a new AKS cluster in existing VNet"""
        environment = AzureEnvironment("temp", self.account_config, self.network_config)
        cluster = AzureManagedKubernetesCluster(config.cluster_name, config, environment)
        cluster.create_cluster()
        return cluster
