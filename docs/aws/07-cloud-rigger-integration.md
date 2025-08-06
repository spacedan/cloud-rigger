# Cloud Rigger Integration for AWS

This guide covers connecting your AWS EKS cluster to Cloud Rigger for workload migration capabilities.

## Prerequisites Checklist

Before integrating with Cloud Rigger, ensure you have completed all previous steps:

✅ **AWS Account Setup**: Active account with billing alerts  
✅ **CLI Installation**: AWS CLI, eksctl, and kubectl installed  
✅ **IAM Setup**: Service roles and user permissions configured  
✅ **VPC Setup**: VPC and subnets created with proper CIDR blocks  
✅ **EKS Cluster**: Running EKS cluster with accessible nodes  
✅ **kubectl Setup**: Can connect to cluster and run commands  

## Step 1: Collect Required Information

### Gather AWS Environment Details
```bash
# Set your variables (replace with your actual values)
export CLUSTER_NAME="cloudrigger-dev-cluster"
export AWS_REGION="us-east-1"
export VPC_ID="vpc-0123456789abcdef0"
export SUBNET_IDS="subnet-0123456789abcdef0,subnet-0fedcba9876543210"

# Get AWS Account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Get EKS Cluster Details
EKS_CLUSTER_ENDPOINT=$(aws eks describe-cluster \
    --name $CLUSTER_NAME \
    --region $AWS_REGION \
    --query 'cluster.endpoint' \
    --output text)

EKS_CLUSTER_ARN=$(aws eks describe-cluster \
    --name $CLUSTER_NAME \
    --region $AWS_REGION \
    --query 'cluster.arn' \
    --output text)

# Display collected information
cat << EOF
AWS Environment Information for Cloud Rigger:
============================================
Account ID: $AWS_ACCOUNT_ID
Region: $AWS_REGION
VPC ID: $VPC_ID
Subnet IDs: $SUBNET_IDS
EKS Cluster Name: $CLUSTER_NAME
EKS Cluster Endpoint: $EKS_CLUSTER_ENDPOINT
EKS Cluster ARN: $EKS_CLUSTER_ARN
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
pip install boto3 kubernetes
```

## Step 3: Create Cloud Rigger Configuration

### Python API Integration
Create a Python script to configure Cloud Rigger with your AWS environment:

```python
#!/usr/bin/env python3
"""
Cloud Rigger AWS Integration Script
"""

from cloud_rigger import (
    MigrationManager, AccountConfig, NetworkConfig, CloudProviderType
)

def setup_aws_environment():
    """Set up AWS environment in Cloud Rigger"""
    
    # Initialize migration manager
    manager = MigrationManager()
    
    # Configure AWS account
    aws_account = AccountConfig(
        account_id="YOUR_AWS_ACCOUNT_ID",  # Replace with actual account ID
        region="us-east-1"  # Replace with your region
    )
    
    # Configure AWS network (using existing VPC and subnets)
    aws_network = NetworkConfig(
        vpc_id="YOUR_VPC_ID",  # Replace with actual VPC ID
        subnet_ids=["subnet-123", "subnet-456"]  # Replace with actual subnet IDs
    )
    
    # Add AWS environment to Cloud Rigger
    aws_env = manager.add_environment(
        name="aws-dev",
        provider_type=CloudProviderType.AWS,
        account_config=aws_account,
        network_config=aws_network
    )
    
    print(f"✅ Added AWS environment: {aws_env.name}")
    
    # Add EKS cluster to environment
    eks_cluster = manager.add_cluster(
        environment_name="aws-dev",
        cluster_name="eks-cluster",  # Replace with your cluster name
        existing_cluster_endpoint="YOUR_CLUSTER_ENDPOINT",  # Replace with actual endpoint
        kubeconfig_path="/home/user/.kube/config"  # Replace with actual path
    )
    
    print(f"✅ Added EKS cluster: {eks_cluster.name}")
    
    # Validate the setup
    validation = manager.validate_migration_path(
        source_environment="aws-dev",
        source_cluster="eks-cluster",
        target_environment="aws-dev",  # Same environment for testing
        target_cluster="eks-cluster"
    )
    
    if validation["valid"]:
        print("✅ Cloud Rigger setup validation successful!")
    else:
        print(f"❌ Validation issues: {validation['issues']}")
    
    return manager

if __name__ == "__main__":
    manager = setup_aws_environment()
    
    # Display summary
    summary = manager.get_migration_summary()
    print("\n📊 Environment Summary:")
    print(f"   Environments: {len(summary['environments'])}")
    print(f"   Total clusters: {summary['total_clusters']}")
    print(f"   Providers: {summary['provider_distribution']}")
```

