from typing import Dict, List, Optional, Any
import yaml
import json
from kubernetes import client, config
from .base import (
    Workload, WorkloadResource, WorkloadType, ManagedKubernetesCluster,
    CloudEnvironment, CloudProviderType
)


class WorkloadTransformer:
    """Handles transformation of workloads between different cloud providers"""
    
    def __init__(self):
        self.provider_transformations = {
            (CloudProviderType.AWS, CloudProviderType.AZURE): self._aws_to_azure,
            (CloudProviderType.AZURE, CloudProviderType.AWS): self._azure_to_aws,
            (CloudProviderType.AWS, CloudProviderType.AWS): self._no_transform,
            (CloudProviderType.AZURE, CloudProviderType.AZURE): self._no_transform,
        }
    
    def transform_workload(self, workload: Workload, source_provider: CloudProviderType, 
                          target_provider: CloudProviderType) -> Workload:
        """Transform a workload from source provider format to target provider format"""
        
        transformation_key = (source_provider, target_provider)
        if transformation_key not in self.provider_transformations:
            raise ValueError(f"Transformation from {source_provider} to {target_provider} not supported")
        
        transformer = self.provider_transformations[transformation_key]
        return transformer(workload)
    
    def _no_transform(self, workload: Workload) -> Workload:
        """No transformation needed for same provider"""
        return workload
    
    def _aws_to_azure(self, workload: Workload) -> Workload:
        """Transform AWS-specific configurations to Azure equivalents"""
        transformed_resources = []
        
        for resource in workload.resources:
            transformed_resource = WorkloadResource(
                name=resource.name,
                namespace=resource.namespace,
                resource_type=resource.resource_type,
                manifest=resource.manifest.copy(),
                dependencies=resource.dependencies.copy(),
                provider_specific_annotations={}
            )
            
            # Transform AWS-specific annotations and configurations
            manifest = transformed_resource.manifest
            
            # Handle LoadBalancer services
            if resource.resource_type == WorkloadType.SERVICE and manifest.get("spec", {}).get("type") == "LoadBalancer":
                # Transform AWS ALB annotations to Azure equivalents
                annotations = manifest.get("metadata", {}).get("annotations", {})
                new_annotations = {}
                
                for key, value in annotations.items():
                    if key.startswith("service.beta.kubernetes.io/aws-"):
                        # Transform AWS-specific service annotations
                        if "load-balancer-type" in key and value == "nlb":
                            new_annotations["service.beta.kubernetes.io/azure-load-balancer-internal"] = "true"
                        elif "load-balancer-backend-protocol" in key:
                            # Azure doesn't need backend protocol specification in the same way
                            continue
                    elif key.startswith("kubernetes.io/elb"):
                        # Skip ELB-specific annotations
                        continue
                    else:
                        new_annotations[key] = value
                
                manifest.setdefault("metadata", {})["annotations"] = new_annotations
            
            # Handle Ingress transformations
            elif resource.resource_type == WorkloadType.INGRESS:
                annotations = manifest.get("metadata", {}).get("annotations", {})
                new_annotations = {}
                
                for key, value in annotations.items():
                    if key == "kubernetes.io/ingress.class" and value == "alb":
                        new_annotations["kubernetes.io/ingress.class"] = "azure/application-gateway"
                    elif key.startswith("alb.ingress.kubernetes.io/"):
                        # Transform ALB-specific annotations to Application Gateway
                        if "scheme" in key:
                            new_annotations["appgw.ingress.kubernetes.io/backend-protocol"] = "http"
                    else:
                        new_annotations[key] = value
                
                manifest.setdefault("metadata", {})["annotations"] = new_annotations
            
            # Handle PersistentVolumeClaim storage classes
            elif resource.resource_type == WorkloadType.PERSISTENTVOLUMECLAIM:
                spec = manifest.get("spec", {})
                if spec.get("storageClassName") == "gp2":
                    spec["storageClassName"] = "managed-premium"
                elif spec.get("storageClassName") == "gp3":
                    spec["storageClassName"] = "managed-premium"
            
            transformed_resources.append(transformed_resource)
        
        return Workload(
            name=workload.name,
            namespace=workload.namespace,
            resources=transformed_resources,
            labels=workload.labels.copy(),
            annotations=workload.annotations.copy(),
            source_cluster=workload.source_cluster
        )
    
    def _azure_to_aws(self, workload: Workload) -> Workload:
        """Transform Azure-specific configurations to AWS equivalents"""
        transformed_resources = []
        
        for resource in workload.resources:
            transformed_resource = WorkloadResource(
                name=resource.name,
                namespace=resource.namespace,
                resource_type=resource.resource_type,
                manifest=resource.manifest.copy(),
                dependencies=resource.dependencies.copy(),
                provider_specific_annotations={}
            )
            
            manifest = transformed_resource.manifest
            
            # Handle LoadBalancer services
            if resource.resource_type == WorkloadType.SERVICE and manifest.get("spec", {}).get("type") == "LoadBalancer":
                annotations = manifest.get("metadata", {}).get("annotations", {})
                new_annotations = {}
                
                for key, value in annotations.items():
                    if key.startswith("service.beta.kubernetes.io/azure-"):
                        if "load-balancer-internal" in key and value == "true":
                            new_annotations["service.beta.kubernetes.io/aws-load-balancer-internal"] = "true"
                            new_annotations["service.beta.kubernetes.io/aws-load-balancer-type"] = "nlb"
                    else:
                        new_annotations[key] = value
                
                manifest.setdefault("metadata", {})["annotations"] = new_annotations
            
            # Handle Ingress transformations
            elif resource.resource_type == WorkloadType.INGRESS:
                annotations = manifest.get("metadata", {}).get("annotations", {})
                new_annotations = {}
                
                for key, value in annotations.items():
                    if key == "kubernetes.io/ingress.class" and value == "azure/application-gateway":
                        new_annotations["kubernetes.io/ingress.class"] = "alb"
                        new_annotations["alb.ingress.kubernetes.io/scheme"] = "internet-facing"
                        new_annotations["alb.ingress.kubernetes.io/target-type"] = "ip"
                    elif key.startswith("appgw.ingress.kubernetes.io/"):
                        # Transform Application Gateway annotations to ALB
                        if "backend-protocol" in key:
                            new_annotations["alb.ingress.kubernetes.io/backend-protocol"] = value
                    else:
                        new_annotations[key] = value
                
                manifest.setdefault("metadata", {})["annotations"] = new_annotations
            
            # Handle PersistentVolumeClaim storage classes
            elif resource.resource_type == WorkloadType.PERSISTENTVOLUMECLAIM:
                spec = manifest.get("spec", {})
                if spec.get("storageClassName") == "managed-premium":
                    spec["storageClassName"] = "gp3"
                elif spec.get("storageClassName") == "managed":
                    spec["storageClassName"] = "gp2"
            
            transformed_resources.append(transformed_resource)
        
        return Workload(
            name=workload.name,
            namespace=workload.namespace,
            resources=transformed_resources,
            labels=workload.labels.copy(),
            annotations=workload.annotations.copy(),
            source_cluster=workload.source_cluster
        )


