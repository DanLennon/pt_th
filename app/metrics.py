import logging
import random

import psutil
import GPUtil
import time
from dataclasses import dataclass
from typing import Optional


@dataclass
class SystemMetrics:
    timestamp: float
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    gpu_utilization: Optional[float] = None
    gpu_memory: Optional[float] = None
    temperature: Optional[float] = None


class MetricsCollector:
    def __init__(self):
        self.gpu_available = self._check_gpu_availability()

    def collect_metrics(self) -> SystemMetrics:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        disk = psutil.disk_usage("/")
        disk_percent = disk.percent

        gpu_util = gpu_mem = None
        if self.gpu_available:
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu = gpus[0]
                    gpu_util = gpu.load * 100
                    gpu_mem = gpu.memoryUtil * 100
            except Exception as e:
                logging.warning(f"GPU metrics unavailable: {e}")

        return SystemMetrics(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            disk_percent=disk_percent,
            gpu_utilization=gpu_util,
            gpu_memory=gpu_mem,
        )

    def _check_gpu_availability(self) -> bool:
        try:
            gpus = GPUtil.getGPUs()
            if not gpus:
                logging.info("No NVIDIA GPUs detected")
                return False
            gpu = gpus[0]

            logging.info(f"GPU detected: {gpu.name} (Memory: {gpu.memoryTotal}MB)")
            return True

        except Exception as e:
            logging.warning(f"GPU not accessible: {e}")
            return False