Save this as `setup-aws-cloudrigger.py` and update the placeholders with your actual values.

## Step 4: Configure Using CLI

### Add AWS Environment
```bash
# Add AWS environment using Cloud Rigger CLI
cloud-rigger add-environment \
    --provider aws \
    --name "aws-dev" \
    --account-id "$AWS_ACCOUNT_ID" \
    --region "$AWS_REGION" \
    --vpc-id "$VPC_ID" \
    --subnet-ids "$SUBNET_IDS"
```

### Add EKS Cluster
```bash
# Add EKS cluster to the environment
cloud-rigger add-cluster \
    --environment "aws-dev" \
    --name "$CLUSTER_NAME" \
    --endpoint "$EKS_CLUSTER_ENDPOINT" \
    --kubeconfig "$HOME/.kube/config"
```

### Validate Configuration
```bash
# List configured environments and clusters
cloud-rigger list-clusters

# Validate migration path (self-test)
cloud-rigger validate-migration \
    --source-env "aws-dev" \
    --source-cluster "$CLUSTER_NAME" \
    --target-env "aws-dev" \
    --target-cluster "$CLUSTER_NAME"
```

## Step 5: Test Workload Discovery

### Deploy Test Application
```bash
# Create test namespace
kubectl create namespace test-workload

# Deploy test application with AWS-specific configurations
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
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "nlb"
    service.beta.kubernetes.io/aws-load-balancer-backend-protocol: "http"
spec:
  selector:
    app: test-nginx
  ports:
  - port: 80
    targetPort: 80
  type: LoadBalancer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: test-storage
  namespace: test-workload
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: gp3
  resources:
    requests:
      storage: 10Gi
EOF
```

### Test Workload Discovery
```bash
# Test workload discovery using Cloud Rigger CLI
cloud-rigger discover-workload \
    --environment "aws-dev" \
    --cluster "$CLUSTER_NAME" \
    --workload "test-nginx" \
    --namespace "test-workload"
```

### Test Workload Migration (Dry Run)
```bash
# Test migration within the same cluster (dry run)
cloud-rigger migrate-workload \
    --workload "test-nginx" \
    --namespace "test-workload" \
    --source-env "aws-dev" \
    --source-cluster "$CLUSTER_NAME" \
    --target-env "aws-dev" \
    --target-cluster "$CLUSTER_NAME" \
    --dry-run
```

## Step 6: Create Service Account for Cloud Rigger

### Create Dedicated Service Account
```bash
# Create namespace and service account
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
  resources: ["pods", "services", "configmaps", "secrets", "persistentvolumeclaims", "namespaces"]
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
- apiGroups: ["storage.k8s.io"]
  resources: ["storageclasses", "volumeattachments"]
  verbs: ["get", "list"]
EOF

# Bind role to service account
kubectl create clusterrolebinding cloud-rigger-workload-manager \
    --clusterrole=cloud-rigger-workload-manager \
    --serviceaccount=cloud-rigger-system:cloud-rigger-operator
```

### Generate Service Account Token and kubeconfig
```bash
# Create token secret
cat << EOF | kubectl apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: cloud-rigger-token
  namespace: cloud-rigger-system
  annotations:
    kubernetes.io/service-account.name: cloud-rigger-operator
type: kubernetes.io/service-account-token
EOF

# Wait for token generation
sleep 5

# Generate kubeconfig for Cloud Rigger
CLUSTER_NAME_KUBE=$(kubectl config view --minify -o jsonpath='{.clusters[0].name}')
CLUSTER_SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
CLUSTER_CA=$(kubectl config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}')
TOKEN=$(kubectl get secret cloud-rigger-token -n cloud-rigger-system -o jsonpath='{.data.token}' | base64 --decode)

cat > cloud-rigger-kubeconfig.yaml << EOF
apiVersion: v1
kind: Config
clusters:
- cluster:
    certificate-authority-data: ${CLUSTER_CA}
    server: ${CLUSTER_SERVER}
  name: ${CLUSTER_NAME_KUBE}
contexts:
- context:
    cluster: ${CLUSTER_NAME_KUBE}
    user: cloud-rigger-operator
  name: cloud-rigger-operator@${CLUSTER_NAME_KUBE}
current-context: cloud-rigger-operator@${CLUSTER_NAME_KUBE}
users:
- name: cloud-rigger-operator
  user:
    token: ${TOKEN}
EOF

echo "Service account kubeconfig created: cloud-rigger-kubeconfig.yaml"
```

