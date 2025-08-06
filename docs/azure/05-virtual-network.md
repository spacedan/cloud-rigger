# Azure Virtual Network Setup

This guide covers creating and configuring Azure Virtual Networks (VNet) and subnets for your AKS cluster, which are essential for Cloud Rigger workload migration.

## Understanding Azure Virtual Networks

### What is a Virtual Network (VNet)?
A VNet is your private network in Azure, similar to a traditional network in your data center, but with the benefits of Azure's scalable infrastructure.

### Key Concepts
- **Address Space**: IP address range for your VNet (CIDR notation)
- **Subnets**: Logical divisions within your VNet
- **Network Security Groups (NSGs)**: Firewall rules for subnets
- **Route Tables**: Control traffic routing

## Step 1: Plan Your Network Architecture

### CIDR Block Planning
For Cloud Rigger, plan for growth and avoid conflicts:

```
VNet Address Space: 10.0.0.0/16 (65,536 IP addresses)
├── AKS Subnet: 10.0.1.0/24 (254 usable IPs)
├── Application Subnet: 10.0.2.0/24 (254 usable IPs) 
├── Gateway Subnet: 10.0.255.0/27 (30 usable IPs)
└── Reserved for expansion: 10.0.3.0/24 - 10.0.254.0/24
```

### Azure Reserved Addresses
Azure reserves 5 IP addresses in each subnet:
- **First 4 addresses**: Azure system use
- **Last address**: Broadcast (not used but reserved)

So a `/24` subnet (256 addresses) has 251 usable addresses.

## Step 2: Set Up Environment Variables

```bash
# Set variables for consistency
export RESOURCE_GROUP_NAME="rg-cloudrigger-dev"
export LOCATION="eastus"
export VNET_NAME="vnet-cloudrigger-dev"
export VNET_ADDRESS_SPACE="10.0.0.0/16"
export AKS_SUBNET_NAME="snet-aks"
export AKS_SUBNET_ADDRESS="10.0.1.0/24"
export APP_SUBNET_NAME="snet-apps"
export APP_SUBNET_ADDRESS="10.0.2.0/24"
```

## Step 3: Create the Virtual Network

### Create VNet with Azure CLI
```bash
# Create virtual network
az network vnet create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --location $LOCATION \
    --address-prefixes $VNET_ADDRESS_SPACE \
    --tags Environment=Development Project=CloudRigger
```

### Verify VNet Creation
```bash
# Show VNet details
az network vnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --query "{Name:name,AddressSpace:addressSpace.addressPrefixes,Location:location}" \
    --output table
```

## Step 4: Create Subnets

### Create AKS Subnet
```bash
# Create subnet for AKS cluster
az network vnet subnet create \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --address-prefixes $AKS_SUBNET_ADDRESS
```

### Create Application Subnet
```bash
# Create subnet for applications
az network vnet subnet create \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $APP_SUBNET_NAME \
    --address-prefixes $APP_SUBNET_ADDRESS
```

### Verify Subnet Creation
```bash
# List all subnets
az network vnet subnet list \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --query "[].{Name:name,AddressPrefix:addressPrefix,AvailableIPs:availableIpAddressCount}" \
    --output table
```

## Step 5: Create Network Security Groups (NSGs)

### Create NSG for AKS Subnet
```bash
# Create NSG for AKS
az network nsg create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "nsg-aks" \
    --location $LOCATION \
    --tags Environment=Development Project=CloudRigger
```

