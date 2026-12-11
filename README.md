# PDFPilot

A simple web app for common PDF tasks, built with Python and Streamlit.

Merge, split, compress, and convert PDFs.

## Features

- **Merge PDFs**: Upload multiple PDFs, merge them into one, and download the result.
- **Split PDF**: Upload one PDF, enter a page range (for example `1-3, 5`), and download a new PDF with those pages.
- **PDF to Images**: Convert each PDF page to a PNG image and download all images as a ZIP file.
- **Images to PDF**: Upload multiple JPG/PNG images and combine them into one PDF.
- **Compress PDF**: Reduce PDF file size and see the before/after size and percentage saved.
- **Compress to Target Size**: Upload a PDF or image, enter a target size in KB, and download a smaller version when possible.
- **CNIC Merger**: Upload front and back ID card images and combine them into a single A4 PDF.
- **Add Password**: Protect a PDF with a password.

## Project structure

```text
pdf-tools/
├── app.py                  # Main Streamlit app (UI only)
├── tools/
│   ├── __init__.py
│   ├── merge.py            # Merge PDFs logic
│   ├── split.py            # Split PDF logic
│   ├── to_images.py        # PDF to images logic
│   ├── to_pdf.py           # Images to PDF logic
│   ├── compress.py         # Compress PDF logic
│   ├── compress_to_target.py  # Compress to a target size logic
│   ├── cnic_merger.py      # CNIC front/back merge logic
│   └── protect.py          # Add password logic
├── .streamlit/
│   └── config.toml         # Streamlit theme/config
├── .python-version         # Python version for deployment
├── packages.txt            # System packages for deployment (Linux)
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+ (Python 3.12 recommended for deployment)
- The Python packages listed in `requirements.txt`

## Run locally

1. Open a terminal and go to the project folder:

   ```bash
   cd pdf-tools
   ```

2. (Optional but recommended) Create and activate a virtual environment:

   **Windows (PowerShell):**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   If `pip` is blocked on Windows, try:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

   If `streamlit` is blocked on Windows, use:

   ```powershell
   python -m streamlit run app.py
   ```

Streamlit will open the app in your browser (usually at `http://localhost:8501`).

## Deploy (make it usable on mobile and desktop)

To let anyone use the app without installing Python or packages, deploy it as a web app.

### Option 1: Streamlit Community Cloud (recommended)

1. Push this project to a GitHub repository.
2. Go to [Streamlit Community Cloud](https://streamlit.io/cloud) and sign in.
3. Click **Create app** and select your GitHub repo.
4. Set:
   - **Main file path:** `app.py`
   - **Python version:** `3.12` (recommended)
5. Deploy the app.

After deployment, Streamlit gives you a public URL that users can open on mobile or desktop.

### Deployment files included

- `requirements.txt` for Python dependencies
- `.python-version` to pin Python 3.12
- `packages.txt` for Linux system packages (useful for PyMuPDF)
- `.streamlit/config.toml` for app theme/settings

## Notes

- Files are processed in memory.
- Each tool's logic is kept in its own file inside the `tools/` folder to keep the code easy to read and maintain.
- The app shows clear error messages for common problems like empty uploads, invalid page ranges, or corrupt files.
