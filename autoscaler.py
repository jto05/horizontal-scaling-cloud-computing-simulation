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

def wait_for_worker(port: int, timeout: float = 10.0):
    url = f"http://{LB_HOST}:{port}/health"
    end_time =time.perf_counter() + timeout
    while time.perf_counter() < end_time:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                    return True
        except requests.RequestException:
            pass
        time.sleep(0.2)
    return False
        

def start_worker(port):
    # TODO: Use Docker client to run "worker-app" container on specific port
    container = client.containers.run(
        IMAGE_NAME,
        detach = True,
        ports={f'{CONTAINER_PORT}/tcp':port},
    )
    print("created container on ", port)

    # wait for worker

    active_containers[port] = container

    if not wait_for_worker(port):
        try:
            container.kill()
        except Exception:
            pass
        return None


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
        start = time.perf_counter()
        latencies = []
        for i in range(3):
            try:
                start = time.perf_counter()
                requests.post(f"{LB_URL}/work",json={"complexity":0.5},timeout=5)
                latencies.append(time.perf_counter() - start)

            except Exception as e:
                print(f"Error found: {e}")

        avg_latency =  sum(latencies) / len(latencies)


        # check health
        response = requests.get(f"{LB_URL}/health")
        data = response.json()
        for port in list(active_containers.keys()):
            if port not in data["workers"]:
                print(f"LB no longer has port {port}. Stopping it now")
                active_containers.pop(port)

        # get stats
        print("Stats: ", f"Latency={avg_latency:.2f}, Workers={len(active_containers)}")


        # check scale up condition
        if avg_latency > SCALE_UP_THRESHOLD and len(active_containers) < MAX_WORKERS: 
            print(f"High load detected ({avg_latency:.2f}s)! Scaling up! Starting worker on port {next_port} ")
            start_worker(next_port)
            next_port += 1

        # check sclae down condition
        if avg_latency < SCALE_DOWN_THRESHOLD and len(active_containers) > MIN_WORKERS:
            last_added_port = list(active_containers.keys())[-1]
            print(f"Low load detected ({avg_latency:.2f}s)! Scaling down! Stopping worker on port {last_added_port} ")
            stop_worker(last_added_port)
            # next_port -= 1

        delta_time = time.perf_counter() - start
        if delta_time < CHECK_INTERVAL:
            time.sleep(CHECK_INTERVAL - delta_time)

if __name__ == "__main__":
    # TODO: Build Docker image first
    # TODO: Start initial worker
    start_worker(WORKER_START_PORT)

    # laptop is slow so I need time for docker container to start
    time.sleep(3) 

    # TODO: Start monitoring loop
    monitor()
    pass
