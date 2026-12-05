# IACK™ Framework

**IACK** stands for **Integrity, Authenticity, Confidentiality, Key Management**: the four security properties it assesses.

*Motto: Integrate · Analyze · Collaborate · Protect.*

IACK is an open-source framework for evidence-based security assessment. Each metric has a score, a weight, a pass threshold and the evidence behind it. IACK validates that input, scores it with an explicit formula, and produces repeatable, interpretable and auditable results.

> **Limit:** results are only as accurate as the assessed values and the evidence behind them. IACK makes them transparent and checkable; it does not make them true.

See [docs/DEFINITION.md](docs/DEFINITION.md) for the full definition, what IACK does not do, and which ideas are still research.

## Install

```powershell
python -m pip install -e .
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
```

`iack-pqc` reads a cryptographic inventory and prints three Key Management metrics: inventory coverage, harvest-now-decrypt-later exposure and post-quantum migration progress. Add them to your assessment and rebalance the weights so they sum to 1. The inventory must state its assumption for the years until a cryptographically relevant quantum computer, with a source. See [docs/DEFINITION.md](docs/DEFINITION.md#post-quantum-readiness-key-management).

## Citation

If you use IACK in your work, please cite it. GitHub shows a **Cite this repository** button generated from [CITATION.cff](CITATION.cff).

## License and copyright

Copyright 2026 Félix Antonio Cepeda.

Licensed under the [Apache License, Version 2.0](LICENSE). If you redistribute IACK or a derivative work, you must keep the copyright notice and the attribution in [NOTICE](NOTICE).

IACK™ is a trademark of Félix Antonio Cepeda. The license does not grant permission to use the IACK name, except to describe the origin of the work.