class WorkloadDiscovery:
    """Discovers and extracts workloads from Kubernetes clusters"""
    
    def __init__(self, kubeconfig_path: Optional[str] = None):
        if kubeconfig_path:
            config.load_kube_config(config_file=kubeconfig_path)
        else:
            try:
                config.load_incluster_config()
            except:
                config.load_kube_config()
        
        self.v1 = client.CoreV1Api()
        self.apps_v1 = client.AppsV1Api()
        self.networking_v1 = client.NetworkingV1Api()
        self.batch_v1 = client.BatchV1Api()
    
    def discover_workload(self, workload_name: str, namespace: str = "default", 
                         label_selector: Optional[str] = None) -> Workload:
        """Discover a workload by name and/or labels"""
        
        if label_selector:
            selector = label_selector
        else:
            # Try to find resources with the workload name
            selector = f"app={workload_name}"
        
        resources = []
        
        # Discover Deployments
        deployments = self.apps_v1.list_namespaced_deployment(
            namespace=namespace, label_selector=selector
        )
        for deployment in deployments.items:
            resources.append(self._convert_to_workload_resource(deployment, WorkloadType.DEPLOYMENT))
        
        # Discover Services
        services = self.v1.list_namespaced_service(
            namespace=namespace, label_selector=selector
        )
        for service in services.items:
            resources.append(self._convert_to_workload_resource(service, WorkloadType.SERVICE))
        
        # Discover ConfigMaps
        configmaps = self.v1.list_namespaced_config_map(
            namespace=namespace, label_selector=selector
        )
        for cm in configmaps.items:
            resources.append(self._convert_to_workload_resource(cm, WorkloadType.CONFIGMAP))
        
        # Discover Secrets
        secrets = self.v1.list_namespaced_secret(
            namespace=namespace, label_selector=selector
        )
        for secret in secrets.items:
            if secret.type != "kubernetes.io/service-account-token":  # Skip service account tokens
                resources.append(self._convert_to_workload_resource(secret, WorkloadType.SECRET))
        
        # Discover Ingresses
        try:
            ingresses = self.networking_v1.list_namespaced_ingress(
                namespace=namespace, label_selector=selector
            )
            for ingress in ingresses.items:
                resources.append(self._convert_to_workload_resource(ingress, WorkloadType.INGRESS))
        except Exception:
            pass  # Ingress API might not be available
        
        # Discover PVCs
        pvcs = self.v1.list_namespaced_persistent_volume_claim(
            namespace=namespace, label_selector=selector
        )
        for pvc in pvcs.items:
            resources.append(self._convert_to_workload_resource(pvc, WorkloadType.PERSISTENTVOLUMECLAIM))
        
        return Workload(
            name=workload_name,
            namespace=namespace,
            resources=resources,
            labels={},
            annotations={}
        )
    
    def _convert_to_workload_resource(self, k8s_resource: Any, resource_type: WorkloadType) -> WorkloadResource:
        """Convert a Kubernetes resource to a WorkloadResource"""
        
        # Convert the Kubernetes resource to a dictionary
        resource_dict = self._k8s_object_to_dict(k8s_resource)
        
        # Clean up the resource (remove status, managed fields, etc.)
        cleaned_dict = self._clean_resource_dict(resource_dict)
        
        return WorkloadResource(
            name=k8s_resource.metadata.name,
            namespace=k8s_resource.metadata.namespace or "default",
            resource_type=resource_type,
            manifest=cleaned_dict,
            dependencies=self._extract_dependencies(cleaned_dict, resource_type)
        )
    
    def _k8s_object_to_dict(self, obj: Any) -> Dict[str, Any]:
        """Convert a Kubernetes API object to a dictionary"""
        return client.ApiClient().sanitize_for_serialization(obj)
    
    def _clean_resource_dict(self, resource_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Clean up a resource dictionary by removing runtime fields"""
        cleaned = resource_dict.copy()
        
        # Remove status
        if "status" in cleaned:
            del cleaned["status"]
        
        # Clean up metadata
        if "metadata" in cleaned:
            metadata = cleaned["metadata"]
            # Remove runtime fields
            for field in ["uid", "resourceVersion", "generation", "creationTimestamp", "managedFields"]:
                if field in metadata:
                    del metadata[field]
        
        return cleaned
    
    def _extract_dependencies(self, resource_dict: Dict[str, Any], resource_type: WorkloadType) -> List[str]:
        """Extract dependencies from a resource"""
        dependencies = []
        
        if resource_type == WorkloadType.DEPLOYMENT:
            spec = resource_dict.get("spec", {})
            template = spec.get("template", {}).get("spec", {})
            
            # Extract ConfigMap and Secret references
            for container in template.get("containers", []):
                # Environment variables
                for env in container.get("env", []):
                    if "valueFrom" in env:
                        if "configMapKeyRef" in env["valueFrom"]:
                            dependencies.append(f"configmap/{env['valueFrom']['configMapKeyRef']['name']}")
                        elif "secretKeyRef" in env["valueFrom"]:
                            dependencies.append(f"secret/{env['valueFrom']['secretKeyRef']['name']}")
                
                # Volume mounts
                for volume_mount in container.get("volumeMounts", []):
                    volume_name = volume_mount["name"]
                    # Find corresponding volume
                    for volume in template.get("volumes", []):
                        if volume["name"] == volume_name:
                            if "configMap" in volume:
                                dependencies.append(f"configmap/{volume['configMap']['name']}")
                            elif "secret" in volume:
                                dependencies.append(f"secret/{volume['secret']['secretName']}")
                            elif "persistentVolumeClaim" in volume:
                                dependencies.append(f"persistentvolumeclaim/{volume['persistentVolumeClaim']['claimName']}")
        
        return dependencies


class WorkloadMigrator:
    """Orchestrates workload migration between clusters"""
    
    def __init__(self):
        self.transformer = WorkloadTransformer()
    
    def migrate_workload(self, workload_name: str, namespace: str,
                        source_cluster: ManagedKubernetesCluster,
                        target_cluster: ManagedKubernetesCluster,
                        dry_run: bool = False) -> Dict[str, Any]:
        """Migrate a workload from source to target cluster"""
        
        migration_result = {
            "workload_name": workload_name,
            "namespace": namespace,
            "source_cluster": source_cluster.name,
            "target_cluster": target_cluster.name,
            "status": "started",
            "steps": [],
            "issues": []
        }
        
        try:
            # Step 1: Extract workload from source cluster
            migration_result["steps"].append("Extracting workload from source cluster")
            workload = source_cluster.extract_workload(workload_name, namespace)
            
            # Step 2: Transform workload for target provider
            migration_result["steps"].append("Transforming workload for target provider")
            transformed_workload = self.transformer.transform_workload(
                workload, source_cluster.provider_type, target_cluster.provider_type
            )
            
            # Step 3: Validate compatibility with target cluster
            migration_result["steps"].append("Validating compatibility with target cluster")
            compatibility_issues = target_cluster.validate_workload_compatibility(transformed_workload)
            if compatibility_issues:
                migration_result["issues"].extend(compatibility_issues)
                if not dry_run and compatibility_issues:
                    migration_result["status"] = "failed"
                    migration_result["error"] = f"Compatibility issues: {compatibility_issues}"
                    return migration_result
            
            # Step 4: Deploy to target cluster (if not dry run)
            if not dry_run:
                migration_result["steps"].append("Deploying workload to target cluster")
                deployment_result = target_cluster.deploy_workload(transformed_workload)
                migration_result["deployment_result"] = deployment_result
                
                # Step 5: Validate deployment
                migration_result["steps"].append("Validating deployment")
                # TODO: Add deployment validation logic
                
                migration_result["status"] = "completed"
            else:
                migration_result["status"] = "dry_run_completed"
                migration_result["transformed_workload"] = transformed_workload.dict()
            
        except Exception as e:
            migration_result["status"] = "failed"
            migration_result["error"] = str(e)
        
        return migration_result