======================
Command-line reference
======================

Every ledger subcommand, with its options, its arguments and the report it prints.

Usage
-----

The program is called ``ledger``. You give it any global options first, then a subcommand (``COMMAND``) with that subcommand's own options and arguments.

Global options:

- ``--version`` prints the program name and its ``__version__``, then exits.
- ``-f`` / ``--file`` sets the ledger file to use. If you leave it out, ``main`` uses ``default_path()``.

You must give a subcommand. The choices are ``add``, ``remove``, ``list``, ``import``, ``export``, ``balance``, ``top``, ``count``, ``months``, ``categories``, ``summary`` and ``budget``. The ``budget`` command needs its own action (``ACTION``), which is ``set``, ``remove`` or ``show``.

``build_parser`` builds the argument parser. Each subparser uses ``set_defaults(handler=...)`` to attach its handler function, for example ``command_add`` or ``command_budget_show``. ``main`` then runs these steps:

#. It parses the arguments.
#. It loads the ledger with ``load_ledger``.
#. It calls ``args.handler(ledger, args)``.
#. If the handler returns ``True``, it writes the ledger back with ``save_ledger``.

Commands that change data return ``True`` when they succeed: ``add``, ``remove``, ``budget set`` and ``budget remove``. ``import`` returns ``True`` only if it added at least one transaction. Read-only commands return ``False``: ``list``, ``export``, ``balance``, ``top``, ``count``, ``months``, ``categories``, ``summary`` and ``budget show``.

If a ``LedgerError`` is raised, the program prints ``ledger: error: ...`` to standard error and returns ``EXIT_ERROR`` (1). Otherwise it returns ``EXIT_OK`` (0). Dates and months go through ``_date_argument`` and ``_month_argument``. If one can't be parsed, argparse reports it as a usage error.

Subcommands
-----------

.. docnevis:begin id=cli-cli-command

.. list-table::
   :header-rows: 1

   * - Command
     - Description
     - Handler
   * - ``add``
     - Adds a transaction with an amount and category, optionally with a description, date, or as income.
     - command_add
   * - ``balance``
     - Prints the balance of transactions, optionally limited to a date range.
     - command_balance
   * - ``budget``
     - Groups the budget actions set, remove, and show under one command.
     - none
   * - ``categories``
     - Prints totals by category for expenses, or for income with the income flag.
     - command_categories
   * - ``count``
     - Prints the number of transactions in the ledger.
     - command_count
   * - ``export``
     - Exports transactions within an optional date range to a CSV file.
     - command_export
   * - ``import``
     - Imports transactions from a CSV file, optionally skipping invalid rows.
     - command_import
   * - ``list``
     - Lists transactions, optionally filtered by date range, category, kind, or limited count.
     - command_list
   * - ``months``
     - Prints the number of transactions recorded for each month.
     - command_months
   * - ``remove``
     - Removes the transaction with the given transaction ID.
     - command_remove
   * - ``set``
     - Sets the monthly spending limit for a category.
     - command_budget_set
   * - ``show``
     - Shows the budget status for the given month, defaulting to the current month.
     - command_budget_show
   * - ``summary``
     - Prints a monthly summary for the given month, defaulting to the current month.
     - command_summary
   * - ``top``
     - Lists the largest expenses, biggest first, limited to a count of three by default.
     - command_top

.. docnevis:end

Options and arguments
---------------------

.. docnevis:begin id=cli-cli-flag