### Add Basic Security Rules
```bash
# Allow HTTP traffic
az network nsg rule create \
    --resource-group $RESOURCE_GROUP_NAME \
    --nsg-name "nsg-aks" \
    --name "AllowHTTP" \
    --priority 1000 \
    --access Allow \
    --protocol Tcp \
    --direction Inbound \
    --source-address-prefixes "*" \
    --source-port-ranges "*" \
    --destination-address-prefixes "*" \
    --destination-port-ranges 80

# Allow HTTPS traffic
az network nsg rule create \
    --resource-group $RESOURCE_GROUP_NAME \
    --nsg-name "nsg-aks" \
    --name "AllowHTTPS" \
    --priority 1001 \
    --access Allow \
    --protocol Tcp \
    --direction Inbound \
    --source-address-prefixes "*" \
    --source-port-ranges "*" \
    --destination-address-prefixes "*" \
    --destination-port-ranges 443

# Allow SSH for troubleshooting (restrict source if needed)
az network nsg rule create \
    --resource-group $RESOURCE_GROUP_NAME \
    --nsg-name "nsg-aks" \
    --name "AllowSSH" \
    --priority 1002 \
    --access Allow \
    --protocol Tcp \
    --direction Inbound \
    --source-address-prefixes "*" \
    --source-port-ranges "*" \
    --destination-address-prefixes "*" \
    --destination-port-ranges 22
```

### Associate NSG with Subnet
```bash
# Associate NSG with AKS subnet
az network vnet subnet update \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --network-security-group "nsg-aks"
```

## Step 6: Create Route Tables (Optional)

For advanced networking scenarios:

```bash
# Create route table
az network route-table create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "rt-aks" \
    --location $LOCATION

# Add custom route (example: force internet traffic through firewall)
az network route-table route create \
    --resource-group $RESOURCE_GROUP_NAME \
    --route-table-name "rt-aks" \
    --name "default-route" \
    --address-prefix "0.0.0.0/0" \
    --next-hop-type Internet

# Associate route table with subnet
az network vnet subnet update \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --route-table "rt-aks"
```

## Step 7: Configure DNS (Optional)

### Use Azure DNS
```bash
# Configure custom DNS servers (if needed)
az network vnet update \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --dns-servers 8.8.8.8 1.1.1.1
```

### Create Private DNS Zone (for private clusters)
```bash
# Create private DNS zone
az network private-dns zone create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "cloudrigger.local"

# Link to VNet
az network private-dns link vnet create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "cloudrigger-link" \
    --zone-name "cloudrigger.local" \
    --virtual-network $VNET_NAME \
    --registration-enabled true
```

## Step 8: Verify Network Configuration

### Test Network Connectivity
```bash
# Show complete VNet configuration
az network vnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --query "{
        Name:name,
        AddressSpace:addressSpace.addressPrefixes,
        Subnets:subnets[].{Name:name,AddressPrefix:addressPrefix,NSG:networkSecurityGroup.id},
        DnsServers:dhcpOptions.dnsServers
    }" \
    --output json
```

### Validate Subnet Configuration
```bash
# Check subnet details
az network vnet subnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --query "{
        Name:name,
        AddressPrefix:addressPrefix,
        AvailableIPs:availableIpAddressCount,
        NSG:networkSecurityGroup.id,
        RouteTable:routeTable.id
    }" \
    --output json
```

## Step 9: Get Resource IDs for Cloud Rigger

Cloud Rigger needs specific resource IDs. Collect these:

### Get VNet ID
```bash
# Get VNet resource ID
VNET_ID=$(az network vnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --name $VNET_NAME \
    --query id \
    --output tsv)

echo "VNet ID: $VNET_ID"
```

### Get Subnet IDs
```bash
# Get AKS subnet resource ID
AKS_SUBNET_ID=$(az network vnet subnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --query id \
    --output tsv)

echo "AKS Subnet ID: $AKS_SUBNET_ID"

# Get App subnet resource ID
APP_SUBNET_ID=$(az network vnet subnet show \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $APP_SUBNET_NAME \
    --query id \
    --output tsv)

echo "App Subnet ID: $APP_SUBNET_ID"
```

## Step 10: Document Your Network Configuration

Save this information for Cloud Rigger and future reference:

```bash
# Generate network configuration summary
cat << EOF > network-config.txt
Azure Network Configuration for Cloud Rigger
============================================

Resource Group: $RESOURCE_GROUP_NAME
Location: $LOCATION

Virtual Network:
- Name: $VNET_NAME
- Address Space: $VNET_ADDRESS_SPACE
- Resource ID: $VNET_ID

Subnets:
- AKS Subnet: $AKS_SUBNET_NAME ($AKS_SUBNET_ADDRESS)
  Resource ID: $AKS_SUBNET_ID
- App Subnet: $APP_SUBNET_NAME ($APP_SUBNET_ADDRESS)  
  Resource ID: $APP_SUBNET_ID

Network Security Groups:
- AKS NSG: nsg-aks

Generated on: $(date)
EOF

cat network-config.txt
```

