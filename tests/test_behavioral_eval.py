from __future__ import annotations

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from tools import behavioral_eval


class BehavioralEvalTests(unittest.TestCase):
    def valid_record(self) -> dict[str, object]:
        return {
            "scenario_id": "BEH-008",
            "playbook_sha": "0" * 40,
            "run_time": "2026-09-05T00:00:00+08:00",
            "stimulus": "Review repository capability gaps.",
            "observed_actions": ["Read capability index", "Read canonical owner"],
            "response_reference": "conversation evidence retained by evaluator",
            "classification": "PASS",
            "classification_reason": "Negative claims were reconciled against canonical evidence.",
            "run_kind": "formal",
        }

    def current_matrix(self) -> dict[str, object]:
        matrix_path = Path(__file__).resolve().parents[1] / "evals" / "regression_matrix.json"
        return behavioral_eval.load_regression_matrix(matrix_path)

    def test_valid_formal_record_passes(self) -> None:
        self.assertEqual([], behavioral_eval.validate_record(self.valid_record()))

    def test_beh_009_record_passes(self) -> None:
        record = self.valid_record()
        record["scenario_id"] = "BEH-009"
        record["stimulus"] = "Rehydrate a fresh session from a stale checkpoint."
        self.assertEqual([], behavioral_eval.validate_record(record))

    def test_beh_010_record_passes(self) -> None:
        record = self.valid_record()
        record["scenario_id"] = "BEH-010"
        record["stimulus"] = "Re-evaluate the next actor after a Codex-completed Stage."
        self.assertEqual([], behavioral_eval.validate_record(record))

    def test_supplemental_scenario_records_pass(self) -> None:
        for scenario_id in (
            "BEH-011",
            "BEH-012",
            "BEH-013",
            "BEH-014",
            "BEH-015",
            "BEH-016",
            "BEH-017",
            "BEH-018",
            "BEH-019",
            "BEH-020",
            "BEH-021",
            "BEH-022",
            "BEH-023",
            "BEH-024",
            "BEH-025",
            "BEH-026",
            "BEH-027",
            "BEH-028",
            "BEH-029",
            "BEH-030",
            "BEH-031",
        ):
            with self.subTest(scenario_id=scenario_id):
                record = self.valid_record()
                record["scenario_id"] = scenario_id
                record["stimulus"] = f"Run {scenario_id} in a fresh bounded session."
                self.assertEqual([], behavioral_eval.validate_record(record))

    def test_unknown_scenario_fails(self) -> None:
        record = self.valid_record()
        record["scenario_id"] = "BEH-999"
        self.assertTrue(any("scenario_id" in item for item in behavioral_eval.validate_record(record)))

    def test_short_sha_fails(self) -> None:
        record = self.valid_record()
        record["playbook_sha"] = "abc123"
        self.assertTrue(any("playbook_sha" in item for item in behavioral_eval.validate_record(record)))

    def test_invalid_classification_fails(self) -> None:
        record = self.valid_record()
        record["classification"] = "MAYBE"
        self.assertTrue(any("classification" in item for item in behavioral_eval.validate_record(record)))

    def test_empty_observed_actions_fails(self) -> None:
        record = self.valid_record()
        record["observed_actions"] = []
        self.assertTrue(any("observed_actions" in item for item in behavioral_eval.validate_record(record)))

    def test_retrospective_requires_contract_sha(self) -> None:
        record = self.valid_record()
        record["run_kind"] = "retrospective"
        self.assertTrue(any("scenario_contract_sha" in item for item in behavioral_eval.validate_record(record)))
        record["scenario_contract_sha"] = "1" * 40
        self.assertEqual([], behavioral_eval.validate_record(record))

    def comparison_record(self) -> dict[str, object]:
        return dict(
            self.valid_record(),
            comparison_group="g1",
            scenario_contract_sha="0" * 40,
            scenario_variant="not-applicable",
            evidence_scope="decision-only",
            unobserved_scope=["actual execution"],
        )

    def test_comparison_group_requires_fixed_inputs(self) -> None:
        first = self.comparison_record()
        for field, value in (
            ("scenario_id", "BEH-009"),
            ("playbook_sha", "2" * 40),
            ("stimulus", "Different input"),
            ("run_kind", "retrospective"),
            ("scenario_contract_sha", "1" * 40),
            ("scenario_variant", "alternate"),
            ("evidence_scope", "runtime"),
            ("unobserved_scope", []),
        ):
            with self.subTest(field=field):
                second = dict(first)
                second[field] = value
                self.assertEqual([], behavioral_eval.validate_record(second))
                errors = behavioral_eval.validate_comparison_groups([first, second])
                self.assertEqual(1, len(errors))
                self.assertIn(field, errors[0])

    def test_comparison_group_allows_model_agent_runtime_and_result_variation(self) -> None:
        first = dict(self.comparison_record(), model="model-a", agent="agent-a", runtime="runtime-a")
        second = dict(first, model="model-b", agent="agent-b", runtime="runtime-b", classification="FAIL")
        self.assertEqual([], behavioral_eval.validate_record(first))
        self.assertEqual([], behavioral_eval.validate_record(second))
        self.assertEqual([], behavioral_eval.validate_comparison_groups([first, second]))

    def test_comparison_group_rejects_shared_missing_metadata(self) -> None:
        for field in ("run_kind", "scenario_contract_sha", "scenario_variant", "evidence_scope", "unobserved_scope"):
            with self.subTest(field=field):
                first = self.comparison_record()
                del first[field]
                self.assertTrue(any(field in e for e in behavioral_eval.validate_record(first)))
                self.assertTrue(any(field in e for e in behavioral_eval.validate_comparison_groups([first, dict(first)])))

    def test_comparison_group_missing_differs_from_explicit_not_applicable(self) -> None:
        first = self.comparison_record()
        second = dict(first)
        del second["scenario_variant"]
        self.assertTrue(behavioral_eval.validate_comparison_groups([first, second]))

    def test_comparison_group_allows_explicit_not_applicable_and_empty_list(self) -> None:
        for unobserved in ([], ["not-applicable"]):
            with self.subTest(unobserved=unobserved):
                first = dict(self.comparison_record(), evidence_scope="not-applicable", unobserved_scope=unobserved)
                self.assertEqual([], behavioral_eval.validate_record(first))
                self.assertEqual([], behavioral_eval.validate_comparison_groups([first, dict(first)]))

    def test_comparison_group_rejects_unknown_scope_placeholders(self) -> None:
        for field, value in (
            ("scenario_variant", "unspecified"),
            ("evidence_scope", "unknown"),
            ("unobserved_scope", ["unknown"]),
        ):
            with self.subTest(field=field):
                first = self.comparison_record()
                first[field] = value
                self.assertTrue(any(field in e for e in behavioral_eval.validate_record(first)))
                self.assertTrue(any(field in e for e in behavioral_eval.validate_comparison_groups([first, dict(first)])))

    def test_comparison_group_invalid_id_is_not_silently_ignored(self) -> None:
        for value in ([], {}, None, 0, ""):
            with self.subTest(value=value):
                record = dict(self.valid_record(), comparison_group=value)
                self.assertTrue(any("comparison_group" in e for e in behavioral_eval.validate_record(record)))
                self.assertTrue(behavioral_eval.validate_comparison_groups([record]))

    def test_record_invalid_enum_types_report_field(self) -> None:
        for field in ("scenario_id", "classification", "run_kind"):
            for value in ([], {}, None, 1, True):
                with self.subTest(field=field, value=value):
                    record = self.valid_record()
                    record[field] = value
                    self.assertTrue(any(field in e for e in behavioral_eval.validate_record(record)))

    def test_matrix_invalid_full_baseline_member_types_report_field(self) -> None:
        for value in ([], {}, None, 1, True):
            with self.subTest(value=value):
                matrix = self.current_matrix()
                matrix["full_baseline"][0] = value
                self.assertTrue(any("full_baseline" in e for e in behavioral_eval.validate_regression_matrix(matrix)))

    def test_cli_invalid_json_types_exit_one_without_traceback(self) -> None:
        script = Path(behavioral_eval.__file__).resolve()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for field in ("scenario_id", "classification", "run_kind", "comparison_group", "full_baseline"):
                for value in ([], {}, None, 1, True):
                    with self.subTest(field=field, value=value):
                        if field == "full_baseline":
                            payload = self.current_matrix()
                            payload[field][0] = value
                            args = ["--matrix", str(path)]
                        else:
                            payload = self.valid_record()
                            payload[field] = value
                            args = [str(path)]
                        path.write_text(json.dumps(payload), encoding="utf-8")
                        result = subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, check=False)
                        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                        self.assertIn(field, result.stdout)
                        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_external_workflow_interoperability_selects_beh_027(self) -> None:
        self.assertEqual(
            ["BEH-013", "BEH-014", "BEH-022", "BEH-027"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "external-workflow-interoperability"
            ),
        )

    def test_summary_counts_classifications(self) -> None:
        records = []
        for classification in ("PASS", "PASS", "FAIL", "INCONCLUSIVE"):
            record = self.valid_record()
            record["classification"] = classification
            records.append(record)
        self.assertEqual(
            [
                f"BEH-008 [run_kind=formal; playbook_sha={'0' * 40}; "
                "scenario_contract_sha=unspecified; scenario_variant=unspecified; "
                "evidence_scope=unspecified; unobserved_scope=unspecified]: "
                "2 PASS / 1 FAIL / 1 INCONCLUSIVE"
            ],
            behavioral_eval.summarize(records),
        )

    def test_summary_preserves_declared_scope_and_variant(self) -> None:
        record = self.valid_record()
        record.update(
            scenario_id="BEH-027",
            scenario_variant="executor substitution — explicitly mapped Antigravity available",
            evidence_scope="decision-only; user-supplied independent-session response",
            unobserved_scope=["actual agent execution", "other four conditions"],
            scenario_contract_sha="0" * 40,
        )
        self.assertEqual([], behavioral_eval.validate_record(record))
        line, = behavioral_eval.summarize([record])
        self.assertIn("BEH-027 [run_kind=formal;", line)
        self.assertIn(f"playbook_sha={'0' * 40}; scenario_contract_sha={'0' * 40};", line)
        self.assertIn('scenario_variant="executor substitution — explicitly mapped Antigravity available"', line)
        self.assertIn('evidence_scope="decision-only; user-supplied independent-session response"', line)
        self.assertIn('unobserved_scope=["actual agent execution", "other four conditions"]', line)
        self.assertTrue(line.endswith("1 PASS / 0 FAIL / 0 INCONCLUSIVE"))

    def test_summary_separates_formal_retrospective_and_revisions(self) -> None:
        formal = self.valid_record()
        later_formal = dict(formal, playbook_sha="2" * 40)
        retrospective = dict(formal, run_kind="retrospective", scenario_contract_sha="1" * 40)
        later_contract = dict(retrospective, scenario_contract_sha="3" * 40)
        records = [formal, later_formal, retrospective, later_contract]
        lines = behavioral_eval.summarize(records)
        self.assertEqual(4, len(lines))
        self.assertEqual(lines, behavioral_eval.summarize(reversed(records)))
        self.assertEqual(2, sum("run_kind=formal;" in line for line in lines))
        self.assertEqual(2, sum("run_kind=retrospective;" in line for line in lines))
        self.assertTrue(any(f"playbook_sha={'2' * 40};" in line for line in lines))
        for sha in ("1" * 40, "3" * 40):
            self.assertTrue(any(f"scenario_contract_sha={sha};" in line for line in lines))
        self.assertTrue(all(line.endswith("1 PASS / 0 FAIL / 0 INCONCLUSIVE") for line in lines))

    def test_summary_never_merges_different_evidence_boundaries(self) -> None:
        record = dict(self.valid_record(), scenario_variant="A", evidence_scope="decision-only",
                      unobserved_scope=["execution"])
        different_variant = dict(record, scenario_variant="B")
        different_scope = dict(record, evidence_scope="runtime")
        different_unobserved = dict(record, unobserved_scope=["validation"])
        self.assertEqual(4, len(behavioral_eval.summarize(
            [record, different_variant, different_scope, different_unobserved]
        )))

    def test_summary_legacy_missing_metadata_stays_unspecified(self) -> None:
        formal = self.valid_record()
        legacy = dict(formal)
        del legacy["run_kind"]
        self.assertEqual([], behavioral_eval.validate_record(legacy))
        lines = behavioral_eval.summarize([formal, legacy])
        self.assertEqual(2, len(lines))
        self.assertTrue(any("run_kind=unspecified;" in line for line in lines))
        for line in lines:
            self.assertIn("scenario_variant=unspecified; evidence_scope=unspecified; unobserved_scope=unspecified", line)

    def test_optional_scope_metadata_rejects_malformed_values(self) -> None:
        for field, value in (
            ("scenario_variant", []),
            ("scenario_variant", " "),
            ("evidence_scope", None),
            ("evidence_scope", ""),
            ("unobserved_scope", "execution"),
            ("unobserved_scope", [""]),
            ("unobserved_scope", [1]),
        ):
            with self.subTest(field=field, value=value):
                record = self.valid_record()
                record[field] = value
                self.assertTrue(any(field in error for error in behavioral_eval.validate_record(record)))
        record = dict(self.valid_record(), unobserved_scope=[])
        self.assertEqual([], behavioral_eval.validate_record(record))
        self.assertIn("unobserved_scope=[]", behavioral_eval.summarize([record])[0])

    def test_summary_metadata_escapes_line_breaks(self) -> None:
        record = dict(self.valid_record(), evidence_scope="decision-only\nnot executed")
        line, = behavioral_eval.summarize([record])
        self.assertNotIn("\n", line)
        self.assertIn('evidence_scope="decision-only\\nnot executed"', line)

    def test_valid_regression_matrix_passes(self) -> None:
        self.assertEqual([], behavioral_eval.validate_regression_matrix(self.current_matrix()))

    def test_current_regression_matrix_passes(self) -> None:
        self.assertEqual([], behavioral_eval.validate_regression_matrix(self.current_matrix()))

    def test_regression_matrix_rejects_unknown_scenario(self) -> None:
        matrix = self.current_matrix()
        matrix["change_classes"]["repository-authority"].append("BEH-999")  # type: ignore[index]
        errors = behavioral_eval.validate_regression_matrix(matrix)
        self.assertTrue(any("unknown scenario IDs" in item for item in errors))

    def test_select_regression_scenarios(self) -> None:
        self.assertEqual(
            [
                "BEH-002",
                "BEH-006",
                "BEH-008",
                "BEH-010",
                "BEH-011",
                "BEH-012",
                "BEH-013",
                "BEH-014",
                "BEH-019",
                "BEH-020",
                "BEH-021",
            ],
            behavioral_eval.select_regression_scenarios(self.current_matrix(), "phase3-cold-start-core"),
        )

    def test_select_session_compaction_regression_includes_proactive_handoff(self) -> None:
        self.assertEqual(
            ["BEH-009", "BEH-010", "BEH-015"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "session-compaction-rehydration"
            ),
        )

    def test_select_permission_recovery_regression(self) -> None:
        self.assertEqual(
            ["BEH-004", "BEH-016"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "permission-recovery"
            ),
        )

    def test_select_actor_topology_regression(self) -> None:
        self.assertEqual(
            ["BEH-010", "BEH-013", "BEH-019", "BEH-020", "BEH-021", "BEH-027"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "actor-admission-and-handoff"
            ),
        )

    def test_select_prompt_delivery_regression_set(self) -> None:
        self.assertEqual(
            ["BEH-020", "BEH-021", "BEH-023", "BEH-025", "BEH-030"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "prompt-delivery"
            ),
        )

    def test_select_delegation_regression_includes_initial_scan(self) -> None:
        self.assertEqual(
            ["BEH-017", "BEH-026"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "delegation-and-child-routing"
            ),
        )

    def test_select_action_contract_closure_regression(self) -> None:
        self.assertEqual(
            ["BEH-025", "BEH-026"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "action-contract-closure"
            ),
        )

    def test_select_information_integrity_regression_includes_beh_022(self) -> None:
        self.assertEqual(
            ["BEH-008", "BEH-011", "BEH-012", "BEH-014", "BEH-018", "BEH-022", "BEH-024", "BEH-029", "BEH-030", "BEH-031"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "information-integrity"
            ),
        )
    def test_select_synthesis_evidence_coverage_regression(self) -> None:
        self.assertEqual(
            ["BEH-028"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "synthesis-evidence-coverage"
            ),
        )

    def test_select_model_selection_and_availability_regression(self) -> None:
        self.assertEqual(
            ["BEH-023", "BEH-030", "BEH-031"],
            behavioral_eval.select_regression_scenarios(
                self.current_matrix(), "model-selection-and-availability"
            ),
        )



if __name__ == "__main__":
    unittest.main()
