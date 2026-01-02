import pymupdf
from utils import RawFolderFilesPath
import logging.config
import tomllib
from datetime import datetime

logger = logging.getLogger(__name__)


class Preprocess:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.doc = pymupdf.open(pdf_path)

    def extractProjectDetails(self, page_index=1):
        """This should get features-> ifund, Proponent Equity, total project cost, type of organization, profit or non profit,
        micro or small or medium. no of workers, company age."""
        logger.info("Extracting project details from page %d", page_index)
        choices = []
        years_operated = 0
        # proponent_equity = 0
        # ifund = 0
        # total_project_cost = 0
        total_workers = 0
        try:
            page = self.doc.load_page(page_index - 1)
            text = str(page.get_text("text"))  # temp fix for type issues
            choices = self._getWordsAfterToken("x", text)
            years_operated = self.getYearsOperated(text)
            total_workers = self.getTotalWorkers(text)
            # print(text)
            print("total_workers", total_workers)
        except FileNotFoundError:
            logger.error("File not found")
        except Exception:
            logger.error("Extraction failed")
        finally:
            return choices, years_operated, total_workers

    def projectSectionExtraction(self):
        """This should get Text correlating to each sector [overview, operation, marketing, technological, financial]"""
        pass

    def _cleanText(self):
        """remove unnecessary words, fillers, should return clean text"""
        pass

    def close(self):
        if not self.doc.is_closed:
            self.doc.close()

    def _getWordsAfterToken(self, token: str, text: str) -> list[str]:
        """This returs the next word after the token"""
        checkmark_variants = ["x", "X", "✓", "✗", "✘", "√"]
        out = []
        if not text:
            return []
        splitted_text = text.split()
        for i, word in enumerate(splitted_text):
            if (word == token or word in checkmark_variants) and i + 1 < len(
                splitted_text
            ):
                out.append(splitted_text[i + 1])
        return out

    def getYearsOperated(self, text: str) -> int:
        """This should get and calculate the years established"""
        splitted_text = text.split()
        token = "Established"
        for i, year in enumerate(splitted_text):
            if year == token and i + 1 < len(splitted_text):
                year_str = splitted_text[i + 1]
                try:
                    years_established = int(year_str)
                    current_year = datetime.now().year
                    years_operated = current_year - years_established
                    return years_operated
                except (ValueError, IndexError):
                    logger.warning("Could not parse year from: %s", year_str)
                    return 0
        return 0

    def getTotalWorkers(self, text: str) -> int:
        """This should get the total workers from the intersection of Total row and Total column"""

        splitted_text = text.split()
        token = "Indirect/Contract"
        for i, word in enumerate(splitted_text):
            if word == token and i + 1 < len(splitted_text):
                print("here", word)
                no_of_workers_str = splitted_text[i + 4]
                try:
                    no_of_workers = int(no_of_workers_str)
                    return no_of_workers
                except (ValueError, IndexError):
                    logger.warning("Could not workers: %s", no_of_workers_str)
                    return 0
        return 0


if __name__ == "__main__":
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))

    a = Preprocess(pdf_path=f"{RawFolderFilesPath}/sample.pdf")
    details = a.extractProjectDetails(2)
    a.close()

    logger.warning("Feature not fully implemented yet")
