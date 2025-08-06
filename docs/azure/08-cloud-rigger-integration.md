# Cloud Rigger Integration for Azure

This guide covers connecting your Azure AKS cluster to Cloud Rigger for workload migration capabilities.

## Prerequisites Checklist

Before integrating with Cloud Rigger, ensure you have completed all previous steps:

✅ **Azure Account Setup**: Active subscription with billing alerts  
✅ **CLI Installation**: Azure CLI and kubectl installed and working  
✅ **Authentication**: Successfully logged in to Azure  
✅ **Resource Group**: Created and configured resource groups  
✅ **Virtual Network**: VNet and subnets created with proper CIDR blocks  
✅ **AKS Cluster**: Running AKS cluster with accessible nodes  
✅ **kubectl Setup**: Can connect to cluster and run commands  

## Step 1: Collect Required Information

### Gather Azure Environment Details
```bash
# Set your resource variables
export RESOURCE_GROUP_NAME="rg-cloudrigger-dev"
export AKS_CLUSTER_NAME="aks-cloudrigger-dev"
export VNET_NAME="vnet-cloudrigger-dev"
export AKS_SUBNET_NAME="snet-aks"

# Get Subscription ID
SUBSCRIPTION_ID=$(az account show --query id --output tsv)

# Get VNet Resource ID
VNET_ID=$(az network vnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --query id \
    --output tsv)

# Get Subnet Resource IDs
AKS_SUBNET_ID=$(az network vnet subnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --query id \
    --output tsv)

# Get AKS Cluster Details
AKS_CLUSTER_FQDN=$(az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query fqdn \
    --output tsv)

AKS_LOCATION=$(az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query location \
    --output tsv)

# Display collected information
cat << EOF
Azure Environment Information for Cloud Rigger:
==============================================
Subscription ID: $SUBSCRIPTION_ID
Location: $AKS_LOCATION
VNet Resource ID: $VNET_ID
AKS Subnet ID: $AKS_SUBNET_ID
AKS Cluster Name: $AKS_CLUSTER_NAME
AKS Cluster FQDN: $AKS_CLUSTER_FQDN
kubeconfig Path: ~/.kube/config
EOF
```

## Step 2: Install Cloud Rigger

### Install via pip
```bash
# Install Cloud Rigger (adjust path if needed)
pip install -e /path/to/cloud-rigger

# Verify installation
cloud-rigger --version
```

### Install Dependencies
```bash
# Install additional Python dependencies
pip install kubernetes azure-mgmt-containerservice azure-identity
```

## Step 3: Create Cloud Rigger Configuration

### Python API Integration
Create a Python script to configure Cloud Rigger with your Azure environment:

```python
#!/usr/bin/env python3
"""
Cloud Rigger Azure Integration Script
"""

from cloud_rigger import (
    MigrationManager, AccountConfig, NetworkConfig, CloudProviderType
)

def setup_azure_environment():
    """Set up Azure environment in Cloud Rigger"""
    
    # Initialize migration manager
    manager = MigrationManager()
    
    # Configure Azure account
    azure_account = AccountConfig(
        account_id="YOUR_SUBSCRIPTION_ID",  # Replace with actual subscription ID
        region="eastus"  # Replace with your region
    )
    
    # Configure Azure network (using existing VNet and subnet)
    azure_network = NetworkConfig(
        vpc_id="YOUR_VNET_RESOURCE_ID",  # Replace with actual VNet resource ID
        subnet_ids=["YOUR_SUBNET_RESOURCE_ID"]  # Replace with actual subnet resource ID
    )
    
    # Add Azure environment to Cloud Rigger
    azure_env = manager.add_environment(
        name="azure-dev",
        provider_type=CloudProviderType.AZURE,
        account_config=azure_account,
        network_config=azure_network
    )
    
    print(f"✅ Added Azure environment: {azure_env.name}")
    
    # Add AKS cluster to environment
    aks_cluster = manager.add_cluster(
        environment_name="azure-dev",
        cluster_name="aks-cluster",  # Replace with your cluster name
        existing_cluster_endpoint="YOUR_CLUSTER_FQDN",  # Replace with actual FQDN
        kubeconfig_path="/home/user/.kube/config"  # Replace with actual path
    )
    
    print(f"✅ Added AKS cluster: {aks_cluster.name}")
    
    # Validate the setup
    validation = manager.validate_migration_path(
        source_environment="azure-dev",
        source_cluster="aks-cluster",
        target_environment="azure-dev",  # Same environment for testing
        target_cluster="aks-cluster"
    )
    
    if validation["valid"]:
        print("✅ Cloud Rigger setup validation successful!")
    else:
        print(f"❌ Validation issues: {validation['issues']}")
    
    return manager

if __name__ == "__main__":
    manager = setup_azure_environment()
    
    # Display summary
    summary = manager.get_migration_summary()
    print("\n📊 Environment Summary:")
    print(f"   Environments: {len(summary['environments'])}")
    print(f"   Total clusters: {summary['total_clusters']}")
    print(f"   Providers: {summary['provider_distribution']}")
```

