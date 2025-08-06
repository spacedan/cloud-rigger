# Azure Resource Group Setup

This guide covers creating and managing Azure Resource Groups, which are logical containers for your Azure resources and essential for organizing your Cloud Rigger infrastructure.

## Understanding Resource Groups

### What is a Resource Group?
A Resource Group is a logical container that holds related Azure resources. Think of it as a folder that organizes all resources for a specific project or environment.

### Key Concepts
- **Lifecycle Management**: Delete a resource group to delete all resources inside it
- **Permissions**: Apply access controls at the resource group level
- **Billing**: Track costs by resource group
- **Location**: Resource group has a location (for metadata), but resources can be in different regions

## Step 1: Plan Your Resource Group Strategy

### Naming Convention
Choose a consistent naming pattern. Examples:
- `rg-cloudrigger-prod-eastus`
- `cloudrigger-prod-rg`
- `cr-prod-001`

### Recommended Structure for Cloud Rigger
```
rg-cloudrigger-dev     # Development environment
rg-cloudrigger-staging # Staging environment  
rg-cloudrigger-prod    # Production environment
```

## Step 2: Choose Your Region

### List Available Regions
```bash
# List all available regions
az account list-locations --query "[?metadata.regionType=='Physical'].{Name:name,DisplayName:displayName}" -o table
```

### Recommended Regions for Cloud Rigger
- **East US** (`eastus`) - Generally cheapest, Microsoft's primary region
- **West Europe** (`westeurope`) - Good for European users
- **Southeast Asia** (`southeastasia`) - Good for Asian users

### Consider These Factors
- **Latency**: Choose region closest to your users
- **Cost**: Pricing varies by region
- **Service Availability**: Some services available only in certain regions
- **Compliance**: Data residency requirements

## Step 3: Create Your Resource Group

### Basic Resource Group Creation
```bash
# Set variables for consistency
export RESOURCE_GROUP_NAME="rg-cloudrigger-dev"
export LOCATION="eastus"

# Create resource group
az group create \
    --name $RESOURCE_GROUP_NAME \
    --location $LOCATION
```

### Verify Creation
```bash
# List your resource groups
az group list --output table

# Show details of your new resource group
az group show --name $RESOURCE_GROUP_NAME --output table
```

Expected output:
```
Name                Location    Status
------------------  ----------  ---------
rg-cloudrigger-dev  eastus      Succeeded
```

## Step 4: Add Tags for Organization

Tags help organize and track resources for billing and management:

```bash
# Add tags to your resource group
az group update \
    --name $RESOURCE_GROUP_NAME \
    --tags \
        Environment=Development \
        Project=CloudRigger \
        Owner=$(az account show --query user.name -o tsv) \
        CreatedDate=$(date +%Y-%m-%d)

# Verify tags
az group show --name $RESOURCE_GROUP_NAME --query tags
```

## Step 5: Set Up Resource Group Permissions (Optional)

If working in a team, configure appropriate permissions:

### Add a User as Contributor
```bash
# Add user with Contributor role
az role assignment create \
    --assignee "user@example.com" \
    --role "Contributor" \
    --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP_NAME"
```

### Add a User as Reader
```bash
# Add user with Reader role (view only)
az role assignment create \
    --assignee "user@example.com" \
    --role "Reader" \
    --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP_NAME"
```

## Step 6: Configure Resource Group Policies (Optional)

Set up policies to enforce standards:

### Require Tags on Resources
```bash
# Create policy to require specific tags
az policy assignment create \
    --name "require-tags" \
    --policy "1e30110a-5ceb-460c-a204-c1c3969c6d62" \
    --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP_NAME" \
    --params '{
        "tagName": {
            "value": "Environment"
        },
        "tagValue": {
            "value": "Development"
        }
    }'
```

### Restrict Resource Types (Optional)
```bash
# Only allow specific resource types
az policy assignment create \
    --name "allowed-resources" \
    --policy "a08ec900-254a-4555-9bf5-e42af04b5c5c" \
    --scope "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP_NAME" \
    --params '{
        "listOfResourceTypesAllowed": {
            "value": [
                "Microsoft.ContainerService/managedClusters",
                "Microsoft.Network/virtualNetworks",
                "Microsoft.Network/networkSecurityGroups",
                "Microsoft.Network/loadBalancers",
                "Microsoft.Network/publicIPAddresses",
                "Microsoft.Compute/disks"
            ]
        }
    }'
```