## Step 7: Multi-Environment Setup (Optional)

If you have multiple AWS environments, configure them:

```bash
# Add staging environment
cloud-rigger add-environment \
    --provider aws \
    --name "aws-staging" \
    --account-id "$AWS_ACCOUNT_ID" \
    --region "$AWS_REGION" \
    --vpc-id "$STAGING_VPC_ID" \
    --subnet-ids "$STAGING_SUBNET_IDS"

cloud-rigger add-cluster \
    --environment "aws-staging" \
    --name "staging-cluster" \
    --endpoint "$STAGING_CLUSTER_ENDPOINT" \
    --kubeconfig "$HOME/.kube/config"

# Test cross-environment migration validation
cloud-rigger validate-migration \
    --source-env "aws-dev" \
    --source-cluster "$CLUSTER_NAME" \
    --target-env "aws-staging" \
    --target-cluster "staging-cluster"
```

## Step 8: Advanced AWS Integrations

### Configure AWS Load Balancer Controller
```bash
# Install AWS Load Balancer Controller for advanced ingress features
curl -o iam_policy.json https://raw.githubusercontent.com/kubernetes-sigs/aws-load-balancer-controller/v2.7.2/docs/install/iam_policy.json

aws iam create-policy \
    --policy-name AWSLoadBalancerControllerIAMPolicy \
    --policy-document file://iam_policy.json

# Associate IAM OIDC provider
eksctl utils associate-iam-oidc-provider --region=$AWS_REGION --cluster=$CLUSTER_NAME --approve

# Create service account
eksctl create iamserviceaccount \
  --cluster=$CLUSTER_NAME \
  --namespace=kube-system \
  --name=aws-load-balancer-controller \
  --role-name AmazonEKSLoadBalancerControllerRole \
  --attach-policy-arn=arn:aws:iam::$AWS_ACCOUNT_ID:policy/AWSLoadBalancerControllerIAMPolicy \
  --approve

# Install the controller using Helm
helm repo add eks https://aws.github.io/eks-charts
helm repo update
helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=$CLUSTER_NAME \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller

rm iam_policy.json
```

### Configure EBS CSI Driver for Persistent Volumes
```bash
# Enable EBS CSI driver add-on
aws eks create-addon \
    --cluster-name $CLUSTER_NAME \
    --addon-name aws-ebs-csi-driver \
    --service-account-role-arn arn:aws:iam::$AWS_ACCOUNT_ID:role/AmazonEKS_EBS_CSI_DriverRole
```

## Step 9: Create Integration Test

### Comprehensive Integration Test
```bash
# Create comprehensive test script
cat << 'EOF' > test-aws-cloud-rigger-integration.sh
#!/bin/bash

echo "🧪 Testing Cloud Rigger AWS Integration"
echo "======================================"

# Test 1: Environment listing
echo "Test 1: List environments"
cloud-rigger list-clusters

# Test 2: AWS cluster connectivity
echo -e "\nTest 2: Test AWS cluster connectivity"
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes

# Test 3: Workload discovery
echo -e "\nTest 3: Test workload discovery"
cloud-rigger discover-workload \
    --environment "aws-dev" \
    --cluster "$CLUSTER_NAME" \
    --workload "test-nginx" \
    --namespace "test-workload" || echo "No test workload found (expected if not deployed)"

# Test 4: Migration validation
echo -e "\nTest 4: Test migration validation"
cloud-rigger validate-migration \
    --source-env "aws-dev" \
    --source-cluster "$CLUSTER_NAME" \
    --target-env "aws-dev" \
    --target-cluster "$CLUSTER_NAME"

# Test 5: AWS-specific features
echo -e "\nTest 5: Test AWS-specific features"
kubectl get storageclass
aws eks describe-cluster --name $CLUSTER_NAME --query 'cluster.status'

echo -e "\n✅ Integration tests completed!"
EOF

chmod +x test-aws-cloud-rigger-integration.sh
./test-aws-cloud-rigger-integration.sh
```

