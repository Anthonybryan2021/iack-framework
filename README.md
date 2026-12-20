# IACK™ Framework

**IACK** stands for **Integrity, Authenticity, Confidentiality, Key Management**: the four security properties it assesses.

*Motto: Integrate · Analyze · Collaborate · Protect.*

IACK is an open-source framework for evidence-based security assessment. Each metric has a score, a weight, a pass threshold and the evidence behind it. IACK validates that input, scores it with an explicit formula, and produces repeatable, interpretable and auditable results.

> **Limit:** results are only as accurate as the assessed values and the evidence behind them. IACK makes them transparent and checkable; it does not make them true.

See [docs/DEFINITION.md](docs/DEFINITION.md) for the full definition, what IACK does not do, and which ideas are still research. For how it is built (modules and data flow), see [docs/architecture.md](docs/architecture.md).

## Quickstart

```bash
pip install iack-framework
curl -O https://raw.githubusercontent.com/Anthonybryan2021/iack-framework/main/examples/assessment-input.json
iack-validate assessment-input.json   # Validation passed.
iack-score assessment-input.json      # overall_weighted_score 0.8: 3 metrics passed, 1 failed
```

Each metric in the result shows its score, whether it passed its threshold, and its confidence: high with 3 or more pieces of evidence, medium with 2, low with 1.

**Post-quantum readiness:** follow the [first-pass guide](docs/guides/pqc-readiness-quickstart.md) and the [inventory template](templates/pqc-inventory-template.json).

## Install

From PyPI:

```bash
pip install iack-framework
```

From source, for development:

```bash
git clone https://github.com/Anthonybryan2021/iack-framework.git
cd iack-framework
pip install -e ".[dev]"
```

## Import

```python
from iack.metrics import model
from iack.validators import assessment_validator
from iack.mappings import csf_mapping
from iack.outputs import report_writer
```

## Example inputs

- `examples/assessment-input.json`
- `examples/expected-output.json`

## Run tests

```powershell
pytest
```

## Package layout

The package is distributed from `src/iack/` only. Legacy root-level modules are not part of the wheel.

## Command line

```powershell
iack-validate examples/assessment-input.json   # check the input
iack-score    examples/assessment-input.json   # weighted score and per-metric results
iack-report   examples/assessment-input.json   # JSON, CSV and Markdown reports in data/output/
iack-map-csf  examples/assessment-input.json   # add NIST CSF function mapping
iack-pqc      examples/pqc-inventory.json --weight 0.1   # post-quantum readiness metrics (Key Management)
iack-pqc      examples/pqc-inventory.json --weight 0.1 --format table   # the same, readable in a terminal
```

`iack-pqc` reads a cryptographic inventory and prints three Key Management metrics: inventory coverage, harvest-now-decrypt-later exposure and post-quantum migration progress. Add them to your assessment and rebalance the weights so they sum to 1. The inventory must state its assumption for the years until a cryptographically relevant quantum computer, with a source.

By default the output is JSON, for tools. `--format table` prints one line per metric, with its score and what the score counts, followed by the CRQC assumption and its source. It fits an 80-column terminal. See [docs/DEFINITION.md](docs/DEFINITION.md#post-quantum-readiness-key-management).

## Contributing

Contributions are welcome, including use reports, documentation, tests and post-quantum algorithm classifications. Read [CONTRIBUTING.md](CONTRIBUTING.md), pick a [good first issue](https://github.com/Anthonybryan2021/iack-framework/labels/good%20first%20issue), or ask in [Discussions](https://github.com/Anthonybryan2021/iack-framework/discussions).

## Citation

If you use IACK in your work, please cite it. GitHub shows a **Cite this repository** button generated from [CITATION.cff](CITATION.cff).

## License and copyright

Copyright 2026 Félix Antonio Cepeda.

Licensed under the [Apache License, Version 2.0](LICENSE). If you redistribute IACK or a derivative work, you must keep the copyright notice and the attribution in [NOTICE](NOTICE).

IACK™ is a trademark of Félix Antonio Cepeda. The license does not grant permission to use the IACK name, except to describe the origin of the work.
