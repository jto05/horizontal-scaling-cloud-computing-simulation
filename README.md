# Horizontal Scaling Lab

## Author
Julian To
REDID: 130405272

## Goal 
To simulate a horizontally scaling server by sharing the load along multiple workers.

## How to run:
1. Run 'make venv' to create python virtual environment
2. On linux, enter environment using 'source venv/bin/activate'
3. Run 'make install' while in environment to install requirements
4. Run 'make run' to start load balancer and auto scaler
5. To test, run 'python3 test_load.py high' in seperate venv environment terminal 

# Screenshots:
**functional_test.png**: on the left terminal is the highlighted POST and status code from request,
and on the right is the curl post to the load balancer

**load_test.png**: on the left terminal is the load balancer and autoscaler output when latency
reaches the scale up threshold. Another worker is added on the next available port, and 
a register request is made. Subsequent requests to the load balancer are still accepted
and processed after additional worker is added.

**scale_down_test.png**: on the left terminal is the output from load balancer and autoscaler
after the scale down threshold is met, where a deregister request was made to load balancer
and the amount of workers reflects the scaled down server. Subsequent requests are accepted
without crashing and processed after a worker was removed.

**resilience_test.png**: The bottom right terminal shows how a worker is killed from the list
of docker containers, and the left terminal shows the output from load balancer and autoscaler
after worker was killed. Load balancer does not crash and instead removes worker from active
ports, the autoscaler syncs removed port with its list of active containers, and subsequent
requests are processed properly without crashes.


