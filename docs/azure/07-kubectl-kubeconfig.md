# kubectl and kubeconfig Setup for Azure AKS

This guide covers setting up kubectl and managing kubeconfig files to connect to your AKS cluster, which is essential for Cloud Rigger workload migration.

## Understanding kubectl and kubeconfig

### What is kubectl?
kubectl is the command-line tool for interacting with Kubernetes clusters. Think of it as your "remote control" for Kubernetes.

### What is kubeconfig?
kubeconfig is a configuration file that contains:
- **Cluster information**: API server endpoints, certificates
- **User credentials**: Authentication tokens, certificates
- **Contexts**: Combinations of cluster, user, and namespace

## Step 1: Verify kubectl Installation

### Check if kubectl is Already Installed
```bash
# Check kubectl version
kubectl version --client
```

If you see version information, kubectl is installed. If not, install it:

### Install kubectl via Azure CLI
```bash
# Install kubectl using Azure CLI (recommended)
az aks install-cli

# Verify installation
kubectl version --client
```

### Manual kubectl Installation (Alternative)

#### Linux
```bash
# Download latest stable version
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Make it executable
chmod +x kubectl

# Move to PATH
sudo mv kubectl /usr/local/bin/

# Verify installation
kubectl version --client
```

#### macOS
```bash
# Using Homebrew
brew install kubectl

# Or download directly
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/darwin/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

#### Windows
```powershell
# Using Chocolatey
choco install kubernetes-cli

# Or using Scoop
scoop install kubectl
```

## Step 2: Get AKS Credentials

### Download Cluster Credentials
```bash
# Set variables from previous steps
export RESOURCE_GROUP_NAME="rg-cloudrigger-dev"
export AKS_CLUSTER_NAME="aks-cloudrigger-dev"

# Download and configure credentials
az aks get-credentials \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $AKS_CLUSTER_NAME \
    --overwrite-existing
```

This command:
- Downloads cluster certificates and configuration
- Updates your kubeconfig file (`~/.kube/config`)
- Sets the new cluster as the current context

### Verify Connection
```bash
# Test connection to cluster
kubectl cluster-info

# List nodes
kubectl get nodes

# List all pods across namespaces
kubectl get pods --all-namespaces
```

Expected output:
```
NAME                                STATUS   ROLES   AGE   VERSION
aks-nodepool1-12345678-vmss000000   Ready    agent   1h    v1.28.x
aks-nodepool1-12345678-vmss000001   Ready    agent   1h    v1.28.x
```

## Step 3: Understand Your kubeconfig File

### Locate kubeconfig File
```bash
# Default location
echo $KUBECONFIG
# If empty, default is ~/.kube/config

# View kubeconfig content
kubectl config view
```

### kubeconfig Structure
```yaml
apiVersion: v1
kind: Config
clusters:
- cluster:
    certificate-authority-data: <base64-encoded-ca-cert>
    server: https://aks-cluster-dns.hcp.eastus.azmk8s.io:443
  name: aks-cloudrigger-dev
contexts:
- context:
    cluster: aks-cloudrigger-dev
    user: clusterUser_rg-cloudrigger-dev_aks-cloudrigger-dev
  name: aks-cloudrigger-dev
current-context: aks-cloudrigger-dev
users:
- name: clusterUser_rg-cloudrigger-dev_aks-cloudrigger-dev
  user:
    exec:
      apiVersion: client.authentication.k8s.io/v1beta1
      command: kubelogin
      args:
      - get-token
      - --environment
      - AzurePublicCloud
      - --server-id
      - <server-id>
      - --client-id
      - <client-id>
      - --tenant-id
      - <tenant-id>
```

## Step 4: Manage Multiple Clusters

### View Available Contexts
```bash
# List all configured contexts
kubectl config get-contexts
```

### Switch Between Clusters
```bash
# Switch to different context
kubectl config use-context CONTEXT_NAME

# View current context
kubectl config current-context
```

### Add Another AKS Cluster
```bash
# Add production cluster credentials
az aks get-credentials \
    --resource-group "rg-cloudrigger-prod" \
    --name "aks-cloudrigger-prod" \
    --context "aks-prod"

# Switch between dev and prod
kubectl config use-context "aks-cloudrigger-dev"  # Development
kubectl config use-context "aks-prod"             # Production
```

## Step 5: Set Up kubectl Auto-completion

### Bash Auto-completion
```bash
# Install bash-completion (if not already installed)
# Ubuntu/Debian
sudo apt-get install bash-completion

# CentOS/RHEL
sudo yum install bash-completion

# Add to your .bashrc
echo 'source <(kubectl completion bash)' >> ~/.bashrc
echo 'alias k=kubectl' >> ~/.bashrc
echo 'complete -F __start_kubectl k' >> ~/.bashrc

