import asyncio
import logging
import time
from app.alert_manager import AlertManager
from app.load_config import load_config
from app.metrics import MetricsCollector
from app.metrics_publish import MetricsPublisher


class HardwareMonitor:
    def __init__(self):
        self.config = load_config()
        self.collector = MetricsCollector()
        self.publisher = MetricsPublisher(self.config.mqtt)
        self.alert_manager = AlertManager(self.config.thresholds, self.config.slack)

        self.interval = self.config.collection_interval
        self.running = True
        self.last_alert_sent = 0
        self.alert_send_interval = getattr(self.config, "alert_send_interval", 1800)

    async def run(self):
        logging.info(f"Starting hardware monitoring (interval: {self.interval}s)")

        while self.running:
            try:
                metrics = self.collector.collect_metrics()
                logging.info("Collected metrics")

                self.alert_manager.check_thresholds(metrics)

                now = time.time()
                if now - self.last_alert_sent >= self.alert_send_interval:
                    self.alert_manager.send_slack_status(metrics, self.config.device.id)
                    self.last_alert_sent = now

                success = self.publisher.publish_metrics(metrics)
                if success:
                    logging.info("Metrics published successfully")
                else:
                    logging.error("Failed to publish metrics")

            except Exception as e:
                logging.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(5)  # brief pause before retry
            else:
                # wait until next collection cycle
                await asyncio.sleep(self.interval)


if __name__ == "__main__":
    try:
        asyncio.run(HardwareMonitor().run())
    except KeyboardInterrupt:
        logging.info("Hardware monitor stopped.")
