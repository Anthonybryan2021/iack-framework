# Copyright 2026 Félix Antonio Cepeda
# SPDX-License-Identifier: Apache-2.0

"""Post-quantum readiness metrics for the Key Management pillar.

Turns a cryptographic inventory into three IACK metrics:

- KM-PQC-01  Cryptographic inventory coverage
- KM-PQC-02  Harvest-now-decrypt-later (HNDL) exposure
- KM-PQC-03  Post-quantum migration progress

Algorithm classification follows NIST FIPS 203/204/205 (ML-KEM, ML-DSA, SLH-DSA),
SP 800-208 (LMS, XMSS) and NIST IR 8547, which deprecates quantum-vulnerable public-key
algorithms (RSA, DH, ECDH, DSA, ECDSA, EdDSA) after 2030 and disallows them after 2035.
Symmetric algorithms and hashes (AES, ChaCha20, SHA-2, SHA-3, HMAC) are not treated as
quantum-vulnerable, in line with IR 8547.

HNDL exposure uses Mosca's inequality: data protected today by a quantum-vulnerable
algorithm is exposed if  shelf_life + migration_time > years_to_crqc.  The number of years
until a cryptographically relevant quantum computer (CRQC) is an assumption that the
assessor must state, with its source. IACK does not predict it.

Limits: the metrics are only as accurate as the inventory. IACK does not discover
cryptography, test implementations, or verify the evidence cited for each asset.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import textwrap
from pathlib import Path

TABLE_WIDTH = 80  # fits an 80-column terminal

# SNTRUP (Streamlined NTRU Prime) is not a NIST standard, but OpenSSH uses it in the
# hybrid key exchange sntrup761x25519-sha512, so it is recognised as post-quantum.
# FrodoKEM and Classic McEliece are not NIST standards either; both are standardized
# by ISO/IEC 18033-2:2006/Amd 2:2026. "FRODO" (not "FRODOKEM") is used because OpenSSL's
# oqs-provider names the scheme without "KEM", e.g. frodo640aes, x25519_frodo640aes.
PQC_TOKENS = (
    "MLKEM", "MLDSA", "SLHDSA", "FNDSA", "HQC", "LMS", "HSS", "XMSS", "SNTRUP",
    "FRODO", "MCELIECE",
)
VULNERABLE_TOKENS = (
    "RSA", "ECDSA", "ECDH", "EDDSA", "ED25519", "ED448", "X25519", "X448", "ECC",
    "CURVE25519", "CURVE448", "NISTP", "P256", "P384", "P521", "SECP", "BRAINPOOL",
    "DIFFIEHELLMAN", "FFDH", "DHE", "DH", "DSA", "DSS",
)
SYMMETRIC_TOKENS = (
    "AES", "CHACHA20", "SHA2", "SHA224", "SHA256", "SHA384", "SHA512", "SHA3",
    "HMAC", "SHAKE", "KMAC",
)

CONFIDENTIALITY_USES = ("key_establishment", "encryption")
VALID_USES = (*CONFIDENTIALITY_USES, "signature")

CATEGORY_VULNERABLE = "quantum_vulnerable"
CATEGORY_HYBRID = "hybrid"
CATEGORY_PQC = "post_quantum"
CATEGORY_SYMMETRIC = "symmetric"


def classify_algorithm(name: str) -> str | None:
    """Classify an algorithm name. Returns None when the name is not recognised."""
    key = re.sub(r"[^A-Z0-9]", "", str(name).upper())
    if not key:
        return None
    has_pqc = any(token in key for token in PQC_TOKENS)
    stripped = key
    for token in PQC_TOKENS:
        stripped = stripped.replace(token, "")
    has_vulnerable = any(token in stripped for token in VULNERABLE_TOKENS)
    if has_pqc:
        return CATEGORY_HYBRID if has_vulnerable else CATEGORY_PQC
    if has_vulnerable:
        return CATEGORY_VULNERABLE
    if any(token in key for token in SYMMETRIC_TOKENS):
        return CATEGORY_SYMMETRIC
    return None


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_inventory(inventory: dict) -> list[str]:
    errors: list[str] = []
    for field in ("inventory_id", "assessment_date", "systems_total", "assumptions", "assets"):
        if field not in inventory:
            errors.append(f"Missing top-level field: {field}")

    total = inventory.get("systems_total")
    if not isinstance(total, int) or isinstance(total, bool) or total < 1:
        errors.append("systems_total must be a positive integer")

    assumptions = inventory.get("assumptions") or {}
    years = assumptions.get("years_to_crqc")
    if not _is_number(years) or years <= 0:
        errors.append("assumptions.years_to_crqc must be a positive number")
    if not str(assumptions.get("source", "")).strip():
        errors.append("assumptions.source must state where the years_to_crqc assumption comes from")

    assets = inventory.get("assets")
    if not isinstance(assets, list) or not assets:
        errors.append("assets must be a non-empty list")
        return errors

    seen_ids: set[str] = set()
    for index, asset in enumerate(assets, start=1):
        label = asset.get("asset_id", f"Asset #{index}")
        for field in ("asset_id", "system", "algorithm", "use", "evidence"):
            if field not in asset:
                errors.append(f"{label} missing field: {field}")
        if asset.get("asset_id") in seen_ids:
            errors.append(f"{label} is duplicated")
        seen_ids.add(asset.get("asset_id"))

        if "algorithm" in asset and classify_algorithm(asset["algorithm"]) is None:
            errors.append(f"{label} algorithm not recognised: {asset['algorithm']!r}")
        if "use" in asset and asset["use"] not in VALID_USES:
            errors.append(f"{label} use must be one of {', '.join(VALID_USES)}")
        if asset.get("use") in CONFIDENTIALITY_USES:
            for field in ("data_shelf_life_years", "migration_time_years"):
                value = asset.get(field)
                if not _is_number(value) or value < 0:
                    errors.append(f"{label} {field} must be a number >= 0")
        evidence = asset.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{label} must include at least one evidence item")

    if isinstance(total, int) and not isinstance(total, bool) and total >= 1:
        systems = {a.get("system") for a in assets}
        if len(systems) > total:
            errors.append(f"assets cover {len(systems)} systems but systems_total is {total}")

    if not any(
        a.get("use") in CONFIDENTIALITY_USES
        and classify_algorithm(a.get("algorithm", "")) not in (None, CATEGORY_SYMMETRIC)
        for a in assets
    ):
        errors.append(
            "no public-key key_establishment or encryption assets: HNDL exposure cannot be assessed"
        )
    return errors


def _evidence(assets: list[dict]) -> list[str]:
    seen: list[str] = []
    for asset in assets:
        for item in asset["evidence"]:
            if item not in seen:
                seen.append(item)
    return seen


def compute_pqc_metrics(inventory: dict, weight: float, threshold: float = 0.7) -> list[dict]:
    """Return the three post-quantum readiness metrics in IACK assessment format.

    Raises ValueError if the inventory is invalid.
    """
    errors = validate_inventory(inventory)
    if errors:
        raise ValueError("; ".join(errors))

    assets = inventory["assets"]
    years_to_crqc = inventory["assumptions"]["years_to_crqc"]
    category = {a["asset_id"]: classify_algorithm(a["algorithm"]) for a in assets}

    public_key = [a for a in assets if category[a["asset_id"]] != CATEGORY_SYMMETRIC]
    confidentiality = [a for a in public_key if a["use"] in CONFIDENTIALITY_USES]
    exposed = [
        a for a in confidentiality
        if category[a["asset_id"]] == CATEGORY_VULNERABLE
        and a["data_shelf_life_years"] + a["migration_time_years"] > years_to_crqc
    ]
    migrated = [a for a in public_key if category[a["asset_id"]] in (CATEGORY_PQC, CATEGORY_HYBRID)]
    systems = sorted({a["system"] for a in assets})

    def metric(metric_id, name, score, evidence, details):
        return {
            "metric_id": metric_id,
            "metric_name": name,
            "domain": "key_management",
            "weight": weight,
            "threshold": threshold,
            "confidence_rule": "evidence_count",
            "score": round(score, 4),
            "evidence": evidence,
            "details": details,
        }

    metrics = [
        metric(
            "KM-PQC-01", "Cryptographic inventory coverage",
            len(systems) / inventory["systems_total"], _evidence(assets),
            {"systems_inventoried": len(systems), "systems_total": inventory["systems_total"]},
        ),
        metric(
            "KM-PQC-02", "Harvest-now-decrypt-later exposure",
            1 - len(exposed) / len(confidentiality), _evidence(confidentiality),
            {
                "rule": (
                    "exposed if quantum-vulnerable and "
                    "data_shelf_life_years + migration_time_years > years_to_crqc"
                ),
                "years_to_crqc": years_to_crqc,
                "years_to_crqc_source": inventory["assumptions"]["source"],
                "confidentiality_assets": len(confidentiality),
                "exposed_assets": [a["asset_id"] for a in exposed],
            },
        ),
        metric(
            "KM-PQC-03", "Post-quantum migration progress",
            len(migrated) / len(public_key), _evidence(public_key),
            {
                "public_key_assets": len(public_key),
                "post_quantum_or_hybrid": [a["asset_id"] for a in migrated],
                "quantum_vulnerable": [
                    a["asset_id"]
                    for a in public_key
                    if category[a["asset_id"]] == CATEGORY_VULNERABLE
                ],
            },
        ),
    ]
    return metrics


def _detail(metric: dict) -> str:
    """One short sentence saying what the score counts, from the metric's details."""
    details = metric["details"]
    if metric["metric_id"] == "KM-PQC-01":
        return f"{details['systems_inventoried']} of {details['systems_total']} systems inventoried"
    if metric["metric_id"] == "KM-PQC-02":
        exposed = details["exposed_assets"]
        text = f"{len(exposed)} of {details['confidentiality_assets']} exposed"
        return f"{text}: {', '.join(exposed)}" if exposed else text
    return f"{len(details['post_quantum_or_hybrid'])} of {details['public_key_assets']} migrated"


