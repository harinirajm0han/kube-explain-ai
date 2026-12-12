
import pytest

from validator import validate_kubernetes_yaml


def valid_deployment():
    return {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": "test-app"},
        "spec": {
            "replicas": 2,
            "selector": {
                "matchLabels": {"app": "test-app"}
            },
            "template": {
                "metadata": {
                    "labels": {"app": "test-app"}
                },
                "spec": {
                    "containers": [
                        {
                            "name": "test-container",
                            "image": "nginx:1.27",
                            "resources": {
                                "requests": {"cpu": "100m", "memory": "128Mi"},
                                "limits": {"cpu": "500m", "memory": "256Mi"}
                            },
                            "readinessProbe": {
                                "httpGet": {"path": "/", "port": 80}
                            },
                            "livenessProbe": {
                                "httpGet": {"path": "/", "port": 80}
                            }
                        }
                    ]
                }
            }
        }
    }


def test_valid_deployment_has_no_findings():
    findings = validate_kubernetes_yaml([valid_deployment()])

    assert findings == []


def test_missing_container_image():
    deployment = valid_deployment()
    deployment["spec"]["template"]["spec"]["containers"][0].pop("image")

    findings = validate_kubernetes_yaml([deployment])

    assert any(
        item["severity"] == "ERROR"
        and "missing an image" in item["message"]
        for item in findings
    )


def test_invalid_replica_count():
    deployment = valid_deployment()
    deployment["spec"]["replicas"] = -1

    findings = validate_kubernetes_yaml([deployment])

    assert any(
        item["severity"] == "ERROR"
        and "replica count" in item["message"]
        for item in findings
    )


def test_zero_replicas_produces_warning():
    deployment = valid_deployment()
    deployment["spec"]["replicas"] = 0

    findings = validate_kubernetes_yaml([deployment])

    assert any(
        item["severity"] == "WARNING"
        and "zero replicas" in item["message"]
        for item in findings
    )


def test_missing_resources_produces_warnings():
    deployment = valid_deployment()
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    container.pop("resources")

    findings = validate_kubernetes_yaml([deployment])

    warning_messages = [
        item["message"]
        for item in findings
        if item["severity"] == "WARNING"
    ]

    assert any("resource requests" in message for message in warning_messages)
    assert any("resource limits" in message for message in warning_messages)


def test_invalid_service_port():
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": "test-service"},
        "spec": {
            "selector": {"app": "test-app"},
            "ports": [{"port": 70000}]
        }
    }

    findings = validate_kubernetes_yaml([service])

    assert any(
        item["severity"] == "ERROR"
        and "invalid port" in item["message"]
        for item in findings
    )


def test_multiple_yaml_documents():
    deployment = valid_deployment()

    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": "test-service"},
        "spec": {
            "selector": {"app": "test-app"},
            "ports": [{"port": 80}]
        }
    }

    findings = validate_kubernetes_yaml([deployment, service])

    assert findings == []


def test_empty_document_is_ignored():
    findings = validate_kubernetes_yaml([None])

    assert findings == []



def test_empty_container_image_is_rejected():
    deployment = valid_deployment()
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    container["image"] = ""

    findings = validate_kubernetes_yaml([deployment])

    assert any(
        item["severity"] == "ERROR"
        and "missing an image" in item["message"]
        for item in findings
    )


def test_non_string_container_image_is_rejected():
    deployment = valid_deployment()
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    container["image"] = 123

    findings = validate_kubernetes_yaml([deployment])

    assert any(
        item["severity"] == "ERROR"
        and "image" in item["message"].lower()
        for item in findings
    )


def test_invalid_service_protocol_is_rejected():
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": "test-service"},
        "spec": {
            "selector": {"app": "test-app"},
            "ports": [
                {
                    "port": 80,
                    "protocol": "INVALID"
                }
            ]
        }
    }

    findings = validate_kubernetes_yaml([service])

    assert any(
        item["severity"] == "ERROR"
        and "protocol" in item["message"].lower()
        for item in findings
    )


def test_valid_service_protocol_is_accepted():
    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": "test-service"},
        "spec": {
            "selector": {"app": "test-app"},
            "ports": [
                {"port": 80, "protocol": "TCP"}
            ]
        }
    }

    findings = validate_kubernetes_yaml([service])

    assert findings == []
