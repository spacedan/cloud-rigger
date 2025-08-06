# Azure Account Setup

This guide walks you through creating a Microsoft Azure account from scratch, understanding subscriptions, and setting up billing controls.

## Prerequisites

- A valid email address (personal or work)
- A phone number for verification
- A credit card for identity verification (you won't be charged immediately)

## Step 1: Create Your Azure Account

### Option 1: Azure Free Account (Recommended for Beginners)

1. **Visit the Azure Portal**
   - Go to [https://azure.microsoft.com/free/](https://azure.microsoft.com/free/)
   - Click "Start free"

2. **Sign in or Create Microsoft Account**
   - If you have a Microsoft account (Outlook, Xbox, Office 365), sign in
   - If not, click "Create one" and follow the prompts

3. **Complete Account Verification**
   - Provide your phone number for SMS verification
   - Enter the verification code sent to your phone
   - Add a credit card for identity verification (required, but not charged)

4. **Accept Terms and Create Account**
   - Review the terms and conditions
   - Click "Sign up"

### Option 2: Azure for Students (If Eligible)

If you're a student with a .edu email:
1. Go to [https://azure.microsoft.com/free/students/](https://azure.microsoft.com/free/students/)
2. Sign in with your student email
3. Verify your student status
4. No credit card required!

## Step 2: Understand Azure Subscriptions

### What is a Subscription?
An Azure subscription is a logical container for your resources and billing. Think of it as your "account" within Azure.

### Free Account Benefits
- **$200 credit** for first 30 days
- **12 months** of free services
- **Always free** services (with limits)

### Key Services for Cloud Rigger:
- **Azure Kubernetes Service (AKS)**: Control plane is free, only pay for worker nodes
- **Virtual Networks**: Free
- **Network Security Groups**: Free
- **Load Balancers**: Basic tier free
- **Public IP addresses**: First 5 static IPs free

## Step 3: Set Up Billing Alerts

⚠️ **Important**: Set up billing alerts to avoid unexpected charges!

1. **Access Billing**
   - In Azure Portal, search for "Subscriptions"
   - Click on your subscription name
   - Select "Budgets" from the left menu

2. **Create a Budget Alert**
   ```
   Budget Name: Monthly Limit
   Amount: $50 (or your preferred limit)
   Alert Conditions:
   - Alert at 80% of budget ($40)
   - Alert at 100% of budget ($50)
   Email: your-email@example.com
   ```

3. **Set Up Cost Analysis**
   - Go to "Cost Management + Billing"
   - Set up daily cost alerts
   - Review costs weekly

## Step 4: Verify Your Account Setup

1. **Check Subscription Status**
   - Go to Azure Portal → Subscriptions
   - Verify your subscription shows "Active"
   - Note your **Subscription ID** (you'll need this later)

2. **Verify Free Credits**
   - In the portal, look for "Credits" or "Free trial status"
   - Should show remaining credit amount

3. **Test Resource Creation**
   - Try creating a resource group to verify permissions
   - Go to "Resource groups" → "Create"
   - Name: `test-rg`
   - Region: Choose one close to you
   - Click "Review + create" → "Create"
   - Delete it after verification

## Step 5: Important Account Information to Record

Create a secure note with these details (you'll need them throughout the setup):

```
Azure Account Information:
- Email: your-email@example.com
- Subscription ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
- Subscription Name: Free Trial (or your chosen name)
- Tenant ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
- Primary Region: East US (or your chosen region)
```

## Step 6: Security Best Practices

### Enable Multi-Factor Authentication (MFA)
1. Go to [https://account.microsoft.com/security](https://account.microsoft.com/security)
2. Select "Two-step verification"
3. Set up using your phone or authenticator app

### Create a Recovery Plan
1. Add alternative email addresses
2. Add recovery phone numbers
3. Save recovery codes in a secure location

## Common Issues and Solutions

### Issue: Credit Card Declined
**Solution**: 
- Try a different card
- Contact your bank to verify international transactions are allowed
- Use a debit card instead

### Issue: Phone Verification Fails
**Solution**:
- Ensure phone number format is correct (include country code)
- Try voice call instead of SMS
- Use a different phone number

### Issue: Student Verification Fails
**Solution**:
- Ensure your .edu email is active
- Contact your school's IT department
- Try the regular free account instead

## Next Steps

✅ **Account Created Successfully**

Now you're ready to proceed to [CLI Installation](02-cli-installation.md) to set up the tools needed to manage your Azure resources.

## Cost Estimation for Cloud Rigger Setup

For a minimal Cloud Rigger test environment:
- **AKS Control Plane**: Free
- **1 Worker Node (Standard_B2s)**: ~$31/month
- **Virtual Network**: Free
- **Load Balancer (Basic)**: Free
- **Storage (30GB)**: ~$2/month

**Total estimated cost**: ~$33/month

💡 **Tip**: Use your $200 free credit to experiment without charges for the first 30 days!

---
**Next**: [CLI Installation](02-cli-installation.md)