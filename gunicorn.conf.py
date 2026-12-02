# Render settings for the bioreactor dashboard.
# server.py is NOT changed. When Render runs the app with gunicorn,
# the "if __name__ == '__main__'" part of server.py is skipped, so this
# file starts the MQTT connection instead, exactly like that part does.

workers = 1        # one copy only, so there is one MQTT connection
threads = 8


def post_worker_init(worker):
    import server
    server.mqtt_client.connect(server.broker_add, server.port)
    server.mqtt_client.loop_start()
