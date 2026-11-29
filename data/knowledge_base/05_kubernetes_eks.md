# Kubernetes and Amazon EKS

Kubernetes is a container orchestration platform. Important Kubernetes objects include Pods, Deployments, ReplicaSets, Services, ConfigMaps, Secrets, and Ingress.

A Pod is the basic deployable unit and can contain one or more containers. A Deployment manages a desired number of Pod replicas and supports rolling updates.

A ReplicaSet maintains a specified number of Pods. Deployments normally manage ReplicaSets automatically.

A Kubernetes Service provides a stable network endpoint for a set of Pods. ClusterIP is normally internal to the cluster. NodePort exposes a service through a port on each node. LoadBalancer can integrate with a cloud load balancer.

Ingress defines HTTP or HTTPS routing rules. In AWS, the AWS Load Balancer Controller can translate Kubernetes Ingress resources into Application Load Balancers and route traffic to Kubernetes Services.

Amazon EKS is a managed Kubernetes service. AWS manages the Kubernetes control plane while customers manage workloads and supporting resources.

Readiness probes indicate whether an application is ready to receive traffic. Liveness probes help detect unhealthy containers. Resource requests and limits help Kubernetes schedule workloads and constrain resource usage.

A model-serving application can run as a Deployment with multiple replicas behind a Service. An external Application Load Balancer can route client requests to that Service.

Kubernetes supports horizontal scaling by increasing the number of Pod replicas. Autoscaling policies can react to CPU, memory, or custom metrics depending on the configuration.