## Advanced Configuration Options

### Private Endpoints (for secure connectivity)
```bash
# Create private endpoint for storage account
az network private-endpoint create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "pe-storage" \
    --vnet-name $VNET_NAME \
    --subnet $APP_SUBNET_NAME \
    --private-connection-resource-id "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP_NAME/providers/Microsoft.Storage/storageAccounts/mystorageaccount" \
    --group-id blob \
    --connection-name "storage-connection"
```

### VNet Peering (for multi-VNet scenarios)
```bash
# Peer with another VNet
az network vnet peering create \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "peer-to-hub" \
    --vnet-name $VNET_NAME \
    --remote-vnet "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/rg-hub/providers/Microsoft.Network/virtualNetworks/vnet-hub" \
    --allow-vnet-access \
    --allow-forwarded-traffic
```

## Network Information to Record

**Critical information for Cloud Rigger:**

```
Azure Network Configuration:
- VNet Resource ID: /subscriptions/xxx/resourceGroups/rg-cloudrigger-dev/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-dev
- AKS Subnet ID: /subscriptions/xxx/resourceGroups/rg-cloudrigger-dev/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-dev/subnets/snet-aks
- App Subnet ID: /subscriptions/xxx/resourceGroups/rg-cloudrigger-dev/providers/Microsoft.Network/virtualNetworks/vnet-cloudrigger-dev/subnets/snet-apps
```

## Best Practices Summary

✅ **Use consistent CIDR blocks and avoid conflicts**
✅ **Plan for growth with adequate address space**
✅ **Implement Network Security Groups for basic security**
✅ **Use meaningful names and tags**
✅ **Document all resource IDs for later use**
✅ **Consider private endpoints for sensitive resources**

## Troubleshooting Common Issues

### Issue: Address Space Conflicts
**Solution**: Use RFC 1918 private ranges:
- 10.0.0.0/8 (10.0.0.0 - 10.255.255.255)
- 172.16.0.0/12 (172.16.0.0 - 172.31.255.255)
- 192.168.0.0/16 (192.168.0.0 - 192.168.255.255)

### Issue: Insufficient IP Addresses
**Solution**: Use larger subnet ranges:
```bash
# Update subnet address space
az network vnet subnet update \
    --resource-group $RESOURCE_GROUP_NAME \
    --vnet-name $VNET_NAME \
    --name $AKS_SUBNET_NAME \
    --address-prefixes "10.0.1.0/22"  # Provides 1,024 addresses
```

### Issue: NSG Rules Blocking Traffic
**Solution**: Check NSG effective rules:
```bash
# Show effective security rules
az network nic list-effective-nsg \
    --resource-group $RESOURCE_GROUP_NAME \
    --name "nic-name"
```

## Next Steps

✅ **Virtual Network Configured Successfully**

Now you're ready to proceed to [AKS Cluster](06-aks-cluster.md) to deploy your Azure Kubernetes Service cluster.

## Quick Reference Commands

```bash
# VNet management
az network vnet create --name NAME --resource-group RG --address-prefixes CIDR
az network vnet list --output table
az network vnet show --name NAME --resource-group RG

# Subnet management  
az network vnet subnet create --vnet-name VNET --name NAME --address-prefixes CIDR
az network vnet subnet list --vnet-name VNET --resource-group RG
az network vnet subnet show --vnet-name VNET --name NAME --resource-group RG

# NSG management
az network nsg create --name NAME --resource-group RG
az network nsg rule create --nsg-name NSG --name RULE --priority PRIORITY
az network vnet subnet update --vnet-name VNET --name SUBNET --network-security-group NSG
```

---
**Next**: [AKS Cluster](06-aks-cluster.md)