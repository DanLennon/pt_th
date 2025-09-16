from app.load_config import MQTTConfig
import json
import logging
from awscrt import io, mqtt
from awsiot import mqtt_connection_builder
from app.metrics import SystemMetrics


class MetricsPublisher:
    def __init__(self, mqttConfig: MQTTConfig):
        self.endpoint = mqttConfig.endpoint
        self.client_id = mqttConfig.client_id
        self.ca_cert = mqttConfig.ca_cert
        self.cert_file = mqttConfig.cert_file
        self.key_file = mqttConfig.key_file
        self.topic = mqttConfig.topic_formatted

        event_loop_group = io.EventLoopGroup(1)
        host_resolver = io.DefaultHostResolver(event_loop_group)
        client_bootstrap = io.ClientBootstrap(event_loop_group, host_resolver)

        self.mqtt_connection = mqtt_connection_builder.mtls_from_path(
            endpoint=self.endpoint,
            cert_filepath=self.cert_file,
            pri_key_filepath=self.key_file,
            ca_filepath=self.ca_cert,
            client_bootstrap=client_bootstrap,
            client_id="basicPubSub",
            clean_session=False,
            keep_alive_secs=30,
        )

        logging.info(f"Connecting to {self.endpoint} with client ID {self.client_id}")
        connect_future = self.mqtt_connection.connect()
        connect_future.result()
        logging.info("Connected to AWS IoT Core.")

    def publish_metrics(self, metrics: SystemMetrics):
        """Publish metrics to AWS IoT Core via MQTT"""
        payload = {
            "device_id": self.topic,
            "timestamp": metrics.timestamp,
            "metrics": {
                "cpu_percent": metrics.cpu_percent,
                "memory_percent": metrics.memory_percent,
                "disk_percent": metrics.disk_percent,
                "gpu_utilization": metrics.gpu_utilization,
                "gpu_memory": metrics.gpu_memory,
            },
        }

        message = json.dumps(payload)
        logging.info(f"Publishing to {self.topic}: {message}")
        pub_future, _ = self.mqtt_connection.publish(
            topic=self.topic, payload=message, qos=mqtt.QoS.AT_LEAST_ONCE
        )
        result = pub_future.result()
        if result["packet_id"]:
            return True

        return False
