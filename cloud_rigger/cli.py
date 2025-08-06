import click
import json
from typing import Dict, Any
from .core.base import AccountConfig, NetworkConfig, ClusterConfig, CloudProviderType
from .core.migration_manager import MigrationManager


@click.group()
@click.version_option(version="0.1.0")
def main():
    """Cloud Rigger - Multi-cloud workload migration with Pulumi"""
    pass


@main.command()
@click.option('--provider', required=True, type=click.Choice(['aws', 'azure']), help='Cloud provider')
@click.option('--name', required=True, help='Environment name')
@click.option('--account-id', required=True, help='Account/Subscription ID')
@click.option('--region', required=True, help='Region')
@click.option('--vpc-id', required=True, help='Existing VPC/VNet ID')
@click.option('--subnet-ids', required=True, help='Comma-separated existing subnet IDs')
def add_environment(provider: str, name: str, account_id: str, region: str, 
                   vpc_id: str, subnet_ids: str):
    """Add a cloud environment (existing account + network)"""
    click.echo(f"Adding {provider} environment '{name}'...")
    
    account_config = AccountConfig(
        account_id=account_id,
        region=region
    )
    
    network_config = NetworkConfig(
        vpc_id=vpc_id,
        subnet_ids=subnet_ids.split(',')
    )
    
    manager = MigrationManager()
    try:
        provider_type = CloudProviderType.AWS if provider == 'aws' else CloudProviderType.AZURE
        env = manager.add_environment(name, provider_type, account_config, network_config)
        click.echo(f"✓ Environment '{name}' configured successfully")
        click.echo(f"  Provider: {env.provider_type.value}")
        click.echo(f"  Region: {region}")
        click.echo(f"  VPC ID: {vpc_id}")
    except Exception as e:
        click.echo(f"✗ Error adding environment: {e}", err=True)


@main.command()
@click.option('--environment', required=True, help='Environment name')
@click.option('--name', required=True, help='Cluster name')
@click.option('--endpoint', help='Existing cluster endpoint URL')
@click.option('--kubeconfig', help='Path to kubeconfig file')
def add_cluster(environment: str, name: str, endpoint: str, kubeconfig: str):
    """Add an existing Kubernetes cluster to an environment"""
    click.echo(f"Adding cluster '{name}' to environment '{environment}'...")
    
    manager = MigrationManager()
    try:
        cluster = manager.add_cluster(
            environment_name=environment,
            cluster_name=name,
            existing_cluster_endpoint=endpoint,
            kubeconfig_path=kubeconfig
        )
        click.echo(f"✓ Cluster '{name}' added successfully")
        click.echo(f"  Environment: {environment}")
        click.echo(f"  Endpoint: {endpoint or 'Not specified'}")
        click.echo(f"  Kubeconfig: {kubeconfig or 'Not specified'}")
    except Exception as e:
        click.echo(f"✗ Error adding cluster: {e}", err=True)


@main.command()
@click.option('--workload', required=True, help='Workload name')
@click.option('--namespace', default='default', help='Kubernetes namespace')
@click.option('--source-env', required=True, help='Source environment name')
@click.option('--source-cluster', required=True, help='Source cluster name')
@click.option('--target-env', required=True, help='Target environment name')
@click.option('--target-cluster', required=True, help='Target cluster name')
@click.option('--dry-run', is_flag=True, help='Perform a dry run without actual migration')
def migrate_workload(workload: str, namespace: str, source_env: str, source_cluster: str,
                    target_env: str, target_cluster: str, dry_run: bool):
    """Migrate a workload between clusters"""
    click.echo(f"Migrating workload '{workload}' from {source_env}/{source_cluster} to {target_env}/{target_cluster}...")
    
    if dry_run:
        click.echo("🧪 Running in dry-run mode")
    
    manager = MigrationManager()
    try:
        result = manager.migrate_workload(
            workload_name=workload,
            namespace=namespace,
            source_environment=source_env,
            source_cluster=source_cluster,
            target_environment=target_env,
            target_cluster=target_cluster,
            dry_run=dry_run
        )
        
        status_icon = "✅" if result["status"] in ["completed", "dry_run_completed"] else "❌"
        click.echo(f"{status_icon} Migration {result['status']}")
        
        click.echo("Steps completed:")
        for step in result.get("steps", []):
            click.echo(f"  ✓ {step}")
        
        if result.get("issues"):
            click.echo("Issues found:")
            for issue in result["issues"]:
                click.echo(f"  ⚠️  {issue}")
        
        if result.get("error"):
            click.echo(f"Error: {result['error']}")
            
    except Exception as e:
        click.echo(f"✗ Migration failed: {e}", err=True)


