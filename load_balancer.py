import requests
from flask import Flask, request, jsonify

# Configuration
LB_PORT = 8080                    # Port the load balancer listens on
WORKER_TIMEOUT_SECONDS = 10       # Timeout for forwarding requests to workers

HTTP_STATUS_OK = 200              # Status code ok

app = Flask(__name__)

# TODO: Initialize a list of active ports
active_ports = []
current_index = 0

@app.route('/register', methods=['POST'])
def register():
    payload = request.get_json()

    # # handle error if payload is empty
    # error_found = payload is None
    # if error_found:
    #     print("payload was empty")

    # get port from payload
    port = payload.get("port")

    # # handle error if no port is found
    # error_found = port is None
    # if error_found:
    #     return "no port found"

    # TODO: Add port from request body to active_ports list
    active_ports.append(port)
    return jsonify({"status":"OK"}), HTTP_STATUS_OK
    

@app.route('/deregister', methods=['POST'])
def deregister():
    global current_index

    payload = request.get_json()
    # handle error if payload is empty
    error_found = payload is None
    if error_found:
        return "payload was empty"

    # get port from payload
    port = payload.get("port")

    # handle error if no port is found
    error_found = port is None
    if error_found:
        return "no port found"

    # TODO: Remove port from request body from active_ports list
    active_ports.remove(port)

    if current_index >= len(active_ports):
        current_index = 0

    return jsonify({"status":"OK"}), HTTP_STATUS_OK

@app.route('/work', methods=['POST'])
def proxy_work():
    global current_index
    print(active_ports)

    payload = request.get_json()
    # TODO: Check if there are any active workers
    # TODO: Implement Round Robin selection of worker
    
    #gets port using round robin
    port = active_ports[current_index]

    # set active port to beginning if at the end
    if len(active_ports) - 1 == current_index:
        current_index = 0
    else:
        current_index += 1

    # TODO: Forward request to the selected worker (http://localhost:<port>/work)
    url = f"http://localhost:{port}/work"
    # print(f"forwarding request to {port}")
    try:
        response = requests.post(url=url, json=payload,timeout=WORKER_TIMEOUT_SECONDS)
        return (response.content, response.status_code, response.headers)
    except Exception as e:
        print(f"Request failed: {e}")
        
        if port in active_ports:
            active_ports.remove(port)

        if current_index >= len(active_ports):
            current_index = 0

        return jsonify(
                {"error":"worker failed",
                 "port":port}
        ), 502

    
    # TODO: Return the response from the worker
    # TODO: Handle connection errors (if worker is down)

@app.route('/health', methods=['GET'])
def health():
    # Optional: Return status and number of workers
    return jsonify({
        "status": "healthy",
        "workers": active_ports
                    }), HTTP_STATUS_OK

if __name__ == '__main__':
    print(f"Load Balancer running on port {LB_PORT}")
    app.run(host='0.0.0.0', port=LB_PORT, threaded=True)