.. list-table::
   :header-rows: 1

   * - Option
     - Command
     - Type
     - Default
     - Required
     - Description
   * - ``--category``
     - list
     - none
     - none
     - no
     - Only includes transactions in this category.
   * - ``--count``
     - top
     - int
     - 3
     - no
     - Number of top expenses to show.
   * - ``--date``
     - add
     - _date_argument
     - None
     - no
     - The date of the transaction; defaults to today when not given.
   * - ``--description``
     - add
     - str
     - \""
     - no
     - A free-text description of the transaction.
   * - ``--file``
     - (global)
     - Path
     - None
     - no
     - Sets the ledger file to use instead of the default path.
   * - ``--from``
     - list
     - _date_argument
     - None
     - no
     - Only lists transactions on or after this date.
   * - ``--income``
     - add
     - flag
     - False
     - no
     - With ``add``: records the transaction as income instead of an expense. With ``categories`` (``-i``): totals income instead of expenses.
   * - ``--kind``
     - list
     - choice
     - None
     - no
     - Only lists transactions of the given kind.
   * - ``--max``
     - list
     - int
     - None
     - no
     - Shows only the last N matching transactions.
   * - ``--month``
     - summary
     - _month_argument
     - none
     - no
     - The month to summarize, given as a year and month; defaults to the current month.
   * - ``--search``
     - list
     - str
     - None
     - no
     - Only transactions whose description contains this text.
   * - ``--skip-invalid``
     - import
     - flag
     - False
     - no
     - Imports valid rows even when some rows are invalid.
   * - ``--to``
     - list
     - _date_argument
     - None
     - no
     - Only lists transactions on or before this date.
   * - ``--version``
     - (global)
     - n/a
     - n/a
     - no
     - Prints the program version and exits.
   * - ``amount``
     - add
     - str
     - n/a
     - yes
     - The amount of the transaction.
   * - ``category``
     - add
     - str
     - n/a
     - yes
     - The category of the transaction (``add``) or of the budget (``budget set``, ``budget remove``).
   * - ``csv_path``
     - import
     - Path
     - n/a
     - yes
     - The CSV file to import transactions from.
   * - ``limit``
     - set
     - none
     - none
     - yes
     - Monthly spending limit for the category.
   * - ``transaction_id``
     - remove
     - str
     - n/a
     - yes
     - The identifier of the transaction to remove.

.. docnevis:end

Examples
--------

**Adding expenses and income.** The ``add`` command takes ``amount`` and ``category`` as positional arguments. By default the new transaction is an expense. Pass ``--income`` to record it as income. You can also add a description with ``-d`` / ``--description`` and a date with ``--date``; without ``--date``, today's date is used. When it succeeds, ``add`` prints a line like ``Added <kind> <id>: <amount> in <category>``.

**Filtering lists.** The ``list`` command prints transactions as a table built by ``format_transactions``. If nothing matches, it prints ``No transactions.`` You can narrow the results with these options:

- ``--from`` and ``--to`` set the start and end dates.
- ``-c`` / ``--category`` limits the list to one category.
- ``-k`` / ``--kind`` limits the list to one transaction kind. It only accepts the values of ``Kind``.
- ``-n`` / ``--max`` keeps only the last N matching transactions. A limit of 0 or less gives an empty list.

``list`` has no ``--month`` option. For a monthly view, use ``summary`` with ``-m`` / ``--month``. It prints income, expenses, net and a breakdown of expenses by category. If you don't give a month, it uses the current month.

**Budgets.** ``budget set`` takes a ``category`` and a ``limit`` and prints ``Budget for <category> set to <limit> per month``. ``budget show`` prints the report from ``format_budget_report`` for the month given with ``-m`` / ``--month``, or for the current month. The report shows limit, spent and remaining amounts, a usage bar, and an ``OVER`` marker on each exceeded budget. Its footer counts exceeded budgets, or says ``All budgets on track.`` ``budget remove`` deletes the budget for a category.

**Importing CSV.** ``import`` takes a ``csv_path``. Each invalid row is reported on standard error. By default, any invalid row stops the import and nothing is added. Pass ``--skip-invalid`` to import the valid rows anyway. The command then prints ``Imported <n> transaction(s) from <path>``.

**Exporting.** ``export`` takes a ``csv_path`` and writes transactions to it. You can limit the export with ``--from`` and ``--to``. It prints ``Exported <n> transaction(s) to <path>``. If the file can't be read or written, the command fails with a ``LedgerError`` message.

Reports
-------

.. docnevis:begin id=cli-report-type

.. list-table::
   :header-rows: 1

   * - Report
     - Description
     - Output format
   * - ``format_budget_report``
     - Shows each budget's limit, amount spent, remaining amount, and usage for a given month, and reports how many are exceeded.
     - A titled text block with a budget table (category, limit, spent, left, progress bar, OVER flag), followed by a footer line stating how many budgets were exceeded or that all are on track; returns the title with "No budgets set." when there are none.
   * - ``format_monthly_summary``
     - Summarizes income, expenses, and net for a given month, with a breakdown of expenses by category.
     - A titled text block listing income, expenses, and net, followed by a category table with spent amount, percentage share, and a progress bar, or "No expenses recorded." when there are none.
   * - ``format_transactions``
     - Formats a list of transactions as a table showing ID, date, category, signed amount, and description.
     - A text table with a header row, a dashed separator, and one row per transaction; returns "No transactions." when empty.

.. docnevis:end
