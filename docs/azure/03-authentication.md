# Azure Authentication

This guide covers authenticating with Azure, understanding permissions, and setting up secure access for managing resources.

## Understanding Azure Authentication

### Authentication Methods
1. **Interactive Login**: Sign in with your browser (recommended for development)
2. **Service Principal**: Automated/programmatic access (for production)
3. **Managed Identity**: For resources running in Azure
4. **Device Code**: For environments without web browsers

For Cloud Rigger setup, we'll use **Interactive Login** as it's the simplest and most secure for individual use.

## Step 1: Login to Azure

### Method 1: Standard Login
```bash
# Login with your Azure account
az login
```

This will:
1. Open your default web browser
2. Navigate to Microsoft login page
3. Ask you to sign in with your Azure account
4. Display a success message in the terminal

### Method 2: Device Code Login (if browser doesn't work)
```bash
# Use device code if browser login fails
az login --use-device-code
```

Follow the instructions to:
1. Visit the displayed URL
2. Enter the provided code
3. Sign in with your Azure account

## Step 2: Verify Authentication

### Check Your Account
```bash
# List all subscriptions you have access to
az account list --output table
```

Expected output:
```
Name                     CloudName    SubscriptionId                        State    IsDefault
-----------------------  -----------  ------------------------------------  -------  -----------
Free Trial               AzureCloud   xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  Enabled  True
```

### Check Current Subscription
```bash
# Show currently active subscription
az account show --output table
```

## Step 3: Set Your Default Subscription

If you have multiple subscriptions, set the one you want to use:

```bash
# Set default subscription (replace with your subscription ID)
az account set --subscription "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

# Or use subscription name
az account set --subscription "Free Trial"
```

## Step 4: Understand Azure Permissions

### Built-in Roles for Cloud Rigger
For Cloud Rigger to work properly, your account needs these permissions:

1. **Reader**: View resources
2. **Network Contributor**: Manage virtual networks
3. **Azure Kubernetes Service Contributor**: Manage AKS clusters
4. **Resource Group Contributor**: Manage resource groups

### Check Your Current Permissions
```bash
# List your role assignments
az role assignment list --assignee $(az account show --query user.name -o tsv) --output table
```

### If You're the Subscription Owner
Great! You have all necessary permissions. Skip to Step 5.

### If You're Not the Subscription Owner
You may need to request permissions from your subscription administrator:

```bash
# Check specific permissions for resource groups
az role assignment list --assignee $(az account show --query user.name -o tsv) --scope "/subscriptions/$(az account show --query id -o tsv)" --output table
```

## Step 5: Test Your Permissions

### Test Resource Group Creation
```bash
# Try creating a test resource group
az group create --name "test-permissions-rg" --location "East US"

# If successful, clean up
az group delete --name "test-permissions-rg" --yes --no-wait
```

### Test AKS Permissions
```bash
# Check if you can list AKS clusters (should return empty list, not an error)
az aks list --output table
```

## Step 6: Set Up Secure Authentication for Production (Optional)

For production use or CI/CD pipelines, consider creating a Service Principal:

### Create Service Principal
```bash
# Create service principal for Cloud Rigger
az ad sp create-for-rbac --name "cloud-rigger-sp" --role "Contributor" --scopes "/subscriptions/$(az account show --query id -o tsv)"
```

**Important**: Save the output securely! You'll need:
- `appId` (Client ID)
- `password` (Client Secret)
- `tenant` (Tenant ID)

### Login with Service Principal
```bash
# Login using service principal
az login --service-principal --username APP_ID --password PASSWORD --tenant TENANT_ID
```

## Step 7: Configure Authentication for kubectl

Once you create an AKS cluster, you'll need to authenticate kubectl:

```bash
# Get AKS credentials (run this after creating AKS cluster later)
az aks get-credentials --resource-group YOUR_RESOURCE_GROUP --name YOUR_CLUSTER_NAME
```

This command:
- Downloads cluster certificates
- Configures kubectl to use Azure authentication
- Sets up kubeconfig file at `~/.kube/config`

## Step 8: Authentication Best Practices

### Secure Token Storage
Azure CLI stores tokens securely:
- **Windows**: Windows Credential Manager
- **macOS**: Keychain Access
- **Linux**: Encrypted files in `~/.azure/`

### Token Refresh
Azure CLI automatically refreshes tokens. If you get authentication errors:

```bash
# Clear cached tokens and re-login
az account clear
az login
```

### Multiple Account Management
```bash
# Login with different account
az login --tenant TENANT_ID

# Switch between accounts
az account list
az account set --subscription "SUBSCRIPTION_NAME"
```

## Step 9: Verify Complete Setup

Run this comprehensive test:

```bash
# Check authentication
echo "=== Authentication Status ==="
az account show --query "user.name" -o tsv

# Check subscription
echo "=== Active Subscription ==="
az account show --query "name" -o tsv

# Check permissions
echo "=== Testing Permissions ==="
az group list --query "length([?name=='test'])" -o tsv

# Check regions
echo "=== Available Regions ==="
az account list-locations --query "[?metadata.regionType=='Physical'].{Name:name,DisplayName:displayName}" -o table | head -10
```

## Troubleshooting Authentication Issues

### Issue: Browser Login Fails
**Solution**:
```bash
az login --use-device-code
```

### Issue: Permission Denied
**Solutions**:
1. Verify you're using the correct subscription:
   ```bash
   az account show
   ```
2. Check if your account has necessary roles
3. Contact your Azure administrator

### Issue: Token Expired
**Solution**:
```bash
az account clear
az login
```

### Issue: Multiple Tenants
**Solution**:
```bash
# List available tenants
az account tenant list

# Login to specific tenant
az login --tenant TENANT_ID
```

### Issue: Corporate Network/Proxy
**Solution**:
```bash
# Configure proxy (if needed)
az configure --defaults core.proxy=http://proxy.company.com:8080
```

## Authentication Information to Record

Save this information securely for Cloud Rigger configuration:

```
Azure Authentication Details:
- Subscription ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
- Tenant ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  
- User Principal: your-email@example.com
- Default Region: East US
- Authentication Method: Interactive Login
```

## Next Steps

✅ **Authentication Configured Successfully**

Now you're ready to proceed to [Resource Group](04-resource-group.md) to create your first Azure resource group.

## Quick Reference Commands

```bash
# Authentication commands
az login                          # Interactive login
az login --use-device-code        # Device code login
az account list                   # List subscriptions
az account show                   # Show current subscription
az account set --subscription ID  # Set active subscription
az account clear                  # Clear cached credentials

# Permission commands
az role assignment list --assignee USER  # Check user permissions
az role definition list --name "Contributor"  # List role details
```

---
**Next**: [Resource Group](04-resource-group.md)