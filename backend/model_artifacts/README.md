# Backend Serving Model Artifacts

This directory serves as the runtime mount point for production-verified machine learning models, calibrated scalers, and ONNX runtime bundles.

> [!IMPORTANT]
> **Production Isolation Policy**:
> Heavy experimental weights and training checkpoints must NOT be checked into version control. Only cryptographically verified, audited production artifacts approved by the Model Registry are loaded into this directory during deployment.
