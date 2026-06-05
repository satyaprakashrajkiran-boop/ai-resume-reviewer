# AI Resume Reviewer

AI Resume Reviewer is a simple Streamlit web app that uses the Google Generative Language (Gemini) API to analyze PDF resumes and provide an ATS score, strengths, weaknesses, missing keywords, suggested improvements, and an overall evaluation.

## Features

- Upload a PDF resume and analyze it with an AI model
- Extract text using `pdfplumber`
- Returns a structured analysis including an ATS score
- Beginner-friendly, runs locally with your API key

## Project Structure

AI-Resume-Reviewer/
- app.py
- config.py (contains `API_KEY` — do NOT commit this file)
- requirements.txt
- README.md
- .gitignore

## Installation

1. Clone or download this repository.
2. Create and activate a Python virtual environment (recommended).

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Add your API key in one of two ways:

- Edit `config.py` and set `API_KEY = "YOUR_API_KEY"`, or
- Set the environment variable `AI_STUDIO_API_KEY`.

For PowerShell:

```powershell
setx AI_STUDIO_API_KEY "YOUR_API_KEY"
```

Then restart your terminal before running the app.

## Usage

Run the Streamlit app:

```powershell
python -m streamlit run app.py
```

If the `streamlit` command is not available, use the Python module form above.

Open the provided local URL in your browser, upload a PDF resume, and click **Analyze Resume**. The app will display an ATS score and expandable sections with strengths, weaknesses, missing keywords, suggested improvements, and a raw AI response.

## Technologies Used

- Python
- Streamlit
- pdfplumber
- Google Generative Language (Gemini) API (via SDK)

## Screenshots

Add screenshots of the running app here (placeholder).

## Future Improvements

- Add `.docx` parsing support (python-docx)
- Improve prompt engineering and enforce strict JSON output
- Support offline/simple heuristics ATS scoring when API not available
- Add user-provided job description to match keywords against

## Security and Privacy

- The app sends resume text to the Google API — do not upload sensitive data unless you accept sending it to the service provider.
- Keep `config.py` out of source control (it is included in `.gitignore`).

## License

This project is provided as-is for demonstration purposes.
