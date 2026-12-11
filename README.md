# PDFPilot

PDFPilot is a web app for common PDF tasks, built with Python and Streamlit.

**Live app:** https://pdfpilot-ahsan.streamlit.app/

Merge, split, compress, and convert PDFs.

## What it can do

- **Merge PDFs**: Combine multiple PDF files into one PDF.
- **Split PDF**: Extract selected pages from a PDF using a page range (for example `1-3, 5`).
- **PDF to Images**: Convert each PDF page into a PNG image and download them as a ZIP file.
- **Images to PDF**: Combine JPG/PNG images into one PDF.
- **Compress PDF**: Reduce PDF file size and show before/after size.
- **Compress to Target Size**: Try to compress a PDF or image to a target size in KB.
- **CNIC Merger**: Place front and back ID card images on a single A4 PDF page.
- **Add Password**: Add password protection to a PDF.

## Tech used

- Python
- Streamlit
- pypdf
- PyMuPDF
- Pillow
- img2pdf

## Project structure

```text
pdf-tools/
├── app.py                  # Main Streamlit app (UI)
├── tools/                  # Tool logic (one file per feature)
│   ├── merge.py
│   ├── split.py
│   ├── to_images.py
│   ├── to_pdf.py
│   ├── compress.py
│   ├── compress_to_target.py
│   ├── cnic_merger.py
│   └── protect.py
├── .streamlit/
│   └── config.toml
├── requirements.txt
├── packages.txt
├── runtime.txt
├── .python-version
└── README.md
```

## Run locally

1. Go to the project folder:

   ```bash
   cd pdf-tools
   ```

2. (Optional) Create and activate a virtual environment:

   **Windows (PowerShell)**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

The app usually opens at `http://localhost:8501`.

## Deploy

This app can be deployed on Streamlit Community Cloud.

Deployment settings used for this repo:
- Main file: `app.py`
- Python version: `3.12` (recommended)
- Dependencies: `requirements.txt`
- Extra deployment files: `runtime.txt`, `.python-version`, `packages.txt`, `.streamlit/config.toml`

## Notes

- Files are processed in memory.
- Some features depend on PyMuPDF (`PDF to Images`, `Compress PDF`, and PDF target-size compression).
- Target-size compression is best-effort and may not always reach the exact size.
ear error messages for common problems like empty uploads, invalid page ranges, or corrupt files.
