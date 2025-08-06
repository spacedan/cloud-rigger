# AWS IAM Setup for EKS

This guide covers setting up AWS Identity and Access Management (IAM) users, roles, and policies required for EKS cluster management and Cloud Rigger integration.

## Understanding AWS IAM for EKS

### Key IAM Components
- **Users**: Individual people or systems
- **Roles**: Assumed by AWS services or users
- **Policies**: Define permissions (what actions are allowed)
- **Groups**: Collections of users with similar permissions

### EKS-Specific Requirements
- **EKS Service Role**: Allows EKS to manage cluster resources
- **Node Group Role**: Allows EC2 instances to join the cluster
- **User Permissions**: Allow you to create and manage clusters

## Step 1: Create EKS Service Role

### Why EKS Needs a Service Role
The EKS service needs permissions to:
- Create and manage network interfaces
- Apply security groups
- Manage Route 53 records for service discovery

### Create EKS Cluster Service Role
```bash
# Create trust policy for EKS service
cat << EOF > eks-cluster-trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "eks.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# Create the EKS cluster service role
aws iam create-role \
  --role-name CloudRiggerEKSClusterRole \
  --assume-role-policy-document file://eks-cluster-trust-policy.json \
  --description "EKS cluster service role for Cloud Rigger"

# Attach required AWS managed policies
aws iam attach-role-policy \
  --role-name CloudRiggerEKSClusterRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy

# Clean up
rm eks-cluster-trust-policy.json
```

### Verify EKS Service Role
```bash
# Check if role was created
aws iam get-role --role-name CloudRiggerEKSClusterRole

# List attached policies
aws iam list-attached-role-policies --role-name CloudRiggerEKSClusterRole
```

## Step 2: Create EKS Node Group Role

### Why Node Groups Need a Role
Worker nodes need permissions to:
- Register with the EKS cluster
- Pull container images from ECR
- Connect to the cluster API server

### Create Node Group Service Role
```bash
# Create trust policy for EC2 service
cat << EOF > eks-nodegroup-trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

# Create the EKS node group service role
aws iam create-role \
  --role-name CloudRiggerEKSNodeRole \
  --assume-role-policy-document file://eks-nodegroup-trust-policy.json \
  --description "EKS node group service role for Cloud Rigger"

# Attach required AWS managed policies
aws iam attach-role-policy \
  --role-name CloudRiggerEKSNodeRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy

aws iam attach-role-policy \
  --role-name CloudRiggerEKSNodeRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy

aws iam attach-role-policy \
  --role-name CloudRiggerEKSNodeRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly

# Clean up
rm eks-nodegroup-trust-policy.json
```

### Verify Node Group Role
```bash
# Check if role was created
aws iam get-role --role-name CloudRiggerEKSNodeRole

# List attached policies
aws iam list-attached-role-policies --role-name CloudRiggerEKSNodeRole
```

## Step 3: Create IAM User for Cloud Rigger

### Create Dedicated User
```bash
# Create IAM user for Cloud Rigger operations
aws iam create-user \
  --user-name cloudrigger-operator \
  --tags Key=Purpose,Value=CloudRigger Key=Environment,Value=Development

# Create access keys for programmatic access
aws iam create-access-key --user-name cloudrigger-operator

# Save the output! You'll need:
# - AccessKeyId
# - SecretAccessKey
```

⚠️ **Important**: Save the access key and secret key immediately. You cannot retrieve the secret key again.

## Step 4: Create Custom Policy for Cloud Rigger

### Create Cloud Rigger Permissions Policy
```bash
# Create custom policy for Cloud Rigger operations
cat << EOF > cloudrigger-policy.json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "eks:*",
                "ec2:DescribeInstances",
                "ec2:DescribeImages",
                "ec2:DescribeKeyPairs",
                "ec2:DescribeSecurityGroups",
                "ec2:DescribeSubnets",
                "ec2:DescribeVpcs",
                "ec2:DescribeAvailabilityZones",
                "ec2:DescribeAccountAttributes",
                "ec2:DescribeAddresses",
                "ec2:DescribeInternetGateways",
                "ec2:DescribeNatGateways",
                "ec2:DescribeRouteTables",
                "ec2:DescribeTags",
                "ec2:CreateTags",
                "autoscaling:DescribeAutoScalingGroups",
                "autoscaling:DescribeLaunchConfigurations",
                "autoscaling:DescribeLaunchTemplates",
                "iam:ListInstanceProfiles",
                "iam:PassRole",
                "logs:CreateLogGroup",
                "logs:DescribeLogGroups",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "logs:DescribeLogStreams",
                "cloudformation:*"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": "iam:PassRole",
            "Resource": [
                "arn:aws:iam::*:role/CloudRiggerEKSClusterRole",
                "arn:aws:iam::*:role/CloudRiggerEKSNodeRole"
            ]
        }
    ]
}
EOF

# Create the policy
aws iam create-policy \
  --policy-name CloudRiggerOperatorPolicy \
  --policy-document file://cloudrigger-policy.json \
  --description "Permissions for Cloud Rigger EKS operations"

# Get your account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Attach policy to user
aws iam attach-user-policy \
  --user-name cloudrigger-operator \
  --policy-arn arn:aws:iam::${ACCOUNT_ID}:policy/CloudRiggerOperatorPolicy

# Clean up
rm cloudrigger-policy.json
```

