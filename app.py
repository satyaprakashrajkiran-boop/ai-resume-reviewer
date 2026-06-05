import io
import json
import os
import re
import streamlit as st
import pdfplumber
import google.generativeai as genai

import config


def get_api_key() -> str:
    """Return the API key from the environment or config.py."""
    return os.getenv("AI_STUDIO_API_KEY") or getattr(config, "API_KEY", None) or ""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pdfplumber.

    Returns extracted text or raises ValueError if extraction fails.
    """
    try:
        text = ""
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text += page_text + "\n"
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("No readable text found in PDF.")
        return cleaned
    except Exception as e:
        raise ValueError(f"Failed to extract PDF text: {e}")


def call_gemini(prompt: str) -> str:
    """Call Google Gemini API using the official SDK.

    This function expects an API key in config.py or the environment.
    """
    api_key = get_api_key().strip()
    if not api_key:
        raise RuntimeError(
            "API_KEY not set. Add it to config.py or set environment variable AI_STUDIO_API_KEY."
        )

    genai.configure(api_key=api_key)

    try:
        models = genai.list_models()
        available_models = [
            m.name
            for m in models
            if any("generateContent" in method for method in getattr(m, "supported_generation_methods", []))
        ]

        if not available_models:
            available_models = [
                m.name
                for m in models
                if any("generate" in method.lower() for method in getattr(m, "supported_generation_methods", []))
            ]

        if not available_models:
            raise RuntimeError("No supported models found. Check that your API key has access to Gemini models.")

        model_name = available_models[0]
        model = genai.GenerativeModel(model_name)
        gen_config = genai.GenerationConfig(temperature=0.0, top_p=1.0)
        response = model.generate_content(prompt, generation_config=gen_config)
        return response.text
    except Exception as e:
        raise RuntimeError(f"Gemini API request failed: {e}")


def build_prompt(resume_text: str) -> str:
    """Create a prompt instructing Gemini to analyze the resume.

    We ask for a clear structured output including an ATS score and sections.
    """
    prompt = f"""
You are an expert career coach and hiring manager. Analyze the resume provided.

Respond in two parts: first a short human-readable Markdown summary, then a JSON object inside ```json markers containing the following keys: "ATS_Score" (integer 0-100), "Strengths" (list of strings), "Weaknesses" (list of strings), "Missing_Keywords" (list of strings), "Suggested_Improvements" (list of strings), "Overall_Evaluation" (short string).

Here is the resume text to analyze:
"""
    prompt += "\n---RESUME START---\n" + resume_text[:25000] + "\n---RESUME END---\n"
    prompt += "\nMake the ATS_Score between 0 and 100. Be concise and actionable."
    return prompt


def parse_json_from_text(text: str):
    """Attempt to extract a JSON object from the model text.

    Returns a dict or None if parsing failed.
    """
    try:
        # Look for a JSON code block
        m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if m:
            return json.loads(m.group(1))

        # Otherwise try to find first brace pair
        m = re.search(r"(\{.*\})", text, re.DOTALL)
        if m:
            return json.loads(m.group(1))
    except Exception:
        return None
    return None


def main():
    st.set_page_config(page_title="AI Resume Reviewer")
    st.title("AI Resume Reviewer")

    st.markdown("Upload a PDF resume and click **Analyze Resume**.")
    st.caption("Set your API key in `config.py` or via the environment variable `AI_STUDIO_API_KEY`.")
    st.caption("If you use an environment variable, restart the terminal before running the app.")

    uploaded_file = st.file_uploader("Upload PDF resume", type=["pdf"])

    if uploaded_file:
        bytes_data = uploaded_file.read()
        st.write("File uploaded:", uploaded_file.name)

        if st.button("Analyze Resume"):
            with st.spinner("Analyzing resume with AI..."):
                try:
                    resume_text = extract_text_from_pdf(bytes_data)
                except ValueError as e:
                    st.error(f"Error extracting PDF text: {e}")
                    return

                prompt = build_prompt(resume_text)

                try:
                    ai_response = call_gemini(prompt)
                except RuntimeError as e:
                    st.error(f"AI API error: {e}")
                    return

                # Show full AI response in an expander
                st.subheader("AI Analysis")
                st.markdown("---")

                # Try to parse JSON for structured display
                parsed = parse_json_from_text(ai_response)

                if parsed and isinstance(parsed, dict):
                    # Display ATS score prominently if present
                    ats = parsed.get("ATS_Score") or parsed.get("ATS score") or parsed.get("ats_score")
                    try:
                        ats_value = int(ats) if ats is not None else None
                    except Exception:
                        ats_value = None

                    if ats_value is not None:
                        st.metric("ATS Score", f"{ats_value}/100")

                    # Strengths
                    st.expander("Strengths", expanded=False).write("\n".join(parsed.get("Strengths", [])))
                    st.expander("Weaknesses", expanded=False).write("\n".join(parsed.get("Weaknesses", [])))
                    st.expander("Missing Keywords", expanded=False).write("\n".join(parsed.get("Missing_Keywords", [])))
                    st.expander("Suggested Improvements", expanded=False).write("\n".join(parsed.get("Suggested_Improvements", [])))
                    st.expander("Overall Evaluation", expanded=False).write(parsed.get("Overall_Evaluation", ""))

                    st.markdown("---")
                    st.subheader("Raw AI Response")
                    st.markdown(ai_response)
                else:
                    st.warning("Could not parse structured JSON from AI. Showing raw response below.")
                    st.markdown(ai_response)


if __name__ == "__main__":
    main()
