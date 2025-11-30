import logging
import io
import requests
import pypdf
from google.genai import types

logger = logging.getLogger(__name__)

class PDFParserTool:
    def __init__(self):
        self.name = "pdf_parser"
        self.description = "Extracts text from a PDF URL."

    def parse_pdf(self, pdf_url: str = None, file_obj=None) -> str:
        """
        Downloads and parses a PDF from a URL or file object.
        """
        logger.info(f"Parsing PDF: {pdf_url if pdf_url else 'Uploaded File'}")
        try:
            if file_obj:
                # Read from uploaded file object
                reader = pypdf.PdfReader(file_obj)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text[:20000]

            elif pdf_url:
                # Download from URL
                headers = {
                    'User-Agent': 'Mozilla/5.0'
                }
                response = requests.get(pdf_url, headers=headers, timeout=15)
                response.raise_for_status()
                
                with io.BytesIO(response.content) as f:
                    reader = pypdf.PdfReader(f)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
                
                return text[:20000] # Limit content length
            
            else:
                return "Error: No PDF source provided."
            
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            return f"Error parsing PDF: {str(e)}"

    def as_tool(self):
        return types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name=self.name,
                    description=self.description,
                    parameters={
                        "type": "object",
                        "properties": {
                            "pdf_url": {
                                "type": "string",
                                "description": "The URL of the PDF to parse."
                            }
                        },
                        "required": ["pdf_url"]
                    }
                )
            ]
        )
