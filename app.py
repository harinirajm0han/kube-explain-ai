
import streamlit as st
import yaml

from validator import validate_kubernetes_yaml
from schema_validator import validate_kubernetes_schema
from ai_explainer import explain_findings


st.set_page_config(
    page_title="KubeExplain AI",
    page_icon="☸️",
    layout="wide"
)

st.title("☸️ KubeExplain AI")

st.subheader("Your Intelligent Kubernetes Configuration Assistant")

st.write(
    "Analyze Kubernetes YAML configurations, "
    "identify potential issues and understand your deployments."
)

st.divider()

st.header("Kubernetes YAML Analyzer")

yaml_input = st.text_area(
    "Paste your Kubernetes YAML configuration",
    height=350,
    placeholder="Paste your YAML here..."
)

if st.button("Analyze Configuration", type="primary"):

    if not yaml_input.strip():
        st.warning("Please enter a YAML configuration.")

    else:
        try:
            documents = list(yaml.safe_load_all(yaml_input))

            schema_findings = validate_kubernetes_schema(documents)
            custom_findings = validate_kubernetes_yaml(documents)

            st.session_state["schema_findings"] = schema_findings
            st.session_state["custom_findings"] = custom_findings
            st.session_state["analysis_done"] = True
            st.session_state["ai_explanation"] = None

        except yaml.YAMLError as error:
            st.session_state["analysis_done"] = False
            st.error(f"Invalid YAML syntax: {error}")

        except Exception as error:
            st.session_state["analysis_done"] = False
            st.error(f"Unexpected error: {error}")


if st.session_state.get("analysis_done", False):

    schema_findings = st.session_state["schema_findings"]
    custom_findings = st.session_state["custom_findings"]

    st.divider()
    st.header("Validation Report")

    st.subheader("1. Kubernetes Schema Validation")

    if schema_findings:
        for item in schema_findings:
            st.error("🔴 " + item["message"])

            if item.get("path"):
                st.caption("Field path: " + item["path"])

            st.caption("Suggested action: " + item["suggestion"])
    else:
        st.success("No Kubernetes schema issues detected for supported resource types.")

    st.divider()

    st.subheader("2. Configuration Best-Practice Checks")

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

    col1, col2, col3 = st.columns(3)

    col1.metric("Errors", len(errors))
    col2.metric("Warnings", len(warnings))
    col3.metric("Information", len(info))

    if not custom_findings:
        st.success("No issues detected by our custom checks!")

    for item in custom_findings:

        severity = item["severity"]

        if severity == "ERROR":
            st.error("🔴 " + item["message"])
        elif severity == "WARNING":
            st.warning("🟡 " + item["message"])
        else:
            st.info("🔵 " + item["message"])

        st.caption("Suggested action: " + item["suggestion"])

    # AI explanation
    all_findings = schema_findings + custom_findings

    st.divider()
    st.subheader("3. AI-Powered Explanation")

    if all_findings:

        if st.button("✨ Explain Findings with AI"):

            try:
                with st.spinner("Gemini is analyzing your findings..."):
                    explanation = explain_findings(all_findings)

                st.session_state["ai_explanation"] = explanation

            except Exception as error:
                st.error(f"Unable to generate AI explanation: {error}")

        if st.session_state.get("ai_explanation"):
            st.markdown(st.session_state["ai_explanation"])

    else:
        st.success("No findings to explain. Your supported resources passed these checks.")


st.divider()

st.caption("KubeExplain AI | Open Source Kubernetes Assistant")
