# Makefile for CS496 Week 2

.PHONY: venv venv-deactivate venv-clean install build run test clean

# Create virtual environment
venv:
	@echo "Creating virtual environment..."
	python3 -m venv venv
	@echo ""
	@echo "Virtual environment created. To activate it, run:"
	@echo "  Linux/Mac:  source venv/bin/activate"
	@echo "  Windows:    .\\venv\\Scripts\\Activate.ps1"
	@echo ""
	@echo "Then run 'make install' to install dependencies."

# Show how to deactivate virtual environment
venv-deactivate:
	@echo "To deactivate the virtual environment, simply run:"
	@echo "  deactivate"
	@echo ""
	@echo "(This is a shell command, not a make target)"

# Delete virtual environment
venv-clean:
	@echo "Removing virtual environment..."
	rm -rf venv
	@echo "Virtual environment deleted."
	@echo "Run 'make venv' to create a new one."

# Install dependencies (run after activating venv)
install:
	pip install -r requirements.txt

build:
	docker build -t worker-app:latest .

run: build
	@echo "Starting Load Balancer (background) and Autoscaler..."
	@echo "Open a new terminal to run 'python3 test_load.py high'"
	@echo "(Remember to activate the venv first: source venv/bin/activate)"
	python3 load_balancer.py & \
	sleep 2 && \
	python3 autoscaler.py

clean:
	@echo "Stopping all processes..."
	-pkill -f load_balancer.py
	-pkill -f autoscaler.py
	@echo "Stopping containers..."
	-docker stop $$(docker ps -q --filter ancestor=worker-app:latest)
	-docker rm $$(docker ps -a -q --filter ancestor=worker-app:latest)