## Step 5: Set Up AWS Profiles

### Create AWS Profile for Cloud Rigger
```bash
# Configure AWS CLI profile for Cloud Rigger user
aws configure set aws_access_key_id YOUR_ACCESS_KEY_ID --profile cloudrigger
aws configure set aws_secret_access_key YOUR_SECRET_ACCESS_KEY --profile cloudrigger
aws configure set region us-east-1 --profile cloudrigger
aws configure set output json --profile cloudrigger

# Test the profile
aws sts get-caller-identity --profile cloudrigger
```

### Set Default Profile (Optional)
```bash
# Use Cloud Rigger profile as default
export AWS_PROFILE=cloudrigger

# Or add to ~/.bashrc for permanent use
echo 'export AWS_PROFILE=cloudrigger' >> ~/.bashrc
```

## Step 6: Verify IAM Setup

### Test Permissions
```bash
# Test EKS permissions
aws eks list-clusters --profile cloudrigger

# Test EC2 permissions
aws ec2 describe-vpcs --profile cloudrigger

# Test IAM permissions
aws iam list-roles --query 'Roles[?contains(RoleName, `CloudRigger`)]' --profile cloudrigger
```

### Get Role ARNs
```bash
# Get EKS cluster role ARN (you'll need this for cluster creation)
EKS_CLUSTER_ROLE_ARN=$(aws iam get-role \
  --role-name CloudRiggerEKSClusterRole \
  --query 'Role.Arn' \
  --output text \
  --profile cloudrigger)

# Get EKS node role ARN (you'll need this for node group creation)
EKS_NODE_ROLE_ARN=$(aws iam get-role \
  --role-name CloudRiggerEKSNodeRole \
  --query 'Role.Arn' \
  --output text \
  --profile cloudrigger)

echo "EKS Cluster Role ARN: $EKS_CLUSTER_ROLE_ARN"
echo "EKS Node Role ARN: $EKS_NODE_ROLE_ARN"
```

## Step 7: Enhanced Security Setup

### Enable MFA for IAM User (Recommended)
```bash
# Create virtual MFA device
aws iam create-virtual-mfa-device \
  --virtual-mfa-device-name cloudrigger-mfa \
  --outfile cloudrigger-mfa-qr.png \
  --bootstrap-method QRCodePNG \
  --profile cloudrigger

# Get the MFA device ARN from the output
# Scan QR code with authenticator app
# Enable MFA (replace with actual codes from your app)
aws iam enable-mfa-device \
  --user-name cloudrigger-operator \
  --serial-number "arn:aws:iam::${ACCOUNT_ID}:mfa/cloudrigger-mfa" \
  --authentication-code1 123456 \
  --authentication-code2 789012 \
  --profile cloudrigger
```

### Create MFA-Required Policy (High Security)
```bash
# Create policy requiring MFA for sensitive operations
cat << EOF > cloudrigger-mfa-policy.json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Deny",
            "NotAction": [
                "iam:CreateVirtualMFADevice",
                "iam:EnableMFADevice",
                "iam:GetUser",
                "iam:ListMFADevices",
                "iam:ListVirtualMFADevices",
                "iam:ResyncMFADevice",
                "sts:GetSessionToken"
            ],
            "Resource": "*",
            "Condition": {
                "BoolIfExists": {
                    "aws:MultiFactorAuthPresent": "false"
                }
            }
        }
    ]
}
EOF

aws iam create-policy \
  --policy-name CloudRiggerMFAPolicy \
  --policy-document file://cloudrigger-mfa-policy.json \
  --profile cloudrigger

aws iam attach-user-policy \
  --user-name cloudrigger-operator \
  --policy-arn arn:aws:iam::${ACCOUNT_ID}:policy/CloudRiggerMFAPolicy \
  --profile cloudrigger

rm cloudrigger-mfa-policy.json
```

