# Cloud Rigger Prerequisites Documentation

This documentation provides complete step-by-step guides for setting up cloud environments from scratch to work with Cloud Rigger. Whether you're starting with nothing but an internet connection or need to configure existing cloud resources, these guides will walk you through every step.

## 🎯 What You'll Achieve

By following these guides, you'll have:
- A fully configured cloud environment (Azure or AWS)
- A running Kubernetes cluster (AKS or EKS)
- Proper authentication and networking setup
- Everything ready to connect to Cloud Rigger for workload migration

## 📋 Prerequisites Documentation

### Microsoft Azure Setup
Complete guide from Azure account creation to AKS cluster ready for Cloud Rigger:

1. **[Account Setup](azure/01-account-setup.md)** - Create Azure account, subscription management
2. **[CLI Installation](azure/02-cli-installation.md)** - Install Azure CLI and tools
3. **[Authentication](azure/03-authentication.md)** - Set up authentication and permissions
4. **[Resource Group](azure/04-resource-group.md)** - Create and manage resource groups
5. **[Virtual Network](azure/05-virtual-network.md)** - Configure VNet and subnets
6. **[AKS Cluster](azure/06-aks-cluster.md)** - Deploy Azure Kubernetes Service
7. **[kubectl & kubeconfig](azure/07-kubectl-kubeconfig.md)** - Configure cluster access
8. **[Cloud Rigger Integration](azure/08-cloud-rigger-integration.md)** - Connect to Cloud Rigger

### Amazon Web Services Setup
Complete guide from AWS account creation to EKS cluster ready for Cloud Rigger:

1. **[Account Setup](aws/01-account-setup.md)** - Create AWS account, billing setup
2. **[CLI Installation](aws/02-cli-installation.md)** - Install AWS CLI and eksctl
3. **[IAM Setup](aws/03-iam-setup.md)** - Configure users, roles, and permissions
4. **[VPC Setup](aws/04-vpc-setup.md)** - Create VPC and subnet architecture
5. **[EKS Cluster](aws/05-eks-cluster.md)** - Deploy Elastic Kubernetes Service
6. **[kubectl & kubeconfig](aws/06-kubectl-kubeconfig.md)** - Configure cluster access
7. **[Cloud Rigger Integration](aws/07-cloud-rigger-integration.md)** - Connect to Cloud Rigger

### Troubleshooting
When things don't work as expected:

- **[Common Issues](troubleshooting/common-issues.md)** - General problems and solutions
- **[Azure Troubleshooting](troubleshooting/azure-troubleshooting.md)** - Azure-specific issues
- **[AWS Troubleshooting](troubleshooting/aws-troubleshooting.md)** - AWS-specific issues

## 🚀 Quick Start Paths

### I'm Completely New to Cloud
Start here if you've never used cloud services:
1. Choose your provider (Azure or AWS)
2. Follow **ALL** steps in order from account setup through Cloud Rigger integration
3. Budget 2-4 hours for complete setup

### I Have an Existing Cloud Account
If you already have an Azure or AWS account:
1. Skip account setup, start with CLI installation
2. Follow authentication and permission steps carefully
3. Proceed through infrastructure setup

### I Have Existing Infrastructure
If you already have VPC/VNet and want to add Kubernetes:
1. Skip to the Kubernetes cluster deployment section
2. Follow kubectl/kubeconfig setup
3. Jump to Cloud Rigger integration

## 💰 Cost Considerations

### Azure Costs
- **AKS Control Plane**: Free
- **Worker Nodes**: Standard VM pricing (use B2s for testing: ~$30/month)
- **Networking**: Minimal for basic setup
- **Storage**: Standard managed disks

### AWS Costs
- **EKS Control Plane**: $0.10/hour (~$73/month)
- **Worker Nodes**: EC2 pricing (use t3.medium for testing: ~$30/month)
- **Networking**: Data transfer charges apply
- **Storage**: EBS volume costs

**💡 Tip**: Both providers offer free tiers and credits for new accounts. Use these guides to set up minimal configurations for learning and testing.

## 🎯 Cloud Rigger Integration Requirements

To successfully connect to Cloud Rigger, you'll need to collect these details during setup:

### Azure Requirements
- **Subscription ID**: Your Azure subscription identifier
- **Region**: Azure region where resources are deployed
- **VNet ID**: Full resource ID of your virtual network
- **Subnet IDs**: Resource IDs of subnets where AKS is deployed
- **AKS Cluster Name**: Name of your AKS cluster
- **kubeconfig path**: Location of your kubeconfig file

### AWS Requirements
- **Account ID**: Your 12-digit AWS account ID
- **Region**: AWS region where resources are deployed
- **VPC ID**: ID of your VPC (vpc-xxxxxx)
- **Subnet IDs**: IDs of subnets where EKS is deployed
- **EKS Cluster Name**: Name of your EKS cluster
- **kubeconfig path**: Location of your kubeconfig file

## 🔒 Security Best Practices

These guides emphasize security throughout:
- ✅ Principle of least privilege for IAM/RBAC
- ✅ Secure credential storage and rotation
- ✅ Network security with proper subnet isolation
- ✅ Enable logging and monitoring
- ✅ Regular security updates and patches

## 📞 Getting Help

If you encounter issues:
1. Check the troubleshooting section for your specific provider
2. Verify you've followed all prerequisite steps
3. Check Cloud Rigger GitHub issues for known problems
4. Consult cloud provider documentation for latest updates

## 📝 Documentation Conventions

Throughout these guides:
- `$VARIABLE` - Replace with your specific values
- **Bold text** - Important concepts or warnings
- `code blocks` - Commands to run or configuration files
- 💡 **Tips** - Helpful suggestions and best practices
- ⚠️ **Warnings** - Important security or cost considerations

---

**Ready to get started?** Choose your cloud provider and begin with the account setup guide!