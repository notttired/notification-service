# notification-service

---

## Setup

Assuming cwd is folder
1. `brew install minikube kubectl`
2. `minikube start --driver=docker`
3. `eval $(minikube docker-env)`
4. `kubectl apply -f https://github.com/kedacore/keda/releases/latest/download/keda.yaml`
4. `docker build -t notification-service:dev .`
5. `kubectl apply -f k8s/`
6. `kubectl get pods`