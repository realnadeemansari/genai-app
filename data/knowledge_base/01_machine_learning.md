# Machine Learning Fundamentals

Machine learning systems learn patterns from data and use those patterns to make predictions or decisions. A typical lifecycle includes data collection, validation, preprocessing, feature engineering, model training, evaluation, deployment, monitoring, and retraining.

Supervised learning uses labeled examples. Classification predicts categories such as fraud or not fraud, while regression predicts continuous values such as revenue or house price. Unsupervised learning works without target labels and includes clustering and dimensionality reduction.

A dataset is commonly divided into training, validation, and test sets. Training data is used to learn model parameters. Validation data supports model selection and hyperparameter tuning. Test data provides a final estimate on unseen data. Data leakage must be avoided because information from evaluation data or the future can make performance appear better than it really is.

Overfitting occurs when a model learns training-specific patterns and performs poorly on unseen data. Underfitting occurs when a model is too simple to capture useful patterns. Regularization, cross-validation, feature selection, and appropriate model complexity can improve generalization.

Classification metrics include accuracy, precision, recall, F1 score, ROC-AUC, and PR-AUC. Accuracy can be misleading for imbalanced classes. Precision measures how many predicted positives are actually positive. Recall measures how many actual positives were detected.

Regression metrics include MAE, MSE, RMSE, and R-squared. Metric selection should reflect the business objective.

Feature engineering converts raw data into model-ready features. Numerical features may require scaling. Categorical features can use one-hot or other encodings. Text and images require specialized representations.

Reproducible ML requires versioning code, data, configuration, dependencies, and model artifacts. A production model should be traceable to the data and code that produced it.
