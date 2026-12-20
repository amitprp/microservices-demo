#!/usr/bin/env python3
"""
Deployment script for Online Boutique microservices.

Usage:
    python3 deploy.py --deploy                          # Fresh deployment with local images
    python3 deploy.py --rebuild                         # Rebuild changed services (auto-detect)
    python3 deploy.py --rebuild --services frontend     # Rebuild specific service(s)
    python3 deploy.py --open                            # Just open port-forward (no rebuild)
    python3 deploy.py --stop                            # Stop minikube
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import os
from pathlib import Path

# Service definitions: {name: (source_path, dockerfile, context)}
SERVICES = {
    "adservice": ("src/adservice", "src/adservice/Dockerfile", "src/adservice"),
    "cartservice": ("src/cartservice", "src/cartservice/src/Dockerfile", "src/cartservice/src"),
    "checkoutservice": ("src/checkoutservice", "src/checkoutservice/Dockerfile", "src/checkoutservice"),
    "compareservice": ("src/compareservice", "src/compareservice/Dockerfile", "src/compareservice"),
    "currencyservice": ("src/currencyservice", "src/currencyservice/Dockerfile", "src/currencyservice"),
    "emailservice": ("src/emailservice", "src/emailservice/Dockerfile", "src/emailservice"),
    "frontend": ("src/frontend", "src/frontend/Dockerfile", "src/frontend"),
    "loadgenerator": ("src/loadgenerator", "src/loadgenerator/Dockerfile", "src/loadgenerator"),
    "paymentservice": ("src/paymentservice", "src/paymentservice/Dockerfile", "src/paymentservice"),
    "productcatalogservice": ("src/productcatalogservice", "src/productcatalogservice/Dockerfile", "src/productcatalogservice"),
    "recommendationservice": ("src/recommendationservice", "src/recommendationservice/Dockerfile", "src/recommendationservice"),
    "shippingservice": ("src/shippingservice", "src/shippingservice/Dockerfile", "src/shippingservice"),
}

# Services to build locally (have custom code not in Google's images)
LOCAL_BUILD_SERVICES = ["frontend", "cartservice", "compareservice"]


class Colors:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    END = "\033[0m"


def log_info(msg: str) -> None:
    print(f"{Colors.BLUE}[INFO]{Colors.END} {msg}")


def log_success(msg: str) -> None:
    print(f"{Colors.GREEN}[OK]{Colors.END} {msg}")


def log_warning(msg: str) -> None:
    print(f"{Colors.YELLOW}[WARN]{Colors.END} {msg}")


def log_error(msg: str) -> None:
    print(f"{Colors.RED}[ERROR]{Colors.END} {msg}")


def log_header(msg: str) -> None:
    print(f"\n{Colors.BOLD}{'='*50}")
    print(msg)
    print(f"{'='*50}{Colors.END}\n")


def run(cmd: str, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    """Run a shell command."""
    log_info(f"Running: {cmd}")
    return subprocess.run(cmd, shell=True, check=check, capture_output=capture, text=True)


def get_project_root() -> Path:
    return Path(__file__).parent.resolve()


def check_minikube_running() -> bool:
    result = run("minikube status", check=False, capture=True)
    return "Running" in result.stdout


def start_minikube() -> bool:
    log_header("Starting Minikube")
    if check_minikube_running():
        log_success("Minikube already running")
        return True
    try:
        run("minikube start --cpus=4 --memory=6144 --disk-size=32g")
        log_success("Minikube started")
        return True
    except subprocess.CalledProcessError:
        log_error("Failed to start minikube")
        return False


def build_and_load(service: str, no_cache: bool = False) -> bool:
    """Build Docker image directly in minikube's Docker daemon."""
    project_root = get_project_root()

    if service not in SERVICES:
        log_error(f"Unknown service: {service}")
        return False

    _, dockerfile, context = SERVICES[service]
    dockerfile_path = project_root / dockerfile
    context_path = project_root / context

    if not dockerfile_path.exists():
        log_error(f"Dockerfile not found: {dockerfile_path}")
        return False

    image = f"{service}:local"
    cache_flag = "--no-cache" if no_cache else ""

    try:
        log_info(f"Building {service} in minikube's Docker daemon...")
        # Build directly in minikube's Docker daemon
        run(f'eval $(minikube docker-env) && docker build {cache_flag} -t {image} -f {dockerfile_path} {context_path}')

        log_success(f"Built {service}")
        return True
    except subprocess.CalledProcessError:
        log_error(f"Failed to build {service}")
        return False


def update_deployment(service: str) -> bool:
    """Update k8s deployment with local image."""
    image = f"{service}:local"

    try:
        result = run(f"kubectl get deployment {service}", check=False, capture=True)
        if result.returncode != 0:
            log_warning(f"Deployment {service} not found, skipping")
            return True

        log_info(f"Updating {service}...")
        run(f"kubectl set image deployment/{service} server={image}")
        run(f"kubectl rollout restart deployment/{service}")
        run(f"kubectl rollout status deployment/{service} --timeout=180s")

        log_success(f"Updated {service}")
        return True
    except subprocess.CalledProcessError:
        log_error(f"Failed to update {service}")
        return False


