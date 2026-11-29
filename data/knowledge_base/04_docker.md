# Docker and Containerization

Docker packages applications and dependencies into portable container images. A Dockerfile describes how an image is built.

A Python ML inference image may install Python, required libraries, application code, and a serving command. The resulting image can be tested locally and pushed to a container registry.

A container is a running instance of an image. Images are immutable artifacts identified by tags and, more reliably, by digests.

Amazon Elastic Container Registry, or ECR, is an AWS managed container registry. A CI/CD pipeline can build an ML inference image, push it to ECR, and deploy it to ECS or EKS.

Containerized inference applications commonly expose an HTTP API. The API receives input data and returns predictions. Production services should validate requests, handle errors, configure timeouts, and provide health endpoints.

Docker images should use appropriate base images and dependency versions. Security practices include vulnerability scanning, avoiding unnecessary packages, running as a non-root user when practical, and never hard-coding secrets into images.

Containers make deployment environments more reproducible because application dependencies are packaged with the application. However, containers do not remove the need for monitoring, security, resource management, and CI/CD.