## Step 8: Create IAM Groups (Team Management)

### Create Cloud Rigger Admin Group
```bash
# Create group for Cloud Rigger administrators
aws iam create-group --group-name CloudRiggerAdmins --profile cloudrigger

# Attach policies to group
aws iam attach-group-policy \
  --group-name CloudRiggerAdmins \
  --policy-arn arn:aws:iam::${ACCOUNT_ID}:policy/CloudRiggerOperatorPolicy \
  --profile cloudrigger

# Add user to group
aws iam add-user-to-group \
  --group-name CloudRiggerAdmins \
  --user-name cloudrigger-operator \
  --profile cloudrigger
```

## Step 9: Document IAM Configuration

### Generate IAM Summary
```bash
# Create summary of IAM setup
cat << EOF > iam-setup-summary.txt
AWS IAM Setup for Cloud Rigger
==============================

Service Roles:
- EKS Cluster Role: CloudRiggerEKSClusterRole
  ARN: $(aws iam get-role --role-name CloudRiggerEKSClusterRole --query 'Role.Arn' --output text --profile cloudrigger)
  
- EKS Node Role: CloudRiggerEKSNodeRole
  ARN: $(aws iam get-role --role-name CloudRiggerEKSNodeRole --query 'Role.Arn' --output text --profile cloudrigger)

IAM User:
- Username: cloudrigger-operator
- Groups: CloudRiggerAdmins
- Policies: CloudRiggerOperatorPolicy

AWS Profile:
- Profile Name: cloudrigger
- Default Region: $(aws configure get region --profile cloudrigger)

Generated on: $(date)
EOF

cat iam-setup-summary.txt
```

## Troubleshooting Common Issues

### Issue: Role Creation Fails
```bash
# Check if role already exists
aws iam get-role --role-name CloudRiggerEKSClusterRole --profile cloudrigger

# Delete and recreate if needed
aws iam detach-role-policy --role-name CloudRiggerEKSClusterRole --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy --profile cloudrigger
aws iam delete-role --role-name CloudRiggerEKSClusterRole --profile cloudrigger
```

### Issue: Access Denied Errors
```bash
# Check current user permissions
aws sts get-caller-identity --profile cloudrigger

# Check policy attachments
aws iam list-attached-user-policies --user-name cloudrigger-operator --profile cloudrigger

# Check group memberships
aws iam get-groups-for-user --user-name cloudrigger-operator --profile cloudrigger
```

### Issue: Policy Too Permissive
For production, consider using more restrictive policies:
```bash
# List unused permissions (after running workloads)
aws iam generate-service-last-accessed-details --arn arn:aws:iam::${ACCOUNT_ID}:user/cloudrigger-operator --profile cloudrigger
```

## IAM Information to Record

**Critical information for Cloud Rigger and EKS setup:**

```
AWS IAM Configuration:
- Account ID: 123456789012
- EKS Cluster Role ARN: arn:aws:iam::123456789012:role/CloudRiggerEKSClusterRole
- EKS Node Role ARN: arn:aws:iam::123456789012:role/CloudRiggerEKSNodeRole
- Cloud Rigger User: cloudrigger-operator
- AWS Profile: cloudrigger
- Access Key ID: AKIA... (store securely)
```

## Security Best Practices Summary

✅ **Use dedicated IAM user for Cloud Rigger operations**
✅ **Enable MFA for enhanced security**
✅ **Use least privilege principle**
✅ **Regular rotation of access keys**
✅ **Monitor IAM usage with CloudTrail**
✅ **Use IAM groups for team management**

## Next Steps

✅ **IAM Roles and Users Configured Successfully**

Now you're ready to proceed to [VPC Setup](04-vpc-setup.md) to create the network infrastructure for your EKS cluster.

## Quick Reference Commands

```bash
# IAM role management
aws iam create-role --role-name NAME --assume-role-policy-document file://policy.json
aws iam attach-role-policy --role-name NAME --policy-arn ARN
aws iam list-attached-role-policies --role-name NAME
aws iam get-role --role-name NAME

# IAM user management
aws iam create-user --user-name NAME
aws iam create-access-key --user-name NAME
aws iam attach-user-policy --user-name NAME --policy-arn ARN
aws iam list-attached-user-policies --user-name NAME

# Test permissions
aws sts get-caller-identity --profile PROFILE
aws iam simulate-principal-policy --policy-source-arn ARN --action-names ACTION
```

---
**Next**: [VPC Setup](04-vpc-setup.md)