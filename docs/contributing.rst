============
Contributing
============

Code layout, core models and report functions, and how to run tests and docs CI for contributors.

Development setup
-----------------

Clone the repository and create a virtual environment inside it. Then install the package in editable mode so that your changes to ``src/ledger`` take effect without reinstalling:

::

   pip install -e .

The test suite is in ``test/``. Run it before you open a pull request, and add tests for any behaviour you change.

Architecture
------------

The package is in ``src/ledger``. Each module has one job:

- ``models.py`` defines the core data types and the validation helpers. ``Transaction`` and ``Budget`` are frozen dataclasses. Each one validates and normalizes its fields in ``__post_init__``. Amounts go through ``parse_amount``, which rounds them to two decimal places and requires them to be positive. Categories go through ``normalize_category``, which lowercases them and collapses whitespace. ``Kind`` (``EXPENSE`` or ``INCOME``) gives a transaction its sign through ``signed_amount``. Both dataclasses round-trip through ``to_dict`` and ``from_dict``. Invalid input raises ``ValidationError``, a subclass of ``LedgerError``. The module also provides ``parse_date`` (expects ``YYYY-MM-DD``) and ``parse_month`` (expects ``YYYY-MM``).
- ``book.py`` holds the ledger operations. ``report.py`` uses its ``Ledger`` (``total``, ``totals_by_category``), ``BudgetStatus`` and ``month_bounds``.
- ``storage.py`` handles persistence.
- ``csvio.py`` handles CSV import and export.
- ``report.py`` turns ledger data into plain-text output. ``format_transactions``, ``format_monthly_summary`` and ``format_budget_report`` each return a string and print nothing.
- ``cli.py`` is the argparse entry point.

A command flows through the modules in this order:

#. ``cli.py`` parses the arguments.
#. User input becomes model objects, which are validated as they are created.
#. The ledger operations in ``book.py`` run.
#. A function in ``report.py`` builds the text, and the CLI prints it.

Core models
-----------

.. docnevis:begin id=contributing-data-model

- ``Budget``
- ``Transaction``

.. docnevis:end

Report functions
----------------

.. docnevis:begin id=contributing-report-type

- ``format_budget_report``
- ``format_monthly_summary``
- ``format_transactions``

.. docnevis:end

Adding a command or report
--------------------------

#. **Register the parser.** Add a subcommand and its arguments in ``cli.py``.
#. **Write a handler.** Turn the raw arguments into domain values with the helpers in ``models.py``, such as ``parse_amount``, ``parse_date``, ``parse_month`` or ``Kind.parse``. These helpers raise ``ValidationError`` for bad input, so you don't need to write your own checks. Then call the ledger operations you need.
#. **Add a formatter in report.py.** Follow the pattern of the existing formatters:

   - Return a string.
   - Build tables with ``_render_table``, using right-aligned columns for numbers.
   - Format amounts with ``format_money`` and show proportions with ``progress_bar``.
   - Underline the title with ``=``.
   - Return a short message when there is nothing to show, such as ``No transactions.``.

#. **Add tests.** Cover both the new formatter's output and the command's behaviour, including the empty case and invalid input.

Tests and CI
------------

Tests in ``test/`` are organised by module: each module in ``src/ledger`` has matching tests. Put new tests next to the existing ones for the module you changed.

The repository also has a GitHub Actions workflow that builds the documentation, configured by ``.docnevis.yml``. If your change adds or renames a command, report or model, check that the docs still build.
