import serial
import json
import time
import paho.mqtt.client as mqtt

# -----------------------------
# Serial settings
# -----------------------------
SERIAL_PORT = "/dev/ttyUSB0"   # άλλαξέ το σε /dev/ttyUSB0 αν χρειάζεται
BAUD_RATE = 9600

# -----------------------------
# MQTT settings
# -----------------------------
MQTT_BROKER = "192.168.1.213"   # Rasberry Pi IP
MQTT_PORT = 1883
MQTT_TOPIC = "home/dht11"

# -----------------------------
# MQTT client
# -----------------------------
client = mqtt.Client()

def main():
    try:
        print("Connecting to MQTT broker...")
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
        print("Connected to MQTT broker:", MQTT_BROKER)

        print("Connecting to Arduino on", SERIAL_PORT)
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("Connected to Arduino.")
        print("Publishing data to topic:", MQTT_TOPIC)
        print("-" * 40)

        while True:
            line = arduino.readline().decode("utf-8", errors="ignore").strip()

            if not line:
                continue

            try:
                data = json.loads(line)

                if "error" in data:
                    print("Arduino error:", data["error"])
                    continue

                temperature = data["temperature"]
                humidity = data["humidity"]
                heat_index = data["heatIndex"]

                payload = {
                    "temperature": temperature,
                    "humidity": humidity,
                    "heatIndex": heat_index
                }

                payload_json = json.dumps(payload)

                result = client.publish(MQTT_TOPIC, payload_json)

                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    print("Published:", payload_json)
                else:
                    print("Publish failed. Code:", result.rc)

            except json.JSONDecodeError:
                print("Invalid JSON received from Arduino:", line)

    except serial.SerialException as e:
        print("Serial error:", e)
        print("Check Arduino USB connection and SERIAL_PORT.")

    except ConnectionRefusedError:
        print("MQTT connection refused.")
        print("Check if Mosquitto is running on the laptop and port 1883 is open.")

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    finally:
        try:
            arduino.close()
        except:
            pass

        client.loop_stop()
        client.disconnect()
        print("Closed connections.")

if __name__ == "__main__":
    main()