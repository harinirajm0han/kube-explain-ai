
from schema_validator import validate_kubernetes_schema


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
                            "image": "nginx:1.27"
                        }
                    ]
                }
            }
        }
    }


def test_valid_deployment_passes_schema_validation():
    findings = validate_kubernetes_schema(
        [valid_deployment()]
    )

    assert findings == []


def test_invalid_deployment_field_type_is_rejected():
    deployment = valid_deployment()
    deployment["spec"]["replicas"] = "two"

    findings = validate_kubernetes_schema([deployment])

    assert len(findings) > 0
    assert findings[0]["severity"] == "ERROR"
    assert "Schema validation failed" in findings[0]["message"]


def test_unsupported_resource_kind_is_skipped():
    config_map = {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {"name": "test-config"},
        "data": {"key": "value"}
    }

    findings = validate_kubernetes_schema([config_map])

    assert findings == []


def test_empty_yaml_document_is_skipped():
    findings = validate_kubernetes_schema([None])

    assert findings == []
