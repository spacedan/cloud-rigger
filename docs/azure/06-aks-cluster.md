# Azure Kubernetes Service (AKS) Cluster Setup

This guide covers creating and configuring an AKS cluster that will be ready for Cloud Rigger workload migration.

## Understanding AKS

### What is Azure Kubernetes Service (AKS)?
AKS is Microsoft's managed Kubernetes service that simplifies deploying and managing containerized applications using Kubernetes.

### Key Benefits
- **Managed Control Plane**: Microsoft manages the Kubernetes master nodes (free)
- **Integrated Security**: Built-in Azure Active Directory integration
- **Auto-scaling**: Horizontal pod autoscaler and cluster autoscaler
- **Monitoring**: Integration with Azure Monitor and Container Insights

## Step 1: Plan Your AKS Configuration

### Cluster Sizing for Cloud Rigger
For development/testing:
- **Node Count**: 2-3 nodes
- **Node Size**: Standard_B2s (2 vCPU, 4GB RAM)
- **Kubernetes Version**: Latest stable (1.28+)

For production:
- **Node Count**: 3-5 nodes (or more based on workload)
- **Node Size**: Standard_D4s_v3 (4 vCPU, 16GB RAM)
- **Multiple Node Pools**: Separate system and user workloads

## Step 2: Set Up Environment Variables

```bash
# Use variables from previous steps
export RESOURCE_GROUP_NAME="rg-cloudrigger-dev"
export LOCATION="eastus"
export AKS_CLUSTER_NAME="aks-cloudrigger-dev"
export AKS_SUBNET_NAME="snet-aks"
export VNET_NAME="vnet-cloudrigger-dev"

# New variables for AKS
export NODE_COUNT=2
export NODE_SIZE="Standard_B2s"
export KUBERNETES_VERSION="1.28"
```

## Step 3: Get Subnet ID

```bash
# Get the subnet resource ID for AKS
AKS_SUBNET_ID=$(az network vnet subnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --query id \
    --output tsv)

echo "AKS Subnet ID: $AKS_SUBNET_ID"
```

## Step 4: Create the AKS Cluster

### Basic AKS Cluster Creation
```bash
# Create AKS cluster
az aks create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --location $LOCATION \
    --node-count $NODE_COUNT \
    --node-vm-size $NODE_SIZE \
    --kubernetes-version $KUBERNETES_VERSION \
    --vnet-subnet-id $AKS_SUBNET_ID \
    --enable-managed-identity \
    --generate-ssh-keys \
    --tags Environment=Development Project=CloudRigger
```

This command will take 5-10 minutes to complete.

### Monitor Creation Progress
```bash
# Check cluster creation status
az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query "provisioningState" \
    --output tsv
```

## Step 5: Configure Advanced Features

### Enable Container Insights (Monitoring)
```bash
# Enable monitoring and logging
az aks enable-addons \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --addons monitoring
```

### Enable Auto-scaling
```bash
# Enable cluster autoscaler
az aks update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --enable-cluster-autoscaler \
    --min-count 1 \
    --max-count 5
```

### Enable Pod Identity (for Azure integrations)
```bash
# Enable pod identity for Azure service access
az aks update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --enable-pod-identity
```

## Step 6: Create Additional Node Pools (Optional)

For production workloads, separate system and user workloads:

```bash
# Create user node pool for applications
az aks nodepool add \
    --resource-group $RESOURCE_GROUP_NAME \
    --cluster-name $AKS_CLUSTER_NAME \
    --name "userpool" \
    --node-count 2 \
    --node-vm-size "Standard_D2s_v3" \
    --mode User \
    --labels workload=applications \
    --tags Environment=Development
```

## Step 7: Verify Cluster Creation

### Check Cluster Status
```bash
# Show cluster details
az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query "{
        Name:name,
        Status:provisioningState,
        KubernetesVersion:kubernetesVersion,
        NodeResourceGroup:nodeResourceGroup,
        FQDN:fqdn,
        Location:location
    }" \
    --output table
```

### List Node Pools
```bash
# Show node pools
az aks nodepool list \
    --resource-group $RESOURCE_GROUP_NAME \
    --cluster-name $AKS_CLUSTER_NAME \
    --query "[].{Name:name,Count:count,VmSize:vmSize,Mode:mode}" \
    --output table
```

### Check Nodes
```bash
# Get cluster credentials first
az aks get-credentials \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --overwrite-existing

# Check nodes
kubectl get nodes
```

Expected output:
```
NAME                                STATUS   ROLES   AGE   VERSION
aks-nodepool1-12345678-vmss000000   Ready    agent   5m    v1.28.x
aks-nodepool1-12345678-vmss000001   Ready    agent   5m    v1.28.x
```

## Step 8: Configure Network Policies (Security)

### Install Calico Network Policy
```bash
# Enable network policy using Calico
az aks update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --network-policy calico
```

### Create Sample Network Policy
```bash
# Create a sample network policy file
cat << EOF > sample-network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-all-ingress
  namespace: default
spec:
  podSelector: {}
  policyTypes:
  - Ingress
EOF

# Apply the policy
kubectl apply -f sample-network-policy.yaml
```

## Step 9: Install Essential Add-ons

### Install Azure Load Balancer Controller
```bash
# Install Azure Load Balancer Controller
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update

helm install ingress-nginx ingress-nginx/ingress-nginx \
    --namespace ingress-system \
    --create-namespace \
    --set controller.service.type=LoadBalancer
```

### Install cert-manager (for TLS certificates)
```bash
# Install cert-manager
helm repo add jetstack https://charts.jetstack.io
helm repo update

kubectl create namespace cert-manager
helm install cert-manager jetstack/cert-manager \
    --namespace cert-manager \
    --version v1.13.0 \
    --set installCRDs=true
```