# Reload shell
source ~/.bashrc
```

### Zsh Auto-completion
```bash
# Add to your .zshrc
echo 'source <(kubectl completion zsh)' >> ~/.zshrc
echo 'alias k=kubectl' >> ~/.zshrc
echo 'complete -F __start_kubectl k' >> ~/.zshrc

# Reload shell
source ~/.zshrc
```

### PowerShell Auto-completion
```powershell
# Add to PowerShell profile
kubectl completion powershell | Out-String | Invoke-Expression
```

## Step 6: Configure kubectl for Cloud Rigger

### Create Cloud Rigger Namespace
```bash
# Create dedicated namespace
kubectl create namespace cloud-rigger

# Set as default namespace for convenience
kubectl config set-context --current --namespace=cloud-rigger
```

### Create Service Account for Cloud Rigger
```bash
# Create service account
kubectl create serviceaccount cloud-rigger-sa --namespace cloud-rigger

# Create cluster role binding (full access for migration operations)
kubectl create clusterrolebinding cloud-rigger-admin \
    --clusterrole=cluster-admin \
    --serviceaccount=cloud-rigger:cloud-rigger-sa
```

### Generate Service Account kubeconfig
```bash
# Create a separate kubeconfig for Cloud Rigger service account
cat << 'EOF' > create-service-account-kubeconfig.sh
#!/bin/bash

NAMESPACE="cloud-rigger"
SERVICE_ACCOUNT="cloud-rigger-sa"
KUBECONFIG_FILE="cloud-rigger-kubeconfig.yaml"

# Get service account token
SECRET_NAME=$(kubectl get serviceaccount $SERVICE_ACCOUNT -n $NAMESPACE -o jsonpath='{.secrets[0].name}')
TOKEN=$(kubectl get secret $SECRET_NAME -n $NAMESPACE -o jsonpath='{.data.token}' | base64 --decode)

# Get cluster information
CLUSTER_NAME=$(kubectl config view --minify -o jsonpath='{.clusters[0].name}')
CLUSTER_SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
CLUSTER_CA=$(kubectl config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}')

# Create kubeconfig file
cat > $KUBECONFIG_FILE << EOL
apiVersion: v1
kind: Config
clusters:
- cluster:
    certificate-authority-data: $CLUSTER_CA
    server: $CLUSTER_SERVER
  name: $CLUSTER_NAME
contexts:
- context:
    cluster: $CLUSTER_NAME
    namespace: $NAMESPACE
    user: $SERVICE_ACCOUNT
  name: $SERVICE_ACCOUNT@$CLUSTER_NAME
current-context: $SERVICE_ACCOUNT@$CLUSTER_NAME
users:
- name: $SERVICE_ACCOUNT
  user:
    token: $TOKEN
EOL

echo "kubeconfig file created: $KUBECONFIG_FILE"
EOF

# Make executable and run
chmod +x create-service-account-kubeconfig.sh
./create-service-account-kubeconfig.sh
```

### Test Service Account kubeconfig
```bash
# Test the generated kubeconfig
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes

# Test permissions
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml auth can-i create deployments
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml auth can-i create services
```

## Step 7: Set Up kubeconfig Security

### Secure kubeconfig File Permissions
```bash
# Set secure permissions on kubeconfig files
chmod 600 ~/.kube/config
chmod 600 cloud-rigger-kubeconfig.yaml

# Verify permissions
ls -la ~/.kube/config
ls -la cloud-rigger-kubeconfig.yaml
```

### Backup kubeconfig Files
```bash
# Create backup directory
mkdir -p ~/kubeconfig-backups

# Backup main kubeconfig
cp ~/.kube/config ~/kubeconfig-backups/config-$(date +%Y%m%d)

# Backup Cloud Rigger kubeconfig
cp cloud-rigger-kubeconfig.yaml ~/kubeconfig-backups/cloud-rigger-kubeconfig-$(date +%Y%m%d).yaml
```

## Step 8: Install Useful kubectl Plugins

### Install krew (kubectl plugin manager)
```bash
# Install krew
(
  set -x; cd "$(mktemp -d)" &&
  OS="$(uname | tr '[:upper:]' '[:lower:]')" &&
  ARCH="$(uname -m | sed -e 's/x86_64/amd64/' -e 's/\(arm\)\(64\)\?.*/\1\2/' -e 's/aarch64$/arm64/')" &&
  KREW="krew-${OS}_${ARCH}" &&
  curl -fsSLO "https://github.com/kubernetes-sigs/krew/releases/latest/download/${KREW}.tar.gz" &&
  tar zxvf "${KREW}.tar.gz" &&
  ./"${KREW}" install krew
)

# Add to PATH
echo 'export PATH="${KREW_ROOT:-$HOME/.krew}/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Install Useful Plugins
```bash
# Update plugin index
kubectl krew update

# Install useful plugins
kubectl krew install ctx       # Switch contexts easily
kubectl krew install ns        # Switch namespaces easily
kubectl krew install tree      # Show resources in tree format
kubectl krew install tail      # Tail logs from multiple pods
kubectl krew install whoami    # Show current user info
```

