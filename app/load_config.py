import os
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Optional

# Load environment variables from .env file
load_dotenv()


@dataclass
class DeviceConfig:
    id: str = os.getenv("DEVICE__ID", "default-device")
    location: str = os.getenv("DEVICE__LOCATION", "unknown")
    site_id: str = os.getenv("DEVICE__SITE_ID", "default-site")


@dataclass
class MQTTConfig:
    endpoint: str = os.getenv("MQTT__ENDPOINT", "localhost")
    client_id: str = os.getenv("MQTT__CLIENT_ID", "basicPubSub")
    port: int = int(os.getenv("MQTT__PORT", "1883"))
    topic: str = os.getenv("MQTT__TOPIC", "metrics/data")
    ca_cert: str = os.getenv("SSL__CA_CERT", "")
    cert_file: str = os.getenv("SSL__CERT_FILE", "")
    key_file: str = os.getenv("SSL__KEY_FILE", "")

    @property
    def topic_formatted(self) -> str:
        """Format topic with actual device ID"""
        device_id = os.getenv("DEVICE__ID", "default-device")
        return self.topic.format(device_id=device_id)


@dataclass
class ThresholdConfig:
    cpu_warning: float = os.getenv("THRESHOLDS__CPU__WARNING", "90.0")
    memory_warning: float = os.getenv("THRESHOLDS__MEMORY__WARNING", "90.0")
    disk_warning: float = os.getenv("THRESHOLDS__DISK__WARNING", "90.0")
    gpu_utilization_warning: float = os.getenv("THRESHOLDS__GPU__UTILIZATION__WARNING", "90.0")
    gpu_memory_warning: float = os.getenv("THRESHOLDS__GPU__MEMORY__WARNING", "90.0")


@dataclass
class SlackConfig:
    webhook_url: Optional[str] = os.getenv("SLACK_WEBHOOK_URL")
    enabled: bool = os.getenv("SLACK_ENABLED", "false").lower() == "true"


@dataclass
class AppConfig:
    device: DeviceConfig
    mqtt: MQTTConfig
    thresholds: ThresholdConfig
    slack: SlackConfig

    collection_interval: int = int(os.getenv("COLLECTION_INTERVAL", "30"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "/var/log/hardware-monitor.log")

    def __post_init__(self):
        """Validate configuration after initialization"""
        if not self.device.id:
            raise ValueError("DEVICE__ID is required")
        if not self.mqtt.endpoint:
            raise ValueError("MQTT__ENDPOINT is required")


# Initialize configuration
def load_config() -> AppConfig:
    load_dotenv(dotenv_path=".env")
    return AppConfig(
        device=DeviceConfig(),
        mqtt=MQTTConfig(),
        thresholds=ThresholdConfig(),
        slack=SlackConfig(),
    )
