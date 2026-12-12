
import streamlit as st
import yaml

from validator import validate_kubernetes_yaml
from schema_validator import validate_kubernetes_schema


# Page configuration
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
    height=350,
    placeholder="Paste your YAML here..."
)


# Analyze configuration
if st.button("Analyze Configuration", type="primary"):

    if not yaml_input.strip():

        st.warning("Please enter a YAML configuration.")

    else:

        try:
            documents = list(yaml.safe_load_all(yaml_input))

            # Run schema validation
            schema_findings = validate_kubernetes_schema(
                documents
            )

            # Run custom validation
            custom_findings = validate_kubernetes_yaml(
                documents
            )

            st.divider()
            st.header("Validation Report")

            # Separate schema findings from custom findings
            st.subheader("1. Kubernetes Schema Validation")

            if schema_findings:

                for item in schema_findings:

                    st.error("🔴 " + item["message"])

                    if item.get("path"):
                        st.caption("Field path: " + item["path"])

                    st.caption(
                        "Suggested action: "
                        + item["suggestion"]
                    )

            else:
                st.success(
                    "No Kubernetes schema issues detected "
                    "for the supported resource types."
                )

            st.divider()

            st.subheader("2. Configuration Best-Practice Checks")

            # Categorize custom findings
            errors = [
                item for item in custom_findings
                if item["severity"] == "ERROR"
            ]

            warnings = [
                item for item in custom_findings
                if item["severity"] == "WARNING"
            ]

            info = [
                item for item in custom_findings
                if item["severity"] == "INFO"
            ]

            # Display custom validation summary
            col1, col2, col3 = st.columns(3)

            col1.metric("Errors", len(errors))
            col2.metric("Warnings", len(warnings))
            col3.metric("Information", len(info))

            if not custom_findings:

                st.success(
                    "No issues detected by our custom checks!"
                )

            # Display detailed custom findings
            for item in custom_findings:

                severity = item["severity"]

                if severity == "ERROR":
                    st.error("🔴 " + item["message"])

                elif severity == "WARNING":
                    st.warning("🟡 " + item["message"])

                else:
                    st.info("🔵 " + item["message"])

                st.caption(
                    "Suggested action: "
                    + item["suggestion"]
                )

        except yaml.YAMLError as error:

            st.error(f"Invalid YAML syntax: {error}")

        except Exception as error:

            st.error(f"Unexpected error: {error}")


st.divider()

st.caption(
    "KubeExplain AI | Open Source Kubernetes Assistant"
)
