# Developer documentation (English)

**Project:** *Analysis of factors associated with heart disease* – a Python application for the
course *Analiza zestawów danych* (WSPA Lublin, Computer Science – AI).
**Author:** Danylo Chubatiuk, student no. 24132. **Version:** 1.0.0.
**Educational use only – the model is not a diagnostic tool.**

This is the programmer's documentation. It explains what every module does and, in the module pages,
what each line or block of code does. A Polish version is in [`../pl/`](../pl/README.md).
(The Word document in `docs/` is the *project report*; this folder is the *code documentation*.)

## Reading order
| # | Page | Read it to learn |
|---|---|---|
| 1 | [Overview](01-overview.md) | what the project does and why |
| 2 | [Installation and usage](02-installation-and-usage.md) | how to install and run it |
| 3 | [Architecture](03-architecture.md) | folders, modules, data flow, design decisions |
| 4 | [Data](04-data.md) | input files, columns, derived variables, output files |
| 5 | Module reference (below) | what every line of code does |
| 6 | [Results](05-results.md) | key numbers produced by the code |
| 7 | [Troubleshooting and FAQ](06-troubleshooting-faq.md) | common problems, how to extend the code |
| 8 | [Glossary](07-glossary.md) | Polish names ↔ English meaning, terms |

## Module reference (line-by-line)
| Module | Stage / task | Page |
|---|---|---|
| `main.py`, `__init__.py` | command-line entry point | [main](modules/main.md) |
| `config.py` | paths, constants, palette | [config](modules/config.md) |
| `utils.py` | rounding, JSON, logging, chart saving | [utils](modules/utils.md) |
| `cleaning.py` | generic cleaning functions (Task 2) | [cleaning](modules/cleaning.md) |
| `sales.py` | shop-sales cleaning (Task 2) | [sales](modules/sales.md) |
| `heart_data.py` | loading/preparing heart data (Stages 1–2) | [heart_data](modules/heart_data.md) |
| `profil.py` | dataset characterisation (Task 1) | [profil](modules/profil.md) |
| `eda.py` | Pandas + NumPy + tests (Task 3, Stage 3) | [eda](modules/eda.md) |
| `visualization.py` | 7 charts (Stage 4) | [visualization](modules/visualization.md) |
| `database.py` | SQLite + 13 queries (Stage 5) | [database](modules/database.md) |
| `sklep.py` | `sklep_internetowy` database, ERD, 13 SQL queries (Task 5) | [sklep](modules/sklep.md) |
| `lab6.py` | regression, Iris classification, CV, GridSearchCV, prediction (Laboratory 6) | [lab6](modules/lab6.md) |
| `modeling.py` | Scikit-learn classification (Stage 6) | [modeling](modules/modeling.md) |
| `bigdata.py` | memory and scaling (Stage 7) | [bigdata](modules/bigdata.md) |
| `pipeline.py` | orchestration of stages | [pipeline](modules/pipeline.md) |
| `zadania/*.py` | stand-alone scripts for tasks 1–5 and Lab 6 | [zadania](modules/zadania.md) |
| `tests/*.py` | 36 automated tests | [tests](modules/tests.md) |

## How to read a module page
Each page starts with the module's purpose, then a table *Lines | Code | What it does*. Line numbers
refer to the file as delivered in version 1.0.0; if you edit a file the numbers shift, but the order of
blocks stays the same. Names in the code are Polish (`wiek` = age, `choroba` = disease, `plec` = sex);
see the [glossary](07-glossary.md).
