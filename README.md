# Enterprise DevSecOps & GitOps Platform (`visitor-app`)

An end-to-end **DevSecOps CI/CD and GitOps** portfolio project demonstrating automated security scanning, multi-stage container builds, immutable image tagging, and multi-environment Kubernetes deployments (`dev`, `staging`, `prod`) using **GitHub Actions**, **Kustomize**, and **ArgoCD**.

---

## Tech Stack

| Layer | Tools & Technologies |
| :--- | :--- |
| **Application** | Python 3.11, Redis |
| **Containerization** | Docker (multi-stage build, non-root `UID 10001`, patched slim base) |
| **CI / DevSecOps** | GitHub Actions, Gitleaks, Flake8, Bandit, Pytest, Trivy (Config, FS, Image) |
| **Container Registry** | Docker Hub (`dilip001/visitor-app`) |
| **GitOps & CD** | ArgoCD (`AppProject` + `ApplicationSet`), Kustomize |
| **Infrastructure** | Kubernetes on AWS EC2 |

---

## Project Structure

```text
gitops-portfolio-project/
├── .github/
│   └── workflows/
│       ├── ci-devsecops.yaml        # 4-stage DevSecOps CI & dev GitOps auto-update
│       └── cd-promote.yaml          # Environment promotion workflow (staging / prod)
├── src/
│   ├── app/                         # Python visitor-app source code
│   ├── tests/                       # Pytest unit tests
│   ├── requirements.txt             # Python dependencies
│   └── Dockerfile                   # Hardened multi-stage Dockerfile
├── deploy/
│   └── k8s/
│       ├── base/                    # Base K8s manifests (visitor-app + Redis)
│       └── overlays/
│           ├── dev/                 # Dev Kustomize overlay (auto-updated by CI)
│           ├── staging/             # Staging Kustomize overlay
│           └── prod/                # Production Kustomize overlay
└── gitops/
    └── argocd/
        ├── projects/
        │   └── app-project.yaml     # ArgoCD AppProject RBAC & repo restrictions
        └── applicationset.yaml      # Generates dev, staging, and prod ArgoCD Apps
```

---

## Multi-Environment Delivery

All three environments are built from one shared `base/` with a Kustomize overlay per environment. A single ArgoCD `ApplicationSet` generates the `dev`, `staging` and `prod` Applications, so adding or changing an environment is a small Git change.

| Environment | Overlay | How it gets updated |
| :--- | :--- | :--- |
| **dev** | `deploy/k8s/overlays/dev` | Automatically, by the CI pipeline on every verified push |
| **staging** | `deploy/k8s/overlays/staging` | Promoted with `cd-promote.yaml` |
| **prod** | `deploy/k8s/overlays/prod` | Promoted with `cd-promote.yaml` |

The image is built and scanned once. The same immutable `sha-<commit>` tag is then promoted through the environments, so what was tested is exactly what runs in production.

---

## DevSecOps CI/CD Pipeline

Every pull request and push to `main` or `develop` (touching `src/**` or `deploy/**`) triggers `.github/workflows/ci-devsecops.yaml`.

### Stage 1: Secret Scanning, Linting & SAST
- **Gitleaks:** scans git history for accidentally committed secrets.
- **Flake8:** enforces Python code style and linting rules.
- **Bandit:** runs Static Application Security Testing (SAST), failing on Medium/High issues.
- **Pytest:** executes automated unit tests.

### Stage 2: IaC & Dependency Scanning
- **Trivy Config:** scans Kubernetes manifests and the Dockerfile for misconfigurations (`CRITICAL,HIGH`).
- **Trivy FS:** scans Python dependencies in `src/` for known vulnerabilities.

### Stage 3: Build, Container Scan & Push (runs on push events)
- Builds a multi-stage Docker image tagged with the immutable 7-character Git SHA (`sha-<commit>`).
- **Trivy Image:** scans the built container image before pushing (blocks on `CRITICAL,HIGH`).
- Pushes the verified image to Docker Hub (`dilip001/visitor-app:sha-<commit>`).

### Stage 4: GitOps Auto-Update
- Automatically updates `newTag` in `deploy/k8s/overlays/dev/kustomization.yaml` and commits back to Git with `[skip ci]`.
- ArgoCD detects the manifest change and syncs the `dev` namespace.

---

## Security Highlights

- **Hardened container image:** the multi-stage build removes build tools (`setuptools`, `wheel`), applies OS security upgrades, and runs as a non-root user (`appuser`, UID `10001`).
- **Kubernetes security:** Redis runs with `readOnlyRootFilesystem: true`, and ArgoCD deployments are scoped through an `AppProject`.
- **Immutable deployments:** commit SHA tags (`sha-xxxxxxx`) replace mutable `latest` tags, giving full traceability and instant rollbacks.
- **Shift-left scanning:** secrets, code, dependencies, manifests and the final image are all scanned before anything reaches the cluster.

---

## Getting Started

### Prerequisites
- A running Kubernetes cluster (for example k3s or kubeadm on AWS EC2) with `kubectl` configured.
- ArgoCD installed in the `argocd` namespace.
- GitHub repository secrets configured:
  - `DOCKERHUB_USERNAME`
  - `DOCKERHUB_TOKEN`
- GitHub Actions workflow permissions set to **Read and write** (*Settings → Actions → General*).

### 1. Create environment namespaces
```bash
kubectl create namespace dev
kubectl create namespace staging
kubectl create namespace prod
```

### 2. Deploy the ArgoCD project and ApplicationSet
```bash
git clone https://github.com/dipuSuthar/gitops-portfolio-project.git
cd gitops-portfolio-project

kubectl apply -f gitops/argocd/projects/app-project.yaml
kubectl apply -f gitops/argocd/applicationset.yaml
```

### 3. Verify applications and pods
```bash
kubectl get applications -n argocd
kubectl get pods -n dev
```

### 4. Access the ArgoCD UI
```bash
# Retrieve the initial admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo

# Port-forward the ArgoCD server
kubectl port-forward svc/argocd-server -n argocd 8080:443 --address 0.0.0.0
```
Open `https://<EC2_PUBLIC_IP>:8080` in your browser and log in with username `admin`.

### 5. Access visitor-app (dev)
```bash
kubectl port-forward svc/visitor-app-service -n dev 8081:80 --address 0.0.0.0
```
Open `http://<EC2_PUBLIC_IP>:8081` in your browser.

---

## Author

**Dilip Suthar**, DevOps and Cloud Engineer (AWS, Terraform, Kubernetes, CI/CD)

- GitHub: [github.com/dipuSuthar](https://github.com/dipuSuthar)
- LinkedIn: [linkedin.com/in/dilip-suthar-124b9a235](https://linkedin.com/in/dilip-suthar-124b9a235)
- Portfolio: [madebydilip.vercel.app](https://madebydilip.vercel.app)
- Email: dilipsutharbca05@gmail.com
