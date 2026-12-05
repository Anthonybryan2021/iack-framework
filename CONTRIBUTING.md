# Contributing to IACK

Thank you for your interest in IACK (**Integrity, Authenticity, Confidentiality, Key Management**), an open-source framework for evidence-based security assessment. Read [docs/DEFINITION.md](docs/DEFINITION.md) first: it explains what IACK is, what it does, and what it does not do.

## The one rule: integrity

IACK exists to make security results transparent and checkable. Every contribution must keep it that way:

- **Nothing may look like a measurement unless it is measured.** If a value is not computed from the input, export `null`, mark it as not measured, and say so.
- **No claims beyond the code.** Documentation, the website and graphics describe only what the released code does. Ideas still under study go under "Research directions".
- **State the limits.** If a feature depends on an assumption, such as a quantum computing timeline, the user must supply it and its source.
- **Reject rather than guess.** Unknown input, such as an unrecognised algorithm, is an error, not a silent default.

A pull request that improves a number by weakening one of these rules will not be merged.

## Ways to help

You do not need to write code to make a difference.

- **Use IACK and tell us what happened.** Run it on a real or test system and report what was confusing, wrong or missing.
- **Join the validation study.** Independent assessors score the same reference system so we can measure how consistent IACK results are. Watch [Discussions](https://github.com/Anthonybryan2021/iack-framework/discussions) for the call for participants.
- **Improve the documentation**, including translations.
- **Extend post-quantum classification**, for example new algorithm names from TLS, SSH, VPN or KMS products, with sources.
- **Add tests**, especially edge cases.
- **Pick a [good first issue](https://github.com/Anthonybryan2021/iack-framework/labels/good%20first%20issue).**

Questions and ideas belong in [Discussions](https://github.com/Anthonybryan2021/iack-framework/discussions). Issues are for bugs and agreed work.

## Development setup

Requires Python 3.11 or later.

```bash
git clone https://github.com/Anthonybryan2021/iack-framework.git
cd iack-framework
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest                           # run the tests
ruff check .                     # run the linter
python scripts/verify-artifacts.py   # check the published artifacts
```

## Workflow

1. **For anything larger than a small fix, open an issue or a discussion first,** so the direction can be agreed before you invest time.
2. **Create a branch** from `main`, named for the change: `fix/...`, `feat/...`, `docs/...` or `test/...`.
3. **Keep each pull request focused** on one purpose.
4. **Add or update tests** for any change in behaviour.
5. **Update the documentation** (README, `docs/DEFINITION.md`, `CHANGELOG.md` under *Unreleased*) when behaviour, assumptions or limits change.
6. **Open the pull request** using the template. Explain what changed, why, and how you checked it.
7. **CI must pass.** It runs tests, lint, the package build and artifact verification.

Commit messages follow a simple convention: `type(scope): summary`, for example `fix(pqc): classify OpenSSH algorithm names`.

## Licensing of contributions

IACK is licensed under the [Apache License 2.0](LICENSE). Unless you state otherwise, any contribution you submit is licensed under the same terms (Section 5 of the license). Only submit work you have the right to contribute.

## Security issues

Do **not** open public issues for vulnerabilities. Follow [SECURITY.md](SECURITY.md).

## Conduct

Be respectful and constructive, and keep discussions grounded in evidence. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Review

The maintainer reviews every contribution for alignment with the definition, technical quality and integrity. If you have had no response after a week, a polite reminder on the pull request is welcome.