@main.command()
@click.option('--environment', help='Filter by environment name')
def list_clusters(environment: str):
    """List all managed clusters"""
    manager = MigrationManager()
    
    if environment:
        if environment in manager.environments:
            env = manager.environments[environment]
            clusters = env.list_clusters()
            click.echo(f"Clusters in environment '{environment}':")
            for cluster_name, cluster in clusters.items():
                click.echo(f"  📋 {cluster_name} ({cluster.provider_type.value})")
        else:
            click.echo(f"Environment '{environment}' not found")
    else:
        summary = manager.get_migration_summary()
        click.echo(f"📊 Migration Environment Summary")
        click.echo(f"   Total environments: {len(summary['environments'])}")
        click.echo(f"   Total clusters: {summary['total_clusters']}")
        click.echo(f"   Provider distribution: {summary['provider_distribution']}")
        
        for env_name, env_info in summary['environments'].items():
            click.echo(f"\n🌍 Environment: {env_name}")
            click.echo(f"   Provider: {env_info['provider']}")
            click.echo(f"   Region: {env_info['region']}")
            click.echo(f"   Clusters: {', '.join(env_info['clusters'])}")


@main.command()
@click.option('--source-env', required=True, help='Source environment name')
@click.option('--source-cluster', required=True, help='Source cluster name')
@click.option('--target-env', required=True, help='Target environment name')
@click.option('--target-cluster', required=True, help='Target cluster name')
def validate_migration(source_env: str, source_cluster: str, target_env: str, target_cluster: str):
    """Validate that a migration path is possible"""
    click.echo(f"Validating migration path from {source_env}/{source_cluster} to {target_env}/{target_cluster}...")
    
    manager = MigrationManager()
    try:
        validation = manager.validate_migration_path(
            source_environment=source_env,
            source_cluster=source_cluster,
            target_environment=target_env,
            target_cluster=target_cluster
        )
        
        if validation["valid"]:
            click.echo("✅ Migration path is valid!")
            click.echo(f"   Cross-provider migration: {validation['cross_provider']}")
            click.echo(f"   Source: {validation['source_info']['provider']} cluster")
            click.echo(f"   Target: {validation['target_info']['provider']} cluster")
        else:
            click.echo("❌ Migration path has issues:")
            for issue in validation["issues"]:
                click.echo(f"   • {issue}")
                
    except Exception as e:
        click.echo(f"✗ Validation failed: {e}", err=True)


@main.command()
@click.option('--environment', required=True, help='Environment name')
@click.option('--cluster', required=True, help='Cluster name')
@click.option('--workload', required=True, help='Workload name')
@click.option('--namespace', default='default', help='Kubernetes namespace')
def discover_workload(environment: str, cluster: str, workload: str, namespace: str):
    """Discover a workload in a cluster"""
    click.echo(f"Discovering workload '{workload}' in {environment}/{cluster}...")
    
    manager = MigrationManager()
    try:
        discovered = manager.discover_workload(
            environment_name=environment,
            cluster_name=cluster,
            workload_name=workload,
            namespace=namespace
        )
        
        click.echo(f"✅ Discovered workload: {discovered.name}")
        click.echo(f"   Namespace: {discovered.namespace}")
        click.echo(f"   Resources: {len(discovered.resources)} items")
        
        resource_types = {}
        for resource in discovered.resources:
            resource_type = resource.resource_type.value
            resource_types[resource_type] = resource_types.get(resource_type, 0) + 1
        
        click.echo("   Resource breakdown:")
        for resource_type, count in resource_types.items():
            click.echo(f"     • {resource_type}: {count}")
            
    except Exception as e:
        click.echo(f"✗ Discovery failed: {e}", err=True)


if __name__ == '__main__':
    main()