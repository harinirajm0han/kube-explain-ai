
import streamlit as st
import yaml

# Application configuration
st.set_page_config(
    page_title="KubeExplain AI",
    page_icon="☸️",
    layout="wide"
)

# Application header
st.title("☸️ KubeExplain AI")

st.subheader(
    "Your Intelligent Kubernetes Configuration Assistant"
)

st.write(
    "Analyze Kubernetes YAML configurations, "
    "identify potential issues and understand your deployments."
)

st.divider()

# YAML input
st.header("Kubernetes YAML Analyzer")

yaml_input = st.text_area(
    "Paste your Kubernetes YAML configuration",
    height=300,
    placeholder="Paste your YAML here..."
)

# Analysis function
def analyze_yaml(content):

    issues = []

    try:
        documents = list(yaml.safe_load_all(content))

    except yaml.YAMLError as error:
        return [f"Invalid YAML syntax: {error}"]

    for doc in documents:

        if doc is None:
            continue

        if not isinstance(doc, dict):
            issues.append("Each YAML document must contain a resource object.")
            continue

        kind = doc.get("kind")
        metadata = doc.get("metadata", {})
        spec = doc.get("spec", {})

        if not kind:
            issues.append("Missing resource kind.")

        if not isinstance(metadata, dict):
            issues.append("Metadata must be a YAML object.")
            continue

        if not metadata.get("name"):
            issues.append("Missing resource name.")

        if kind == "Deployment":

            if not isinstance(spec, dict):
                issues.append("Deployment spec must be an object.")
                continue

            containers = (
                spec.get("template", {})
                .get("spec", {})
                .get("containers", [])
            )

            if not containers:
                issues.append("No containers defined in Deployment.")

            for container in containers:

                if not container.get("image"):
                    issues.append(
                        "Container is missing its Docker image."
                    )

    return issues


# Analyze button
if st.button("Analyze YAML", type="primary"):

    if not yaml_input.strip():

        st.warning("Please enter a YAML configuration.")

    else:

        issues = analyze_yaml(yaml_input)

        st.divider()
        st.header("Analysis Report")

        if issues:

            st.error(f"{len(issues)} issue(s) found.")

            for issue in issues:
                st.write("🔴", issue)

        else:

            st.success(
                "No issues detected by our current basic checks!"
            )

            st.info(
                "This is an initial validation, not a guarantee "
                "that the configuration will work in a cluster."
            )

st.divider()

st.caption(
    "KubeExplain AI | Open Source Kubernetes Assistant"
)
