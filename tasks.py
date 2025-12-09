import os
from pathlib import Path
import comtypes.client
from dependencies.utilities import LOGGER, get_file_extension
import docx2pdf
import pptxtopdf

def convert_to_pdf2():
    import time
    time.sleep(5)  # Simulate a delay for the conversion process
    return "comptypes"


def convert_to_pdf(file_path: str):
    """    
    Converts a document to PDF format.
    
    Args:
        file_path (str): The path to the document to be converted.
    """
    pdf_converter = PdfConverter(file_path)
    file_format = get_file_extension(file_path)
    LOGGER.debug(f"File extension identified: {file_format}")

    if file_format == "doc":
        return pdf_converter.convert_doc_to_pdf()
    elif file_format == "docx":
        return pdf_converter.convert_docx_to_pdf_windows()
    elif file_format == "ppt":
        return pdf_converter.convert_ppt_to_pdf_windows()
    elif file_format == "pptx":
        return pdf_converter.convert_pptx_to_pdf_windows()
    else:
        LOGGER.error(f"Unsupported file format: {file_format}")
        return ""  # Empty Path

class PdfConverter:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
    
    def convert_doc_to_pdf(self) -> str:
        pdf_path = os.path.splitext(self.file_path)[0] + ".pdf"
        LOGGER.debug(f"Output PDF path set to: {pdf_path}")
        # pdf_path = self.doc_file.stem + ".pdf"

        # Initialize Word application
        word = comtypes.client.CreateObject("Word.Application")
        word.Visible = 1  # Set to 0 for hidden mode
        word.DisplayAlerts = 0  # Suppress any alerts

        try:
            # Open the document

            doc = word.Documents.Open(self.file_path, ReadOnly=True)

            # Save as PDF
            doc.SaveAs(pdf_path, FileFormat=17)  # 17 is the constant for PDF format
            doc.Close(False)  # Close without saving changes

            # Verify if the PDF was created in the specified location
            if os.path.exists(pdf_path):
                LOGGER.debug(f"Conversion successful! PDF saved at: {pdf_path}")
                return pdf_path
        except comtypes.COMError as com_err:
            LOGGER.error(f"COM error occurred: {com_err}", exc_info=True)
        except Exception as e:
            LOGGER.error(f"Unexpected error occurred: {e}", exc_info=True)
        finally:
            # Quit Word application
            word.Quit()

        return ""  # Empty Path
    
    def convert_docx_to_pdf_windows(self) -> str:
        """
        Converts a DOCX file to PDF format using docx2pdf and returns the path of the PDF.

        Returns:
            str: The path to the converted PDF file, or None if conversion failed.
        """
        # Platform-specific import for Windows
        # Define the PDF output path
        pdf_path = os.path.splitext(self.file_path)[0] + ".pdf"

        # Perform conversion
        try:

            docx2pdf.convert(
                self.file_path, pdf_path
            )  # This will save the PDF in the same directory as the DOCX file
            if os.path.exists(pdf_path):
                LOGGER.debug(f"Conversion successfull! PDF saved at: {pdf_path}")
                return pdf_path
        except Exception as e:
            LOGGER.debug(f"Conversion failed: {e}", exc_info=True)

        return ""  # Empty Path
    
    def convert_ppt_to_pdf_windows(self) -> str:
        """
        Converts the PPT file to PDF format.

        Returns:
            str: The path to the converted PDF file, or None if conversion failed.
        """
        # Platform-specific import for Windows

        # Define the output directory and PDF path
        output_dir = os.path.dirname(self.file_path)
        pdf_file_name = os.path.splitext(os.path.basename(self.file_path))[0] + ".pdf"
        created_pdf_path = Path(output_dir).joinpath(pdf_file_name).resolve()

        try:
            # Convert the presentation to PDF
            pptxtopdf.convert(self.file_path, output_dir)

            # Verify if the PDF was created successfully
            if os.path.exists(created_pdf_path):
                LOGGER.debug(f"Conversion successful! PDF saved at: {created_pdf_path}.")
                return str(created_pdf_path)
        except Exception as e:
            LOGGER.error(f"Conversion failed: {e}", exc_info=True)

        return ""  # Empty Path
    
    def convert_pptx_to_pdf_windows(self) -> str:
        """
        Converts the PPTX file to PDF format.

        Returns:
            str: The path to the converted PDF file, or None if conversion failed.
        """
        # Platform-specific import for windows

        # Define the output directory and PDF path
        output_dir = os.path.dirname(self.file_path)
        pdf_file_name = os.path.splitext(os.path.basename(self.file_path))[0] + ".pdf"
        created_pdf_path = os.path.join(output_dir, pdf_file_name)

        try:
            # Convert the presentation to PDF
            pptxtopdf.convert(self.file_path, output_dir)

            # Verify if the PDF was created in the specified location
            if os.path.exists(created_pdf_path):
                LOGGER.debug(f"Conversion successful! PDF saved at: {created_pdf_path}")
                return created_pdf_path
        except Exception as e:
            LOGGER.error(f"Conversion failed: {e}", exc_info=True)

        return ""  # Empty Path