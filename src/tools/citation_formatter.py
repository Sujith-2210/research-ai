import logging

logger = logging.getLogger(__name__)

class CitationFormatterTool:
    def __init__(self):
        self.name = "citation_formatter"
        self.description = "Formats citations in various styles (APA, MLA, Chicago)."

    def format_citation(self, source: dict, style: str = "APA") -> str:
        """
        Formats a citation based on the source metadata and requested style.
        """
        title = source.get("title", "Unknown Title")
        author = source.get("author", "Unknown Author")
        year = source.get("year", "n.d.")
        url = source.get("url", "")

        if style == "APA":
            return f"{author} ({year}). {title}. Retrieved from {url}"
        elif style == "MLA":
            return f"{author}. \"{title}.\" {year}, {url}."
        else:
            return f"{title} - {url}"

    # This tool might not need to be exposed to the LLM directly if used internally by Synthesis Agent,
    # but we can expose it if we want the LLM to use it explicitly.
    # For now, we'll keep it as a utility class that can be used as a tool if needed.
