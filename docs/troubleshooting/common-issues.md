# Common Cloud Rigger Issues and Solutions

This guide covers common problems you might encounter when setting up and using Cloud Rigger, along with their solutions.

## Installation and Setup Issues

### Issue: Cloud Rigger Installation Fails
**Symptoms**: `pip install` fails or command not found after installation

**Solutions**:
```bash
# Check Python version (requires 3.8+)
python --version

# Use virtual environment
python -m venv cloud-rigger-env
source cloud-rigger-env/bin/activate  # Linux/macOS
# or
cloud-rigger-env\Scripts\activate  # Windows

# Install in virtual environment
pip install --upgrade pip
pip install -e /path/to/cloud-rigger

# Verify installation
cloud-rigger --version
```

### Issue: Missing Dependencies
**Symptoms**: ImportError when running Cloud Rigger commands

**Solutions**:
```bash
# Install all required dependencies
pip install kubernetes azure-mgmt-containerservice azure-identity boto3

# For Azure
pip install azure-cli azure-mgmt-resource

# For AWS
pip install awscli boto3

# Verify imports work
python -c "import kubernetes, azure, boto3; print('All dependencies available')"
```

## Authentication and Permissions Issues

### Issue: "Authentication Failed" or "Access Denied"
**Symptoms**: Cannot connect to cloud providers or clusters

**Azure Solutions**:
```bash
# Re-authenticate with Azure
az login
az account show

# Check subscription access
az account list --output table

# Verify resource group permissions
az role assignment list --assignee $(az account show --query user.name -o tsv)
```

**AWS Solutions**:
```bash
# Check AWS credentials
aws sts get-caller-identity

# Verify credentials configuration
aws configure list

# Test permissions
aws eks list-clusters
aws ec2 describe-vpcs
```

### Issue: Kubernetes Cluster Access Denied
**Symptoms**: kubectl commands fail with authentication errors

**Solutions**:
```bash
# Azure AKS
az aks get-credentials --resource-group RG_NAME --name CLUSTER_NAME --overwrite-existing

# AWS EKS
aws eks update-kubeconfig --region REGION --name CLUSTER_NAME

# Test cluster access
kubectl get nodes
kubectl cluster-info

# Check kubeconfig
kubectl config view --minify
kubectl config get-contexts
```

## Network and Connectivity Issues

### Issue: Cannot Connect to Kubernetes API Server
**Symptoms**: Timeouts or connection refused errors

**Solutions**:
```bash
# Check cluster status
# Azure
az aks show --resource-group RG_NAME --name CLUSTER_NAME --query provisioningState

# AWS
aws eks describe-cluster --name CLUSTER_NAME --query 'cluster.status'

# Test network connectivity
kubectl cluster-info
kubectl get nodes

# Check firewall/security groups
# Ensure your IP is allowed to access the API server
```

### Issue: DNS Resolution Problems
**Symptoms**: Services cannot resolve each other, external DNS fails

**Solutions**:
```bash
# Test DNS from within cluster
kubectl run -it --rm debug --image=busybox --restart=Never -- nslookup kubernetes.default

# Check CoreDNS pods
kubectl get pods -n kube-system -l k8s-app=kube-dns

# Check DNS configuration
kubectl get configmap coredns -n kube-system -o yaml

# Restart CoreDNS if needed
kubectl rollout restart deployment/coredns -n kube-system
```

## Workload Migration Issues

### Issue: Workload Discovery Fails
**Symptoms**: Cloud Rigger cannot find or extract workloads

**Solutions**:
```bash
# Verify kubectl access with correct kubeconfig
kubectl --kubeconfig=/path/to/kubeconfig get pods -A

# Check if workload exists
kubectl get deployments,services,configmaps,secrets -n NAMESPACE

# Verify workload labels
kubectl get deployment WORKLOAD_NAME -n NAMESPACE --show-labels

# Test with simple workload first
kubectl create deployment test-nginx --image=nginx -n default
cloud-rigger discover-workload --environment ENV --cluster CLUSTER --workload test-nginx --namespace default
```

### Issue: Cross-Provider Migration Fails
**Symptoms**: Migration between AWS and Azure fails with compatibility errors

**Solutions**:
```bash
# Run dry-run first to see issues
cloud-rigger migrate-workload \
    --workload WORKLOAD_NAME \
    --source-env SOURCE_ENV \
    --target-env TARGET_ENV \
    --dry-run

# Check transformation issues
# Common problems:
# - Storage class incompatibilities (gp2 vs managed-premium)
# - Load balancer annotation differences
# - Ingress controller differences

# Fix storage classes
kubectl patch pvc PVC_NAME -p '{"spec":{"storageClassName":"managed-premium"}}'

# Update service annotations for target provider
kubectl annotate service SERVICE_NAME service.beta.kubernetes.io/aws-load-balancer-type-
kubectl annotate service SERVICE_NAME service.beta.kubernetes.io/azure-load-balancer-internal=true
```

### Issue: Persistent Volume Migration Fails
**Symptoms**: PVCs fail to bind in target cluster

**Solutions**:
```bash
# List available storage classes in target cluster
kubectl get storageclass

# Create compatible storage class if needed
# Azure example:
cat << EOF | kubectl apply -f -
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: managed-premium-retain
provisioner: disk.csi.azure.com
parameters:
  skuName: Premium_LRS
reclaimPolicy: Retain
allowVolumeExpansion: true
EOF

# AWS example:
cat << EOF | kubectl apply -f -
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3-retain
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
reclaimPolicy: Retain
allowVolumeExpansion: true
EOF
```

## Configuration Issues

