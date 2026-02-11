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

# wait_for_worker keeps posting worker until it is finished building
# returning if the worker has started or not 
def wait_for_worker(port: int, timeout: float = 10.0):
    url = f"http://{LB_HOST}:{port}/health"
    end_time =time.perf_counter() + timeout

    # while timeout has not been reached
    while time.perf_counter() < end_time:
        try:
            # request /health of worker
            response = requests.get(url, timeout=1)

            # if worker responds with OK, return true
            if response.status_code == 200:
                    return True
        except requests.RequestException:
            pass
        time.sleep(0.2)
    # if timeout has been reached, return FALSE
    return False
        

def start_worker(port):
    # run docker container on specified port
    container = client.containers.run(
        IMAGE_NAME,
        detach = True,
        ports={f'{CONTAINER_PORT}/tcp':port},
    )
    print("created container on ", port)


    # wait for worker to start before continuing
    if not wait_for_worker(port):
        # if worker was not built before timeout, kill container
        try:
            container.kill()
        except Exception:
            pass
        return None

    # set map port to containerr in active_containers dict
    active_containers[port] = container

    port_payload = {
        "port" : port,
    }

    # register port with load_balancer
    try:
        requests.post(url=f"{LB_URL}/register",json=port_payload)
    except Exception as e:
        print(f"Request failed: {e}")

def stop_worker(port):
    port_payload = {
        "port" : port,
    }

    # deregister port with load_balancer
    try:
        requests.post(url=f"{LB_URL}/deregister",json=port_payload)
    except Exception as e:
        print(f"Request failed: {e}")

    # get container from active_containers, then remove it
    container = active_containers.pop(port, None)
    # stop the container and remove it from docker containers list
    container.stop()
    container.remove()

def monitor():
    # initialize next_port (initial worker starts at WORKER_START_PORT in main func)
    next_port = WORKER_START_PORT + 1

    while True:
        start = time.perf_counter()

        # get average latency over three requests
        latencies = []
        for i in range(3):
            try:
                # post /work on load_balancer
                start = time.perf_counter()
                requests.post(f"{LB_URL}/work",json={"complexity":0.5},timeout=5)
                latencies.append(time.perf_counter() - start)

            except Exception as e:
                # don't add latency if error found 
                print(f"Error found: {e}")

        # calculate average latency
        avg_latency =  sum(latencies) / len(latencies)

        # check health
        response = requests.get(f"{LB_URL}/health")

        # sync active_containers to active_ports on load_balancer
        data = response.json()
        # find bad port in active_containers
        for port in list(active_containers.keys()):
            if port not in data["workers"]:
                # stop worker
                print(f"LB no longer has port {port}. Stopping it now")
                active_containers.pop(port)

        # print stats to user
        print("Stats: ", f"Latency={avg_latency:.2f}, Workers={len(active_containers)}")


        # check scale up condition
        if avg_latency > SCALE_UP_THRESHOLD and len(active_containers) < MAX_WORKERS: 
            print(f"High load detected ({avg_latency:.2f}s)! Scaling up! Starting worker on port {next_port} ")
            # add another worker on the next available port
            start_worker(next_port)
            next_port += 1

        # check sclae down condition
        if avg_latency < SCALE_DOWN_THRESHOLD and len(active_containers) > MIN_WORKERS:
            last_added_port = list(active_containers.keys())[-1]
            print(f"Low load detected ({avg_latency:.2f}s)! Scaling down! Stopping worker on port {last_added_port} ")
            # stop last added worker (LIFO)
            stop_worker(last_added_port)

        # calculate time passed since beginning of loop
        delta_time = time.perf_counter() - start

        # if time passed is less than the check interval
        if delta_time < CHECK_INTERVAL:
            # sleep the difference so AT MINIMUM 5 seconds occur between each check instance
            time.sleep(CHECK_INTERVAL - delta_time)

if __name__ == "__main__":
    
    # build docker image
    client.images.build(
        path=".",
        tag=IMAGE_NAME,
        nocache=True,
    )

    # start initial worker
    start_worker(WORKER_START_PORT)

    # start monitor loop
    monitor()
