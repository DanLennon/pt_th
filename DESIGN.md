# Hardware Monitor: Design Overview

## Architectural Choices
- **Modular Python Application**: The system is split into focused modules (`metrics`, `metrics_publish`, `alert_manager`, etc.) for maintainability and extensibility.
- **MQTT for IoT Communication**: Metrics are published to AWS IoT Core using MQTT, a lightweight protocol ideal for unreliable networks and resource-constrained devices.
- **AWS IoT Core as Cloud Backend**: Chosen for its managed, scalable, and secure device connectivity, native MQTT support, and integration with AWS services (vs. custom brokers or other cloud platforms).
- **Configuration via Environment and Files**: Device-specific settings and credentials are managed through environment variables and config files, supporting easy deployment and updates.
- **Containerization (Docker)**: The app runs in a Docker container for consistent environments, simplified updates, and isolation from host systems.

## Trade-offs Considered
- **Docker vs. Native Execution**: Docker simplifies deployment and security but adds overhead. For most edge devices, the overhead is acceptable given the operational benefits.
- **MQTT vs. HTTP**: MQTT is more efficient for telemetry and device-to-cloud communication, but less suitable for large payloads or complex queries.
- **MQTT vs. S3**: S3 is designed for bulk storage and batch uploads, not real-time telemetry. Using S3 would require devices to buffer data and upload periodically, increasing latency and complexity. MQTT enables low-latency, event-driven communication ideal for monitoring and alerting use cases.
- **AWS IoT Core vs. Alternatives**: AWS IoT Core provides managed device authentication, scalability, and integration with AWS analytics and alerting. Alternatives (self-hosted brokers, other clouds) would require more operational overhead, custom security, and scaling solutions.

## Scalability Across Thousands of Devices
- **Stateless Design**: Each device operates independently, reporting metrics to AWS IoT Core. No device-to-device dependencies.
- **Cloud-Native Integration**: AWS IoT Core can handle millions of simultaneous connections, scaling horizontally as more devices come online.
- **Device Provisioning**: Certificates and configuration files allow automated, secure onboarding of new devices.
- **Monitoring and Alerting**: Centralized cloud dashboards and alerting can aggregate data and trigger actions at scale.

## Security Considerations
- **Credential Management**: AWS IoT certificates are stored securely on each device and never hard-coded. Docker image does not bake in secrets.
- **Data Exposure**: All communication is encrypted (TLS) via AWS IoT Core. Sensitive data is not exposed in logs or error messages.
- **Least Privilege**: The container runs as a non-root user. Only required ports and permissions are granted.
- **Update and Patchability**: Containerization allows for rapid updates and rollbacks, reducing exposure to vulnerabilities.
- **Environment Isolation**: Docker ensures the app is isolated from the host, limiting the blast radius of any compromise.

---
This architecture is designed for reliability, security, and operational simplicity at scale, leveraging cloud-native patterns and best practices for IoT deployments.

