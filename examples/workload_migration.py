#!/usr/bin/env python3
"""
Workload Migration Example for Cloud Rigger

This example demonstrates the core functionality of Cloud Rigger:
migrating workloads between Kubernetes clusters across different cloud providers.
"""

from cloud_rigger import (
    MigrationManager, AccountConfig, NetworkConfig, ClusterConfig,
    CloudProviderType
)


def main():
    """Main workload migration example"""
    
    # Initialize the migration manager
    manager = MigrationManager()
    
    print("🚀 Cloud Rigger - Workload Migration Example")
    print("=" * 50)
    
    # Step 1: Configure cloud environments (existing account + network combinations)
    print("\n📋 Step 1: Configuring Cloud Environments")
    
    # AWS Environment (using existing VPC and subnets)
    aws_account = AccountConfig(
        account_id="123456789012",  # Your AWS account ID
        region="us-west-2"
    )
    
    aws_network = NetworkConfig(
        vpc_id="vpc-0abc123def456789",  # Your existing VPC ID
        subnet_ids=[
            "subnet-0abc123def456789",   # Your existing subnet IDs
            "subnet-0def456abc123789"
        ]
    )
    
    aws_env = manager.add_environment("aws-prod", CloudProviderType.AWS, aws_account, aws_network)
    print(f"✅ Added AWS environment: {aws_env.name}")
    
    # Azure Environment (using existing VNet and subnets)
    azure_account = AccountConfig(
        account_id="subscription-uuid-here",  # Your Azure subscription ID
        region="East US"
    )
    
    azure_network = NetworkConfig(
        vpc_id="/subscriptions/sub-id/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/vnet",
        subnet_ids=[
            "/subscriptions/sub-id/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/vnet/subnets/subnet1"
        ]
    )
    
    azure_env = manager.add_environment("azure-prod", CloudProviderType.AZURE, azure_account, azure_network)
    print(f"✅ Added Azure environment: {azure_env.name}")
    
    # Step 2: Add existing Kubernetes clusters to environments
    print("\n🎯 Step 2: Adding Existing Kubernetes Clusters")
    
    # Add existing AWS EKS cluster
    aws_cluster = manager.add_cluster(
        environment_name="aws-prod",
        cluster_name="production-eks",
        existing_cluster_endpoint="https://ABC123.yl4.us-west-2.eks.amazonaws.com",
        kubeconfig_path="/path/to/aws-kubeconfig.yaml"
    )
    print(f"✅ Added EKS cluster: {aws_cluster.name}")
    
    # Add existing Azure AKS cluster
    azure_cluster = manager.add_cluster(
        environment_name="azure-prod", 
        cluster_name="production-aks",
        existing_cluster_endpoint="https://prod-aks-dns-12345.hcp.eastus.azmk8s.io:443",
        kubeconfig_path="/path/to/azure-kubeconfig.yaml"
    )
    print(f"✅ Added AKS cluster: {azure_cluster.name}")
    
    # Step 3: Validate migration path
    print("\n🔍 Step 3: Validating Migration Path")
    
    validation = manager.validate_migration_path(
        source_environment="aws-prod",
        source_cluster="production-eks",
        target_environment="azure-prod", 
        target_cluster="production-aks"
    )
    
    if validation["valid"]:
        print("✅ Migration path is valid!")
        print(f"   Cross-provider migration: {validation['cross_provider']}")
        print(f"   Source: {validation['source_info']['provider']} cluster")
        print(f"   Target: {validation['target_info']['provider']} cluster")
    else:
        print(f"❌ Migration path issues: {validation['issues']}")
        return
    
    # Step 4: Discover workloads in source cluster
    print("\n🔍 Step 4: Discovering Workloads")
    
    # Example: Discover a workload named 'web-app' in the 'production' namespace
    try:
        workload = manager.discover_workload(
            environment_name="aws-prod",
            cluster_name="production-eks",
            workload_name="web-app",
            namespace="production"
        )
        print(f"✅ Discovered workload: {workload.name}")
        print(f"   Resources: {len(workload.resources)} items")
        print(f"   Types: {[r.resource_type.value for r in workload.resources]}")
    except Exception as e:
        print(f"⚠️  Could not discover workload: {e}")
        print("   (This is expected if kubeconfig files don't exist)")
        
        # Create a mock workload for demonstration
        from cloud_rigger import Workload, WorkloadResource, WorkloadType
        
        workload = Workload(
            name="web-app",
            namespace="production",
            resources=[
                WorkloadResource(
                    name="web-app-deployment",
                    namespace="production",
                    resource_type=WorkloadType.DEPLOYMENT,
                    manifest={
                        "apiVersion": "apps/v1",
                        "kind": "Deployment",
                        "metadata": {"name": "web-app-deployment", "namespace": "production"},
                        "spec": {
                            "replicas": 3,
                            "selector": {"matchLabels": {"app": "web-app"}},
                            "template": {
                                "metadata": {"labels": {"app": "web-app"}},
                                "spec": {
                                    "containers": [{
                                        "name": "web-app",
                                        "image": "nginx:1.20",
                                        "ports": [{"containerPort": 80}]
                                    }]
                                }
                            }
                        }
                    }
                ),
                WorkloadResource(
                    name="web-app-service",
                    namespace="production", 
                    resource_type=WorkloadType.SERVICE,
                    manifest={
                        "apiVersion": "v1",
                        "kind": "Service",
                        "metadata": {
                            "name": "web-app-service",
                            "namespace": "production",
                            "annotations": {
                                "service.beta.kubernetes.io/aws-load-balancer-type": "nlb"
                            }
                        },
                        "spec": {
                            "type": "LoadBalancer",
                            "selector": {"app": "web-app"},
                            "ports": [{"port": 80, "targetPort": 80}]
                        }
                    }
                )
            ]
        )
        print(f"📝 Created mock workload for demonstration: {workload.name}")
    
    # Step 5: Perform dry-run migration
    print("\n🧪 Step 5: Dry-Run Migration")
    
    dry_run_result = manager.migrate_workload(
        workload_name="web-app",
        namespace="production",
        source_environment="aws-prod",
        source_cluster="production-eks", 
        target_environment="azure-prod",
        target_cluster="production-aks",
        dry_run=True
    )
    
    print(f"🎯 Dry-run result: {dry_run_result['status']}")
    print(f"   Steps completed: {len(dry_run_result['steps'])}")
    for step in dry_run_result['steps']:
        print(f"   ✓ {step}")
    
    if dry_run_result.get('issues'):
        print(f"   ⚠️  Issues found: {dry_run_result['issues']}")
    
    # Step 6: Batch migration example
    print("\n📦 Step 6: Batch Migration Example")
    
    workloads_to_migrate = [
        {"name": "web-app", "namespace": "production"},
        {"name": "api-service", "namespace": "production"}, 
        {"name": "worker", "namespace": "production"}
    ]
    
    batch_results = manager.batch_migrate_workloads(
        workloads=workloads_to_migrate,
        source_environment="aws-prod",
        source_cluster="production-eks",
        target_environment="azure-prod", 
        target_cluster="production-aks",
        dry_run=True
    )
    
    print(f"📊 Batch migration results:")
    for result in batch_results:
        status_icon = "✅" if result["status"] in ["completed", "dry_run_completed"] else "❌"
        print(f"   {status_icon} {result['workload_name']}: {result['status']}")
    
    # Step 7: Environment summary
    print("\n📈 Step 7: Migration Environment Summary")
    
    summary = manager.get_migration_summary()
    print(f"🌍 Total environments: {len(summary['environments'])}")
    print(f"🎯 Total clusters: {summary['total_clusters']}")
    print(f"☁️  Provider distribution: {summary['provider_distribution']}")
    
    for env_name, env_info in summary['environments'].items():
        print(f"   📋 {env_name}: {env_info['provider']} in {env_info['region']}")
        print(f"      Clusters: {env_info['clusters']}")
    
    print("\n🎉 Migration example completed!")
    print("\n💡 Next steps:")
    print("   1. Update kubeconfig paths to point to your actual cluster configs")
    print("   2. Replace placeholder account IDs and resource IDs with real values")
    print("   3. Run with dry_run=False to perform actual migrations")
    print("   4. Add monitoring and validation logic for production use")


if __name__ == "__main__":
    main()