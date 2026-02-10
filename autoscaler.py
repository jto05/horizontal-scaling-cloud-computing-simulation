import docker
import requests
import time

# Important: Do NOT change the names (with upper case) of 
# all the constants defined at the beginning. 

# Configuration
IMAGE_NAME = "worker-app:latest"
LB_HOST = "localhost"
LB_PORT = 8080
LB_URL = f"http://{LB_HOST}:{LB_PORT}"

# Scaling thresholds - adjust these based on your testing

# VERY IMPORTANT: the numbers used below are only for example, experiment and use 
# the numbers specific to your run-time environment in your code
# as long as the scaling up and scaling down logic can be exercised 
# with your testing.

MIN_WORKERS = 1
MAX_WORKERS = 5
SCALE_UP_THRESHOLD = 0.6      # seconds - scale up if avg response > this
SCALE_DOWN_THRESHOLD = 0.51    # seconds - scale down if avg response < this
COOLDOWN_PERIOD = 15          # seconds between scaling actions
CHECK_INTERVAL = 5            # seconds between health checks

# Worker configuration
CONTAINER_PORT = 5000         # Port Flask runs on inside container
WORKER_START_PORT = 5001      # First host port for workers

# TODO: Initialize Docker client
client = docker.from_env()
active_containers = {}  # port -> container

def start_worker(port):
    # TODO: Use Docker client to run "worker-app" container on specific port
    container = client.containers.run(
        IMAGE_NAME,
        detach = True,
        ports={f'{CONTAINER_PORT}/tcp':port},
    )
    print("created container on ", port)

    active_containers[port] = container

    port_payload = {
        "port" : port,
    }

    # TODO: Register port with Load Balancer
    try:
        requests.post(url=f"{LB_URL}/register",json=port_payload)
    except Exception as e:
        print(f"Request failed: {e}")

def stop_worker(port):
    # TODO: Deregister from Load Balancer
    port_payload = {
        "port" : port,
    }
    try:
        requests.post(url=f"{LB_URL}/deregister",json=port_payload)
    except Exception as e:
        print(f"Request failed: {e}")

    # TODO: Stop and remove container
    container = active_containers.pop(port, None)
    container.stop()
    container.remove()

def monitor():
    # TODO: Infinite loop
    # 1. Calculate average response time of Load Balancer
    # 2. Check scale up condition
    # 3. Check scale down condition
    # 4. Respect cooldown period
    next_port = WORKER_START_PORT + 1

    while True:
        #check stats
            # calculate latency

        latencies = []
        for i in range(3):
            start = time.perf_counter()
            requests.post(f"{LB_URL}/work",json={"complexity":0.5},timeout=5)
            latencies.append(time.perf_counter() - start)

        avg_latency =  sum(latencies) / len(latencies)

            # get worker amount by getting /health
        # response = requests.get(f"{LB_URL}/health")
        # data = response.json()
        # print("Stats: ", f"Latency={avg_latency:.2f}, Workers={data["workers"]}")
        print("Stats: ", f"Latency={avg_latency:.2f}, Workers={len(active_containers)}")

        # check scale up condition
        if avg_latency > SCALE_UP_THRESHOLD and len(active_containers) < MAX_WORKERS: 
            print(f"High load detected ({avg_latency:.2f}s)! Scaling up! Starting worker on port {next_port} ")
            start_worker(next_port)
            next_port += 1

        # check sclae down condition
        if avg_latency < SCALE_DOWN_THRESHOLD and len(active_containers) > MIN_WORKERS:
            print(f"Low load detected ({avg_latency:.2f}s)! Scaling down! Stopping worker on port {next_port} ")
            stop_worker(next_port - 1)
            next_port -= 1

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    # TODO: Build Docker image first
    # TODO: Start initial worker
    start_worker(WORKER_START_PORT)

    # laptop is slow so I need time for docker container to start
    time.sleep(3) 

    # TODO: Start monitoring loop
    monitor()
    pass
