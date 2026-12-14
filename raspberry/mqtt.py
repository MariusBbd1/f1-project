"""Publication MQTT vers le broker local. Sans paho ou sans broker, le jeu continue."""
import json


class Publisher:
    def __init__(self, host="localhost", enabled=True):
        self.client = None
        if not enabled:
            return
        try:
            import paho.mqtt.client as mqtt
            self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
            self.client.connect_async(host)
            self.client.loop_start()
        except Exception as e:
            print(f"MQTT désactivé : {e}")

    def publish(self, topic, payload, retain=False):
        if self.client:
            self.client.publish(topic, json.dumps(payload), qos=1, retain=retain)
