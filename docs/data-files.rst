===========================
Data storage and CSV format
===========================

Where ledger stores its data, the file format, the data models, and the CSV columns used for import and export.

Where data is stored
--------------------

ledger keeps all transactions and budgets in one JSON file. ``default_path()`` picks the file location. If the ``LEDGER_FILE`` environment variable is set, its value is used as the path, and a leading ``~`` is expanded. If it is not set, the file is ``.ledger.json`` in your home directory.

The file contains a single JSON object with three keys:

- ``version``: the format version. It is currently ``1``.
- ``transactions``: a list of objects, each produced by ``Transaction.to_dict()``. Each object has ``id``, ``date`` (ISO ``YYYY-MM-DD``), ``amount`` (a decimal string), ``category``, ``description`` and ``kind`` (``expense`` or ``income``).
- ``budgets``: a list of objects, each produced by ``Budget.to_dict()``. Each object has ``category`` and ``monthly_limit``.

Amounts are stored as strings so the ``Decimal`` values stay exact. Categories are saved in their normalized form: lowercase, with runs of whitespace collapsed.

When ``load_ledger()`` reads the file:

- If the file does not exist, it returns an empty ledger.
- If the file is not valid JSON, it raises a ``StorageError``.
- If the top level is not an object, or ``version`` is anything other than ``FORMAT_VERSION``, it raises a ``StorageError``.
- If any transaction or budget is missing a field or fails validation, it raises a ``StorageError``.

``save_ledger()`` creates the parent directory if needed. It writes the data as indented UTF-8 JSON to a temporary file in the same directory, then moves that file over the target with ``os.replace``. Because of this, a failed write never leaves a half-written ledger file. If writing fails, the temporary file is deleted and a ``StorageError`` is raised.

Storage settings
----------------

.. docnevis:begin id=data-files-storage-setting

+-------------------------------+--------------+---------------------------------------------------------------------------------------------------------------------------+
| Setting                       | Default      | Description                                                                                                               |
+===============================+==============+===========================================================================================================================+
| ``DEFAULT_FILENAME``          | .ledger.json | Default name of the ledger data file, placed in the user's home directory when no override is given, set to .ledger.json. |
+-------------------------------+--------------+---------------------------------------------------------------------------------------------------------------------------+
| ``ENCODING``                  | utf-8        | Text encoding, "utf-8", used when reading and writing the ledger file.                                                    |
+-------------------------------+--------------+---------------------------------------------------------------------------------------------------------------------------+
| ``FORMAT_VERSION``            | 1            | Version number written into saved ledger files and required when loading them, currently set to 1.                        |
+-------------------------------+--------------+---------------------------------------------------------------------------------------------------------------------------+
| ``PATH_ENVIRONMENT_VARIABLE`` | LEDGER_FILE  | Name of the environment variable that, when set, overrides the default ledger file path.                                  |
+-------------------------------+--------------+---------------------------------------------------------------------------------------------------------------------------+

.. docnevis:end

Data models
-----------

.. docnevis:begin id=data-files-data-model

===============  =============================================  =========================================================================================
Model            Fields                                         Description
===============  =============================================  =========================================================================================
``Budget``       category, monthly_limit                        A monthly spending limit for a single category.
``Transaction``  date, amount, category, description, kind, id  A single income or expense entry with a date, amount, category, and optional description.
===============  =============================================  =========================================================================================

.. docnevis:end

CSV import and export
---------------------

CSV files use the columns ``date``, ``amount``, ``category``, ``description`` and ``kind``.

**Import.** Header names are matched case-insensitively, and surrounding whitespace is ignored. Import stops before reading any rows in two cases:

- The file is empty. The error is reported on line 1.
- The header is missing any of ``date``, ``amount`` or ``category``. The error is reported on line 1.

The file is read as UTF-8, and a leading byte-order mark is accepted. Rows that are entirely blank are skipped. Each remaining row is converted into a ``Transaction``:

- ``date``, ``amount`` and ``category`` must be non-empty.
- Dates must be in ISO ``YYYY-MM-DD`` format.
- Commas in amounts are removed, so ``1,250.00`` is accepted. Amounts are rounded half-up to two decimal places.
- If ``kind`` is filled in, it must be ``expense`` or ``income``, in any letter case. The amount must then be positive.
- If ``kind`` is blank, the sign of the amount decides it. A negative amount becomes an expense with its absolute value. A positive amount becomes income.
- A zero amount is rejected.

An invalid row does not stop the import. ``read_transactions()`` records it as a ``RowError`` with the CSV line number and a message, then moves on to the next row. It returns an ``ImportResult`` that holds both the valid transactions and the errors. ``ImportResult.ok`` is true only when there were no errors. The code shown here doesn't include the command-line handling of these errors.

**Export.** ``write_transactions()`` writes a header row followed by one row per transaction, using all five columns. Dates are written in ISO format, amounts as positive decimal strings, and ``kind`` as ``expense`` or ``income``. Because the kind is written explicitly, exported files can be imported again without relying on the amount's sign. The file is written as UTF-8 with ``\n`` line endings, and the function returns the number of rows written.

CSV columns
-----------

.. docnevis:begin id=data-files-csv-column

.. list-table::
   :header-rows: 1

   * - Column
     - Direction
     - Required
     - Description
   * - ``amount``
     - both
     - yes
     - Signed transaction amount, which also determines the kind when the kind column is blank.
   * - ``category``
     - both
     - yes
     - Category label assigned to the transaction.
   * - ``date``
     - both
     - yes
     - Transaction date, read from the file and written in ISO format.
   * - ``description``
     - both
     - no
     - Free-text note about the transaction, defaulting to an empty string when absent.
   * - ``kind``
     - both
     - no
     - Whether the transaction is income or expense, parsed from the file or inferred from the amount sign.

.. docnevis:end
