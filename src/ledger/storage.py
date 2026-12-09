from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from .book import Ledger
from .models import Budget, LedgerError, Transaction, ValidationError

FORMAT_VERSION = 1
DEFAULT_FILENAME = ".ledger.json"
PATH_ENVIRONMENT_VARIABLE = "LEDGER_FILE"
ENCODING = "utf-8"


class StorageError(LedgerError):
    pass


def default_path() -> Path:
    override = os.environ.get(PATH_ENVIRONMENT_VARIABLE)
    return Path(override).expanduser() if override else Path.home() / DEFAULT_FILENAME


def ledger_to_dict(ledger: Ledger) -> dict:
    return {
        "version": FORMAT_VERSION,
        "transactions": [transaction.to_dict() for transaction in ledger],
        "budgets": [budget.to_dict() for budget in ledger.budgets],
    }


def ledger_from_dict(data: dict) -> Ledger:
    if not isinstance(data, dict):
        raise StorageError("ledger file must contain a JSON object")
    version = data.get("version")
    if version != FORMAT_VERSION:
        raise StorageError(f"unsupported ledger format version {version!r}")
    try:
        transactions = [Transaction.from_dict(item) for item in data.get("transactions", [])]
        budgets = [Budget.from_dict(item) for item in data.get("budgets", [])]
        return Ledger(transactions, budgets)
    except (ValidationError, TypeError, AttributeError) as error:
        raise StorageError(f"corrupt ledger data: {error}") from None


def load_ledger(path: str | Path) -> Ledger:
    path = Path(path)
    try:
        text = path.read_text(encoding=ENCODING)
    except FileNotFoundError:
        return Ledger()
    except OSError as error:
        raise StorageError(f"cannot read {path}: {error.strerror}") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise StorageError(f"{path} is not valid JSON: {error.msg} (line {error.lineno})") from None
    return ledger_from_dict(data)


def save_ledger(ledger: Ledger, path: str | Path) -> None:
    path = Path(path)
    payload = json.dumps(ledger_to_dict(ledger), indent=2, ensure_ascii=False)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    except OSError as error:
        raise StorageError(f"cannot write {path}: {error.strerror}") from None
    try:
        with os.fdopen(descriptor, "w", encoding=ENCODING) as stream:
            stream.write(payload)
            stream.write("\n")
        os.replace(temporary, path)
    except OSError as error:
        Path(temporary).unlink(missing_ok=True)
        raise StorageError(f"cannot write {path}: {error.strerror}") from None
