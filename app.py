import time
import math
import os
import socket
import hashlib
from flask import Flask, jsonify, request

# Configuration
DEFAULT_PORT = 5000
DEFAULT_COMPLEXITY = 0.5  # Default seconds to burn CPU

HTTP_STATUS_OK = 200      # Status code ok

app = Flask(__name__)

def burn_cpu(duration=DEFAULT_COMPLEXITY):
    end_time = time.perf_counter() + duration

    data = b"something to hash" 

    # until the complexity (duration)
    while time.perf_counter() < end_time:
        # keep hashing the data
        data = hashlib.sha384(data).digest()
        
    # return result after complexity
    return data.hex()

@app.route('/work', methods=['POST'])
def work():

    # get payload from JSON body
    payload = request.get_json(silent=True)
        # set to default complexity
    if payload is None:
        complexity = DEFAULT_COMPLEXITY
    else:
        # set to received payload
        complexity = payload.get("complexity", DEFAULT_COMPLEXITY)


    # call burn_cpu() with complexity value
    result = burn_cpu(complexity)

    # compile result and worker id
    data = {
        "result":result,
        "worker_id":request.host,
    }

    return jsonify(data), HTTP_STATUS_OK

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), HTTP_STATUS_OK

if __name__ == '__main__':
    port = int(os.environ.get('PORT', DEFAULT_PORT))
    app.run(host='0.0.0.0', port=port)
