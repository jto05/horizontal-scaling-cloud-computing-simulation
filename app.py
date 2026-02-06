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

def burn_cpu(duration=0.1):
    end_time = time.time() + duration

    
    n = 2
    count = 0
    while time.time() < end_time:
        isPrime = True
        for i in range(2, math.sqrt(n)):
            if (n % i) == 0:
                isPrime = False
        if isPrime:
            count += 1
        n += 1

    return count

@app.route('/work', methods=['POST'])
def work():
    complexity = DEFAULT_COMPLEXITY

    # get payload from JSON body
    payload = request.get_json()
    if payload is not None:
        complexity = payload["complexity"]

    # call burn_cpu() with complexity value
    result = burn_cpu(complexity)

    data = {
        {"result":result},
        {"worker_id":request.host},
    }

    return jsonify(data)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), HTTP_STATUS_OK

if __name__ == '__main__':
    port = int(os.environ.get('PORT', DEFAULT_PORT))
    app.run(host='0.0.0.0', port=port)
