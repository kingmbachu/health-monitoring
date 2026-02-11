# Containerized Health Monitoring Service (Python)

This is a lightweight health-check microservice designed for containerisation and Kubernetes deployment.

## Endpoints
- GET /healthz  -> liveness
- GET /readyz   -> readiness (optional dependency check via DEPENDENCY_URL)
- GET /status   -> detailed status
- GET /metrics  -> Prometheus metrics
- GET /debug/fail -> intentional 500 for testing

## Run locally

### Run once
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### To run server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Optional dependency check:
```bash
export DEPENDENCY_URL="https://example.com"
```

## Setting up Docker image and container:

I first ran ``docker init`` resulting in Creating docker related starter files in my project.

I then added a  ``.gitignore`` file, which is used to exclude environment-specific and generated files—such as virtual environments, build artifacts, and caches—from version control. This keeps the repository clean, reproducible, and prevents accidental commits of local-only files. 

I then ran ``docker compose up --build`` which was to buildn and start the docker app

I then opened a browser and ran ``http://localhost:8000`` to view the application in order to run a simple fastAPI application

This simple fastAPI application is simply A minimal web service built with FastAPI that exposes a few HTTP endpoints.

I then ran ``docker compose up --build -d`` to run the application in the background. ``-d`` is detached mode which allows the services to run independently of the terminal which better reflects how long-running services operate in production

I then ran ``http://localhost:8000/docs`` to see the FastAPIs docs.

I then ran ``docker compose down`` to stop the application from running.

  I then ran ``curl`` which was used to test the HTTP endpoints

Now I got it back running and i wanted to validate the readiness behaviour. 
When the dependency was unavailable:
	•	The liveness endpoint (/healthz) continued to return HTTP 200, indicating the process was running.
	•	The readiness endpoint (/readyz) returned HTTP 503, indicating the service was not safe to receive traffic.



                // KUBERNETES ~ Minikiube
    Step 1 
I then ran the same container under kubernetes. This was to keep the right number of containers running, healthy, and reachable.

I then Started a local Kubernetes cluster using Minikube and verified kubectl connectivity using these commands ``minikube start kubectl get nodes``

I ran ``minikube docker-env`` to get into the minikube docker environemnt

I then ran ``eval $(minikube docker-env)`` which tells the docker to run images in minikube from now on

I then ran ``docker build -t health-monitor:1.0 .`` to build the image in minikube. The ``-t`` option specifies the image indetifier/tag.

I then ran ``docker images`` to see if it worked which it did. To confirm this i saw ``health-monitor   1.0``

In short the Docker image was rebuilt inside the Minikube environment so that it could be used by the Kubernetes cluster

I then created a Deployment

step 2:
I then exposed the service with kubernetes networking. i was able to achieve this by:
Creating a kubernetes sercvice by creating a new file called k8s/service.yaml
I then ran ``kubectl apply -f k8s/service.yaml`` and ``kubectl get svc`` to verify this. 

I then temporarily forwaded a port to my laptop by running ``kubectl port-forward svc/health-monitor 8000:8000``

I then tested the following in my broswer to see if the traffic was flowing: 	    http://localhost:8000/healthz
	•	http://localhost:8000/readyz
	•	http://localhost:8000/status
	•	http://localhost:8000/metrics 

In another terminal I then ran ``kubectl get pods`` to prove load balancing which was done by observing multiple running pods while sending repeated requests to the service endpoints. This just shows that the traffic is being distributed across the pods rather than handled by a single instance. 

    Last Step
This last step is Demo failures. This step just demonstrates that pods are disposable, kubernetes maintains a desired state and manual intervention is not required.

I firstly ran ``kubectl get pods`` which showed me the running pods
I then deleted a pod of my choice. i ended up going with ``kubectl delete pod health-monitor-7f6d7989d8-gsnhq ``

I then ran kubectl get pods and Kubernetes automatically recreated the pod to maintain the desired replica count defined in the Deployment, demonstrating automatic recovery without manual intervention

I then tested the readiness gate