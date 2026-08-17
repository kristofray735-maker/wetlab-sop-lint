# wetlab-sop-lint

`wetlab-sop-lint` is a small, offline command-line tool that flags missing
execution-critical details in wet-lab standard operating procedures (SOPs).
It supports English and Chinese Markdown or plain-text protocols.

The tool looks for signals such as:

- materials, reagents, equipment, volumes, concentrations, times, and temperatures;
- numbered steps, controls, replicate counts, safety, waste, and storage notes;
- references and document-control metadata;
- conditional plate-map and light-protection reminders.

It never uploads protocol text. It is a completeness aid, **not** a scientific,
biosafety, clinical, or regulatory validator. A qualified researcher must still
verify every method, calculation, hazard, and source.

## Why this project exists

Small omissions can make a protocol difficult to reproduce: an unspecified
incubation time, a missing final concentration, an absent plate layout, or an
unstated light-protection condition. This project provides a transparent first
pass that laboratories can customize instead of relying on a closed black-box
review.

## Quick start

Python 3.9 or newer is required. The core package has no runtime dependencies.

```bash
python -m pip install -e .
wetlab-sop-lint examples/incomplete_protocol.md
wetlab-sop-lint examples/complete_protocol.md --json
```

Exit codes:

- `0`: no error-level findings;
- `1`: one or more execution-critical fields are missing;
- `2`: the input could not be read.

## Python API

```python
from wetlab_sop_lint import lint_protocol

report = lint_protocol("1. Add 20 µL sample and incubate 10 min at 25 °C.")
print(report.score)
for finding in report.findings:
    print(finding.rule_id, finding.message)
```

## What the score means

The score is a prioritization aid, not a quality grade. Error-level omissions
receive a larger penalty than warnings; document-control reminders receive a
small penalty. A score of 100 means only that the current rules found no missing
signals. It does not mean the protocol is correct.

## Development

```bash
python -m unittest discover -s tests -v
```

Contributions are welcome. Useful additions include assay-specific rule packs,
better Chinese terminology, structured output formats, and validated examples.
Please do not submit confidential protocols, patient data, personal data,
restricted datasets, or copyrighted manuals.

## Maintainer

Kristof Ray is the founding maintainer of this early-stage project.

## License

MIT. See [LICENSE](LICENSE).