Save this as `setup-azure-cloudrigger.py` and update the placeholders with your actual values.

## Step 4: Configure Using CLI

### Add Azure Environment
```bash
# Add Azure environment using Cloud Rigger CLI
cloud-rigger add-environment \
    --provider azure \
    --name "azure-dev" \
    --account-id "$SUBSCRIPTION_ID" \
    --region "$AKS_LOCATION" \
    --vpc-id "$VNET_ID" \
    --subnet-ids "$AKS_SUBNET_ID"
```

### Add AKS Cluster
```bash
# Add AKS cluster to the environment
cloud-rigger add-cluster \
    --environment "azure-dev" \
    --name "$AKS_CLUSTER_NAME" \
    --endpoint "$AKS_CLUSTER_FQDN" \
    --kubeconfig "$HOME/.kube/config"
```

### Validate Configuration
```bash
# List configured environments and clusters
cloud-rigger list-clusters

# Validate migration path (self-test)
cloud-rigger validate-migration \
    --source-env "azure-dev" \
    --source-cluster "$AKS_CLUSTER_NAME" \
    --target-env "azure-dev" \
    --target-cluster "$AKS_CLUSTER_NAME"
```

## Step 5: Test Workload Discovery

### Deploy Test Application
First, deploy a simple application to test workload discovery:

```bash
# Create test namespace
kubectl create namespace test-workload

# Deploy test application
cat << EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: test-nginx
  namespace: test-workload
  labels:
    app: test-nginx
spec:
  replicas: 2
  selector:
    matchLabels:
      app: test-nginx
  template:
    metadata:
      labels:
        app: test-nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.20
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: test-nginx-service
  namespace: test-workload
  labels:
    app: test-nginx
spec:
  selector:
    app: test-nginx
  ports:
  - port: 80
    targetPort: 80
  type: ClusterIP
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: test-nginx-config
  namespace: test-workload
data:
  index.html: |
    <html>
    <body>
    <h1>Test Application for Cloud Rigger</h1>
    <p>This is a test workload for migration testing.</p>
    </body>
    </html>
EOF
```

### Test Workload Discovery
```bash
# Test workload discovery using Cloud Rigger CLI
cloud-rigger discover-workload \
    --environment "azure-dev" \
    --cluster "$AKS_CLUSTER_NAME" \
    --workload "test-nginx" \
    --namespace "test-workload"
```

### Test Workload Migration (Dry Run)
```bash
# Test migration within the same cluster (dry run)
cloud-rigger migrate-workload \
    --workload "test-nginx" \
    --namespace "test-workload" \
    --source-env "azure-dev" \
    --source-cluster "$AKS_CLUSTER_NAME" \
    --target-env "azure-dev" \
    --target-cluster "$AKS_CLUSTER_NAME" \
    --dry-run
```

## Step 6: Advanced Configuration

### Configure Service Account for Cloud Rigger
```bash
# Create dedicated service account with proper permissions
kubectl create namespace cloud-rigger-system
kubectl create serviceaccount cloud-rigger-operator -n cloud-rigger-system

# Create cluster role for workload management
cat << EOF | kubectl apply -f -
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: cloud-rigger-workload-manager
rules:
- apiGroups: [""]
  resources: ["pods", "services", "configmaps", "secrets", "persistentvolumeclaims"]
  verbs: ["get", "list", "create", "update", "patch", "delete"]
- apiGroups: ["apps"]
  resources: ["deployments", "replicasets", "statefulsets", "daemonsets"]
  verbs: ["get", "list", "create", "update", "patch", "delete"]
- apiGroups: ["batch"]
  resources: ["jobs", "cronjobs"]
  verbs: ["get", "list", "create", "update", "patch", "delete"]
- apiGroups: ["networking.k8s.io"]
  resources: ["ingresses", "networkpolicies"]
  verbs: ["get", "list", "create", "update", "patch", "delete"]
- apiGroups: [""]
  resources: ["namespaces"]
  verbs: ["get", "list", "create"]
EOF

# Bind role to service account
kubectl create clusterrolebinding cloud-rigger-workload-manager \
    --clusterrole=cloud-rigger-workload-manager \
    --serviceaccount=cloud-rigger-system:cloud-rigger-operator
```

