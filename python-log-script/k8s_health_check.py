from kubernetes import client, config
import json
import sys

def check_pods(namespace="default"):
    config.load_kube_config()
    v1 = client.CoreV1Api()
    pods = v1.list_namespaced_pod(namespace)
    report = {"namespace": namespace, "total": 0, "abnormal": [], "healthy": []}

    for pod in pods.items:
        report["total"] += 1
        name = pod.metadata.name
        phase = pod.status.phase
        ready = any(c.ready for c in (pod.status.container_statuses or []))
        restarts = sum(c.restart_count for c in (pod.status.container_statuses or []))

        item = {"name": name, "phase": phase, "ready": ready, "restarts": restarts}
        if phase != "Running" or not ready:
            report["abnormal"].append(item)
        else:
            report["healthy"].append(item)

    return report

if __name__ == "__main__":
    ns = sys.argv[1] if len(sys.argv) > 1 else "default"
    rep = check_pods(ns)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if rep["abnormal"]:
        sys.exit(1)