## Step 10: Test Cluster Functionality

### Deploy Test Application
```bash
# Create test deployment
cat << EOF > test-app.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: test-nginx
  namespace: default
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
  namespace: default
spec:
  selector:
    app: test-nginx
  ports:
  - port: 80
    targetPort: 80
  type: LoadBalancer
EOF

# Deploy test application
kubectl apply -f test-app.yaml
```

### Verify Test Application
```bash
# Check deployment status
kubectl get deployments

# Check pods
kubectl get pods

# Check service (wait for external IP)
kubectl get services
```

### Clean Up Test Resources
```bash
# Remove test application
kubectl delete -f test-app.yaml
rm test-app.yaml
```

## Step 11: Get Cluster Information for Cloud Rigger

### Collect Essential Information
```bash
# Get cluster endpoint
AKS_CLUSTER_FQDN=$(az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query fqdn \
    --output tsv)

# Get kubeconfig location
KUBECONFIG_PATH="$HOME/.kube/config"

# Get node resource group
NODE_RESOURCE_GROUP=$(az aks show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --query nodeResourceGroup \
    --output tsv)

# Display information
cat << EOF
AKS Cluster Information for Cloud Rigger:
==========================================
Cluster Name: $AKS_CLUSTER_NAME
Resource Group: $RESOURCE_GROUP_NAME  
Cluster FQDN: $AKS_CLUSTER_FQDN
Node Resource Group: $NODE_RESOURCE_GROUP
Kubeconfig Path: $KUBECONFIG_PATH
Subnet ID: $AKS_SUBNET_ID
Location: $LOCATION
EOF
```

## Step 12: Configure RBAC (Role-Based Access Control)

### Create Service Account for Cloud Rigger
```bash
# Create namespace for Cloud Rigger
kubectl create namespace cloud-rigger

# Create service account
kubectl create serviceaccount cloud-rigger-sa --namespace cloud-rigger

# Create cluster role binding (admin access for migration)
kubectl create clusterrolebinding cloud-rigger-admin \
    --clusterrole=cluster-admin \
    --serviceaccount=cloud-rigger:cloud-rigger-sa
```

### Get Service Account Token (for programmatic access)
```bash
# Create service account token secret
cat << EOF > cloud-rigger-token.yaml
apiVersion: v1
kind: Secret
metadata:
  name: cloud-rigger-token
  namespace: cloud-rigger
  annotations:
    kubernetes.io/service-account.name: cloud-rigger-sa
type: kubernetes.io/service-account-token
EOF

kubectl apply -f cloud-rigger-token.yaml

# Get the token
kubectl get secret cloud-rigger-token -n cloud-rigger -o jsonpath='{.data.token}' | base64 --decode
```

## Security Best Practices

### Enable Azure Active Directory Integration
```bash
# Enable Azure AD integration (for user authentication)
az aks update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --enable-aad \
    --aad-admin-group-object-ids "your-admin-group-id"
```

### Enable Secret Store CSI Driver
```bash
# Enable Azure Key Vault integration
az aks enable-addons \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --addons azure-keyvault-secrets-provider
```

## Cost Optimization

### Use Spot Instances for Development
```bash
# Create spot instance node pool
az aks nodepool add \
    --resource-group $RESOURCE_GROUP_NAME \
    --cluster-name $AKS_CLUSTER_NAME \
    --name "spotpool" \
    --priority Spot \
    --eviction-policy Delete \
    --spot-max-price -1 \
    --node-count 1 \
    --node-vm-size "Standard_D2s_v3"
```

### Auto-shutdown for Development Clusters
```bash
# Enable auto-shutdown (Azure DevTest Labs feature)
az aks update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --enable-cluster-autoscaler \
    --min-count 0 \
    --max-count 3
```

## Troubleshooting Common Issues

### Issue: Cluster Creation Fails
**Check subscription quotas**:
```bash
az vm list-usage --location $LOCATION --query "[?contains(name.value, 'standardDSv3Family')]"
```

### Issue: Nodes Not Ready
**Check node status**:
```bash
kubectl describe nodes
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Issue: Cannot Connect to Cluster
**Re-download credentials**:
```bash
az aks get-credentials \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --overwrite-existing --admin
```

## AKS Information to Record

**Critical information for Cloud Rigger:**

```
AKS Cluster Configuration:
- Cluster Name: aks-cloudrigger-dev
- Resource Group: rg-cloudrigger-dev
- Cluster FQDN: aks-cloudrigger-dev-rg-cloudrigger-dev-abc123.hcp.eastus.azmk8s.io
- Subnet ID: /subscriptions/xxx/resourceGroups/rg-cloudrigger-dev/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-dev/subnets/snet-aks
- kubeconfig Path: ~/.kube/config
- Location: eastus
```

## Next Steps

✅ **AKS Cluster Created Successfully**

Now you're ready to proceed to [kubectl & kubeconfig](07-kubectl-kubeconfig.md) to configure cluster access tools.

## Quick Reference Commands

```bash
# AKS cluster management
az aks create --resource-group RG --name NAME --node-count COUNT
az aks show --resource-group RG --name NAME
az aks get-credentials --resource-group RG --name NAME
az aks update --resource-group RG --name NAME --enable-cluster-autoscaler
az aks delete --resource-group RG --name NAME

# Node pool management
az aks nodepool add --cluster-name CLUSTER --name POOL --node-count COUNT
az aks nodepool list --cluster-name CLUSTER --resource-group RG
az aks nodepool delete --cluster-name CLUSTER --name POOL --resource-group RG

# Cluster operations
kubectl get nodes
kubectl get pods --all-namespaces
kubectl cluster-info
```

---
**Next**: [kubectl & kubeconfig](07-kubectl-kubeconfig.md)