"""Main Streamlit app for PDFPilot.

This file contains only the UI code. The logic for each tool lives in the
tools/ package.
"""

import streamlit as st

from tools.cnic_merger import merge_cnic_images
from tools.compress import compress_pdf, format_file_size
from tools.compress_to_target import compress_to_target
from tools.merge import merge_pdfs
from tools.protect import protect_pdf
from tools.split import split_pdf
from tools.to_images import pdf_to_images
from tools.to_pdf import images_to_pdf


def apply_custom_styles() -> None:
    """Apply custom styles for a clean red-and-black theme."""
    st.markdown(
        """
        <style>
            .stApp {
                background: linear-gradient(180deg, #0b0b0d 0%, #141417 100%);
                color: #f5f5f5;
            }
            .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 900px;
            }
            .app-card {
                background: #17181c;
                border: 1px solid #2a2d33;
                border-radius: 14px;
                padding: 1.25rem 1.25rem 0.75rem 1.25rem;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
                margin-bottom: 1rem;
            }
            .app-title {
                font-size: 2rem;
                font-weight: 700;
                color: #f5f5f5;
                margin-bottom: 0.25rem;
            }
            .app-title span {
                color: #e53935;
            }
            .app-subtitle {
                color: #c7c9d1;
                font-size: 1rem;
                margin-bottom: 0;
            }
            .section-note {
                color: #c7c9d1;
                font-size: 0.95rem;
                margin-bottom: 0.75rem;
            }
            div.stButton > button[kind="primary"],
            div.stDownloadButton > button {
                background-color: #d32f2f;
                color: #ffffff;
                border: 1px solid #d32f2f;
                border-radius: 8px;
                padding: 0.6rem 1rem;
                font-weight: 600;
            }
            div.stButton > button[kind="primary"]:hover,
            div.stDownloadButton > button:hover {
                background-color: #b71c1c;
                border-color: #b71c1c;
                color: #ffffff;
            }
            div[data-testid="stSidebar"] {
                background-color: #121316;
                border-right: 1px solid #2a2d33;
            }
            div[data-testid="stSidebar"] * {
                color: #f5f5f5;
            }
            label, .stMarkdown, .stCaption, p, li {
                color: #f5f5f5;
            }
            .stCaption, div[data-testid="stCaptionContainer"] * {
                color: #c7c9d1 !important;
            }
            div[data-baseweb="input"] > div,
            div[data-baseweb="base-input"] > input,
            div[data-baseweb="textarea"] > div {
                background-color: #1f2127 !important;
                color: #f5f5f5 !important;
                border-color: #3a3f47 !important;
            }
            div[data-testid="stFileUploader"] section {
                background-color: #1a1c21;
                border: 1px dashed #b71c1c;
            }
            div[data-testid="stFileUploader"] * {
                color: #f5f5f5;
            }
            .stAlert {
                border-radius: 10px;
            }
            hr {
                border-color: #2a2d33;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_page_header(title: str, description: str) -> None:
    """Show a consistent header for each tool page.

    Args:
        title: The tool name.
        description: A short description of what the tool does.
    """
    st.markdown(f"### {title}")
    st.markdown(f"<p class='section-note'>{description}</p>", unsafe_allow_html=True)


def show_merge_page() -> None:
    """Show the UI for the Merge PDFs tool."""
    show_page_header(
        "Merge PDFs",
        "Upload two or more PDF files and combine them into a single PDF.",
    )
    st.caption("Files are merged in the order shown below.")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        key="merge_files",
    )

    if uploaded_files:
        st.write(f"**{len(uploaded_files)} file(s) selected:**")
        for index, uploaded_file in enumerate(uploaded_files, start=1):
            st.write(f"{index}. {uploaded_file.name}")

    if st.button("Merge PDFs", type="primary"):
        # Validate input before calling the merge logic.
        if not uploaded_files or len(uploaded_files) < 2:
            st.error("Please upload at least two PDF files to merge.")
            return

        try:
            merged_pdf = merge_pdfs(uploaded_files)
            st.success("PDFs merged successfully.")
            st.download_button(
                label="Download merged PDF",
                data=merged_pdf,
                file_name="merged.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            # Show friendly validation errors (for example, a corrupt PDF).
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while merging the PDFs. Please try again.")


def show_split_page() -> None:
    """Show the UI for the Split PDF tool."""
    show_page_header(
        "Split PDF",
        "Upload one PDF, enter a page range, and download a new PDF with those pages.",
    )
    st.caption("Examples: 1-3, 5 or 2, 4-6")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="split_file",
    )
    page_range = st.text_input(
        "Page range",
        placeholder="e.g. 1-3, 5",
        key="split_range",
    )

    if st.button("Split PDF", type="primary"):
        # Validate input before calling the split logic.
        if uploaded_file is None:
            st.error("Please upload a PDF file to split.")
            return
        if not page_range.strip():
            st.error("Please enter a page range (for example: 1-3, 5).")
            return

        try:
            split_result = split_pdf(uploaded_file, page_range)
            st.success("PDF split successfully.")
            st.download_button(
                label="Download split PDF",
                data=split_result,
                file_name="split.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while splitting the PDF. Please try again.")


def show_pdf_to_images_page() -> None:
    """Show the UI for the PDF to Images tool."""
    show_page_header(
        "PDF to Images",
        "Convert each page of a PDF into a PNG image and download them as a ZIP file.",
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="to_images_file",
    )

    if st.button("Convert to Images", type="primary"):
        # Validate input before calling the conversion logic.
        if uploaded_file is None:
            st.error("Please upload a PDF file to convert.")
            return

        try:
            images_zip = pdf_to_images(uploaded_file)
            st.success("PDF converted to images successfully.")
            st.download_button(
                label="Download images (ZIP)",
                data=images_zip,
                file_name="pdf_images.zip",
                mime="application/zip",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while converting the PDF. Please try again.")


def show_images_to_pdf_page() -> None:
    """Show the UI for the Images to PDF tool."""
    show_page_header(
        "Images to PDF",
        "Upload multiple JPG or PNG images and combine them into one PDF.",
    )
    st.caption("Images are added to the PDF in the order shown below.")

    uploaded_files = st.file_uploader(
        "Choose image files",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        key="images_to_pdf_files",
    )

    if uploaded_files:
        st.write(f"**{len(uploaded_files)} image(s) selected:**")
        for index, uploaded_file in enumerate(uploaded_files, start=1):
            st.write(f"{index}. {uploaded_file.name}")

    if st.button("Create PDF", type="primary"):
        # Validate input before calling the conversion logic.
        if not uploaded_files:
            st.error("Please upload at least one image file.")
            return

        try:
            pdf_output = images_to_pdf(uploaded_files)
            st.success("Images converted to PDF successfully.")
            st.download_button(
                label="Download PDF",
                data=pdf_output,
                file_name="images.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while creating the PDF. Please try again.")


def show_compress_page() -> None:
    """Show the UI for the Compress PDF tool."""
    show_page_header(
        "Compress PDF",
        "Reduce the file size of a PDF and see how much space you saved.",
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="compress_file",
    )

    if st.button("Compress PDF", type="primary"):
        # Validate input before calling the compression logic.
        if uploaded_file is None:
            st.error("Please upload a PDF file to compress.")
            return

        try:
            compressed_pdf, original_size, compressed_size = compress_pdf(uploaded_file)

            # Calculate how much space was saved.
            saved_bytes = max(original_size - compressed_size, 0)
            saved_percent = (saved_bytes / original_size * 100) if original_size > 0 else 0

            st.success("PDF compressed successfully.")
            st.write(f"**Original size:** {format_file_size(original_size)}")
            st.write(f"**Compressed size:** {format_file_size(compressed_size)}")
            st.write(f"**Saved:** {format_file_size(saved_bytes)} ({saved_percent:.1f}%)")

            if compressed_size == original_size:
                st.info(
                    "This PDF could not be reduced further with the current settings. "
                    "You can still download the processed file."
                )

            st.download_button(
                label="Download compressed PDF",
                data=compressed_pdf,
                file_name="compressed.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while compressing the PDF. Please try again.")


def show_protect_page() -> None:
    """Show the UI for the Add Password tool."""
    show_page_header(
        "Add Password",
        "Protect a PDF with a password.",
    )

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        key="protect_file",
    )
    password = st.text_input(
        "Password",
        type="password",
        placeholder="Enter a password",
        key="protect_password",
    )

    if st.button("Protect PDF", type="primary"):
        # Validate input before calling the protection logic.
        if uploaded_file is None:
            st.error("Please upload a PDF file to protect.")
            return
        if not password.strip():
            st.error("Please enter a password to protect the PDF.")
            return

        try:
            protected_pdf = protect_pdf(uploaded_file, password)
            st.success("Password added successfully.")
            st.download_button(
                label="Download protected PDF",
                data=protected_pdf,
                file_name="protected.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while protecting the PDF. Please try again.")


def show_compress_to_target_page() -> None:
    """Show the UI for the Compress to Target Size tool."""
    show_page_header(
        "Compress to Target Size",
        "Upload a PDF or image and enter a target size in KB.",
    )
    st.caption("The app will try lower quality settings until the file is at or under the target size.")

    uploaded_file = st.file_uploader(
        "Choose a PDF or image file",
        type=["pdf", "jpg", "jpeg", "png"],
        key="target_file",
    )
    target_kb = st.number_input(
        "Target size (KB)",
        min_value=1,
        value=200,
        step=10,
        key="target_kb",
    )

    if st.button("Compress to Target Size", type="primary"):
        # Validate input before calling the compression logic.
        if uploaded_file is None:
            st.error("Please upload a PDF or image file.")
            return
        if target_kb < 1:
            st.error("Please enter a target size of at least 1 KB.")
            return

        try:
            output_file, original_size, final_size, reached_target, output_name = compress_to_target(
                uploaded_file,
                int(target_kb),
            )

            st.write(f"**Original size:** {format_file_size(original_size)}")
            st.write(f"**Final size:** {format_file_size(final_size)}")
            st.write(f"**Target:** {int(target_kb)} KB")

            if reached_target:
                st.success("File compressed to the target size.")
            else:
                st.warning(
                    "Could not reach the target size. The smallest version created is available to download."
                )

            mime_type = "application/pdf" if output_name.lower().endswith(".pdf") else "image/jpeg"
            st.download_button(
                label="Download compressed file",
                data=output_file,
                file_name=output_name,
                mime=mime_type,
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while compressing the file. Please try again.")


def show_cnic_merger_page() -> None:
    """Show the UI for the CNIC Merger tool."""
    show_page_header(
        "CNIC Merger",
        "Upload front and back ID card images and combine them into a single A4 PDF.",
    )
    st.caption("The images are placed on one A4 page, stacked vertically with margins.")

    front_image = st.file_uploader(
        "Front image",
        type=["jpg", "jpeg", "png"],
        key="cnic_front",
    )
    back_image = st.file_uploader(
        "Back image",
        type=["jpg", "jpeg", "png"],
        key="cnic_back",
    )

    if st.button("Create CNIC PDF", type="primary"):
        # Validate input before calling the merge logic.
        if front_image is None:
            st.error("Please upload the front image.")
            return
        if back_image is None:
            st.error("Please upload the back image.")
            return

        try:
            cnic_pdf = merge_cnic_images(front_image, back_image)
            st.success("CNIC PDF created successfully.")
            st.download_button(
                label="Download CNIC PDF",
                data=cnic_pdf,
                file_name="cnic.pdf",
                mime="application/pdf",
            )
        except ValueError as error:
            st.error(str(error))
        except Exception:
            st.error("Something went wrong while creating the CNIC PDF. Please try again.")


def main() -> None:
    """Run the Streamlit app."""
    st.set_page_config(page_title="PDFPilot", layout="centered")
    apply_custom_styles()

    st.markdown(
        """
        <div class="app-card">
            <div class="app-title"><span>PDF</span>Pilot</div>
            <p class="app-subtitle">Merge, split, compress, and convert PDFs.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # The sidebar lets the user switch between tools.
    st.sidebar.markdown("## PDFPilot")
    st.sidebar.caption("Choose a tool to get started.")
    tool_name = st.sidebar.radio(
        "Choose a tool",
        [
            "Merge PDFs",
            "Split PDF",
            "PDF to Images",
            "Images to PDF",
            "Compress PDF",
            "Compress to Target Size",
            "CNIC Merger",
            "Add Password",
        ],
        label_visibility="collapsed",
    )

    st.markdown('<div class="app-card">', unsafe_allow_html=True)

    if tool_name == "Merge PDFs":
        show_merge_page()
    elif tool_name == "Split PDF":
        show_split_page()
    elif tool_name == "PDF to Images":
        show_pdf_to_images_page()
    elif tool_name == "Images to PDF":
        show_images_to_pdf_page()
    elif tool_name == "Compress PDF":
        show_compress_page()
    elif tool_name == "Compress to Target Size":
        show_compress_to_target_page()
    elif tool_name == "CNIC Merger":
        show_cnic_merger_page()
    elif tool_name == "Add Password":
        show_protect_page()

    st.markdown("</div>", unsafe_allow_html=True)

    st.caption("Files are processed in memory.")


if __name__ == "__main__":
    main()
