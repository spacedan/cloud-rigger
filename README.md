# Cloud Rigger

Multi-cloud workload migration tool for Kubernetes clusters across AWS and Azure, with planned support for Google Cloud and Oracle Cloud.

## Core Concept

Cloud Rigger focuses on **workload migration** between **ManagedKubernetesClusters** across different **CloudEnvironments**. The tool assumes you already have:

- **CloudEnvironments**: Existing cloud accounts with configured networks (VPC/VNet + subnets)
- **ManagedKubernetesClusters**: Existing Kubernetes clusters (EKS/AKS) in those environments
- **Workloads**: Applications running on those clusters that need to be migrated

## Key Features

- **Workload-centric design**: Built around migrating applications, not managing infrastructure
- **Cross-cloud migration**: Move workloads between AWS EKS and Azure AKS
- **Intelligent transformation**: Automatically transforms provider-specific configurations
- **Dry-run capability**: Test migrations before executing them
- **CLI and Python API**: Use programmatically or from command line

## Quick Start

### Installation

```bash
pip install -e .
```

### Basic Usage - Python API

```python
from cloud_rigger import MigrationManager, AccountConfig, NetworkConfig, CloudProviderType

# Initialize migration manager
manager = MigrationManager()

# Add existing AWS environment (account + VPC)
aws_account = AccountConfig(account_id="123456789012", region="us-west-2")
aws_network = NetworkConfig(vpc_id="vpc-0abc123", subnet_ids=["subnet-0abc123", "subnet-0def456"])
manager.add_environment("aws-prod", CloudProviderType.AWS, aws_account, aws_network)

# Add existing Azure environment
azure_account = AccountConfig(account_id="subscription-uuid", region="East US")
azure_network = NetworkConfig(vpc_id="/subscriptions/.../virtualNetworks/vnet", subnet_ids=["subnet1"])
manager.add_environment("azure-prod", CloudProviderType.AZURE, azure_account, azure_network)

# Add existing clusters
manager.add_cluster("aws-prod", "eks-cluster", kubeconfig_path="/path/to/aws-kubeconfig.yaml")
manager.add_cluster("azure-prod", "aks-cluster", kubeconfig_path="/path/to/azure-kubeconfig.yaml")

# Migrate a workload
result = manager.migrate_workload(
    workload_name="web-app",
    namespace="production",
    source_environment="aws-prod",
    source_cluster="eks-cluster",
    target_environment="azure-prod", 
    target_cluster="aks-cluster",
    dry_run=True
)
```

### CLI Usage

```bash
# Add environments (existing account + network)
cloud-rigger add-environment --provider aws --name aws-prod \
  --account-id 123456789012 --region us-west-2 \
  --vpc-id vpc-0abc123 --subnet-ids subnet-0abc123,subnet-0def456

cloud-rigger add-environment --provider azure --name azure-prod \
  --account-id subscription-uuid --region "East US" \
  --vpc-id "/subscriptions/.../virtualNetworks/vnet" --subnet-ids subnet1

# Add existing clusters
cloud-rigger add-cluster --environment aws-prod --name eks-cluster \
  --kubeconfig /path/to/aws-kubeconfig.yaml

cloud-rigger add-cluster --environment azure-prod --name aks-cluster \
  --kubeconfig /path/to/azure-kubeconfig.yaml

# Migrate workload
cloud-rigger migrate-workload --workload web-app --namespace production \
  --source-env aws-prod --source-cluster eks-cluster \
  --target-env azure-prod --target-cluster aks-cluster --dry-run
```

## Architecture

### Core Components

- **CloudEnvironment**: Represents existing cloud account + network combination
- **ManagedKubernetesCluster**: Abstract base class for managed Kubernetes services (EKS/AKS)
- **Workload**: Collection of Kubernetes resources that form an application
- **MigrationManager**: High-level orchestration interface for workload migration
- **WorkloadTransformer**: Handles provider-specific configuration transformations

### Migration Flow

1. **Discovery**: Extract workload resources from source cluster
2. **Transformation**: Convert provider-specific configurations (AWS ↔ Azure)
3. **Validation**: Check compatibility with target cluster
4. **Deployment**: Apply transformed workload to target cluster
5. **Verification**: Validate successful deployment

### Provider Implementations

- **AWSEnvironment + AWSManagedKubernetesCluster**: Amazon Web Services (EKS)
- **AzureEnvironment + AzureManagedKubernetesCluster**: Microsoft Azure (AKS)
- **Future**: Google Cloud Platform (GKE), Oracle Cloud (OKE)

## Examples

See the `examples/` directory for complete usage examples:

- `workload_migration.py`: Complete workload migration walkthrough
- `basic_usage.py`: Legacy infrastructure creation example

## Configuration

### AWS Environment Configuration

```python
# Using existing AWS account and VPC
aws_account = AccountConfig(
    account_id="123456789012",
    region="us-west-2"
)

aws_network = NetworkConfig(
    vpc_id="vpc-0abc123def456789",
    subnet_ids=["subnet-0abc123", "subnet-0def456", "subnet-0ghi789"]
)
```

### Azure Environment Configuration

```python
# Using existing Azure subscription and VNet
azure_account = AccountConfig(
    account_id="subscription-uuid-here",
    region="East US"
)

azure_network = NetworkConfig(
    vpc_id="/subscriptions/sub-id/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/vnet",
    subnet_ids=["/subscriptions/sub-id/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/vnet/subnets/subnet1"]
)
```

### Workload Migration Scenarios

**Same provider migration** (AWS → AWS):
- Useful for moving workloads between regions or clusters
- No transformation needed, direct resource copying

**Cross-provider migration** (AWS ↔ Azure):
- Automatic transformation of provider-specific configurations
- LoadBalancer service annotations converted
- Storage class mappings applied
- Ingress controller configurations transformed

## Roadmap

- [ ] Google Cloud Platform support (GKE)
- [ ] Oracle Cloud Infrastructure support (OKE)
- [ ] Advanced workload migration features:
  - [ ] Persistent volume migration
  - [ ] Service mesh configuration migration
  - [ ] Secrets and ConfigMap migration
  - [ ] Network policy translation
- [ ] Migration validation and testing
- [ ] Rollback capabilities
- [ ] GitOps integration
- [ ] Migration monitoring and reporting
- [ ] Policy and compliance frameworks

## Development

### Prerequisites

- Python 3.8+
- Pulumi CLI
- Cloud provider CLI tools (aws-cli, azure-cli)
- Valid cloud provider credentials

### Setup

```bash
git clone <repository>
cd cloud-rigger
pip install -e .
pip install -r requirements.txt
```

### Running Examples

```bash
cd examples
python basic_usage.py
```

### Using with Pulumi

Create a new Pulumi project and use Cloud Rigger:

```bash
pulumi new python
pip install -e /path/to/cloud-rigger
# Edit __main__.py to use Cloud Rigger
pulumi up
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.