## Step 10: Documentation and Configuration Summary

### Generate Integration Summary
```bash
cat << EOF > aws-cloud-rigger-integration-summary.md
# AWS Cloud Rigger Integration Summary

## Environment Configuration
- **Environment Name**: aws-dev
- **Provider**: AWS
- **Account ID**: $AWS_ACCOUNT_ID
- **Region**: $AWS_REGION
- **VPC ID**: $VPC_ID
- **Subnet IDs**: $SUBNET_IDS

## Cluster Configuration
- **Cluster Name**: $CLUSTER_NAME
- **Cluster Endpoint**: $EKS_CLUSTER_ENDPOINT
- **Cluster ARN**: $EKS_CLUSTER_ARN
- **kubeconfig Path**: ~/.kube/config
- **Service Account kubeconfig**: cloud-rigger-kubeconfig.yaml

## Cloud Rigger Commands
\`\`\`bash
# List environments and clusters
cloud-rigger list-clusters

# Discover workloads
cloud-rigger discover-workload --environment aws-dev --cluster $CLUSTER_NAME --workload WORKLOAD_NAME --namespace NAMESPACE

# Migrate workloads (dry run)
cloud-rigger migrate-workload --workload WORKLOAD_NAME --namespace NAMESPACE --source-env aws-dev --source-cluster $CLUSTER_NAME --target-env TARGET_ENV --target-cluster TARGET_CLUSTER --dry-run
\`\`\`

## AWS-Specific Features
- AWS Load Balancer Controller installed
- EBS CSI Driver enabled
- Service account with proper IAM roles
- Support for AWS-specific annotations and storage classes

## Files Created
- setup-aws-cloudrigger.py
- cloud-rigger-kubeconfig.yaml
- test-aws-cloud-rigger-integration.sh
- aws-cloud-rigger-integration-summary.md

## Next Steps
1. Deploy applications to your EKS cluster
2. Set up additional environments (staging, production)
3. Test workload migrations between environments
4. Configure monitoring and alerting for migrations

Generated on: $(date)
EOF

echo "✅ Integration summary created: aws-cloud-rigger-integration-summary.md"
```

## Troubleshooting Common Issues

### Issue: AWS Authentication Errors
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check AWS profile
aws configure list

# Re-configure if needed
aws configure
```

### Issue: EKS Cluster Access
```bash
# Update kubeconfig
aws eks update-kubeconfig --region $AWS_REGION --name $CLUSTER_NAME

# Test cluster access
kubectl get nodes

# Check cluster status
aws eks describe-cluster --name $CLUSTER_NAME --query 'cluster.status'
```

### Issue: Service Account Permissions
```bash
# Test service account access
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml auth can-i create deployments

# Check cluster role binding
kubectl get clusterrolebinding cloud-rigger-workload-manager -o yaml
```

## Summary

✅ **AWS Environment Configured in Cloud Rigger**  
✅ **EKS Cluster Connected and Accessible**  
✅ **Service Account Created with Proper Permissions**  
✅ **AWS-Specific Features Configured**  
✅ **Workload Discovery and Migration Tested**  
✅ **Integration Validated and Documented**  

Your AWS EKS cluster is now fully integrated with Cloud Rigger and ready for workload migration operations!

## Quick Reference

```bash
# Essential Cloud Rigger commands for AWS
cloud-rigger list-clusters
cloud-rigger discover-workload --environment ENV --cluster CLUSTER --workload NAME --namespace NS
cloud-rigger migrate-workload --workload NAME --source-env ENV1 --target-env ENV2 --dry-run
cloud-rigger validate-migration --source-env ENV1 --target-env ENV2

# Essential AWS/kubectl commands
kubectl get nodes
aws eks describe-cluster --name CLUSTER_NAME
kubectl --kubeconfig=cloud-rigger-kubeconfig.yaml get nodes
aws sts get-caller-identity
```

---

🎉 **Congratulations!** Your AWS environment is now fully configured and ready for Cloud Rigger workload migration!