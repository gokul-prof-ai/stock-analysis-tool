import hashlib
from contextlib import closing
from pathlib import Path

from src.config import AppConfig
from src.database import get_connection, init_db, store_normalized
from src.models import NormalizedCompany

from .base import IngestionError, UnsupportedFileError
from .excel_parser import ExcelParser
from .json_parser import JSONParser
from .normalizer import DataNormalizer
from .pdf_parser import PDFParser
from .screener import ScreenerScraper
from .validator import validate_normalized


def ingest(config: AppConfig, *, file: str | None = None, ticker: str | None = None) -> tuple[int, NormalizedCompany]:
    if bool(file) == bool(ticker):
        raise IngestionError("Choose one file or ticker")

    filename = file_hash = None
    if file:
        path = Path(file).expanduser().resolve()
        suffix = path.suffix.lower()
        parsers = {".pdf": PDFParser, ".xlsx": ExcelParser, ".xls": ExcelParser, ".csv": ExcelParser, ".json": JSONParser}
        if suffix not in config.ingestion.allowed_extensions or suffix not in parsers:
            raise UnsupportedFileError(f"Unsupported file type: {suffix}")
        if not path.is_file():
            raise IngestionError(f"File not found: {path}")
        if path.stat().st_size > config.ingestion.max_file_mb * 1024**2:
            raise IngestionError(f"File exceeds the {config.ingestion.max_file_mb} MB limit")
        extract = parsers[suffix]().load(path)
        with path.open("rb") as handle:
            file_hash = hashlib.file_digest(handle, "md5").hexdigest()
        filename = path.name
        source = "file_upload"
    else:
        extract = ScreenerScraper().load(ticker)
        source = "screener"

    normalized = DataNormalizer().normalize(extract)
    validate_normalized(normalized)
    with closing(get_connection(config.database.path)) as conn:
        init_db(conn)
        company_id = store_normalized(conn, normalized, source, filename, file_hash=file_hash)
    return company_id, normalized
