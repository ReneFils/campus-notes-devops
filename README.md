# Campus Notes — DevOps practice

A local classroom demonstration, not a production service. It has no authentication; do not publish it or enter real student data. The assignment does not specify a starter repository, so this is a newly authored example. Run the commands from the project root in Windows PowerShell. Docker Desktop must be running in Linux container mode.

## 1. Docker
`docker build -t campus-notes:v1 .`
`docker run -d --name campus-notes-single -p 127.0.0.1:8086:8000 campus-notes:v1`
Open http://127.0.0.1:8086 and create a note. `Invoke-RestMethod http://127.0.0.1:8086/health`.
`docker rm -f campus-notes-single` (standalone SQLite data is removed).

## 2. Compose
`docker compose -p campus-notes up -d --build --wait`
Open the same URL; add a note. `docker compose -p campus-notes ps`.
`docker compose -p campus-notes exec db psql -U campus -d campus -c "SELECT * FROM notes;"`
`docker compose -p campus-notes down` then `docker compose -p campus-notes up -d --wait` to demonstrate persistence. Never use `down -v` on the demo database unless you want to delete it.

## 3–5. Jenkins and checks
Commit the project to GitHub, then create a Jenkins Pipeline from SCM (Git, branch main, Jenkinsfile). The supplied Jenkinsfile uses a Windows agent with Docker CLI and Docker daemon access. Build Now runs Build, Unit Tests, Integration Tests and SAST; the optional deployment is off by default. If Jenkins is installed as a Windows service, configure an agent/account with Docker Desktop access first. Test `docker version` from the agent, not only your own shell.
Manual checks:
`docker run --rm campus-notes:v1 python -m pytest -p no:cacheprovider -q tests/test_unit.py`
`docker compose -p campus-notes exec -T web python -m pytest -p no:cacheprovider -q tests/test_integration.py`
`docker run --rm campus-notes:v1 bandit -r app.py -ll`
The manual integration check writes a synthetic note. Jenkins uses a separate disposable database on port 8087.

## 6. GitHub release
`git tag -a v1.0.0 -m "First release"`
`git push origin v1.0.0`
Actions runs checks and creates a GitHub release containing the Docker image archive. Repository Actions must be enabled and allow the workflow's requested contents write permission.

## 7. Deployment
Select Build with Parameters in Jenkins, check DEPLOY, and build. Verify the application on port 8086. Deploy uses the same Compose project and its persistent database.

## 8. Minikube
`minikube start --driver=docker`
`kubectl config current-context` (ensure it is minikube before applying manifests)
`minikube image load campus-notes:v1`
`kubectl create namespace campus-raw`
`kubectl -n campus-raw create secret generic campus-secret --from-literal=password=campusdemo --from-literal=database-url=postgresql+psycopg://campus:campusdemo@campus-db:5432/campus`
`kubectl -n campus-raw apply -f k8s/database.yaml`
`kubectl -n campus-raw rollout status deployment/campus-db --timeout=180s`
`kubectl -n campus-raw apply -f k8s/web.yaml`
`kubectl -n campus-raw rollout status deployment/campus-notes --timeout=180s`
`kubectl -n campus-raw get pods,svc,pvc`
`minikube service campus-notes -n campus-raw --url` (keep this terminal open; use printed URL).

## 9. Helm
Use a second namespace to avoid conflicting with raw Kubernetes manifests. It has its own database; notes are not automatically migrated.
`kubectl create namespace campus-helm`
`kubectl -n campus-helm create secret generic campus-secret --from-literal=password=campusdemo --from-literal=database-url=postgresql+psycopg://campus:campusdemo@campus-db:5432/campus`
`helm lint ./helm/campus-notes`
`helm package ./helm/campus-notes`
`helm upgrade --install campus-notes ./helm/campus-notes -n campus-helm --wait --timeout 5m`
`helm list -n campus-helm`
`minikube service campus-notes -n campus-helm --url` (keep terminal open). Save a note here before updating.

## 10. Rolling update
In a second terminal: `docker build --build-arg APP_VERSION=v2 -t campus-notes:v2 .` then `minikube image load campus-notes:v2`.
Run the continuous health monitor in another PowerShell terminal with the Helm service URL (not kubectl port-forward to a single pod): `./watch-health.ps1 -BaseUrl http://127.0.0.1:REPLACE_PORT`.
While monitoring: `helm upgrade campus-notes ./helm/campus-notes -n campus-helm --set image.tag=v2 --wait --timeout 5m`.
`kubectl -n campus-helm rollout status deployment/campus-notes`
`kubectl -n campus-helm get pods`
Verify the displayed version and saved note; zero failures in the sampled requests supports the demonstration but does not prove availability for all possible traffic. Roll back with `helm rollback campus-notes 1 -n campus-helm --wait` if desired.

Demo credentials are intentionally non-secret local examples. Use properly managed secrets, authentication, TLS, and dependency scanning for a real deployment. Raw and Helm namespaces have independent storage; do not delete them unless the data may be lost.
