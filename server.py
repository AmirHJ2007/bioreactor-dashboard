from flask import Flask , send_from_directory, jsonify , request
import os
import json
import time
import paho.mqtt.client as mqtt
broker_add = "engf0001.cs.ucl.ac.uk"
port = 1883
recieve_topic = "group34/sensors/#"

# MQTT connection status, shown at the top of the dashboard
mqtt_state = {"connected": False, "last_message": None}

def on_connect ( client, user_data , flags, reason_code, peroperties):
    print("connected:", end = " ")
    print (reason_code)
    mqtt_state["connected"] = not reason_code.is_failure
    client.subscribe(recieve_topic)

def on_disconnect(client, user_data, flags, reason_code, properties):
    print("disconnected:", reason_code)
    mqtt_state["connected"] = False

def on_message(client, userdata, msg):
    mqtt_state["last_message"] = time.time()
    sensor_val = msg.payload.decode()
    try:
        sensor_val = float(sensor_val)
    except ValueError:
        return 
    key = msg.topic.split("/")[-1]
    if key in data:
        data[key]["current"] = sensor_val
    print(msg.topic, sensor_val)

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="group34-dashboard")
mqtt_client.on_connect = on_connect 
mqtt_client.on_message = on_message
mqtt_client.on_disconnect = on_disconnect


data = {
    "temp" : {
        "current": 36.6,
        "target": 37.0
    },
    "ph" : {
        "current": 7.08,
        "target": 7.20
    },
    "rpm": {
        "current": 236,
        "target": 250
    }
}

app = Flask(__name__)

upload_file = app.root_path

@app.route("/")
def show_hello():
    return  send_from_directory(upload_file, "index.html")

@app.route("/api/status")
def show_data():
    with open("target_data.json", "r", encoding="utf-8") as file:
        target_data = json.load(file)
        for i in data:
            data[i]["target"] = target_data[i]
    

    return jsonify(data) 

@app.route("/api/mqtt")
def show_mqtt():
    last = mqtt_state["last_message"]
    return jsonify(
        connected = mqtt_state["connected"],
        broker = broker_add,
        seconds_since_message = None if last is None else round(time.time() - last, 1),
    )

@app.route("/api/setpoint", methods=["POST"])
def change_target():
    change = request.get_json()
    key = change.get("key")

    if key not in data:
        return jsonify(status="not ok", code = 400)
    
    value = change.get("value")
    try:
        value = float(value)
    except (ValueError, TypeError):
        return jsonify(status = "target va;ue is not number", code = 400)
    topic = f"group34/targets/{key}"
    mqtt_client.publish(topic, str(value), retain=True)
    print("we published sth ")

    
    data[key]["target"] = value

    new_target = {}
    for i in data:
        new_target[i] = data[i]["target"]

    with open("target_data.json", "w", encoding="utf-8") as file:
        json.dump(new_target, file, indent=4)

    return jsonify(status = "ok", code = 200)


if __name__ == "__main__":
    mqtt_client.connect(broker_add, port)
    mqtt_client.loop_start()
    app.run(port=5001, debug=True , use_reloader=False)
