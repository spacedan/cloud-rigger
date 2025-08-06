# Azure CLI Installation

This guide covers installing the Azure CLI and related tools needed to manage Azure resources from your computer or using Azure Cloud Shell.

## Choose Your Installation Method

### Option 1: Azure Cloud Shell (Recommended for Beginners)
**Pros**: No installation needed, always up-to-date, includes all tools
**Cons**: Requires internet connection, limited customization

### Option 2: Local Installation
**Pros**: Works offline, full customization, faster for repeated tasks
**Cons**: Requires installation and updates

## Option 1: Using Azure Cloud Shell

### Step 1: Access Cloud Shell
1. **Open Azure Portal**
   - Go to [https://portal.azure.com](https://portal.azure.com)
   - Sign in with your Azure account

2. **Launch Cloud Shell**
   - Look for the Cloud Shell icon (>_) in the top menu bar
   - Click the icon to open Cloud Shell
   - Choose "Bash" when prompted (recommended)

3. **Create Storage (First Time Only)**
   - Cloud Shell needs storage for your files
   - Click "Create storage" when prompted
   - This creates a small storage account (~$1/month)

4. **Verify Installation**
   ```bash
   az version
   ```
   Should show Azure CLI version 2.35.0 or later

### Cloud Shell Features
- **Pre-installed tools**: Azure CLI, kubectl, helm, terraform
- **Persistent storage**: Your files persist between sessions
- **Authentication**: Already logged in to your Azure account

## Option 2: Local Installation

### Windows Installation

#### Method 1: MSI Installer (Recommended)
1. **Download Installer**
   - Go to [https://aka.ms/installazurecliwindows](https://aka.ms/installazurecliwindows)
   - Download the MSI file

2. **Run Installer**
   - Double-click the downloaded MSI file
   - Follow the installation wizard
   - Accept all defaults

3. **Verify Installation**
   - Open Command Prompt or PowerShell
   ```cmd
   az version
   ```

#### Method 2: Package Manager
Using PowerShell:
```powershell
# Using Chocolatey
choco install azure-cli

# Using Winget
winget install Microsoft.AzureCLI
```

### macOS Installation

#### Method 1: Homebrew (Recommended)
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Azure CLI
brew install azure-cli
```

#### Method 2: Direct Download
```bash
curl -L https://aka.ms/InstallAzureCli | bash
```

### Linux Installation

#### Ubuntu/Debian
```bash
# Update packages
sudo apt-get update

# Install prerequisites
sudo apt-get install ca-certificates curl apt-transport-https lsb-release gnupg

# Add Microsoft signing key
curl -sL https://packages.microsoft.com/keys/microsoft.asc |
    gpg --dearmor |
    sudo tee /etc/apt/trusted.gpg.d/microsoft.gpg > /dev/null

# Add Azure CLI repository
AZ_REPO=$(lsb_release -cs)
echo "deb [arch=amd64] https://packages.microsoft.com/repos/azure-cli/ $AZ_REPO main" |
    sudo tee /etc/apt/sources.list.d/azure-cli.list

# Install Azure CLI
sudo apt-get update
sudo apt-get install azure-cli
```

#### CentOS/RHEL/Fedora
```bash
# Import Microsoft repository key
sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc

# Add repository
sudo dnf install -y https://packages.microsoft.com/config/rhel/8/packages-microsoft-prod.rpm

# Install Azure CLI
sudo dnf install azure-cli
```

## Step 3: Verify Installation

Run these commands to verify everything is installed correctly:

```bash
# Check Azure CLI version
az version

# Check available commands
az --help

# List available extensions
az extension list-available --query "[?name=='aks-preview']" -o table
```

Expected output should show Azure CLI version 2.35.0 or later.

## Step 4: Install Additional Tools

### kubectl (Kubernetes CLI)
```bash
# Install kubectl using Azure CLI
az aks install-cli

# Verify installation
kubectl version --client
```

### Helm (Kubernetes Package Manager)
```bash
# Windows (using Chocolatey)
choco install kubernetes-helm

# macOS (using Homebrew)
brew install helm

# Linux
curl https://baltocdn.com/helm/signing.asc | gpg --dearmor | sudo tee /usr/share/keyrings/helm.gpg > /dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/helm.gpg] https://baltocdn.com/helm/stable/debian/ all main" | sudo tee /etc/apt/sources.list.d/helm-stable-debian.list
sudo apt-get update
sudo apt-get install helm
```

## Step 5: Configure Azure CLI

### Enable Auto-Completion (Optional)
```bash
# Bash
echo 'source <(az completion bash)' >> ~/.bashrc

# Zsh
echo 'source <(az completion zsh)' >> ~/.zshrc

# PowerShell (add to profile)
Register-ArgumentCompleter -Native -CommandName az -ScriptBlock {
    param($commandName, $wordToComplete, $cursorPosition)
    $completion_file = New-TemporaryFile
    $env:ARGCOMPLETE_USE_TEMPFILES = 1
    $env:_ARGCOMPLETE_STDOUT_FILENAME = $completion_file
    $env:COMP_LINE = $wordToComplete
    $env:COMP_POINT = $cursorPosition
    $env:_ARGCOMPLETE = 1
    $env:_ARGCOMPLETE_SUPPRESS_SPACE = 0
    $env:_ARGCOMPLETE_IFS = "`n"
    az 2>&1 | Out-Null
    Get-Content $completion_file
    Remove-Item $completion_file
}
```

### Set Default Output Format (Optional)
```bash
# Set default output to table format (more readable)
az configure --defaults output=table

# Or set to JSON for scripting
az configure --defaults output=json
```

## Step 6: Test Your Installation

Run a simple command to test everything works:

```bash
# This should show "Please run 'az login' to access your accounts"
az account list
```

Perfect! This confirms Azure CLI is installed and ready for authentication.

## Troubleshooting Common Issues

### Issue: Command Not Found
**Windows**: 
- Restart Command Prompt/PowerShell
- Check if installation directory is in PATH

**macOS/Linux**:
```bash
# Reload shell configuration
source ~/.bashrc  # or ~/.zshrc
```

### Issue: Permission Denied (Linux/macOS)
```bash
# Fix permissions
sudo chown -R $(whoami) ~/.azure
```

### Issue: Outdated Version
```bash
# Update Azure CLI
az upgrade  # Available in newer versions

# Or reinstall using your original method
```

### Issue: kubectl Installation Fails
```bash
# Manual kubectl installation
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
```

## Version Requirements Summary

For Cloud Rigger compatibility, ensure these minimum versions:
- **Azure CLI**: 2.35.0 or later
- **kubectl**: 1.28 or later
- **helm**: 3.10 or later (optional but recommended)

## Next Steps

✅ **CLI Tools Installed Successfully**

Now you're ready to proceed to [Authentication](03-authentication.md) to connect your CLI tools to your Azure account.

## Quick Reference Commands

```bash
# Check versions
az version
kubectl version --client
helm version

# Get help
az --help
az aks --help
kubectl --help

# Update CLI
az upgrade
```

---
**Next**: [Authentication](03-authentication.md)