def format_table(metrics: list[dict]) -> str:
    """Render the metrics as a plain-text table that fits TABLE_WIDTH columns.

    The CRQC assumption and its source are always included, so a reader sees the
    assumption behind the exposure score.
    """
    id_width, score_width = len("KM-PQC-01"), 5
    name_width = max(len(m["metric_name"]) for m in metrics)
    detail_column = id_width + 2 + score_width + 2 + name_width + 2
    detail_width = TABLE_WIDTH - detail_column

    lines = [
        "IACK post-quantum readiness (Key Management)",
        "",
        f"{'ID':<{id_width}}  {'Score':<{score_width}}  {'Metric':<{name_width}}  Detail",
    ]
    for metric in metrics:
        prefix = (
            f"{metric['metric_id']:<{id_width}}  "
            f"{metric['score']:<{score_width}.2f}  "
            f"{metric['metric_name']:<{name_width}}  "
        )
        wrapped = textwrap.wrap(_detail(metric), width=detail_width) or [""]
        lines.append(prefix + wrapped[0])
        lines.extend(" " * detail_column + part for part in wrapped[1:])

    assumption = next(m for m in metrics if m["metric_id"] == "KM-PQC-02")["details"]
    lines.append("")
    lines.extend(textwrap.wrap(
        f"Assumption: {assumption['years_to_crqc']} years until a cryptographically "
        "relevant quantum computer (CRQC).",
        width=TABLE_WIDTH,
    ))
    lines.extend(textwrap.wrap(
        f"Source: {assumption['years_to_crqc_source']}",
        width=TABLE_WIDTH,
        subsequent_indent="  ",
    ))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compute IACK post-quantum readiness metrics from a cryptographic inventory."
    )
    parser.add_argument("inventory", help="path to the cryptographic inventory JSON")
    parser.add_argument(
        "--weight",
        type=float,
        required=True,
        help="weight for each metric; rebalance the assessment's weights so they sum to 1",
    )
    parser.add_argument(
        "--threshold", type=float, default=0.7, help="pass threshold for each metric (default 0.7)"
    )
    parser.add_argument(
        "--format",
        choices=("json", "table"),
        default="json",
        help="output format: json (default, for tools) or table (for reading in a terminal)",
    )
    parser.add_argument("--output", help="write the metrics to this file instead of printing")
    args = parser.parse_args(argv)

    path = Path(args.inventory)
    if not path.exists():
        print(f"Input file not found: {path}")
        return 1
    if not (0 <= args.weight <= 1 and 0 <= args.threshold <= 1):
        print("--weight and --threshold must be between 0 and 1")
        return 1

    inventory = json.loads(path.read_text(encoding="utf-8-sig"))
    try:
        metrics = compute_pqc_metrics(inventory, args.weight, args.threshold)
    except ValueError as exc:
        print("Inventory validation failed:")
        for error in str(exc).split("; "):
            print(f"- {error}")
        return 1

    if args.format == "table":
        text = format_table(metrics)
    else:
        text = json.dumps(metrics, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote: {args.output}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
