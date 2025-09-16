import json
import logging
from typing import Dict, List, Any
from dataclasses import dataclass

import requests

from app.load_config import ThresholdConfig, SlackConfig
from app.metrics import SystemMetrics


@dataclass
class AlertThreshold:
    metric: str
    warning: float


def _get_metric_value(metrics: "SystemMetrics") -> Dict[str, Any]:
    return {
        "CPU": getattr(metrics, "cpu_percent", None),
        "Memory": getattr(metrics, "memory_percent", None),
        "Disk": getattr(metrics, "disk_percent", None),
        "GPU Utilization": getattr(metrics, "gpu_utilization", None),
        "GPU Memory": getattr(metrics, "gpu_memory", None),
    }


class AlertManager:
    def __init__(self, thresholds: "ThresholdConfig", slack_config: "SlackConfig"):
        self.logger = logging.getLogger(__name__)
        self.slack_config = slack_config

        self.thresholds: Dict[str, "AlertThreshold"] = {
            "CPU": AlertThreshold(metric="CPU", warning=float(thresholds.cpu_warning)),
            "Memory": AlertThreshold(
                metric="Memory", warning=float(thresholds.memory_warning)
            ),
            "Disk": AlertThreshold(
                metric="Disk", warning=float(thresholds.disk_warning)
            ),
            "GPU Utilization": AlertThreshold(
                metric="GPU Utilization",
                warning=float(thresholds.gpu_utilization_warning),
            ),
            "GPU Memory": AlertThreshold(
                metric="GPU Memory", warning=float(thresholds.gpu_memory_warning)
            ),
        }

    def check_thresholds(self, metrics: "SystemMetrics"):
        metric_values = _get_metric_value(metrics)

        for metric_name, value in metric_values.items():
            threshold = self.thresholds[metric_name]
            if value is None:
                self.logger.warning(f"WARNING: {metric_name} was unavailable. This may indicate an issue with the system%)")
            elif value >= threshold.warning:
                self.logger.warning(f"WARNING: {metric_name} at {value:.1f}% (threshold: {threshold.warning}%)")

    def send_slack_status(self, metrics: SystemMetrics, device_id: str):
        metric_values = _get_metric_value(metrics)
        lines = [
            f"{name}: {value}%"
            for name, value in metric_values.items()
            if value is not None
        ]

        message = f"*System Status Update {device_id}:*\n" + "\n".join(lines)

        # Send to Slack
        payload = {"text": message}
        response = requests.post(
            self.slack_config.webhook_url,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
        )

        if response.status_code != 200:
            raise ValueError(f"Slack returned {response.status_code}: {response.text}")



