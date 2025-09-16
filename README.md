# Hardware Monitor

A Python-based hardware monitoring system that collects system metrics and publishes them to AWS IoT Core via MQTT.

## Features

- Real-time hardware monitoring (CPU, memory, disk, network)
- AWS IoT Core integration via MQTT
- Alert management system
- Configurable metrics collection
- Docker containerization support
- Environment-based configuration

## Project Structure

```
proxteai_takehome/
├── Dockerfile              # Docker container configuration
├── pyproject.toml          # Python project configuration (uv)
├── uv.lock                 # Dependency lock file
└── app/
    ├── hardware_monitor.py    # Main monitoring application
    ├── metrics.py             # Metrics collection
    ├── metrics_publish.py     # MQTT publishing
    ├── alert_manager.py       # Alert handling
    └── load_config.py         # Configuration loading
```

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- Docker (for containerized deployment)
- AWS IoT Core setup with certificates

## Installation

### Local Development

1. Clone the repository:
   ```bash
   git clone https://github.com/DanLennon/pt_th.git
   cd proxteai_takehome
   ```

2. Install dependencies using uv:
   ```bash
   uv sync
   ```

3. Configure environment variables in `server.env`

4. Place your AWS IoT certificates in the `certs/` directory

### Docker Deployment

1. Build the Docker image:
   ```bash
   docker buildx build \
   --platform linux/amd64 \
   --build-arg ENV_FILE=server.env \
   --build-arg CERTS_DIR=certs \
   -t hardware-monitor:latest .
   ```
   #   


2. Run the container:
   ```bash
   docker run -d --name hw-monitor --privileged hardware-monitor
   ```

   **Note:** The `--privileged` flag may be required for hardware access.

## Configuration

Configure the application by editing `server.env` with your AWS IoT settings and monitoring preferences.

## Usage

### Local Execution

```bash
uv run app app/hardware_monitor.py
```

### Docker Execution

The container will automatically start the hardware monitor when run.

## AWS IoT Setup

1. Create an IoT Thing in AWS IoT Core
2. Generate and download certificates
3. Place certificates in the `certs/` directory
4. Update `server.env` with your IoT endpoint and configuration

## Monitoring

The system collects and publishes:
- CPU usage and load
- Memory utilization
- Disk space and I/O
- Network statistics
- System alerts and thresholds

## Health Checks

The Docker container includes health checks that verify the application is running correctly.

## Security

- Runs as non-root user in container
- Uses AWS IoT certificate-based authentication
- Environment-based configuration management

## Development

To contribute to this project:

1. Install development dependencies: `uv sync --dev`
2. Make your changes
3. Test locally before containerizing
4. Build and test the Docker container

