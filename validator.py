
def validate_kubernetes_yaml(documents):
    """
    Validate basic Kubernetes Deployment and Service configurations.

    Args:
        documents: List of parsed Kubernetes YAML documents.

    Returns:
        List of findings containing severity, message and suggestion.
    """

    findings = []

    def report(severity, message, suggestion):
        findings.append({
            "severity": severity,
            "message": message,
            "suggestion": suggestion
        })

    for doc in documents:

        if doc is None:
            continue

        if not isinstance(doc, dict):
            report(
                "ERROR",
                "Invalid Kubernetes resource structure.",
                "Each YAML document must be an object."
            )
            continue

        kind = doc.get("kind")
        metadata = doc.get("metadata", {})
        spec = doc.get("spec", {})

        if not isinstance(kind, str) or not kind.strip():
            report(
                "ERROR",
                "Missing or invalid resource kind.",
                "Add a kind such as Deployment or Service."
            )
            continue

        if not isinstance(metadata, dict):
            report(
                "ERROR",
                "Invalid metadata structure.",
                "Metadata must be a YAML object."
            )
            continue

        if not isinstance(metadata.get("name"), str) or not metadata.get("name", "").strip():
            report(
                "ERROR",
                "Resource name is missing or invalid.",
                "Add a non-empty string as metadata.name."
            )

        if kind not in ["Deployment", "Service"]:
            report(
                "INFO",
                f"{kind} is not yet supported by our validator.",
                "Currently supported resources: Deployment and Service."
            )
            continue

        if not isinstance(spec, dict):
            report(
                "ERROR",
                f"{kind} spec must be an object.",
                "Check the indentation and structure of spec."
            )
            continue

        # DEPLOYMENT VALIDATION
        if kind == "Deployment":

            replicas = spec.get("replicas", 1)

            if (
                not isinstance(replicas, int)
                or isinstance(replicas, bool)
                or replicas < 0
            ):
                report(
                    "ERROR",
                    "Invalid Deployment replica count.",
                    "Use a non-negative integer for replicas."
                )

            elif replicas == 0:
                report(
                    "WARNING",
                    "Deployment has zero replicas.",
                    "Set replicas to at least 1 if you want Pods running."
                )

            selector = spec.get("selector", {})

            if not isinstance(selector, dict):
                report(
                    "ERROR",
                    "Invalid Deployment selector.",
                    "Use a selector object with matchLabels."
                )
                selector = {}

            match_labels = selector.get("matchLabels", {})

            if not isinstance(match_labels, dict) or not match_labels:
                report(
                    "ERROR",
                    "Deployment selector.matchLabels is missing.",
                    "Define labels that identify the Pods."
                )
                match_labels = {}

            template = spec.get("template", {})

            if not isinstance(template, dict):
                report(
                    "ERROR",
                    "Deployment Pod template is invalid.",
                    "Define spec.template as an object."
                )
                template = {}

            pod_metadata = template.get("metadata", {})
            pod_spec = template.get("spec", {})

            if not isinstance(pod_metadata, dict):
                report(
                    "ERROR",
                    "Deployment Pod metadata is invalid.",
                    "Define spec.template.metadata as an object."
                )
                pod_metadata = {}

            if not isinstance(pod_spec, dict):
                report(
                    "ERROR",
                    "Deployment Pod spec is invalid.",
                    "Define spec.template.spec as an object."
                )
                pod_spec = {}

            pod_labels = pod_metadata.get("labels", {})

            if not isinstance(pod_labels, dict):
                report(
                    "ERROR",
                    "Deployment Pod labels are invalid.",
                    "Define template.metadata.labels as an object."
                )
                pod_labels = {}

            if match_labels and not all(
                pod_labels.get(key) == value
                for key, value in match_labels.items()
            ):
                report(
                    "ERROR",
                    "Deployment selector does not match Pod labels.",
                    "Make template.metadata.labels match selector.matchLabels."
                )

            containers = pod_spec.get("containers", [])

            if not isinstance(containers, list) or not containers:
                report(
                    "ERROR",
                    "No valid containers found in Deployment.",
                    "Add at least one container under spec.template.spec.containers."
                )
                containers = []

            for container in containers:

                if not isinstance(container, dict):
                    report(
                        "ERROR",
                        "Invalid container configuration.",
                        "Each container must be a YAML object."
                    )
                    continue

                name = container.get("name", "unnamed")

                # Container image validation
                image = container.get("image")

                if not isinstance(image, str) or not image.strip():
                    report(
                    "ERROR",
                    f"Container '{name}' is missing an image or has an invalid image value.",
                    "Specify a non-empty container image string, such as nginx:1.27."
                    )

                # Resource validation
                resources = container.get("resources", {})

                if not isinstance(resources, dict):
                    report(
                        "ERROR",
                        f"Container '{name}' has invalid resources configuration.",
                        "Define resources as an object containing requests and limits."
                    )
                    resources = {}

                if not resources.get("requests"):
                    report(
                        "WARNING",
                        f"Container '{name}' has no resource requests.",
                        "Consider defining CPU and memory requests."
                    )

                if not resources.get("limits"):
                    report(
                        "WARNING",
                        f"Container '{name}' has no resource limits.",
                        "Consider defining CPU and memory limits."
                    )

                if not container.get("readinessProbe"):
                    report(
                        "WARNING",
                        f"Container '{name}' has no readiness probe.",
                        "Consider configuring a readinessProbe."
                    )

                if not container.get("livenessProbe"):
                    report(
                        "WARNING",
                        f"Container '{name}' has no liveness probe.",
                        "Consider configuring a livenessProbe."
                    )

        # SERVICE VALIDATION
        elif kind == "Service":

            selector = spec.get("selector", {})

            if not isinstance(selector, dict):
                report(
                    "ERROR",
                    "Invalid Service selector.",
                    "Define spec.selector as a YAML object."
                )

            elif not selector:
                report(
                    "WARNING",
                    "Service selector is missing or empty.",
                    "Add labels that identify the Pods this Service should target."
                )

            ports = spec.get("ports", [])

            if not isinstance(ports, list) or not ports:
                report(
                    "ERROR",
                    "Service ports are missing or invalid.",
                    "Define at least one port under spec.ports."
                )
                continue

            for port_config in ports:

                if not isinstance(port_config, dict):
                    report(
                        "ERROR",
                        "Invalid Service port configuration.",
                        "Each Service port must be an object."
                    )
                    continue

                # Service port validation
                port = port_config.get("port")

                if (
                    not isinstance(port, int)
                    or isinstance(port, bool)
                    or not 1 <= port <= 65535
                ):
                    report(
                        "ERROR",
                        "Service has an invalid port.",
                        "Use an integer between 1 and 65535."
                    )

                # Service protocol validation
                protocol = port_config.get("protocol", "TCP")

                if (
                    not isinstance(protocol, str)
                    or protocol not in ["TCP", "UDP", "SCTP"]
                ):
                    report(
                        "ERROR",
                        "Service has an invalid protocol.",
                        "Use TCP, UDP, or SCTP as the Service port protocol."
                    )

    return findings
