from typing import Dict, Any, List, Optional
import pulumi
import pulumi_aws as aws
from kubernetes import client, config
import yaml
import json
from ..core.base import (
    CloudEnvironment, ManagedKubernetesCluster, CloudProviderType,
    AccountConfig, NetworkConfig, ClusterConfig, Workload, WorkloadResource, WorkloadType
)
from ..core.workload_manager import WorkloadDiscovery


class AWSEnvironment(CloudEnvironment):
    """AWS implementation of CloudEnvironment"""
    
    def __init__(self, name: str, account_config: AccountConfig, network_config: NetworkConfig):
        super().__init__(name, CloudProviderType.AWS, account_config, network_config)
        self.aws_provider = aws.Provider(
            f"aws-provider-{name}",
            region=account_config.region
        )


class AWSManagedKubernetesCluster(ManagedKubernetesCluster):
    """AWS EKS implementation of ManagedKubernetesCluster"""
    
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
        return CloudProviderType.AWS
        
    def create_cluster(self) -> pulumi.Output:
        """Create EKS cluster"""
        # Create EKS service role
        eks_role = aws.iam.Role(
            f"{self.config.cluster_name}-eks-role",
            assume_role_policy="""{
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Action": "sts:AssumeRole",
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "eks.amazonaws.com"
                        }
                    }
                ]
            }"""
        )
        
        # Attach required policies
        aws.iam.RolePolicyAttachment(
            f"{self.config.cluster_name}-eks-cluster-policy",
            role=eks_role.name,
            policy_arn="arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
        )
        
        # Create EKS cluster
        self._cluster = aws.eks.Cluster(
            self.config.cluster_name,
            role_arn=eks_role.arn,
            vpc_config=aws.eks.ClusterVpcConfigArgs(
                subnet_ids=self.subnet_ids
            ),
            version=self.config.kubernetes_version
        )
        
        # Create node group role
        node_role = aws.iam.Role(
            f"{self.config.cluster_name}-node-role",
            assume_role_policy="""{
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Action": "sts:AssumeRole",
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "ec2.amazonaws.com"
                        }
                    }
                ]
            }"""
        )
        
        # Attach node group policies
        for policy in [
            "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy",
            "arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy",
            "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
        ]:
            aws.iam.RolePolicyAttachment(
                f"{self.config.cluster_name}-{policy.split('/')[-1]}",
                role=node_role.name,
                policy_arn=policy
            )
        
        # Create node group
        self._node_group = aws.eks.NodeGroup(
            f"{self.config.cluster_name}-nodes",
            cluster_name=self._cluster.name,
            node_role_arn=node_role.arn,
            subnet_ids=self.subnet_ids,
            instance_types=[self.config.node_instance_type],
            scaling_config=aws.eks.NodeGroupScalingConfigArgs(
                desired_size=self.config.node_count,
                max_size=self.config.node_count + 2,
                min_size=1
            )
        )
        
        return self._cluster.arn if self._cluster else pulumi.Output.from_input("existing-cluster")
    
    def get_kubeconfig(self) -> str:
        """Get kubeconfig for EKS cluster"""
        if self.kubeconfig_path:
            with open(self.kubeconfig_path, 'r') as f:
                return f.read()
        elif self._cluster:
            # Generate kubeconfig for newly created cluster
            return f"""
apiVersion: v1
clusters:
- cluster:
    certificate-authority-data: {self._cluster.certificate_authority.data}
    server: {self._cluster.endpoint}
  name: {self.name}
contexts:
- context:
    cluster: {self.name}
    user: {self.name}
  name: {self.name}
current-context: {self.name}
kind: Config
users:
- name: {self.name}
  user:
    exec:
      apiVersion: client.authentication.k8s.io/v1beta1
      command: aws
      args:
        - eks
        - get-token
        - --cluster-name
        - {self.name}
"""
        else:
            raise ValueError("No kubeconfig available for this cluster")
    
    def deploy_workload(self, workload: Workload) -> Dict[str, Any]:
        """Deploy a workload to this EKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload deployment")
        
        deployment_result = {
            "workload_name": workload.name,
            "namespace": workload.namespace,
            "deployed_resources": [],
            "status": "success"
        }
        
        try:
            # Apply each resource in the workload
            for resource in workload.resources:
                # Convert manifest to YAML and apply
                yaml_manifest = yaml.dump(resource.manifest)
                
                # Here you would use kubectl apply or kubernetes client
                # For now, we'll simulate the deployment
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
        """Extract a workload from this EKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload extraction")
        
        return self.discovery.discover_workload(workload_name, namespace)
    
    def delete_workload(self, workload_name: str, namespace: str = "default") -> bool:
        """Delete a workload from this EKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload deletion")
        
        # This would use kubectl delete or kubernetes client
        # For now, we'll simulate the deletion
        return True
    
    def list_workloads(self, namespace: Optional[str] = None) -> List[str]:
        """List workloads in the EKS cluster"""
        if not self.discovery:
            raise ValueError("No kubeconfig available for workload listing")
        
        # This would query the cluster for deployments, services, etc.
        # For now, return a placeholder
        return []
    
    def validate_workload_compatibility(self, workload: Workload) -> List[str]:
        """Validate if a workload can be deployed to this EKS cluster"""
        issues = []
        
        # Check for AWS-specific resource requirements
        for resource in workload.resources:
            if resource.resource_type == WorkloadType.PERSISTENTVOLUMECLAIM:
                storage_class = resource.manifest.get("spec", {}).get("storageClassName")
                if storage_class and storage_class not in ["gp2", "gp3", "io1", "io2", "st1", "sc1"]:
                    issues.append(f"Unsupported storage class for AWS: {storage_class}")
            
            elif resource.resource_type == WorkloadType.SERVICE:
                service_type = resource.manifest.get("spec", {}).get("type")
                if service_type == "LoadBalancer":
                    annotations = resource.manifest.get("metadata", {}).get("annotations", {})
                    # Check for Azure-specific load balancer annotations
                    for annotation in annotations:
                        if annotation.startswith("service.beta.kubernetes.io/azure-"):
                            issues.append(f"Azure-specific annotation found: {annotation}")
        
        return issues
    
    @property
    def cluster_endpoint(self) -> str:
        """Get EKS cluster endpoint"""
        if self.existing_endpoint:
            return self.existing_endpoint
        elif self._cluster:
            return str(self._cluster.endpoint)
        else:
            return "unknown"


# Legacy provider class for backward compatibility
class AWSProvider:
    
    def __init__(self, account_config: AccountConfig, network_config: NetworkConfig):
        self.account_config = account_config
        self.network_config = network_config
        self.aws_provider = aws.Provider(
            "aws-provider",
            region=account_config.region
        )
    
    def create_managed_cluster(self, config: ClusterConfig) -> AWSManagedKubernetesCluster:
        """Create a new EKS cluster in existing VPC"""
        environment = AWSEnvironment("temp", self.account_config, self.network_config)
        cluster = AWSManagedKubernetesCluster(config.cluster_name, config, environment)
        cluster.create_cluster()
        return cluster
