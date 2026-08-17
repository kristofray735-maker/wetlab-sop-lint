import unittest

from wetlab_sop_lint import lint_protocol


COMPLETE = """
# Purpose
Quantify a fluorescent endpoint in cell lysate.

## Materials and reagents
- Assay reagent, 1x working solution
- Cell lysate, 20 µL per well

## Equipment
- 96-well plate and fluorescence plate reader

## Procedure
1. Add 20 µL sample to wells A1-A3 and blank to A4.
2. Add 80 µL reagent and incubate for 15 min at 25 °C, protected from light.
3. Read fluorescence within 5 min.

## Controls and replicates
Use blank, positive control, and three technical replicates (n=3).

## Plate map
| Well | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| Content | Sample | Sample | Sample | Blank |

## Safety and waste disposal
Wear PPE and discard waste according to the reagent SDS.

## Storage
Store reagent at 4 °C for no more than 7 days.

## References
Follow the current manufacturer manual.

Version 1.0, effective date 2026-08-17.
"""


class LintProtocolTests(unittest.TestCase):
    def test_complete_protocol_has_no_findings(self):
        report = lint_protocol(COMPLETE)
        self.assertEqual(report.score, 100)
        self.assertTrue(report.passed)
        self.assertEqual(report.findings, ())

    def test_empty_protocol_is_an_error(self):
        report = lint_protocol("  ")
        self.assertEqual(report.score, 0)
        self.assertFalse(report.passed)
        self.assertEqual(report.findings[0].rule_id, "EMPTY")

    def test_sparse_protocol_flags_critical_details(self):
        report = lint_protocol("Mix the samples and measure the result.")
        ids = {item.rule_id for item in report.findings}
        expected = {"MATERIALS", "VOLUME_CONCENTRATION", "TIME", "TEMPERATURE", "ORDERED_STEPS"}
        self.assertTrue(expected <= ids)
        self.assertFalse(report.passed)

    def test_plate_and_light_context_add_conditional_findings(self):
        text = """
Purpose: fluorescent assay.
Materials: reagent 10 µL.
Equipment: 96-well plate.
1. Incubate for 10 min at 25 °C.
Controls: blank. Replicates: n=3.
Safety and waste: wear PPE. Storage: 4 °C. Reference: manual. Version 1.
"""
        report = lint_protocol(text)
        ids = {item.rule_id for item in report.findings}
        self.assertIn("PLATE_MAP", ids)
        self.assertIn("LIGHT_PROTECTION", ids)


if __name__ == "__main__":
    unittest.main()
