# Amazon SageMaker

Amazon SageMaker provides managed capabilities for building, training, deploying, and operating machine learning models.

A SageMaker training job runs training code on managed compute. It receives input data, executes a training script, and produces model artifacts, commonly stored in Amazon S3.

SageMaker Processing Jobs can be used for preprocessing, feature engineering, evaluation, and other data processing workloads. A processing job can read input data and write outputs to S3.

A SageMaker model represents the information needed to deploy a trained artifact with an inference container. The model can be deployed through an endpoint configuration to a real-time endpoint.

A real-time SageMaker endpoint provides low-latency inference. A client sends an inference request, the serving container processes it, and a prediction is returned.

Endpoints can use multiple instances for availability and scaling. Autoscaling can adjust capacity based on demand. Instance selection affects cost, memory, CPU/GPU availability, and latency.

SageMaker Model Registry provides model version management. A registered model can contain the model artifact, inference configuration, metadata, and evaluation information. Approval states can be integrated into deployment workflows.

SageMaker Pipelines can automate processing, training, evaluation, registration, and deployment-related workflows. Pipeline parameters make workflows reusable across environments.

SageMaker Model Monitor can monitor deployed models. Data quality monitoring can identify changes or quality problems in incoming data. Model quality monitoring can evaluate performance when ground-truth labels become available.

SageMaker is particularly useful when teams want managed infrastructure for the machine learning lifecycle rather than building every training and serving component themselves.
