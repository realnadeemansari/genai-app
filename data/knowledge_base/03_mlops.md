# MLOps

MLOps applies software engineering and operational practices to machine learning systems. The goal is to make ML development, deployment, monitoring, and maintenance repeatable and reliable.

A typical MLOps workflow includes source control, data validation, preprocessing, training, evaluation, model registration, deployment, monitoring, and retraining.

Continuous integration can run unit tests, integration tests, linting, dependency checks, and container builds. Continuous delivery can deploy infrastructure and applications automatically after validation.

GitHub Actions and AWS CodeBuild can execute CI/CD workflows. AWS CDK can define cloud infrastructure as code and synthesize CloudFormation templates.

Infrastructure should be separated into logical components. For example, an ML platform can contain S3, IAM, networking, SageMaker, ECR, and pipeline resources.

IAM roles should follow least privilege. A deployment role should have only the permissions needed for deployment operations. AWS Secrets Manager can store sensitive configuration instead of placing secrets in source code.

Model monitoring should track technical and ML-specific signals. Examples include request rate, error rate, latency, resource utilization, input distributions, prediction distributions, data quality, and model quality.

Data drift occurs when the distribution of production inputs changes over time. Model degradation can occur when the relationship between inputs and targets changes.

A mature MLOps system can connect monitoring signals to investigation and retraining workflows. Versioning should make it possible to identify the model, data, code, and configuration responsible for a prediction.
