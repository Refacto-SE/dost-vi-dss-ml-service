import pymupdf
from utils import RawFolderFilesPath
import logging.config
import tomllib
from datetime import datetime

logger = logging.getLogger(__name__)


class Preprocess:
    def __init__(self, pdf_path: str, filename: str):
        self.pdf_path = pdf_path
        self.doc = pymupdf.open(pdf_path)
        self.filename = filename
        self.page = 0

    def extractProjectDetails(self, page_index=2):
        """This should get features-> ifund, Proponent Equity, total project cost, type of organization, profit or non profit,
        micro or small or medium. no of workers, company age."""
        logger.info("Extracting project details from %s", self.filename)
        choices = []
        years_operated = 0
        proponent_equity = 0
        ifund = 0
        total_project_cost = 0
        total_workers = 0
        try:
            # this parses from the second page
            self.page = self.doc.load_page(page_index - 1)
            text = str(self.page.get_text("text")).lower()  # temp fix for type issues
            choices = self._getWordsAfterToken("x", text)
            years_operated = self.getYearsOperated(text)
            total_workers = self.getTotalWorkers(text)

            # this parses initial page
            self.page = self.doc.load_page(0)
            text = str(self.page.get_text("text")).lower()  # temp fix for type issues
            ifund = self.getIfund(text)
            total_project_cost = self.getProjectCost(text)
            proponent_equity = total_project_cost - ifund
        except FileNotFoundError:
            logger.error("File not found")
        except Exception:
            logger.error("Extraction failed")
        finally:
            return (
                choices,
                years_operated,
                total_workers,
                ifund,
                total_project_cost,
                proponent_equity,
            )

    def projectSectionExtraction(self):
        """This should get Text correlating to each sector [overview, operation, marketing, technological, financial]"""
        pass

    def getYearsOperated(self, text: str) -> int:
        """This should get and calculate the years established"""
        splitted_text = text.split()
        token = "established"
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
        token = "indirect/contract"
        for i, word in enumerate(splitted_text):
            if word == token and i + 1 < len(splitted_text):
                no_of_workers_str = splitted_text[i + 4]
                try:
                    no_of_workers = int(no_of_workers_str)
                    return no_of_workers
                except (ValueError, IndexError):
                    logger.warning("Could not workers: %s", no_of_workers_str)
                    return 0
        return 0

    def getIfund(self, text: str) -> float:
        """This should get the amount provided by the lender"""
        splitted_text = text.split()
        ifund = 0
        token = "requested:"
        for i, word in enumerate(splitted_text):
            try:
                if word == token and i + 2 < len(splitted_text):
                    ifund_str = splitted_text[i + 2]
                    ifund_str = ifund_str.replace(",", "")
                    ifund_str = self._cleanDigits(ifund_str)
                    ifund = int(float(ifund_str))
            except (ValueError, IndexError):
                logger.error("Connot  get Ifund %s", ifund)
        return ifund

    def getProjectCost(self, text: str) -> int:
        """Return the total project cost of the proposal."""
        words = text.split()
        token = "cost:"
        max_cost = 0

        try:
            start_idx = words.index(token)
        except ValueError:
            return 0  # "cost:" not found

        for word in words[start_idx + 1 : start_idx + 31]:
            cleaned = self._cleanDigits(word.replace(",", ""))
            if not cleaned:
                continue

            try:
                cost = int(float(cleaned))
                max_cost = max(max_cost, cost)
            except ValueError:
                continue

        return max_cost

    def close(self):
        if not self.doc.is_closed:
            self.doc.close()

    def _cleanText(self):
        """remove unnecessary words, fillers, should return clean text"""
        pass

    def _getWordsAfterToken(self, token: str, text: str) -> list[str]:
        """This returns the next word after the token"""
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

    def _cleanDigits(self, word) -> str:
        """This cleans the number"""
        out = ""
        for letter in word:
            if letter.isdigit():
                out += letter
        return out


if __name__ == "__main__":
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))
    logging.info("Extracting details")
    for filepath in RawFolderFilesPath.iterdir():
        relative_filepath = filepath.relative_to(RawFolderFilesPath)
        if relative_filepath.suffix != ".pdf":
            continue
        try:
            preprocessedDoc = Preprocess(
                pdf_path=f"{RawFolderFilesPath}/{relative_filepath}",
                filename=relative_filepath.name,
            )
            details = preprocessedDoc.extractProjectDetails()
            print(details)
            print("\n")
            preprocessedDoc.close()
        except Exception:
            logging.error("parsing doc failed")

    logger.warning("Feature not fully implemented yet")