### Generate Service Account kubeconfig
```bash
# Create service account token and kubeconfig
cat << 'EOF' > generate-cloudrigger-kubeconfig.sh
#!/bin/bash

NAMESPACE="cloud-rigger-system"
SERVICE_ACCOUNT="cloud-rigger-operator"
KUBECONFIG_FILE="cloud-rigger-kubeconfig.yaml"

# Create token secret for service account
cat << EOL | kubectl apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: ${SERVICE_ACCOUNT}-token
  namespace: ${NAMESPACE}
  annotations:
    kubernetes.io/service-account.name: ${SERVICE_ACCOUNT}
type: kubernetes.io/service-account-token
EOL

# Wait for token to be generated
sleep 5

# Get token and cluster info
TOKEN=$(kubectl get secret ${SERVICE_ACCOUNT}-token -n ${NAMESPACE} -o jsonpath='{.data.token}' | base64 --decode)
CLUSTER_NAME=$(kubectl config view --minify -o jsonpath='{.clusters[0].name}')
CLUSTER_SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
CLUSTER_CA=$(kubectl config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}')

# Generate kubeconfig
cat > ${KUBECONFIG_FILE} << EOL
apiVersion: v1
kind: Config
clusters:
- cluster:
    certificate-authority-data: ${CLUSTER_CA}
    server: ${CLUSTER_SERVER}
  name: ${CLUSTER_NAME}
contexts:
- context:
    cluster: ${CLUSTER_NAME}
    user: ${SERVICE_ACCOUNT}
  name: ${SERVICE_ACCOUNT}@${CLUSTER_NAME}
current-context: ${SERVICE_ACCOUNT}@${CLUSTER_NAME}
users:
- name: ${SERVICE_ACCOUNT}
  user:
    token: ${TOKEN}
EOL

echo "Service account kubeconfig created: ${KUBECONFIG_FILE}"
echo "Test with: kubectl --kubeconfig=${KUBECONFIG_FILE} get nodes"
EOF

chmod +x generate-cloudrigger-kubeconfig.sh
./generate-cloudrigger-kubeconfig.sh
```

## Step 7: Create Configuration File

### Create Cloud Rigger Configuration File
```bash
# Create configuration file for easy reuse
cat << EOF > cloud-rigger-azure-config.json
{
  "environments": {
    "azure-dev": {
      "provider": "azure",
      "account_config": {
        "account_id": "$SUBSCRIPTION_ID",
        "region": "$AKS_LOCATION"
      },
      "network_config": {
        "vpc_id": "$VNET_ID",
        "subnet_ids": ["$AKS_SUBNET_ID"]
      },
      "clusters": {
        "$AKS_CLUSTER_NAME": {
          "endpoint": "$AKS_CLUSTER_FQDN",
          "kubeconfig_path": "$HOME/.kube/config"
        }
      }
    }
  }
}
EOF

echo "Configuration saved to: cloud-rigger-azure-config.json"
```

## Step 8: Verification and Testing

### Complete Integration Test
```bash
# Run comprehensive test
cat << 'EOF' > test-cloud-rigger-integration.sh
#!/bin/bash

echo "🧪 Testing Cloud Rigger Azure Integration"
echo "========================================"

# Test 1: Environment listing
echo "Test 1: List environments"
cloud-rigger list-clusters

# Test 2: Cluster connectivity
echo -e "\nTest 2: Test cluster connectivity"
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes

# Test 3: Workload discovery
echo -e "\nTest 3: Test workload discovery"
cloud-rigger discover-workload \
    --environment "azure-dev" \
    --cluster "$AKS_CLUSTER_NAME" \
    --workload "test-nginx" \
    --namespace "test-workload" || echo "No test workload found (expected if not deployed)"

# Test 4: Migration validation
echo -e "\nTest 4: Test migration validation"
cloud-rigger validate-migration \
    --source-env "azure-dev" \
    --source-cluster "$AKS_CLUSTER_NAME" \
    --target-env "azure-dev" \
    --target-cluster "$AKS_CLUSTER_NAME"

echo -e "\n✅ Integration tests completed!"
EOF

chmod +x test-cloud-rigger-integration.sh
./test-cloud-rigger-integration.sh
```

## Step 9: Set Up Multi-Environment (Optional)

If you have multiple environments (dev, staging, prod), configure them all:

```bash
# Add staging environment (assuming you created staging resources)
cloud-rigger add-environment \
    --provider azure \
    --name "azure-staging" \
    --account-id "$SUBSCRIPTION_ID" \
    --region "$AKS_LOCATION" \
    --vpc-id "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/rg-cloudrigger-staging/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-staging" \
    --subnet-ids "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/rg-cloudrigger-staging/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-staging/subnets/snet-aks"

cloud-rigger add-cluster \
    --environment "azure-staging" \
    --name "aks-cloudrigger-staging" \
    --endpoint "aks-staging-fqdn" \
    --kubeconfig "$HOME/.kube/config"

# Test cross-environment migration validation
cloud-rigger validate-migration \
    --source-env "azure-dev" \
    --source-cluster "$AKS_CLUSTER_NAME" \
    --target-env "azure-staging" \
    --target-cluster "aks-cloudrigger-staging"
```

## Step 10: Documentation and Next Steps

### Create Integration Summary
```bash
# Generate summary document
cat << EOF > azure-cloud-rigger-integration-summary.md
# Azure Cloud Rigger Integration Summary

## Environment Configuration
- **Environment Name**: azure-dev
- **Provider**: Azure
- **Subscription ID**: $SUBSCRIPTION_ID
- **Region**: $AKS_LOCATION
- **VNet ID**: $VNET_ID
- **Subnet ID**: $AKS_SUBNET_ID

## Cluster Configuration
- **Cluster Name**: $AKS_CLUSTER_NAME
- **Cluster FQDN**: $AKS_CLUSTER_FQDN
- **kubeconfig Path**: ~/.kube/config
- **Service Account kubeconfig**: cloud-rigger-kubeconfig.yaml

## Cloud Rigger Commands
\`\`\`bash
# List environments and clusters
cloud-rigger list-clusters

# Discover workloads
cloud-rigger discover-workload --environment azure-dev --cluster $AKS_CLUSTER_NAME --workload WORKLOAD_NAME --namespace NAMESPACE

# Migrate workloads (dry run)
cloud-rigger migrate-workload --workload WORKLOAD_NAME --namespace NAMESPACE --source-env azure-dev --source-cluster $AKS_CLUSTER_NAME --target-env TARGET_ENV --target-cluster TARGET_CLUSTER --dry-run
\`\`\`

## Files Created
- cloud-rigger-azure-config.json
- cloud-rigger-kubeconfig.yaml
- setup-azure-cloudrigger.py
- test-cloud-rigger-integration.sh

## Next Steps
1. Deploy applications to your AKS cluster
2. Set up additional environments (staging, production)
3. Test workload migrations between environments
4. Configure monitoring and alerting for migrations

Generated on: $(date)
EOF

echo "✅ Integration summary created: azure-cloud-rigger-integration-summary.md"
```

## Troubleshooting Common Issues

### Issue: Authentication Errors
```bash
# Verify Azure authentication
az account show

# Re-authenticate if needed
az login

# Check kubectl authentication
kubectl auth whoami
```

### Issue: Network Connectivity
```bash
# Test cluster connectivity
kubectl cluster-info

# Check kubeconfig
kubectl config view --minify

# Test service account kubeconfig
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes
```

### Issue: Permission Errors
```bash
# Check service account permissions
kubectl auth can-i create deployments --as=system:serviceaccount:cloud-rigger-system:cloud-rigger-operator

# Verify cluster role binding
kubectl get clusterrolebinding cloud-rigger-workload-manager -o yaml
```

## Summary

✅ **Azure Environment Configured in Cloud Rigger**  
✅ **AKS Cluster Connected and Accessible**  
✅ **Service Account Created with Proper Permissions**  
✅ **Workload Discovery and Migration Tested**  
✅ **Integration Validated and Documented**  

Your Azure AKS cluster is now fully integrated with Cloud Rigger and ready for workload migration operations!

## Quick Reference

```bash
# Essential Cloud Rigger commands for Azure
cloud-rigger list-clusters                                    # List all environments and clusters
cloud-rigger discover-workload --environment ENV --cluster CLUSTER --workload NAME --namespace NS
cloud-rigger migrate-workload --workload NAME --source-env ENV1 --target-env ENV2 --dry-run
cloud-rigger validate-migration --source-env ENV1 --target-env ENV2

# Essential kubectl commands
kubectl get nodes                                             # Check cluster health
kubectl get pods --all-namespaces                            # List all pods
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes  # Test service account access
```

---

🎉 **Congratulations!** Your Azure environment is now fully configured and ready for Cloud Rigger workload migration!