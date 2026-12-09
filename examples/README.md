# IACK examples

- [Assessment input](assessment-input.json) and [expected output](expected-output.json)
- [Generic post-quantum inventory](pqc-inventory.json)
- [Fictional healthcare post-quantum inventory](pqc-inventory-healthcare.json)

## Fictional healthcare inventory

From the repository root with IACK installed:

```sh
iack-pqc examples/pqc-inventory-healthcare.json --weight 0.1 --format table
```

This example is not based on a real organisation. The lifetimes, migration estimates and 12-year quantum timeline are invented inputs, not forecasts, retention policy or compliance advice. The evidence references are placeholder identifiers, not scan results.

- The portal carries fictional clinical results and patient messages. Its assumed 20-year confidentiality lifetime plus 2 years to migrate exceeds the illustrative 12-year timeline; its traffic therefore counts toward exposure.
- For the backup archive, the 20-year shelf life and 4-year migration model long-lived copies and time to change how their keys are wrapped. PACS transfers represent another long-lived data flow: 10 years of confidentiality plus 3 years to coordinate changes across systems is above the timeline.
- The EHR example records symmetric database encryption: it contributes to inventoried-system coverage, not the public-key metric denominators. A hybrid VPN and one post-quantum update-signing scheme illustrate already-migrated assets; the second, legacy update-signing asset shares the same system but counts separately in migration progress. Signing does not count toward the confidentiality exposure metric.

The example inventories six of eight systems, flags three of four public-key confidentiality assets, and counts two of six public-key assets as migrated. See the [post-quantum readiness quickstart](../docs/guides/pqc-readiness-quickstart.md) for how to replace these inputs with evidence-based assumptions.