def get_changed_services(base_branch: str = "main") -> list:
    """Detect changed services via git."""
    changed = set()

    try:
        # Changes vs base branch
        result = run(f"git diff --name-only {base_branch}", capture=True, check=False)
        files = result.stdout.strip().split("\n") if result.stdout.strip() else []

        # Uncommitted changes
        result = run("git diff --name-only", capture=True, check=False)
        files += result.stdout.strip().split("\n") if result.stdout.strip() else []

        # Staged changes
        result = run("git diff --cached --name-only", capture=True, check=False)
        files += result.stdout.strip().split("\n") if result.stdout.strip() else []

        for f in files:
            for service, (src_path, _, _) in SERVICES.items():
                if f.startswith(src_path):
                    changed.add(service)
                    break
    except Exception as e:
        log_warning(f"Could not detect changes: {e}")

    return sorted(list(changed))


def deploy_fresh() -> bool:
    """Deploy: kustomize base + build local services."""
    log_header("Deploying Online Boutique")
    project_root = get_project_root()

    # Step 1: Build local services
    log_header("Building Local Services")
    for service in LOCAL_BUILD_SERVICES:
        if not build_and_load(service, no_cache=True):
            return False

    # Step 2: Apply kustomize (includes compareservice)
    log_header("Applying Kubernetes Manifests")
    try:
        run(f"kubectl apply -k {project_root / 'kustomize'}")
    except subprocess.CalledProcessError:
        log_error("Failed to apply manifests")
        return False

    # Step 3: Update deployments to use local images
    log_header("Updating Deployments with Local Images")
    for service in LOCAL_BUILD_SERVICES:
        if not update_deployment(service):
            return False

    # Step 4: Wait for all pods
    log_header("Waiting for Pods")
    try:
        run("kubectl wait --for=condition=ready pod --all --timeout=300s")
        run("kubectl get pods")
        log_success("All pods running")
        return True
    except subprocess.CalledProcessError:
        log_error("Pods not ready")
        run("kubectl get pods", check=False)
        return False


def rebuild_services(services: list = None, base_branch: str = "main") -> bool:
    """Rebuild and redeploy services."""
    log_header("Rebuilding Services")

    if services:
        to_rebuild = services
    else:
        to_rebuild = get_changed_services(base_branch)
        if not to_rebuild:
            log_success("No changed services detected")
            return True

    log_info(f"Rebuilding: {', '.join(to_rebuild)}")

    failed = []
    for service in to_rebuild:
        log_header(f"Processing: {service}")
        if build_and_load(service, no_cache=True) and update_deployment(service):
            continue
        failed.append(service)

    if failed:
        log_error(f"Failed: {', '.join(failed)}")
        return False

    log_success("All services rebuilt")
    return True


def start_port_forward() -> None:
    """Start port-forward to frontend."""
    log_header("Port Forward")

    # Kill any existing port-forward on 8080
    log_info("Killing existing port-forward processes...")
    subprocess.run("pkill -f 'kubectl port-forward.*8080' 2>/dev/null || true", shell=True)
    subprocess.run("lsof -ti:8080 | xargs kill -9 2>/dev/null || true", shell=True)

    import time
    time.sleep(1)

    log_info("Access app at: http://localhost:8080")
    log_info("Press Ctrl+C to stop")

    try:
        subprocess.run(["kubectl", "port-forward", "deployment/frontend", "8080:8080"])
    except KeyboardInterrupt:
        print("\nStopped")


def stop_cluster() -> bool:
    log_header("Stopping Minikube")
    try:
        run("minikube stop")
        log_success("Stopped")
        return True
    except subprocess.CalledProcessError:
        return False


def show_status() -> None:
    log_header("Status")
    run("minikube status", check=False)
    print()
    run("kubectl get pods", check=False)


def main():
    parser = argparse.ArgumentParser(
        description="Deploy Online Boutique locally",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 deploy.py --deploy                    # Full deploy with local builds
  python3 deploy.py --rebuild                   # Rebuild changed services
  python3 deploy.py --rebuild --services frontend,compareservice
  python3 deploy.py --open                      # Just open port-forward
  python3 deploy.py --status
  python3 deploy.py --stop
        """,
    )

    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--deploy", action="store_true", help="Fresh deployment")
    action.add_argument("--rebuild", action="store_true", help="Rebuild changed services")
    action.add_argument("--open", action="store_true", help="Just open port-forward (no rebuild)")
    action.add_argument("--status", action="store_true", help="Show status")
    action.add_argument("--stop", action="store_true", help="Stop minikube")

    parser.add_argument("--services", type=str, help="Services to rebuild (comma-separated)")
    parser.add_argument("--base-branch", default="main", help="Branch to compare (default: main)")
    parser.add_argument("--no-port-forward", action="store_true", help="Skip port-forward")

    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.stop:
        stop_cluster()
        return

    if args.open:
        if not check_minikube_running():
            log_error("Minikube not running. Run --deploy first.")
            sys.exit(1)
        start_port_forward()
        return

    if args.deploy:
        if not start_minikube():
            sys.exit(1)
        if not deploy_fresh():
            sys.exit(1)
        show_status()
        if not args.no_port_forward:
            print(f"\n{Colors.GREEN}Deployed! App at http://localhost:8080{Colors.END}\n")
            start_port_forward()

    elif args.rebuild:
        if not check_minikube_running():
            log_error("Minikube not running. Run --deploy first.")
            sys.exit(1)

        services = args.services.split(",") if args.services else None
        if not rebuild_services(services, args.base_branch):
            sys.exit(1)

        show_status()
        if not args.no_port_forward:
            print(f"\n{Colors.GREEN}Rebuilt! App at http://localhost:8080{Colors.END}\n")
            start_port_forward()


if __name__ == "__main__":
    main()