## Step 9: Test Complete Setup

### Comprehensive Connection Test
```bash
# Test cluster connectivity
echo "=== Cluster Info ==="
kubectl cluster-info

echo -e "\n=== Node Status ==="
kubectl get nodes -o wide

echo -e "\n=== System Pods ==="
kubectl get pods -n kube-system

echo -e "\n=== Current Context ==="
kubectl config current-context

echo -e "\n=== Available Contexts ==="
kubectl config get-contexts

echo -e "\n=== User Permissions ==="
kubectl auth can-i create deployments
kubectl auth can-i create services
kubectl auth can-i get pods

echo -e "\n=== Cloud Rigger Namespace ==="
kubectl get namespace cloud-rigger
kubectl get serviceaccount -n cloud-rigger
```

## Step 10: Document kubeconfig Information

### Generate Configuration Summary
```bash
# Create summary file for Cloud Rigger
cat << EOF > aks-kubeconfig-info.txt
AKS kubectl and kubeconfig Configuration
=======================================

Cluster Information:
- Cluster Name: $AKS_CLUSTER_NAME
- Resource Group: $RESOURCE_GROUP_NAME
- Context Name: $(kubectl config current-context)
- Server: $(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')

kubeconfig Files:
- Main kubeconfig: ~/.kube/config
- Cloud Rigger kubeconfig: $(pwd)/cloud-rigger-kubeconfig.yaml

Service Account:
- Namespace: cloud-rigger
- Service Account: cloud-rigger-sa
- Permissions: cluster-admin

Verification Commands:
kubectl cluster-info
kubectl get nodes
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes

Generated on: $(date)
EOF

cat aks-kubeconfig-info.txt
```

## Troubleshooting Common Issues

### Issue: "Unable to connect to the server"
**Solutions**:
```bash
# Check if cluster is running
az aks show --resource-group $RESOURCE_GROUP_NAME --name $AKS_CLUSTER_NAME --query provisioningState

# Re-download credentials
az aks get-credentials --resource-group $RESOURCE_GROUP_NAME --name $AKS_CLUSTER_NAME --overwrite-existing

# Check network connectivity
ping $(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}' | sed 's|https://||' | sed 's|:443||')
```

### Issue: "Forbidden" or Authentication Errors
**Solutions**:
```bash
# Check current user
kubectl auth whoami

# Get admin credentials
az aks get-credentials --resource-group $RESOURCE_GROUP_NAME --name $AKS_CLUSTER_NAME --admin --overwrite-existing

# Check Azure authentication
az account show
```

### Issue: Multiple kubeconfig Contexts Confusion
**Solutions**:
```bash
# List all contexts
kubectl config get-contexts

# Set default context
kubectl config use-context CORRECT_CONTEXT_NAME

# Rename context for clarity
kubectl config rename-context OLD_NAME NEW_NAME
```

### Issue: kubeconfig File Corruption
**Solutions**:
```bash
# Restore from backup
cp ~/kubeconfig-backups/config-YYYYMMDD ~/.kube/config

# Or re-download from Azure
az aks get-credentials --resource-group $RESOURCE_GROUP_NAME --name $AKS_CLUSTER_NAME --overwrite-existing
```

## kubeconfig Information for Cloud Rigger

**Critical information to provide to Cloud Rigger:**

```
kubectl and kubeconfig Configuration:
- Main kubeconfig path: ~/.kube/config
- Cloud Rigger kubeconfig path: ./cloud-rigger-kubeconfig.yaml
- Cluster context: aks-cloudrigger-dev
- Service account: cloud-rigger-sa
- Namespace: cloud-rigger
```

## Next Steps

✅ **kubectl and kubeconfig Configured Successfully**

Now you're ready to proceed to [Cloud Rigger Integration](08-cloud-rigger-integration.md) to connect your AKS cluster to Cloud Rigger.

## Quick Reference Commands

```bash
# kubeconfig management
kubectl config view                           # View current config
kubectl config get-contexts                   # List all contexts
kubectl config current-context               # Show current context
kubectl config use-context CONTEXT           # Switch context
kubectl config set-context --current --namespace=NS  # Set default namespace

# Cluster operations
kubectl cluster-info                          # Show cluster info
kubectl get nodes                            # List nodes
kubectl get pods --all-namespaces            # List all pods
kubectl auth can-i VERB RESOURCE             # Check permissions
kubectl auth whoami                           # Show current user

# Azure-specific
az aks get-credentials --resource-group RG --name CLUSTER  # Download credentials
az aks get-credentials --admin                             # Get admin credentials
```

---
**Next**: [Cloud Rigger Integration](08-cloud-rigger-integration.md)