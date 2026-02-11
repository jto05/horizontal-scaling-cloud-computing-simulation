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
    # get payload from request
    payload = request.get_json()
    port = payload.get("port")

    # add port from payload to active_ports
    active_ports.append(port)
    return jsonify({"status":"OK"}), HTTP_STATUS_OK
    

@app.route('/deregister', methods=['POST'])
def deregister():
    global current_index

    # get port from payload
    payload = request.get_json()
    port = payload.get("port")

    # remove port from active_ports
    active_ports.remove(port)

    # fix the current index
    if current_index >= len(active_ports):
        current_index = 0

    return jsonify({"status":"OK"}), HTTP_STATUS_OK

@app.route('/work', methods=['POST'])
def proxy_work():
    global current_index

    # get payload from request or get empty {} if no json provided
    payload = request.get_json(silent = True) or {}

    # handle error if there are no active_ports
    if not active_ports:
        return jsonify({"status":"there are no active workers"}), 503
    
    #gets port using round robin
    port = active_ports[current_index]

    # set active port to beginning if at the end
    if len(active_ports) - 1 == current_index:
        current_index = 0
    else:
        # update current_index to next port
        current_index += 1

    url = f"http://localhost:{port}/work"

    try:
        # forward request to the selected worker
            # if payload was empty
        if not payload:
            response = requests.post(url=url, timeout=WORKER_TIMEOUT_SECONDS)
        else:
            # add payload if it was found
            response = requests.post(url=url, json=payload,timeout=WORKER_TIMEOUT_SECONDS)

        # if worker returns error, raise exception
        response.raise_for_status()

        return (response.content, response.status_code, response.headers)
    except Exception as e:
        # if error involving worker, then remove the worker from active ports

        print(f"Request failed: {e}")
        
        # remove from active ports
        if port in active_ports:
            active_ports.remove(port)

        # fix current index
        if current_index >= len(active_ports):
            current_index = 0

        # return status and port
        return jsonify(
                {"status":"worker failed",
                 "port":port}
        ), 503

@app.route('/health', methods=['GET'])
def health():
    # returns the status and the active_porst
    return jsonify({
        "status": "healthy",
        "workers": active_ports
                    }), HTTP_STATUS_OK

if __name__ == '__main__':
    print(f"Load Balancer running on port {LB_PORT}")
    app.run(host='0.0.0.0', port=LB_PORT, threaded=True)
