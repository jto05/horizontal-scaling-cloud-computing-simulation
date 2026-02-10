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

    while time.perf_counter() < end_time:
        data = hashlib.sha384(data).digest()
        
    return data.hex()


    # x = 1.0
    # i = 0
    # while time.perf_counter() < end_time:
    #     x += math.sqrt(x) * math.sin(i) * math.cos(i)
    #     i += 1
    #
    # return int(i)

    #
    # n = 2
    # count = 0
    # while time.time() < end_time:
    #     isPrime = True
    #     for i in range(2, math.sqrt(n)):
    #         if (n % i) == 0:
    #             isPrime = False
    #     if isPrime:
    #         count += 1
    #     n += 1

    # return count

@app.route('/work', methods=['POST'])
def work():
    complexity = DEFAULT_COMPLEXITY

    # get payload from JSON body
    payload = request.get_json()
    if payload is not None:
        complexity = payload["complexity"]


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