### Issue: Invalid Environment Configuration
**Symptoms**: Cloud Rigger rejects environment or cluster configuration

**Solutions**:
```bash
# Validate environment configuration
cloud-rigger validate-migration --source-env ENV1 --target-env ENV2

# Check resource IDs format
# Azure VNet ID format: /subscriptions/SUB_ID/resourceGroups/RG_NAME/providers/Microsoft.Network/virtualNetworks/VNET_NAME
# AWS VPC ID format: vpc-1234567890abcdef0

# Verify subnet existence
# Azure
az network vnet subnet show --vnet-name VNET_NAME --resource-group RG_NAME --name SUBNET_NAME

# AWS
aws ec2 describe-subnets --subnet-ids subnet-1234567890abcdef0
```

### Issue: kubeconfig File Problems
**Symptoms**: Cannot parse kubeconfig or cluster access fails

**Solutions**:
```bash
# Validate kubeconfig syntax
kubectl config view --kubeconfig=/path/to/kubeconfig

# Test kubeconfig
kubectl --kubeconfig=/path/to/kubeconfig get nodes

# Regenerate kubeconfig if corrupted
# Azure
az aks get-credentials --resource-group RG_NAME --name CLUSTER_NAME --file /path/to/new-kubeconfig

# AWS
aws eks update-kubeconfig --region REGION --name CLUSTER_NAME --kubeconfig /path/to/new-kubeconfig

# Check file permissions
ls -la ~/.kube/config
chmod 600 ~/.kube/config
```

## Performance and Resource Issues

### Issue: Migration is Very Slow
**Symptoms**: Workload migration takes much longer than expected

**Solutions**:
```bash
# Check cluster resource usage
kubectl top nodes
kubectl top pods -A

# Monitor network usage
kubectl get events --sort-by=.metadata.creationTimestamp

# Increase migration parallelism (if supported)
# Check Cloud Rigger configuration options

# Verify cluster has sufficient resources
kubectl describe nodes
```

### Issue: Out of Memory or CPU Resources
**Symptoms**: Pods fail to schedule or get evicted

**Solutions**:
```bash
# Check resource usage
kubectl top nodes
kubectl top pods -A

# Check pod resource requests/limits
kubectl describe pod POD_NAME

# Scale cluster if needed
# Azure
az aks scale --resource-group RG_NAME --name CLUSTER_NAME --node-count 5

# AWS
aws eks update-nodegroup-config --cluster-name CLUSTER_NAME --nodegroup-name NODEGROUP_NAME --scaling-config minSize=3,maxSize=10,desiredSize=5
```

## Service-Specific Issues

### Issue: Load Balancer Service Fails
**Symptoms**: External IP remains pending or connection fails

**Azure Solutions**:
```bash
# Check Azure Load Balancer Controller
kubectl get pods -n kube-system -l app=cloud-controller-manager

# Verify service configuration
kubectl describe service SERVICE_NAME

# Check for quota limits
az vm list-usage --location REGION --query "[?contains(name.value, 'Public')]"
```

**AWS Solutions**:
```bash
# Install AWS Load Balancer Controller if not present
helm install aws-load-balancer-controller eks/aws-load-balancer-controller -n kube-system

# Check controller logs
kubectl logs -n kube-system deployment/aws-load-balancer-controller

# Verify service annotations
kubectl get service SERVICE_NAME -o yaml
```

### Issue: Ingress Not Working
**Symptoms**: External traffic cannot reach applications through ingress

**Solutions**:
```bash
# Check ingress controller
kubectl get pods -n ingress-system  # or kube-system

# Verify ingress resource
kubectl describe ingress INGRESS_NAME

# Check ingress class
kubectl get ingressclass

# Test ingress controller
kubectl port-forward -n ingress-system service/ingress-nginx-controller 8080:80
```

## Debugging Commands

### General Debugging
```bash
# Get cluster information
kubectl cluster-info dump

# Check all system pods
kubectl get pods -A --field-selector=status.phase!=Running

# View recent events
kubectl get events --sort-by=.metadata.creationTimestamp --all-namespaces

# Check node conditions
kubectl describe nodes
```

### Cloud Rigger Specific Debugging
```bash
# Enable verbose logging (if supported)
cloud-rigger --verbose migrate-workload ...

# Check Cloud Rigger configuration
cloud-rigger list-clusters --output json

# Validate specific environment
cloud-rigger validate-migration --source-env ENV --target-env ENV
```

### Log Collection
```bash
# Collect kubectl logs
kubectl logs -n NAMESPACE POD_NAME --previous > pod-logs.txt

# Collect events
kubectl get events --all-namespaces --sort-by=.metadata.creationTimestamp > events.txt

# Collect cluster info
kubectl cluster-info dump > cluster-info.txt

# Collect node information
kubectl describe nodes > nodes.txt
```

## Getting Additional Help

### Documentation and Resources
- Cloud Rigger GitHub Issues: [Report bugs and feature requests]
- Kubernetes Documentation: https://kubernetes.io/docs/
- Azure AKS Documentation: https://docs.microsoft.com/en-us/azure/aks/
- AWS EKS Documentation: https://docs.aws.amazon.com/eks/

### Community Support
- Kubernetes Slack: #kubernetes-users
- Azure Community: #azure-kubernetes-service
- AWS Community: #amazon-eks

### Escalation Process
1. Check this troubleshooting guide
2. Search existing GitHub issues
3. Collect debugging information
4. Create detailed issue report with:
   - Environment details
   - Exact error messages
   - Steps to reproduce
   - Debugging logs

---

💡 **Remember**: When reporting issues, always include the Cloud Rigger version, cloud provider details, and exact error messages to help with troubleshooting.