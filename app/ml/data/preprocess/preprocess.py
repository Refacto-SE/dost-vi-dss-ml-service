import pymupdf
from utils import RawFolderFilesPath
import logging.config
import tomllib


logger = logging.getLogger(__name__)


class Preprocess:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.doc = pymupdf.open(pdf_path)

    def extractProjectDetails(self, page_index=1):
        """This should get features-> fund, Proponent Equity, total project cost, type of organization, profit or non profit,
        micro or small or medium. no of workers, company age."""
        logger.info("Extracting project details from page %d", page_index)
        choices = []
        try:
            page = self.doc.load_page(page_index - 1)
            text = str(page.get_text("text"))  # temp fix for type issues
            choices = Preprocess._getWordsAfterToken("x", text)
        except FileNotFoundError:
            logger.error("File not found")
        finally:
            return choices

    def projectSectionExtraction(self):
        """This should get Text correlating to each sector [overview, operation, marketing, technological, financial]"""
        pass

    def _cleanText(self):
        """remove unnecessary words, fillers, should return clean text"""
        pass

    def close(self):
        if not self.doc.is_closed:
            self.doc.close()

    @staticmethod
    def _getWordsAfterToken(token: str, text: str):
        out = []
        if not text:
            return []
        splitted_text = text.split()
        for i, word in enumerate(splitted_text):
            if word == token and i + 1 < len(splitted_text):
                out.append(splitted_text[i + 1])
        return out


if __name__ == "__main__":
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))

    a = Preprocess(pdf_path=f"{RawFolderFilesPath}/sample.pdf")
    details = a.extractProjectDetails(2)
    print(details)
    a.close()

    logger.warning("Feature not fully implemented yet")
