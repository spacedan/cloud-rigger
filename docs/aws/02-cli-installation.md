# AWS CLI and eksctl Installation

This guide covers installing the AWS CLI, eksctl (EKS command-line tool), and other essential tools needed to manage AWS EKS clusters for Cloud Rigger.

## Tool Overview

### Required Tools
- **AWS CLI v2**: Command-line interface for AWS services
- **eksctl**: Official CLI for Amazon EKS
- **kubectl**: Kubernetes command-line tool
- **helm**: Kubernetes package manager (optional but recommended)

### Version Requirements (2025)
- **AWS CLI**: 2.12.3 or later
- **eksctl**: 0.210.0 or later  
- **kubectl**: 1.28 or later
- **helm**: 3.10 or later

## Step 1: Install AWS CLI v2

### Check Existing Installation
```bash
# Check if AWS CLI is already installed
aws --version

# If installed, check version
aws --version
```

If you see AWS CLI version 2.12.3 or later, you can skip the installation.

### Windows Installation

#### Method 1: MSI Installer (Recommended)
1. **Download Installer**
   - Go to [https://awscli.amazonaws.com/AWSCLIV2.msi](https://awscli.amazonaws.com/AWSCLIV2.msi)
   - Download the MSI installer

2. **Run Installer**
   - Double-click the downloaded MSI file
   - Follow the installation wizard
   - Accept all defaults

3. **Verify Installation**
   - Open new Command Prompt or PowerShell
   ```cmd
   aws --version
   ```

#### Method 2: PowerShell
```powershell
# Download and install
$ProgressPreference = 'SilentlyContinue'
Invoke-WebRequest -Uri "https://awscli.amazonaws.com/AWSCLIV2.msi" -OutFile "$env:TEMP\AWSCLIV2.msi"
Start-Process msiexec.exe -Wait -ArgumentList "/i $env:TEMP\AWSCLIV2.msi /quiet"
Remove-Item "$env:TEMP\AWSCLIV2.msi"
```

### macOS Installation

#### Method 1: GUI Installer (Recommended)
```bash
# Download and install
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
rm AWSCLIV2.pkg
```

#### Method 2: Homebrew
```bash
# Install using Homebrew
brew install awscli
```

### Linux Installation

#### Ubuntu/Debian
```bash
# Download and install
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Clean up
rm -rf awscliv2.zip aws/
```

#### Amazon Linux 2/CentOS/RHEL
```bash
# Download and install
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Clean up
rm -rf awscliv2.zip aws/
```

#### Arch Linux
```bash
# Using pacman
sudo pacman -S aws-cli-v2
```

### Verify AWS CLI Installation
```bash
# Check version
aws --version

# Should show: aws-cli/2.x.x Python/3.x.x Linux/x86_64 exe/x86_64
```

## Step 2: Install eksctl

### What is eksctl?
eksctl is the official CLI tool for creating and managing EKS clusters. It simplifies cluster creation and management compared to using the AWS CLI directly.

### Windows Installation

#### Method 1: GitHub Releases (Recommended)
```powershell
# Download and install eksctl
$EKSCTL_VERSION = "0.210.0"  # or latest version
Invoke-WebRequest -Uri "https://github.com/eksctl-io/eksctl/releases/download/v$EKSCTL_VERSION/eksctl_Windows_amd64.zip" -OutFile "$env:TEMP\eksctl.zip"
Expand-Archive -Path "$env:TEMP\eksctl.zip" -DestinationPath "$env:TEMP\eksctl"
Move-Item "$env:TEMP\eksctl\eksctl.exe" "$env:USERPROFILE\bin\eksctl.exe"
Remove-Item -Recurse "$env:TEMP\eksctl*"

# Add to PATH if needed
$env:PATH += ";$env:USERPROFILE\bin"
```

#### Method 2: Chocolatey
```powershell
# Using Chocolatey
choco install eksctl
```

### macOS Installation

#### Method 1: Homebrew (Recommended)
```bash
# Install using Homebrew
brew tap weaveworks/tap
brew install weaveworks/tap/eksctl
```

#### Method 2: Direct Download
```bash
# Download and install
EKSCTL_VERSION="0.210.0"  # or latest version
curl -sLO "https://github.com/eksctl-io/eksctl/releases/download/v${EKSCTL_VERSION}/eksctl_Darwin_amd64.tar.gz"
tar -xzf eksctl_Darwin_amd64.tar.gz -C /tmp && rm eksctl_Darwin_amd64.tar.gz
sudo mv /tmp/eksctl /usr/local/bin
```

### Linux Installation

#### Method 1: Direct Download (Recommended)
```bash
# Download and install latest eksctl
ARCH=amd64
PLATFORM=$(uname -s)_$ARCH

curl -sLO "https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_$PLATFORM.tar.gz"

# Optional: verify checksum
curl -sL "https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_checksums.txt" | grep $PLATFORM | sha256sum --check

tar -xzf eksctl_$PLATFORM.tar.gz -C /tmp && rm eksctl_$PLATFORM.tar.gz
sudo mv /tmp/eksctl /usr/local/bin
```

#### Method 2: Package Manager
```bash
# Arch Linux
yay -S eksctl-bin

# Homebrew on Linux
brew install eksctl
```

### Verify eksctl Installation
```bash
# Check version
eksctl version

# Should show: 0.210.0 or later
```

## Step 3: Install kubectl

### Windows Installation

#### Method 1: Direct Download
```powershell
# Download kubectl
$KUBECTL_VERSION = "v1.28.0"  # or latest stable
Invoke-WebRequest -Uri "https://dl.k8s.io/release/$KUBECTL_VERSION/bin/windows/amd64/kubectl.exe" -OutFile "$env:USERPROFILE\bin\kubectl.exe"

# Add to PATH if needed
$env:PATH += ";$env:USERPROFILE\bin"
```

#### Method 2: Chocolatey
```powershell
choco install kubernetes-cli
```

### macOS Installation

#### Method 1: Homebrew (Recommended)
```bash
brew install kubectl
```

#### Method 2: Direct Download
```bash
# Download latest stable version
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/darwin/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

### Linux Installation

#### Method 1: Direct Download (Recommended)
```bash
# Download latest stable version
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

#### Method 2: Package Manager
```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y kubectl

# CentOS/RHEL
sudo yum install -y kubectl

# Arch Linux
sudo pacman -S kubectl
```

### Verify kubectl Installation
```bash
# Check version
kubectl version --client

# Should show Client Version: v1.28.x or later
```

## Step 4: Install Helm (Optional but Recommended)

### What is Helm?
Helm is the package manager for Kubernetes, making it easy to install and manage applications on EKS clusters.

### Windows Installation
```powershell
# Using Chocolatey
choco install kubernetes-helm

# Or using Scoop
scoop install helm
```

### macOS Installation
```bash
# Using Homebrew
brew install helm
```

### Linux Installation
```bash
# Using installer script
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Or download directly
curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3
chmod 700 get_helm.sh
./get_helm.sh
```

### Verify Helm Installation
```bash
# Check version
helm version

# Should show version.BuildInfo{Version:"v3.x.x", ...}
```

## Step 5: Configure Auto-completion

### AWS CLI Auto-completion

#### Bash
```bash
echo 'complete -C aws_completer aws' >> ~/.bashrc
source ~/.bashrc
```

#### Zsh
```bash
echo 'autoload bashcompinit && bashcompinit && complete -C aws_completer aws' >> ~/.zshrc
source ~/.zshrc
```

#### PowerShell
```powershell
# Add to PowerShell profile
Register-ArgumentCompleter -Native -CommandName aws -ScriptBlock {
    param($commandName, $wordToComplete, $cursorPosition)
    $env:COMP_LINE=$wordToComplete
    $env:COMP_POINT=$cursorPosition
    aws_completer.exe | ForEach-Object {
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
    }
}
```

### kubectl Auto-completion

#### Bash
```bash
echo 'source <(kubectl completion bash)' >> ~/.bashrc
echo 'alias k=kubectl' >> ~/.bashrc
echo 'complete -F __start_kubectl k' >> ~/.bashrc
source ~/.bashrc
```

#### Zsh
```bash
echo 'source <(kubectl completion zsh)' >> ~/.zshrc
echo 'alias k=kubectl' >> ~/.zshrc
echo 'complete -F __start_kubectl k' >> ~/.zshrc
source ~/.zshrc
```

### eksctl Auto-completion

#### Bash
```bash
echo 'source <(eksctl completion bash)' >> ~/.bashrc
source ~/.bashrc
```

#### Zsh
```bash
echo 'source <(eksctl completion zsh)' >> ~/.zshrc
source ~/.zshrc
```

## Step 6: Install Additional Useful Tools

### aws-iam-authenticator
```bash
# This is usually installed with eksctl, but you can install separately
curl -o aws-iam-authenticator https://amazon-eks.s3.us-west-2.amazonaws.com/1.21.2/2021-07-05/bin/linux/amd64/aws-iam-authenticator
chmod +x ./aws-iam-authenticator
sudo mv ./aws-iam-authenticator /usr/local/bin
```

### jq (JSON processor)
```bash
# macOS
brew install jq

# Ubuntu/Debian
sudo apt-get install jq

# CentOS/RHEL
sudo yum install jq

# Windows (Chocolatey)
choco install jq
```

### yq (YAML processor)
```bash
# macOS
brew install yq

# Linux
sudo wget -qO /usr/local/bin/yq https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64
sudo chmod +x /usr/local/bin/yq

# Windows (Chocolatey)
choco install yq
```

## Step 7: Verify Complete Installation

### Run Comprehensive Test
```bash
# Test all tools
echo "=== AWS CLI ==="
aws --version

echo -e "\n=== eksctl ==="
eksctl version

echo -e "\n=== kubectl ==="
kubectl version --client

echo -e "\n=== helm ==="
helm version

echo -e "\n=== jq ==="
jq --version

echo -e "\n=== yq ==="
yq --version

echo -e "\n=== AWS CLI Configuration ==="
aws configure list
```

Expected output should show versions for all tools and AWS CLI configuration.

## Step 8: Set Up Development Environment

### Create Development Directory
```bash
# Create directory for Cloud Rigger projects
mkdir -p ~/cloudrigger-aws
cd ~/cloudrigger-aws

# Create subdirectories
mkdir -p {clusters,configs,scripts,backups}
```

### Set Useful Aliases
```bash
# Add to ~/.bashrc or ~/.zshrc
cat << 'EOF' >> ~/.bashrc
# Cloud Rigger aliases
alias k='kubectl'
alias kgp='kubectl get pods'
alias kgs='kubectl get services'
alias kgd='kubectl get deployments'
alias awsid='aws sts get-caller-identity'
alias eksl='eksctl get cluster'

# AWS shortcuts
alias awswhoami='aws sts get-caller-identity --query "Arn" --output text'
alias awsregion='aws configure get region'
EOF

source ~/.bashrc
```

## Troubleshooting Common Issues

### Issue: Command Not Found
**Windows**:
- Restart Command Prompt/PowerShell
- Check if installation directory is in PATH
- Run `refreshenv` if using Chocolatey

**macOS/Linux**:
```bash
# Reload shell configuration
source ~/.bashrc  # or ~/.zshrc

# Check PATH
echo $PATH

# Find where tool is installed
which aws
which eksctl
which kubectl
```

### Issue: Permission Denied (Linux/macOS)
```bash
# Fix ownership
sudo chown -R $(whoami) ~/.aws

# Fix permissions
chmod 600 ~/.aws/credentials
chmod 600 ~/.aws/config
```

### Issue: Outdated Versions
```bash
# Update AWS CLI
# Download and install latest version from AWS website

# Update eksctl
# Download latest from GitHub releases

# Update kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Update helm
helm repo update
```

### Issue: AWS CLI Configuration Problems
```bash
# Check configuration
aws configure list

# Reconfigure
aws configure

# Test credentials
aws sts get-caller-identity
```

## Tool Versions Summary

After installation, you should have these minimum versions:

```bash
aws --version          # aws-cli/2.12.3 or later
eksctl version         # 0.210.0 or later
kubectl version        # v1.28.0 or later
helm version           # v3.10.0 or later
```

## Next Steps

✅ **CLI Tools Installed Successfully**

Now you're ready to proceed to [IAM Setup](03-iam-setup.md) to configure users, roles, and permissions for EKS.

## Quick Reference Commands

```bash
# Version checks
aws --version
eksctl version
kubectl version --client
helm version

# Help commands
aws help
eksctl help
kubectl help
helm help

# Auto-completion test
aws s3 <TAB><TAB>
kubectl get <TAB><TAB>
eksctl create <TAB><TAB>
```

---
**Next**: [IAM Setup](03-iam-setup.md)