## Step 7: Set Up Cost Management

### Create Budget Alert
```bash
# Create budget for resource group
az consumption budget create \
    --budget-name "cloudrigger-dev-budget" \
    --amount 100 \
    --resource-group $RESOURCE_GROUP_NAME \
    --time-grain Monthly \
    --start-date $(date +%Y-%m-01) \
    --notifications '[{
        "enabled": true,
        "operator": "GreaterThan",
        "threshold": 80,
        "contactEmails": ["your-email@example.com"]
    }]'
```

### Monitor Costs
```bash
# Check current costs for resource group
az consumption usage list \
    --start-date $(date -d "30 days ago" +%Y-%m-%d) \
    --end-date $(date +%Y-%m-%d) \
    --resource-group $RESOURCE_GROUP_NAME \
    --query "value[].{Service:instanceName,Cost:pretaxCost}" \
    --output table
```

## Step 8: Create Multiple Resource Groups (Recommended)

For a complete Cloud Rigger setup, create resource groups for different environments:

```bash
# Development environment
az group create --name "rg-cloudrigger-dev" --location "eastus"
az group update --name "rg-cloudrigger-dev" --tags Environment=Development Project=CloudRigger

# Staging environment  
az group create --name "rg-cloudrigger-staging" --location "eastus"
az group update --name "rg-cloudrigger-staging" --tags Environment=Staging Project=CloudRigger

# Production environment
az group create --name "rg-cloudrigger-prod" --location "eastus"  
az group update --name "rg-cloudrigger-prod" --tags Environment=Production Project=CloudRigger
```

## Step 9: Verify Your Setup

### List All Resource Groups
```bash
# Show all your resource groups
az group list --query "[?tags.Project=='CloudRigger'].{Name:name,Location:location,Environment:tags.Environment}" --output table
```

### Test Resource Creation
```bash
# Test by creating a storage account (we'll delete it immediately)
az storage account create \
    --name "teststorage$(date +%s)" \
    --resource-group $RESOURCE_GROUP_NAME \
    --location $LOCATION \
    --sku Standard_LRS

# List resources in the group
az resource list --resource-group $RESOURCE_GROUP_NAME --output table

# Clean up test resource
az storage account delete \
    --name "teststorage$(date +%s)" \
    --resource-group $RESOURCE_GROUP_NAME \
    --yes
```

## Resource Group Information to Record

Save this information for Cloud Rigger configuration:

```
Azure Resource Groups:
- Development RG: rg-cloudrigger-dev
- Staging RG: rg-cloudrigger-staging  
- Production RG: rg-cloudrigger-prod
- Location: eastus
- Subscription: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

## Best Practices Summary

✅ **Use consistent naming conventions**
✅ **Apply meaningful tags for organization**
✅ **Set up cost monitoring and budgets**
✅ **Configure appropriate permissions**
✅ **Create separate resource groups for different environments**
✅ **Choose regions based on latency and cost requirements**

## Troubleshooting Common Issues

### Issue: Resource Group Creation Fails
**Check permissions**:
```bash
az role assignment list --assignee $(az account show --query user.name -o tsv) --all
```

### Issue: Location Not Available
**List available locations**:
```bash
az account list-locations --query "[?metadata.regionType=='Physical'].name" -o tsv
```

### Issue: Naming Conflicts
Resource group names must be unique within your subscription:
```bash
# Check if name exists
az group exists --name "your-resource-group-name"
```

## Next Steps

✅ **Resource Groups Created Successfully**

Now you're ready to proceed to [Virtual Network](05-virtual-network.md) to create the networking foundation for your AKS cluster.

## Quick Reference Commands

```bash
# Resource group management
az group create --name NAME --location LOCATION     # Create resource group
az group list --output table                        # List resource groups
az group show --name NAME                           # Show resource group details
az group delete --name NAME --yes --no-wait         # Delete resource group

# Tagging
az group update --name NAME --tags Key=Value        # Add tags
az group show --name NAME --query tags              # Show tags

# Cost management
az consumption usage list --resource-group NAME     # Show usage
az consumption budget list --resource-group NAME    # List budgets
```

---
**Next**: [Virtual Network](05-virtual-network.md)