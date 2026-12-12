
import kubernetes_validate


SUPPORTED_KINDS = {"Deployment", "Service"}


def validate_kubernetes_schema(
    documents,
    kubernetes_version="1.35",
    strict=False
):
    """
    Validate supported Kubernetes resources against Kubernetes schemas.
    """

    findings = []

    for doc in documents:

        if doc is None or not isinstance(doc, dict):
            continue

        kind = doc.get("kind")

        if kind not in SUPPORTED_KINDS:
            continue

        try:
            kubernetes_validate.validate(
                doc,
                kubernetes_version,
                strict=strict
            )

        except kubernetes_validate.ValidationError as error:

            error_path = ".".join(
                str(part) for part in error.path
            )

            findings.append({
                "severity": "ERROR",
                "message": (
                    f"Schema validation failed for {kind}: "
                    f"{error.message}"
                ),
                "path": error_path,
                "suggestion": (
                    "Review the Kubernetes resource structure "
                    "and correct the field according to its schema."
                )
            })

    return findings
