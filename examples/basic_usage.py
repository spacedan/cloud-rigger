#!/usr/bin/env python3
"""
Basic usage example for Cloud Rigger

This example demonstrates how to:
1. Configure AWS and Azure providers
2. Create network infrastructure
3. Deploy Kubernetes clusters
4. Get kubeconfig for clusters
"""

import pulumi
from cloud_rigger.core.base import AccountConfig, NetworkConfig, KubernetesConfig
from cloud_rigger.core.cluster_manager import ClusterManager


def main():
    """Main example function"""
    
    # Initialize the cluster manager
    manager = ClusterManager()
    
    # Configure AWS provider
    aws_account = AccountConfig(
        account_id="123456789012",  # Replace with your AWS account ID
        region="us-west-2"
    )
    
    aws_network = NetworkConfig(
        vpc_cidr="10.0.0.0/16",
        subnet_cidrs=["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
    )
    
    print("Adding AWS provider...")
    aws_provider = manager.add_provider("aws-dev", "aws", aws_account, aws_network)
    
    # Configure Azure provider
    azure_account = AccountConfig(
        account_id="subscription-id-here",  # Replace with your Azure subscription ID
        region="East US"
    )
    
    azure_network = NetworkConfig(
        vpc_cidr="10.1.0.0/16",
        subnet_cidrs=["10.1.1.0/24", "10.1.2.0/24"]
    )
    
    print("Adding Azure provider...")
    azure_provider = manager.add_provider("azure-dev", "azure", azure_account, azure_network)
    
    # Create network infrastructure (this would be run in a Pulumi program)
    print("Creating AWS infrastructure...")
    aws_infra = manager.create_infrastructure("aws-dev")
    
    print("Creating Azure infrastructure...")
    azure_infra = manager.create_infrastructure("azure-dev")
    
    # Define Kubernetes cluster configuration
    k8s_config = KubernetesConfig(
        cluster_name="dev-cluster",
        node_count=3,
        node_instance_type="t3.medium",  # AWS instance type
        kubernetes_version="1.28"
    )
    
    # Create AWS EKS cluster
    print("Creating AWS EKS cluster...")
    aws_cluster = manager.create_cluster("aws-dev", "dev-cluster", k8s_config)
    
    # Define Azure-specific cluster config
    azure_k8s_config = KubernetesConfig(
        cluster_name="dev-cluster",
        node_count=3,
        node_instance_type="Standard_DS2_v2",  # Azure VM size
        kubernetes_version="1.28"
    )
    
    # Create Azure AKS cluster
    print("Creating Azure AKS cluster...")
    azure_cluster = manager.create_cluster("azure-dev", "dev-cluster", azure_k8s_config)
    
    # Get kubeconfigs (these would return Pulumi outputs)
    print("Getting kubeconfigs...")
    aws_kubeconfig = manager.get_kubeconfig("aws-dev", "dev-cluster")
    azure_kubeconfig = manager.get_kubeconfig("azure-dev", "dev-cluster")
    
    # List all clusters
    clusters = manager.list_clusters()
    print(f"Total clusters managed: {len(clusters)}")
    
    # Demonstrate migration planning (future feature)
    migration_plan = manager.migrate_workload(
        "aws-dev", "dev-cluster",
        "azure-dev", "dev-cluster"
    )
    print(f"Migration plan: {migration_plan}")


def pulumi_program():
    """
    Example Pulumi program structure
    
    To use this, create a new Pulumi project:
    $ pulumi new python
    $ pip install -e .
    
    Then replace the __main__.py content with this function
    """
    
    # This would be the actual Pulumi program
    manager = ClusterManager()
    
    # Add providers
    aws_account = AccountConfig(account_id="123456789012", region="us-west-2")
    aws_network = NetworkConfig(vpc_cidr="10.0.0.0/16", subnet_cidrs=["10.0.1.0/24", "10.0.2.0/24"])
    aws_provider = manager.add_provider("aws-prod", "aws", aws_account, aws_network)
    
    # Create infrastructure
    aws_infra = manager.create_infrastructure("aws-prod")
    
    # Create cluster
    k8s_config = KubernetesConfig(
        cluster_name="prod-cluster",
        node_count=5,
        node_instance_type="t3.large"
    )
    cluster = manager.create_cluster("aws-prod", "prod-cluster", k8s_config)
    
    # Export kubeconfig
    pulumi.export("kubeconfig", cluster.get_kubeconfig())
    pulumi.export("cluster_endpoint", cluster.cluster_endpoint)


if __name__ == "__main__":
    main()