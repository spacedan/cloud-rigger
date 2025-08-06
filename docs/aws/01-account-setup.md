# AWS Account Setup

This guide walks you through creating an Amazon Web Services (AWS) account from scratch, understanding the billing model, and setting up essential security configurations.

## Prerequisites

- A valid email address (personal or work)
- A phone number for verification
- A credit card for account verification and billing
- Government-issued ID (may be required for verification)

## Step 1: Create Your AWS Account

### Navigate to AWS Sign-Up
1. **Visit AWS Website**
   - Go to [https://aws.amazon.com](https://aws.amazon.com)
   - Click "Create an AWS Account" (orange button in top right)

2. **Enter Account Information**
   - **Email address**: Use a secure email you control
   - **Password**: Create a strong password (12+ characters)
   - **AWS account name**: Choose a meaningful name (e.g., "YourName-CloudRigger")

3. **Choose Account Type**
   - Select **"Personal"** for individual use
   - Select **"Professional"** for business use
   - Both have the same features and pricing

### Complete Contact Information
1. **Personal Information**
   - Full name (must match payment method)
   - Phone number (for verification)
   - Address (must match payment method)

2. **Phone Verification**
   - AWS will call or text your phone
   - Enter the verification code when prompted

### Payment Information
1. **Credit/Debit Card**
   - Enter card details for billing
   - AWS charges $1 for verification (refunded)
   - This enables AWS services

2. **Billing Address**
   - Must match your payment method
   - Used for tax calculations

## Step 2: Choose Support Plan

### AWS Support Plans
- **Basic Support**: Free (included with all accounts)
- **Developer Support**: $29/month (recommended for learning)
- **Business Support**: $100/month (for production workloads)

**For Cloud Rigger**: Start with **Basic Support** (free). You can upgrade later if needed.

## Step 3: Account Verification

### Identity Verification
AWS may require additional verification:
1. **Phone call verification**: Answer automated call
2. **Document verification**: Upload government ID if requested
3. **Wait for approval**: Usually immediate, sometimes takes hours

### Account Activation
- Check your email for activation confirmation
- Account status shows "Active" in AWS Console

## Step 4: Initial Security Setup

### Secure Your Root Account
⚠️ **Critical**: The root account has unlimited access to everything!

1. **Enable Multi-Factor Authentication (MFA)**
   ```
   1. Sign in to AWS Console
   2. Click your account name (top right) → "Security credentials"
   3. Scroll to "Multi-factor authentication (MFA)"
   4. Click "Assign MFA device"
   5. Choose "Virtual MFA device" (recommended)
   6. Use Google Authenticator, Authy, or similar app
   7. Scan QR code and enter two consecutive codes
   ```

2. **Create Strong Root Password**
   - Use password manager
   - Minimum 14 characters
   - Include uppercase, lowercase, numbers, symbols

3. **Set Up Account Recovery**
   - Add alternate contact methods
   - Store recovery information securely

## Step 5: Set Up Billing Alerts

⚠️ **Important**: Set up billing alerts to avoid unexpected charges!

### Enable Billing Alerts
1. **Access Billing Dashboard**
   - Go to AWS Console → Billing & Cost Management
   - Click "Billing preferences" in left menu

2. **Enable CloudWatch Billing Alerts**
   - Check "Receive CloudWatch billing alerts"
   - Check "Receive Free Tier usage alerts"
   - Enter your email address
   - Click "Save preferences"

### Create Budget Alerts
1. **Navigate to Budgets**
   - In Billing & Cost Management, click "Budgets"
   - Click "Create budget"

2. **Create Cost Budget**
   ```
   Budget Type: Cost budget
   Budget Name: Monthly-Limit
   Budget Amount: $50 (or your preferred limit)
   Time Period: Monthly
   Budget Scope: All AWS services
   
   Alert Thresholds:
   - Alert at 80% of budget ($40)
   - Alert at 100% of budget ($50)
   - Email: your-email@example.com
   ```

3. **Create Free Tier Budget**
   ```
   Budget Type: Usage budget
   Budget Name: Free-Tier-Usage
   Service: All services
   Usage Type: All usage types
   Alert when usage exceeds 80% of Free Tier limits
   ```

## Step 6: Understand AWS Free Tier

### Free Tier Benefits (First 12 Months)
- **EC2**: 750 hours/month of t2.micro instances
- **EBS**: 30 GB of storage
- **S3**: 5 GB of standard storage
- **RDS**: 750 hours/month of t2.micro database instances
- **CloudWatch**: 10 custom metrics and alarms

### Always Free Services
- **Lambda**: 1 million requests/month
- **DynamoDB**: 25 GB storage
- **SNS**: 1 million publishes/month
- **CloudFormation**: No additional charges

### Key Services for Cloud Rigger
- **EKS Control Plane**: $0.10/hour (~$73/month)
- **EC2 for EKS nodes**: Free tier eligible (t2.micro/t3.micro)
- **VPC**: Free
- **Application Load Balancer**: $0.0225/hour (~$16/month)

## Step 7: Create IAM Administrative User

⚠️ **Security Best Practice**: Don't use root account for daily operations!

### Create IAM User
1. **Navigate to IAM**
   - Go to AWS Console → Services → IAM
   - Click "Users" in left menu
   - Click "Create user"

2. **User Configuration**
   ```
   User name: admin-user
   Access type: 
   ✅ Programmatic access (for CLI)
   ✅ AWS Management Console access
   Console password: Autogenerated (secure)
   ✅ Require password reset: Yes
   ```

3. **Set Permissions**
   - Choose "Attach existing policies directly"
   - Search for and select "AdministratorAccess"
   - Click "Next" → "Create user"

4. **Save Credentials**
   ⚠️ **Critical**: Save these immediately!
   ```
   Access Key ID: AKIA...
   Secret Access Key: wJalrXUt...
   Console login link: https://123456789012.signin.aws.amazon.com/console
   ```

### Enable MFA for IAM User
1. Sign in as the new IAM user
2. Go to IAM → Users → your-username
3. Security credentials tab → "Assigned MFA device"
4. Set up virtual MFA device (same process as root)

## Step 8: Install AWS CLI

### Download and Install AWS CLI
```bash
# Windows (using installer)
# Download from: https://awscli.amazonaws.com/AWSCLIV2.msi

# macOS
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Linux (x86_64)
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Verify installation
aws --version
```

Should show AWS CLI version 2.12.3 or later.

## Step 9: Configure AWS CLI

### Configure with IAM User Credentials
```bash
# Configure AWS CLI
aws configure

# Enter when prompted:
AWS Access Key ID [None]: AKIA... (your access key)
AWS Secret Access Key [None]: wJalr... (your secret key)
Default region name [None]: us-east-1 (or your preferred region)
Default output format [None]: json
```

### Test Configuration
```bash
# Test CLI access
aws sts get-caller-identity

# Should return:
{
    "UserId": "AIDACKCEVSQ6C2EXAMPLE",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/admin-user"
}
```

## Step 10: Choose Your AWS Region

### Factors to Consider
- **Latency**: Choose region closest to your users
- **Cost**: Pricing varies by region (us-east-1 usually cheapest)
- **Services**: Some services not available in all regions
- **Compliance**: Data residency requirements

### Recommended Regions for Cloud Rigger
- **us-east-1** (N. Virginia): Cheapest, most services, highest capacity
- **us-west-2** (Oregon): Good performance, lower carbon footprint
- **eu-west-1** (Ireland): Good for European users
- **ap-southeast-1** (Singapore): Good for Asian users

### Set Default Region
```bash
# Check current region
aws configure get region

# Change default region if needed
aws configure set region us-east-1
```

## Step 11: Account Information to Record

Save this information securely for Cloud Rigger configuration:

```
AWS Account Information:
- Account ID: 123456789012
- Root email: your-email@example.com
- IAM Admin User: admin-user
- Default Region: us-east-1
- Access Key ID: AKIA... (for CLI)
- Console URL: https://123456789012.signin.aws.amazon.com/console
```

## Step 12: Final Security Checks

### Enable CloudTrail (Recommended)
```bash
# Create CloudTrail for audit logging
aws cloudtrail create-trail \
    --name my-cloudtrail \
    --s3-bucket-name my-cloudtrail-bucket-$(date +%s) \
    --include-global-service-events \
    --is-multi-region-trail
```

### Review Security Recommendations
1. **Root account**: Used only for initial setup
2. **MFA enabled**: On both root and IAM users
3. **Billing alerts**: Set and tested
4. **IAM user**: Created with administrative access
5. **AWS CLI**: Configured and tested

## Common Issues and Solutions

### Issue: Credit Card Declined
**Solutions**:
- Contact your bank about international transactions
- Try a different card
- Ensure billing address matches exactly
- Use debit card if credit card fails

### Issue: Account Under Review
**Solutions**:
- Wait 24-48 hours for automatic approval
- Provide additional documentation if requested
- Contact AWS Support if delayed

### Issue: Free Tier Confusion
**Solutions**:
- Free tier starts when you create the account
- 12-month period begins from account creation date
- Always Free services have no time limit
- Monitor usage in Billing dashboard

### Issue: CLI Configuration Problems
**Solutions**:
```bash
# Check configuration
aws configure list

# Reconfigure if needed
aws configure

# Test with different profile
aws configure --profile test-profile
```

## Cost Estimation for Cloud Rigger

For a minimal Cloud Rigger test environment:
- **EKS Control Plane**: $73/month
- **2 t3.medium EC2 instances**: ~$60/month (beyond free tier)
- **Application Load Balancer**: ~$16/month
- **EBS Storage (100GB)**: ~$10/month
- **Data Transfer**: ~$5/month

**Total estimated cost**: ~$164/month (production ready)
**Free tier eligible**: ~$20/month (for learning, using t2.micro)

💡 **Tip**: Use the AWS Pricing Calculator at https://calculator.aws/ for detailed estimates.

## Next Steps

✅ **AWS Account Created and Secured**

Now you're ready to proceed to [CLI Installation](02-cli-installation.md) to set up additional tools needed for EKS management.

---
**Next**: [CLI Installation](02-cli-installation.md)