import contextlib
import copy
import base64
import hashlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock


CATALOG_DIR = Path(__file__).resolve().parent
VALIDATOR_PATH = CATALOG_DIR / "validate_catalog.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("dss_catalog_validator", VALIDATOR_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CatalogValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validator = load_validator()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.catalog_dir = Path(self.temp_dir.name)
        for name in ("functions.json", "dataframes.json", "study_facades.json", "case_projections.json"):
            shutil.copy2(CATALOG_DIR / name, self.catalog_dir / name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def read(self, name):
        return json.loads((self.catalog_dir / name).read_text(encoding="utf-8"))

    def write(self, name, value):
        (self.catalog_dir / name).write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def facade(self, catalog, function):
        return next(item for item in catalog["facades"] if item["function"] == function)

    def dsa_contract(self, catalog, function):
        return next(
            item for item in catalog["dsa_functions"]
            if function in item["names"]
        )

    def constraint(self, facade, kind):
        return next(item for item in facade["resultConstraints"] if item["type"] == kind)

    def assert_invalid(self, pattern):
        with mock.patch.multiple(
            self.validator,
            FUNCTIONS=self.catalog_dir / "functions.json",
            DATAFRAMES=self.catalog_dir / "dataframes.json",
            STUDY_FACADES=self.catalog_dir / "study_facades.json",
            CASE_PROJECTIONS=self.catalog_dir / "case_projections.json",
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(AssertionError, pattern):
                    self.validator.main()

    def validate_facades(self, catalog):
        functions = self.read("functions.json")
        dsa_by_name = {name: item for item in functions["dsa_functions"] for name in item["names"]}
        self.validator.validate_study_facades(functions, self.read("dataframes.json"), catalog, dsa_by_name)

    def test_ignored_parameters_accepts_existing_struct_fields_and_defaults_empty(self):
        catalog = self.read("study_facades.json")
        for facade in catalog["facades"]:
            facade.pop("ignoredParameters", None)
        self.validate_facades(catalog)
        self.facade(catalog, "ds_radial_pf")["ignoredParameters"] = {"para": ["algorithm"]}
        self.validate_facades(catalog)

    def test_ignored_parameters_rejects_malformed_shapes(self):
        for ignored in (None, [], "para.algorithm", {"para": "algorithm"}, {"para": [None]}, {"para": [""]}):
            with self.subTest(ignored=ignored):
                catalog = self.read("study_facades.json")
                self.facade(catalog, "ds_radial_pf")["ignoredParameters"] = ignored
                with self.assertRaisesRegex(AssertionError, "ignoredParameters"):
                    self.validate_facades(catalog)

    def test_ignored_parameters_rejects_unknown_input_non_struct_unknown_field_and_duplicate(self):
        cases = [
            ({"missing": ["algorithm"]}, "unknown input"),
            ({"bus": ["name"]}, "Struct input"),
            ({"para": ["missing"]}, "unknown field"),
            ({"para": ["algorithm", "algorithm"]}, "duplicate field"),
        ]
        for ignored, diagnostic in cases:
            with self.subTest(ignored=ignored):
                catalog = self.read("study_facades.json")
                self.facade(catalog, "ds_radial_pf")["ignoredParameters"] = ignored
                with self.assertRaisesRegex(AssertionError, "ignoredParameters.*" + diagnostic):
                    self.validate_facades(catalog)

    def test_ignored_parameters_uses_input_id_and_rejects_result_selector_conflict(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_radial_pf")
        next(item for item in facade["inputs"] if item["id"] == "para")["alias"] = "settings"
        self.constraint(facade, "ordered_unique_selection")["selector"] = "settings.result"
        facade["ignoredParameters"] = {"para": ["algorithm"]}
        self.validate_facades(catalog)
        facade["ignoredParameters"] = {"para": ["result"]}
        with self.assertRaisesRegex(AssertionError, "ignoredParameters.*result selector"):
            self.validate_facades(catalog)
        facade["ignoredParameters"] = {"settings": ["algorithm"]}
        with self.assertRaisesRegex(AssertionError, "ignoredParameters.*unknown input"):
            self.validate_facades(catalog)

    def test_ignored_parameters_rejects_both_id_and_alias_selector_references(self):
        for selector in ("para.result", "settings.result"):
            with self.subTest(selector=selector):
                catalog = self.read("study_facades.json")
                facade = self.facade(catalog, "ds_radial_pf")
                next(item for item in facade["inputs"] if item["id"] == "para")["alias"] = "settings"
                self.constraint(facade, "ordered_unique_selection")["selector"] = selector
                facade["ignoredParameters"] = {"para": ["result"]}
                with self.assertRaisesRegex(AssertionError, "ignoredParameters.*result selector"):
                    self.validator.validate_ignored_parameters("ds_radial_pf", facade, self.read("dataframes.json"))

    def test_fixed_static_facades_ignore_algorithm_and_generic_normal_remains_searchable(self):
        catalog = self.read("study_facades.json")
        for function, identity in (("ds_radial_pf", "static_power_flow_radial"), ("ds_newton_raphson_pf", "static_power_flow_newton")):
            facade = self.facade(catalog, function)
            self.assertEqual(facade["id"], identity)
            self.assertEqual(facade.get("ignoredParameters"), {"para": ["algorithm"]})
            self.assertTrue(any("algorithm" in text and "固定" in text for text in facade["differences"]))
        generic = self.facade(catalog, "ds_pf")
        self.assertNotIn("algorithm", generic.get("ignoredParameters", {}).get("para", []))
        for text in (generic["description"], " ".join(generic["differences"])):
            self.assertIn("Normal", text)
            self.assertIn("current_injection", text)

    def test_generic_qsts_preserves_inputs_results_and_strategy_conditions(self):
        catalog = self.read("study_facades.json")
        generic = self.facade(catalog, "ds_qsts")
        fixed = self.facade(catalog, "ds_radial_qsts")
        self.assertEqual(generic["id"], "qsts")
        for field in ("family", "inputs", "results", "resultConstraints"):
            self.assertEqual(generic[field], fixed[field])
        contract = self.dsa_contract(self.read("functions.json"), "ds_qsts")
        self.assertEqual(contract["complete_arity"], 34)
        self.assertEqual(contract["legacy_arities"], [33])
        self.assertNotIn("algorithm", generic.get("ignoredParameters", {}).get("para", []))
        for function in ("ds_radial_qsts", "ds_newton_raphson_qsts"):
            self.assertEqual(self.facade(catalog, function).get("ignoredParameters"), {"para": ["algorithm"]})

    def test_algorithm_cards_match_generic_engine_selection(self):
        catalog = self.read("dataframes.json")
        for family in ("frames", "execution_inputs", "sequence_inputs"):
            columns = {column["name"]: column for column in catalog[family]["para"]["contract"]["columns"]}
            self.assertEqual(columns["algorithm"]["card"]["enum"], {
                "state": "values", "values": ["normal", "current_injection", "radial", "newton"], "caseInsensitive": True,
            })
            self.assertEqual(columns["algorithm"]["card"]["default"], {"state": "omitted"})
            if family != "frames":
                self.assertEqual(columns["solver"]["card"]["enum"]["values"], ["normal", "radial", "newton"])
                self.assertEqual(columns["solver"]["card"]["default"], {"state": "omitted"})
            for rule in catalog[family]["para"]["contract"]["rules"]:
                if rule["type"] == "enum" and rule["field"] in ("algorithm", "solver"):
                    card = columns[rule["field"]]["card"]["enum"]
                    self.assertEqual(rule["values"], card["values"])
                    self.assertEqual(rule["caseInsensitive"], card["caseInsensitive"])

    def test_study_sequence_fixed_v1_profile_and_result_schemas(self):
        catalog = self.read("case_projections.json")
        profiles = [p for p in catalog["profiles"] if p["id"] == "dss_study_sequence_v1"]
        self.assertEqual(len(profiles), 1, "missing sequence v1 profile")
        profile = profiles[0]
        facade = self.facade(self.read("study_facades.json"), "ds_study_sequence")
        self.assertEqual(profile["inputs"], facade["inputs"])
        self.assertEqual(len(profile["inputs"]), 48)
        self.assertEqual([i["position"] for i in profile["inputs"]], list(range(1,49)))
        self.assertEqual([i["id"] for i in profile["inputs"][:2]], ["sequence_plan", "sequence_transition"])
        self.assertEqual([i["id"] for i in profile["inputs"][-3:]], ["sequence_request", "para", "sequence_diagnostic"])
        self.assertEqual(profile["results"], facade["results"])
        dataframes = self.read("dataframes.json")
        load_columns = {c["name"]: c for c in dataframes["sequence_inputs"]["load"]["contract"]["columns"]}
        self.assertEqual(load_columns["p_nom"]["unit"], "W")
        epoch_columns = {c["name"]: c for c in dataframes["sequence_inputs"]["execution_epoch"]["contract"]["columns"]}
        self.assertEqual(epoch_columns["base_frequency_hz"]["unit"], "Hz")
        for item in profile["inputs"] + profile["results"]:
            self.validator.schema_at(dataframes, item["schemaRef"])
        self.assertIn("study_status", [r["name"] for r in profile["results"]])
        self.assertEqual(self.dsa_contract(self.read("functions.json"), "ds_study_sequence")["arity"],48)

    def test_study_sequence_catalog_registers_source_and_projector(self):
        functions = self.read("functions.json")
        self.assertTrue(any("ds_dss_study_sequence" in item["names"] for item in functions["dsa_functions"]))
        self.assertIn("project_dss_study_sequence", json.dumps(functions))

    def test_study_sequence_reactor_preserves_to_terminal_incidence(self):
        dataframes = self.read("dataframes.json")
        reactor = dataframes["sequence_inputs"]["reactor"]
        self.assertEqual(reactor["columns"][2:4], ["phases", "terminal_map_to"])
        columns = reactor["contract"]["columns"]
        self.assertEqual(columns[3], {
            "name": "terminal_map_to", "dtype": "list<str>",
            "required": True, "nullable": True, "unit": "not_applicable",
        })
        self.validator.validate_study_sequence_catalog(
            self.read("functions.json"), dataframes,
            self.read("study_facades.json"), self.read("case_projections.json"),
        )
        reactor["columns"].remove("terminal_map_to")
        columns.pop(3)
        with self.assertRaisesRegex(AssertionError, r"physical schema differs at sequence_inputs\.reactor"):
            self.validator.validate_study_sequence_catalog(
                self.read("functions.json"), dataframes,
                self.read("study_facades.json"), self.read("case_projections.json"),
            )

    def test_reactor_to_terminals_are_optional_in_inherited_v2_contracts(self):
        dataframes = self.read("dataframes.json")
        for reference in ("frames.reactor", "execution_inputs.reactor", "harmonic_snapshot_inputs.reactor"):
            columns = self.validator.resolve_contract_columns(dataframes, reference)
            endpoints = [column for column in columns if column["name"] == "terminal_map_to"]
            self.assertEqual(endpoints, [{
                "name": "terminal_map_to", "dtype": "list<str>",
                "required": False, "nullable": True, "unit": "not_applicable",
            }], reference)
        for family in ("execution_inputs", "harmonic_snapshot_inputs"):
            self.assertEqual(dataframes[family]["reactor"]["contract"]["columnPolicy"], {
                "mode": "closed", "unknownColumns": "forbidden",
            })

    def test_study_sequence_catalog_rejects_fixed_slot_order_drift(self):
        catalog = self.read("case_projections.json")
        profile = next(p for p in catalog["profiles"] if p["id"] == "dss_study_sequence_v1")
        profile["inputs"][0]["schemaRef"] = "sequence_inputs.sequence_transition"
        with self.assertRaisesRegex(AssertionError, "sequence.*schema"):
            self.validator.validate_study_sequence_catalog(self.read("functions.json"), self.read("dataframes.json"), self.read("study_facades.json"), catalog)

    def test_study_sequence_catalog_rejects_unmapped_result(self):
        facades = self.read("study_facades.json")
        facade = self.facade(facades, "ds_study_sequence")
        facade["results"][0]["schemaRef"] = "result_frames.does_not_exist"
        with self.assertRaisesRegex(AssertionError, "schemaRef"):
            self.validator.validate_study_sequence_catalog(self.read("functions.json"), self.read("dataframes.json"), facades, self.read("case_projections.json"))

    def test_study_sequence_catalog_rejects_missing_result_family(self):
        facades = self.read("study_facades.json")
        self.facade(facades, "ds_study_sequence")["results"].pop(0)
        with self.assertRaisesRegex(AssertionError, "sequence.*result"):
            self.validator.validate_study_sequence_catalog(self.read("functions.json"), self.read("dataframes.json"), facades, self.read("case_projections.json"))

    def test_study_sequence_selection_uses_request_and_separate_solver_parameters(self):
        facade = self.facade(self.read("study_facades.json"), "ds_study_sequence")
        self.assertEqual(facade["resultConstraints"][0]["type"], "ordered_stage_selection")
        self.assertEqual(facade["resultConstraints"][0]["selector"], "sequence_request.result")
        columns = self.validator.resolve_contract_columns(self.read("dataframes.json"), "sequence_inputs.para")
        self.assertEqual([(c["name"], c["dtype"]) for c in columns if c["required"]], [("line_model", "str")])
        self.assertEqual({c["name"]: c["dtype"] for c in columns if not c["required"]}, {
            "solver": "str", "algorithm": "str", "max_iter": "u32", "max_control_iter": "u32", "tol": "f64",
        })

    def test_harmonic_monitor_save_uses_full_base_schema(self):
        catalog = self.read("dataframes.json")
        self.assertEqual(
            catalog["result_frames"]["harmonic_monitor_save"]["base_schema"],
            "result_frames.harmonic_monitor",
        )

    def test_harmonic_execution_facade_uses_dedicated_stable_result_schemas(self):
        facades = self.read("study_facades.json")
        facade = self.facade(facades, "ds_harmonic_execution_plan")
        references = [result["schemaRef"] for result in facade["results"]]
        self.assertEqual(
            references,
            [f"result_frames.{name}" for name in self.validator.HARMONIC_EXECUTION_RESULT_COLUMNS],
        )
        catalog = self.read("dataframes.json")
        for name, base_columns in self.validator.HARMONIC_EXECUTION_RESULT_COLUMNS.items():
            schema = catalog["result_frames"][name]
            expected = base_columns + self.validator.HARMONIC_EXECUTION_IDENTITY_COLUMNS
            self.assertEqual(schema["columns"], expected)
            self.assertEqual(
                [column["name"] for column in schema["contract"]["columns"]],
                expected,
            )

    def test_rejects_harmonic_execution_result_schema_drift(self):
        catalog = self.read("dataframes.json")
        schema = catalog["result_frames"]["harmonic_execution_bus_voltage"]
        schema["contract"]["columns"][-1]["unit"] = "not_applicable"
        self.write("dataframes.json", catalog)
        self.assert_invalid(
            r"result_frames\.harmonic_execution_bus_voltage\.time_s has an invalid execution identity contract"
        )

    def test_rejects_non_nullable_harmonic_execution_identity(self):
        catalog = self.read("dataframes.json")
        schema = catalog["result_frames"]["harmonic_execution_branch_flow"]
        harmonic = next(column for column in schema["contract"]["columns"] if column["name"] == "harmonic")
        harmonic["nullable"] = False
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"result_frames\.harmonic_execution_branch_flow\.harmonic must be nullable u32")

    def test_dataframe_builder_columns_accepts_direct_df_result(self):
        source = '''
pub(crate) fn monitor_output_frame() -> Result<DataFrame, PolarsError> {
    df![
        "monitor" => ["m1"],
        "time" => [0.0],
    ]
}
'''
        self.assertEqual(
            self.validator.dataframe_builder_columns(source, "monitor_output_frame"),
            ["monitor", "time"],
        )

    def test_facade_input_aliases_do_not_collide_with_result_names(self):
        catalog = self.read("study_facades.json")
        for facade in catalog["facades"]:
            aliases = {item["alias"] for item in facade["inputs"]}
            result_names = {item["name"] for item in facade["results"]}
            self.assertFalse(
                aliases & result_names,
                f"{facade['function']} input aliases collide with result names",
            )
        fault_study = self.facade(catalog, "ds_fault_study")
        fault_input = next(item for item in fault_study["inputs"] if item["id"] == "fault")
        self.assertEqual(fault_input["alias"], "fault_input")

    def test_rejects_recommended_result_name_colliding_with_input_alias(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_radial_pf")
        recommended = next(item["name"] for item in facade["results"] if item["recommended"])
        facade["inputs"][0]["alias"] = recommended
        self.write("study_facades.json", catalog)
        self.assert_invalid(r"ds_radial_pf input alias bus_voltage collides with a result name")

    def test_rejects_non_recommended_result_name_colliding_with_input_alias(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_motor_dynamics")
        self.assertFalse(next(item for item in facade["results"] if item["name"] == "bus_voltage")["recommended"])
        facade["inputs"][0]["alias"] = "bus_voltage"
        self.write("study_facades.json", catalog)
        self.assert_invalid(r"ds_motor_dynamics input alias bus_voltage collides with a result name")

    def test_four_path_lifecycles_have_fail_closed_dataframe_projections(self):
        catalog = self.read("case_projections.json")
        lifecycle_sources = {
            "ds_dss_execution_plan", "ds_dss_fault_study",
            "ds_dss_harmonic_plan", "ds_dss_dynamic_plan",
        }
        path_profiles = [item for item in catalog["profiles"] if item["sourceFunction"] in lifecycle_sources]
        self.assertEqual(len(path_profiles), 6)
        self.assertEqual(
            {item["sourceFunction"] for item in path_profiles},
            {
                "ds_dss_execution_plan",
                "ds_dss_fault_study",
                "ds_dss_harmonic_plan",
                "ds_dss_dynamic_plan",
            },
        )
        self.assertTrue(all(item["compatibility"]["failClosed"] for item in path_profiles))

    def test_caller_snapshot_profile_reuses_execution_facade_and_fixed_abi(self):
        catalog = self.read("case_projections.json")
        original = next(item for item in catalog["profiles"] if item["id"] == "dss_execution")
        snapshot = next(item for item in catalog["profiles"] if item["id"] == "dss_snapshot_execution")
        expected = copy.deepcopy(original)
        expected.update(id="dss_snapshot_execution", projector="project_dss_snapshot_execution_plan")
        self.assertEqual(snapshot, expected)
        self.assertEqual(snapshot["targetFunction"], "ds_execution_plan")

    def test_caller_snapshot_profile_rejects_contract_drift(self):
        catalog = self.read("case_projections.json")
        snapshot = next(item for item in catalog["profiles"] if item["id"] == "dss_snapshot_execution")
        snapshot["frozenInputOverrides"] = ["para", "switch_control"]
        self.write("case_projections.json", catalog)
        self.assert_invalid("bounded caller requests")

    def test_caller_execution_profile_reuses_complete_execution_contract(self):
        catalog = self.read("case_projections.json")
        original = next(item for item in catalog["profiles"] if item["id"] == "dss_execution")
        requested = next(item for item in catalog["profiles"] if item["id"] == "dss_requested_execution")
        expected = copy.deepcopy(original)
        expected.update(id="dss_requested_execution", projector="project_dss_requested_execution_plan")
        self.assertEqual(requested, expected)

    def test_caller_execution_profile_rejects_contract_drift(self):
        catalog = self.read("case_projections.json")
        requested = next(item for item in catalog["profiles"] if item["id"] == "dss_requested_execution")
        requested["frozenInputOverrides"] = ["para", "load"]
        self.write("case_projections.json", catalog)
        self.assert_invalid("bounded caller requests")

    def test_all_published_bundles_have_pathless_dataframe_projections(self):
        count = self.validator.validate_rssbundles(
            self.read("case_projections.json"),
            self.read("study_facades.json"),
            self.read("dataframes.json"),
        )
        self.assertEqual(count, 261)

    def sequence_manifest_and_profile(self):
        manifest_path = (
            CATALOG_DIR.parent.parent
            / "rssbundle/IEEETestCases/NEVTestCase/Run_NEV.rssbundle/manifest.json"
        )
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        profile = next(
            item for item in self.read("case_projections.json")["profiles"]
            if item["id"] == "dss_study_sequence_v1"
        )
        return manifest, profile

    def test_schema_v3_sequence_manifest_contract_accepts_published_nev_bundle(self):
        manifest, profile = self.sequence_manifest_and_profile()
        self.validator.validate_sequence_manifest_contract("nev", manifest, profile)

    def test_schema_v3_sequence_manifest_contract_accepts_legacy_compatibility_bindings(self):
        _, profile = self.sequence_manifest_and_profile()
        roots = CATALOG_DIR.parent.parent / "rssbundle"
        for relative in (
            "IEEETestCases/4Bus-YYD/YYD-Master.rssbundle/manifest.json",
            "IEEETestCases/ShortCircuitCases/IEEE123Master-SC.rssbundle/manifest.json",
            "Examples/FreqScan/Run_Scan.rssbundle/manifest.json",
        ):
            with self.subTest(relative=relative):
                manifest = json.loads((roots / relative).read_text(encoding="utf-8"))
                self.validator.validate_sequence_manifest_contract(relative, manifest, profile)

    def test_schema_v3_sequence_manifest_contract_rejects_non_sequence_study(self):
        manifest, profile = self.sequence_manifest_and_profile()
        manifest["study"]["kind"] = "snapshot"
        with self.assertRaisesRegex(AssertionError, "reserved for study_sequence"):
            self.validator.validate_sequence_manifest_contract("nev", manifest, profile)

    def test_schema_v3_sequence_manifest_contract_rejects_stage_and_projection_drift(self):
        manifest, profile = self.sequence_manifest_and_profile()
        noncontiguous = copy.deepcopy(manifest)
        noncontiguous["study"]["stages"][1]["index"] = 2
        undeclared = copy.deepcopy(manifest)
        undeclared["projection"]["results"][0]["source"] = "0.bus_voltage"
        empty_binding = copy.deepcopy(manifest)
        empty_binding["projection"]["results"][0]["binding"] = ""
        for name, candidate, expected in (
            ("noncontiguous stage", noncontiguous, "contiguous"),
            ("undeclared result", undeclared, "not declared by its stage"),
            ("empty managed binding", empty_binding, "non-empty unique identifiers"),
        ):
            with self.subTest(name=name), self.assertRaisesRegex(AssertionError, expected):
                self.validator.validate_sequence_manifest_contract("nev", candidate, profile)

    def test_dynamic_handoff_catalog_allows_unknown_source_revision(self):
        contract = self.read("dataframes.json")["analysis_inputs"]["dynamic_handoff"]["contract"]
        revision = next(column for column in contract["columns"] if column["name"] == "locked_source_revision")
        self.assertTrue(revision["required"])
        self.assertTrue(revision["nullable"], "未知来源必须以 null 表示，不能伪造固定发布提交")

    def test_v14_owner_revision_and_dynamic_island_schema(self):
        catalog = self.read("dataframes.json")
        storage = catalog["analysis_inputs"]["dynamic_handoff_storage_state"]["contract"]["columns"]
        self.assertEqual([column["name"] for column in storage[-2:]], ["available_p", "inverter_on"])
        self.assertTrue(all(not column["required"] and column["nullable"] for column in storage[-2:]))
        self.assertTrue(all(column["nullable"] for column in storage if column["name"] in {"soc", "energy", "dispatch_state"}))
        # 普通执行保留原十五列；动态V14的新增归属来自独立继承合同。
        original = self.validator.resolve_contract_columns(catalog, "execution_outputs.island_status")
        dynamic = self.validator.resolve_contract_columns(catalog, "result_frames.network_dynamic_v14_island_status")
        self.assertEqual(dynamic[:-1], original)
        self.assertEqual(dynamic[-1]["name"], "gfm_owners")
        self.assertEqual(dynamic[-1]["dtype"], "list<str>")
        self.assertTrue(dynamic[-1]["nullable"])
        facade = self.facade(self.read("study_facades.json"), "ds_network_dynamics")
        island = next(result for result in facade["results"] if result["name"] == "island_status")
        self.assertEqual(island["schemaRef"], "result_frames.network_dynamic_v14_island_status")

    def test_network_dynamics_catalog_publishes_unified_v14_additively(self):
        functions = self.read("functions.json")
        facades = self.read("study_facades.json")
        projections = self.read("case_projections.json")

        contract = self.dsa_contract(functions, "ds_network_dynamics")
        facade = self.facade(facades, "ds_network_dynamics")
        projection = next(
            item for item in projections["profiles"]
            if item["id"] == "dss_dynamic_plan_v1"
        )

        self.assertEqual(contract["arity"], 35)
        self.assertEqual(contract["legacy_arities"], [29, 30])
        self.assertEqual(
            contract["arguments"][-5:],
            ["handoff_bus_phase", "handoff_storage_state", "handoff_control_state", "prelude_island_status", "dynamic_handoff"],
        )
        self.assertEqual(len(contract["results"]), 18)
        self.assertEqual(contract["results"][-2:], ["gfm_state", "island_status"])
        self.assertIn("V12", contract["behavior"])
        self.assertIn("V13", contract["behavior"])

        self.assertIn("统一", facade["title"])
        self.assertEqual(len(facade["inputs"]), 35)
        self.assertEqual(
            facade["inputs"][-5:][0],
            {
                "id": "handoff_bus_phase",
                "alias": "handoff_bus_phase",
                "inputKind": "data",
                "schemaRef": "analysis_inputs.dynamic_handoff_bus_phase",
                "required": True,
                "position": 31,
                "description": "最终成功 Snapshot 检查点的逐母线逐相复电压。",
            },
        )
        self.assertEqual(len(facade["results"]), 18)
        self.assertEqual([item["name"] for item in facade["results"][-2:]], ["gfm_state", "island_status"])
        self.assertTrue(any("V12" in item and "29" in item for item in facade["differences"]))
        self.assertEqual(projection["inputs"], facade["inputs"][:30])
        self.assertEqual(projection["results"], facade["results"][:16])
        self.assertEqual(
            {
                key: value
                for key, value in projections["profileAliases"]["dss_dynamic_plan_v14"].items()
                if key != "projectorOutputExtensions"
            },
            {"base": "dss_dynamic_plan_v1", "contract": "current_facade"},
        )
        extensions = projections["profileAliases"]["dss_dynamic_plan_v14"]["projectorOutputExtensions"]
        self.assertEqual(
            [item["targetInput"] for item in extensions],
            ["handoff_bus_phase", "handoff_storage_state", "handoff_control_state", "prelude_island_status", "dynamic_handoff"],
        )
        self.assertEqual([item["position"] for item in extensions], [31, 32, 33, 34, 35])

    def test_enabled_case_projections_select_managed_projection_results(self):
        catalog = self.read("case_projections.json")
        selectors = {
            profile["id"]: profile["resultSelector"]["valueSource"]
            for profile in catalog["profiles"]
            if profile["compatibility"]["status"] == "enabled"
        }
        self.assertTrue(selectors)
        self.assertEqual(
            set(selectors.values()),
            {"profile.resultMap(manifest.projection.results)", "manifest.study_sequence.results"},
        )

    def test_rejects_current_facade_alias_projector_extension_drift(self):
        catalog = self.read("case_projections.json")
        catalog["profileAliases"]["dss_dynamic_plan_v14"]["projectorOutputExtensions"].pop()
        self.write("case_projections.json", catalog)
        self.assert_invalid("projector extensions differ from the facade tail")

    def test_native_dynamic_catalog_publishes_v14_results(self):
        functions = self.read("functions.json")
        dataframes = self.read("dataframes.json")
        contract = self.dsa_contract(functions, "ds_dss_dynamic_plan")

        self.assertIn("V14", contract["behavior"])
        self.assertEqual(len(contract["results"]), 18)
        self.assertEqual(contract["results"][-2:], ["gfm_state", "island_status"])
        monitor = dataframes["result_frames"]["qsts_monitor"]
        self.assertIn("ds_network_dynamics", monitor["context"])
        self.assertIn("ds_dss_dynamic_plan", monitor["context"])
        self.assertEqual(monitor["schema_source"], "psa/src/dsa/monitor_output.rs")
        self.assertEqual(monitor["contract"]["source"], ["psa/src/dsa/monitor_output.rs"])

    def test_manifest_dynamic_result_contract_accepts_v13_and_legacy_v12(self):
        profile = next(
            item for item in self.read("case_projections.json")["profiles"]
            if item["id"] == "dss_dynamic_plan_v1"
        )
        native_v13 = list(profile["bundleResultMap"])
        managed_v12 = [
            {"source": name, "target": profile["bundleResultMap"][name], "binding": f"result_{name}"}
            for name in native_v13[:-1]
        ]

        self.validator.validate_manifest_result_contract(
            "v13", profile, native_v13, managed_v12
        )
        self.validator.validate_manifest_result_contract(
            "v12", profile, native_v13[:-1], managed_v12
        )

    def test_manifest_dynamic_result_contract_rejects_malformed_sets(self):
        profile = next(
            item for item in self.read("case_projections.json")["profiles"]
            if item["id"] == "dss_dynamic_plan_v1"
        )
        native_v13 = list(profile["bundleResultMap"])
        managed_v12 = [
            {"source": name, "target": profile["bundleResultMap"][name], "binding": f"result_{name}"}
            for name in native_v13[:-1]
        ]
        malformed = {
            "unknown": (native_v13[:-1] + ["unknown"], managed_v12),
            "missing": (native_v13[:-2], managed_v12[:-1]),
            "duplicate": (native_v13 + ["monitor"], managed_v12),
            "reordered": (native_v13, [managed_v12[1], managed_v12[0], *managed_v12[2:]]),
        }
        for name, (source_results, projected_results) in malformed.items():
            with self.subTest(name=name), self.assertRaises(AssertionError):
                self.validator.validate_manifest_result_contract(
                    name, profile, source_results, projected_results
                )

    def test_rejects_case_projection_contract_drift(self):
        catalog = self.read("case_projections.json")
        catalog["profiles"][0]["inputs"][0]["inputKind"] = "data"
        self.write("case_projections.json", catalog)
        self.assert_invalid("input contract differs")

    def test_enabled_case_projections_publish_complete_ordered_outputs(self):
        catalog = self.read("case_projections.json")
        for profile in catalog["profiles"]:
            if profile["compatibility"]["status"] != "enabled":
                continue
            outputs = profile.get("projectorOutputs")
            self.assertIsInstance(outputs, list, profile["id"])
            self.assertTrue(outputs, profile["id"])
            self.assertEqual(
                [item["position"] for item in outputs],
                list(range(1, len(outputs) + 1)),
                profile["id"],
            )
            facade_outputs = [item for item in outputs if item["disposition"] == "facade_input"]
            self.assertEqual(
                [item["targetInput"] for item in facade_outputs],
                [item["id"] for item in profile["inputs"]],
                profile["id"],
            )

    def test_rejects_case_projection_without_projector_outputs(self):
        catalog = self.read("case_projections.json")
        del catalog["profiles"][0]["projectorOutputs"]
        self.write("case_projections.json", catalog)
        self.assert_invalid("projectorOutputs must be a non-empty list")

    def test_rejects_case_projection_output_position_gap(self):
        catalog = self.read("case_projections.json")
        catalog["profiles"][0]["projectorOutputs"][1]["position"] = 3
        self.write("case_projections.json", catalog)
        self.assert_invalid("projectorOutputs positions must be contiguous")

    def test_rejects_case_projection_output_without_unique_facade_mapping(self):
        catalog = self.read("case_projections.json")
        catalog["profiles"][0]["projectorOutputs"][0]["targetInput"] = "line"
        self.write("case_projections.json", catalog)
        self.assert_invalid("differs from target input")

    def test_rejects_case_projection_diagnostic_as_facade_input(self):
        catalog = self.read("case_projections.json")
        profile = next(item for item in catalog["profiles"] if item["id"] == "dss_fault_study_v1")
        profile["projectorOutputs"][-1]["disposition"] = "facade_input"
        profile["projectorOutputs"][-1]["targetInput"] = "para"
        self.write("case_projections.json", catalog)
        self.assert_invalid("differs from target input")

    def test_execution_and_harmonic_plan_schemas_are_machine_complete(self):
        dataframes = self.read("dataframes.json")
        for section in ("execution_inputs", "execution_outputs", "harmonic_execution_inputs"):
            self.assertIn(section, dataframes)
            self.assertTrue(dataframes[section])
            for name, schema in dataframes[section].items():
                self.assertIsInstance(schema.get("contract"), dict, f"{section}.{name}")
                self.assertIn("columns", schema["contract"], f"{section}.{name}")

    def test_execution_plan_para_is_distinct_from_imported_network_para(self):
        dataframes = self.read("dataframes.json")
        self.assertIn("para", dataframes["execution_inputs"])

        execution_para = dataframes["execution_inputs"]["para"]
        execution_columns = {
            column["name"]: column for column in execution_para["contract"]["columns"]
        }
        self.assertEqual(
            set(execution_columns),
            {"solver", "algorithm", "line_model", "max_iter", "max_control_iter", "tol", "result", "result_steps"},
        )
        self.assertTrue(execution_columns["line_model"]["required"])
        self.assertFalse(execution_columns["result"]["nullable"])
        self.assertEqual(execution_para["contract"]["rowCount"], "one")
        self.assertNotIn("base_frequency_hz", execution_columns)
        self.assertIn(
            "base_frequency_hz",
            dataframes["frames"]["para"]["required_for_imported_network"],
        )

    def test_execution_plan_facades_and_profiles_use_execution_para(self):
        facades = self.read("study_facades.json")
        projections = self.read("case_projections.json")

        for function in ("ds_execution_plan",):
            facade = self.facade(facades, function)
            para = next(item for item in facade["inputs"] if item["id"] == "para")
            self.assertEqual(para["schemaRef"], "execution_inputs.para")

        for profile_id in ("dss_execution",):
            profile = next(
                item for item in projections["profiles"] if item["id"] == profile_id
            )
            para_input = next(
                item for item in profile["inputs"] if item["id"] == "para"
            )
            para_output = next(
                item for item in profile["projectorOutputs"] if item["id"] == "para"
            )
            self.assertEqual(para_input["schemaRef"], "execution_inputs.para")
            self.assertEqual(para_output["schemaRef"], "execution_inputs.para")

    def test_rejects_invalid_recursive_base_schema_reference(self):
        catalog = self.read("dataframes.json")
        catalog["result_frames"]["harmonic_monitor_save"]["base_schema"] = "result_frames.missing"
        self.write("dataframes.json", catalog)
        self.assert_invalid("unknown base_schema")

    def test_rejects_circular_base_schema_reference(self):
        catalog = self.read("dataframes.json")
        catalog["result_frames"]["harmonic_monitor"]["base_schema"] = "result_frames.harmonic_monitor_save"
        catalog["result_frames"]["harmonic_monitor_save"]["base_schema"] = "result_frames.harmonic_monitor"
        self.write("dataframes.json", catalog)
        self.assert_invalid("circular base_schema")

    def test_rejects_base_schema_that_targets_an_array(self):
        catalog = self.read("dataframes.json")
        catalog["result_frames"]["harmonic_monitor_save"]["base_schema"] = "result_frames.harmonic_monitor.columns"
        self.write("dataframes.json", catalog)
        self.assert_invalid("base_schema.*schema object")

    def test_rejects_base_schema_that_targets_a_nested_field_map(self):
        catalog = self.read("dataframes.json")
        catalog["result_frames"]["harmonic_monitor_save"]["base_schema"] = "frames.bus.required"
        self.write("dataframes.json", catalog)
        self.assert_invalid("base_schema.*<catalogSection>.<schemaName>")

    def test_rejects_strategy_audit_column_order_drift(self):
        catalog = self.read("dataframes.json")
        columns = catalog["qsts_outputs"]["strategy_audit"]["contract"]["columns"]
        columns[0], columns[1] = columns[1], columns[0]
        self.write("dataframes.json", catalog)
        self.assert_invalid("strategy_audit columns differ from strategy_audit_frame")

    def test_rejects_strategy_source_column_order_drift(self):
        catalog = self.read("dataframes.json")
        columns = catalog["qsts_outputs"]["strategy_source"]["contract"]["columns"]
        columns[0], columns[1] = columns[1], columns[0]
        self.write("dataframes.json", catalog)
        self.assert_invalid("strategy_source columns differ from strategy_source_frame")

    def test_rejects_constraint_with_missing_required_field(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_pf"), "ordered_unique_selection")
        del constraint["selector"]
        self.write("study_facades.json", catalog)
        self.assert_invalid("ordered_unique_selection.*selector")

    def test_rejects_constraint_field_with_wrong_type(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_pf"), "ordered_unique_selection")
        constraint["minimum"] = "1"
        self.write("study_facades.json", catalog)
        self.assert_invalid("ordered_unique_selection.*minimum")

    def test_rejects_unknown_constraint_result(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_pf"), "default_results")
        constraint["results"] = ["missing"]
        self.write("study_facades.json", catalog)
        self.assert_invalid("unknown results")

    def test_rejects_unknown_conditional_input(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_qsts"), "conditional_unavailable")
        constraint["when"]["input"] = "missing"
        self.write("study_facades.json", catalog)
        self.assert_invalid("unknown input")

    def test_qsts_trace_availability_uses_enabled_rows(self):
        facades = self.read("study_facades.json")
        schemas = self.read("dataframes.json")
        evaluate = getattr(self.validator, "unavailable_results", None)
        self.assertTrue(callable(evaluate), "catalog 必须提供可供宿主调用的条件参考执行器")
        cases = [
            ("缺省策略表", {}, {"execution_trace"}),
            ("空策略表", {"strategy": []}, {"execution_trace"}),
            ("单行禁用", {"strategy": [{"enabled": False}]}, {"execution_trace"}),
            ("全部禁用", {"strategy": [{"enabled": False}, {"enabled": False}]}, {"execution_trace"}),
            ("单行启用", {"strategy": [{"enabled": True}]}, set()),
            ("缺省 enabled", {"strategy": [{"strategy_dir": "local"}]}, set()),
            ("多行缺省 enabled", {"strategy": [{"strategy_id": "a"}, {"strategy_id": "b"}]}, set()),
            ("混合启用", {"strategy": [{"enabled": False}, {"enabled": True}]}, set()),
        ]
        for function in ("ds_qsts", "ds_radial_qsts", "ds_newton_raphson_qsts"):
            for label, inputs, expected in cases:
                for fault_rows in ([], [{"bus": "load"}]):
                    with self.subTest(function=function, case=label, fault=bool(fault_rows)):
                        actual = evaluate(facades, schemas, function, {"fault": fault_rows, **inputs})
                        self.assertEqual(actual, expected if fault_rows else set())

    def test_standalone_catalog_import_and_condition_execution_without_rust_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            standalone = Path(directory)
            for name in ("validate_catalog.py", "study_facades.json", "dataframes.json"):
                shutil.copy2(CATALOG_DIR / name, standalone / name)
            spec = importlib.util.spec_from_file_location("standalone_catalog", standalone / "validate_catalog.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            facades = module.load_json(standalone / "study_facades.json")
            schemas = module.load_json(standalone / "dataframes.json")
            self.assertEqual(
                module.unavailable_results(facades, schemas, "ds_radial_qsts", {"fault": [{}]}),
                {"execution_trace"},
            )
            self.assertEqual(
                module.unavailable_results(facades, schemas, "ds_radial_qsts", {"fault": [{}], "strategy": [{}]}),
                set(),
            )

    def test_qsts_trace_reference_rejects_invalid_enabled_values(self):
        evaluate = getattr(self.validator, "unavailable_results", None)
        self.assertTrue(callable(evaluate), "catalog 必须提供可供宿主调用的条件参考执行器")
        facades = self.read("study_facades.json")
        schemas = self.read("dataframes.json")
        for rows in ([{"enabled": None}], [{"enabled": "true"}], [{"enabled": 1}],
                     [{"enabled": True}, {"enabled": None}], [{"enabled": True}, {}]):
            with self.subTest(rows=rows), self.assertRaisesRegex(AssertionError, "non-null boolean"):
                evaluate(facades, schemas, "ds_radial_qsts", {"fault": [{}], "strategy": rows})

    def test_rejects_old_study_facade_condition_version(self):
        catalog = self.read("study_facades.json")
        catalog["schema_version"] = 1
        self.write("study_facades.json", catalog)
        self.assert_invalid("study_facades.json must use schema_version 2")

    def test_rejects_invalid_qsts_strategy_exception(self):
        cases = [
            (None, "exactly input and anyEnabledRow"),
            ({"input": "missing", "anyEnabledRow": {"field": "enabled", "default": True}}, "unknown input"),
            ({"input": "strategy", "anyEnabledRow": {"field": "missing", "default": True}}, "unknown field"),
            ({"input": "strategy", "anyEnabledRow": {"field": "strategy_id", "default": True}}, "boolean column"),
            ({"input": "strategy", "anyEnabledRow": {"field": "enabled", "default": "true"}}, "default must be boolean"),
            ({"input": "strategy", "anyEnabledRow": None}, "exactly field and default"),
            ({"input": "strategy", "anyEnabledRow": {"field": "enabled"}}, "exactly field and default"),
            ({"input": "strategy", "anyEnabledRow": {"field": "enabled", "default": True, "unknown": True}}, "exactly field and default"),
            ({"input": "strategy", "anyEnabledRow": {"field": "enabled", "default": True}, "unknown": True}, "exactly input and anyEnabledRow"),
            ({"input": "strategy", "nonEmpty": True}, "exactly input and anyEnabledRow"),
        ]
        for condition, diagnostic in cases:
            with self.subTest(condition=condition):
                catalog = json.loads((CATALOG_DIR / "study_facades.json").read_text(encoding="utf-8"))
                constraint = self.constraint(self.facade(catalog, "ds_radial_qsts"), "conditional_unavailable")
                constraint["unless"] = condition
                self.write("study_facades.json", catalog)
                self.assert_invalid(diagnostic)

    def test_rejects_unknown_result_condition_fields(self):
        for target in ("constraint", "when"):
            with self.subTest(target=target):
                catalog = json.loads((CATALOG_DIR / "study_facades.json").read_text(encoding="utf-8"))
                constraint = self.constraint(self.facade(catalog, "ds_radial_qsts"), "conditional_unavailable")
                (constraint if target == "constraint" else constraint["when"])["unknown"] = True
                self.write("study_facades.json", catalog)
                self.assert_invalid("unknown fields|exactly input and nonEmpty")

    def test_rejects_duplicate_default_constraint(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_radial_pf")
        facade["resultConstraints"].append(copy.deepcopy(self.constraint(facade, "default_results")))
        self.write("study_facades.json", catalog)
        self.assert_invalid("exactly one default_results or fixed_results")

    def test_rejects_fixed_result_binding_count_mismatch(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_wls_se"), "fixed_results")
        constraint["bindingCount"] = 2
        self.write("study_facades.json", catalog)
        self.assert_invalid("fixed_results.*bindingCount")

    def test_rejects_non_boolean_conditional_non_empty(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_qsts"), "conditional_unavailable")
        constraint["when"]["nonEmpty"] = "true"
        self.write("study_facades.json", catalog)
        self.assert_invalid("conditional_unavailable.*nonEmpty")

    def test_rejects_selector_on_non_struct_input(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_qsts"), "ordered_unique_selection")
        constraint["selector"] = "fault.kind"
        self.write("study_facades.json", catalog)
        self.assert_invalid("selector.*Struct input")

    def test_rejects_selector_for_unknown_struct_field(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_pf"), "ordered_unique_selection")
        constraint["selector"] = "para.missing"
        self.write("study_facades.json", catalog)
        self.assert_invalid("selector.*unknown schema field")

    def test_rejects_selector_with_nested_path(self):
        catalog = self.read("study_facades.json")
        constraint = self.constraint(self.facade(catalog, "ds_radial_pf"), "ordered_unique_selection")
        constraint["selector"] = "para.nonexistent.result"
        self.write("study_facades.json", catalog)
        self.assert_invalid("selector.*<structAlias>.<field>")

    def test_rejects_selectable_results_without_selection_constraint(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_radial_pf")
        facade["resultConstraints"] = [
            item for item in facade["resultConstraints"] if item["type"] != "ordered_unique_selection"
        ]
        self.write("study_facades.json", catalog)
        self.assert_invalid("selectable result mode")

    def test_rejects_selection_constraint_with_fixed_results(self):
        catalog = self.read("study_facades.json")
        facade = self.facade(catalog, "ds_wls_se")
        facade["resultConstraints"].insert(
            0,
            {
                "type": "ordered_unique_selection",
                "selector": "para.result",
                "minimum": 1,
                "bindingCount": "selected_result_count",
            },
        )
        self.write("study_facades.json", catalog)
        self.assert_invalid("fixed result mode")

    def test_six_historical_model_schemas_have_complete_contracts(self):
        catalog = self.read("dataframes.json")
        for name in ("fuse", "recloser", "relay", "reactor", "transformer_impedance", "transformer_winding"):
            contract = catalog["frames"][name].get("contract")
            self.assertIsInstance(contract, dict, name)
            self.assertEqual(contract.get("kind"), "model", name)
            self.assertTrue(contract.get("columns"), name)
            self.assertIn("columnPolicy", contract, name)
            self.assertIn("rowCount", contract, name)

    def test_eight_struct_schemas_are_parameter_card_contracts(self):
        catalog = self.read("dataframes.json")
        references = (
            "frames.para",
            "frames.solution",
            "execution_inputs.para",
            "analysis_inputs.dynamic_spec",
            "analysis_inputs.fault_location_para",
            "analysis_inputs.harmonic_para",
            "analysis_inputs.monte_carlo_spec",
            "analysis_inputs.protection_para",
        )
        for reference in references:
            section, name = reference.split(".")
            contract = catalog[section][name]["contract"]
            self.assertEqual(contract["kind"], "struct", reference)
            self.assertIn(contract["rowCount"], ("zero", "one", "zero_or_one"), reference)
            for column in contract["columns"]:
                self.assertEqual(
                    set(column["card"]),
                    {"default", "unit", "range", "enum", "visibleWhen", "enabledWhen"},
                    f"{reference}.{column['name']}",
                )

    def test_non_struct_schemas_do_not_publish_parameter_cards(self):
        catalog = self.read("dataframes.json")
        for section, schemas in catalog.items():
            if not isinstance(schemas, dict):
                continue
            for name, schema in schemas.items():
                if not isinstance(schema, dict) or not isinstance(schema.get("contract"), dict):
                    continue
                contract = schema["contract"]
                if contract.get("kind") == "struct":
                    continue
                for column in contract.get("columns", []):
                    self.assertNotIn("card", column, f"{section}.{name}.{column.get('name')}")

    def test_rejects_parameter_card_on_non_struct_schema(self):
        catalog = self.read("dataframes.json")
        card = copy.deepcopy(catalog["frames"]["para"]["contract"]["columns"][0]["card"])
        catalog["frames"]["bus"]["contract"]["columns"][0]["card"] = card
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"non-Struct schema cannot declare card.*frames\.bus")

    def test_rejects_struct_column_without_complete_parameter_card(self):
        catalog = self.read("dataframes.json")
        del catalog["frames"]["para"]["contract"]["columns"][0]["card"]["range"]
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"Struct card metadata incomplete.*frames\.para")

    def test_contiguous_zero_based_rule_is_published_for_unsigned_fields(self):
        catalog = self.read("dataframes.json")
        for reference, field in (
            ("execution_inputs.execution_epoch", "epoch_index"),
            ("harmonic_snapshot_inputs.snapshot", "snapshot_index"),
        ):
            section, name = reference.split(".")
            rules = catalog[section][name]["contract"]["rules"]
            self.assertIn({"type": "contiguous_zero_based", "field": field}, rules)

    def test_rejects_unknown_machine_rule(self):
        catalog = self.read("dataframes.json")
        catalog["frames"]["bus"]["contract"]["rules"].append({"type": "prose_rule"})
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"unsupported rule type prose_rule.*frames\.bus")

    def test_rejects_malformed_contiguous_zero_based_rule(self):
        catalog = self.read("dataframes.json")
        rule = catalog["harmonic_snapshot_inputs"]["snapshot"]["contract"]["rules"][0]
        rule["start"] = 0
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"contiguous_zero_based.*unknown fields.*start")

    def test_rejects_contiguous_zero_based_rule_on_non_unsigned_field(self):
        catalog = self.read("dataframes.json")
        rule = catalog["harmonic_snapshot_inputs"]["snapshot"]["contract"]["rules"][0]
        rule["field"] = "time_s"
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"contiguous_zero_based.*unsigned integer.*time_s")

    def test_all_facade_result_schemas_resolve_to_complete_dtype_contracts(self):
        dataframes = self.read("dataframes.json")
        facades = self.read("study_facades.json")
        for facade in facades["facades"]:
            for result in facade["results"]:
                columns = self.validator.resolve_contract_columns(dataframes, result["schemaRef"])
                self.assertTrue(columns, result["schemaRef"])
                for column in columns:
                    self.assertIsInstance(column.get("dtype"), str, f"{result['schemaRef']}.{column.get('name')}")
                    self.assertIn("nullable", column, f"{result['schemaRef']}.{column.get('name')}")
                    self.assertIn("unit", column, f"{result['schemaRef']}.{column.get('name')}")

    def test_branch_flow_contract_matches_runtime_schema_through_execution_inheritance(self):
        dataframes = self.read("dataframes.json")
        base = [
            ("branch", "u32", True, False, "not_applicable"),
            ("element", "str", True, True, "not_applicable"),
            ("bus_from", "str", True, False, "not_applicable"),
            ("bus_to", "str", True, False, "not_applicable"),
            ("phase_from", "str", True, False, "not_applicable"),
            ("phase_to", "str", True, False, "not_applicable"),
            ("v_from_re", "f64", True, False, "V"),
            ("v_from_im", "f64", True, False, "V"),
            ("v_to_re", "f64", True, False, "V"),
            ("v_to_im", "f64", True, False, "V"),
            ("i_from_re", "f64", True, False, "A"),
            ("i_from_im", "f64", True, False, "A"),
            ("i_from_mag", "f64", True, False, "A"),
            ("i_to_re", "f64", True, False, "A"),
            ("i_to_im", "f64", True, False, "A"),
            ("i_to_mag", "f64", True, False, "A"),
            ("p_from", "f64", True, False, "W"),
            ("q_from", "f64", True, False, "var"),
            ("p_to", "f64", True, False, "W"),
            ("q_to", "f64", True, False, "var"),
            ("p_loss", "f64", True, False, "W"),
            ("q_loss", "f64", True, False, "var"),
            ("winding_1_phase", "u32", True, True, "not_applicable"),
            ("winding_1_v_re", "f64", True, True, "not_applicable"),
            ("winding_1_v_im", "f64", True, True, "not_applicable"),
            ("winding_1_i_re", "f64", True, True, "not_applicable"),
            ("winding_1_i_im", "f64", True, True, "not_applicable"),
            ("winding_1_tap", "f64", True, True, "not_applicable"),
            ("winding_2_phase", "u32", True, True, "not_applicable"),
            ("winding_2_v_re", "f64", True, True, "not_applicable"),
            ("winding_2_v_im", "f64", True, True, "not_applicable"),
            ("winding_2_i_re", "f64", True, True, "not_applicable"),
            ("winding_2_i_im", "f64", True, True, "not_applicable"),
            ("winding_2_tap", "f64", True, True, "not_applicable"),
        ]
        qsts = [
            ("time", "f64", True, False, "s"),
            ("load_multiplier", "f64", True, False, "pu"),
            ("generation_multiplier", "f64", True, False, "pu"),
        ]
        execution = [
            ("epoch_index", "u64", True, False, "not_applicable"),
            ("solve_event_sequence", "u64", True, False, "not_applicable"),
        ]

        def metadata(reference):
            return [
                (
                    column["name"],
                    column["dtype"],
                    column["required"],
                    column["nullable"],
                    column["unit"],
                )
                for column in self.validator.resolve_contract_columns(dataframes, reference)
            ]

        self.assertEqual(metadata("result_frames.branch_flow"), base)
        self.assertEqual(
            dataframes["qsts_outputs"]["branch_flow"]["base_schema"],
            "result_frames.branch_flow",
        )
        self.assertEqual(metadata("qsts_outputs.branch_flow"), base + qsts)
        self.assertEqual(
            dataframes["execution_outputs"]["branch_flow"]["base_schema"],
            "qsts_outputs.branch_flow",
        )
        self.assertEqual(
            metadata("execution_outputs.branch_flow"),
            base + qsts + execution,
        )

    def test_rejects_undeclared_dtype_with_affected_facade_and_field(self):
        catalog = self.read("dataframes.json")
        catalog["frames"]["bus"]["contract"]["columns"][0]["dtype"] = "decimal128"
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"undeclared dtype decimal128.*frames\.bus\.id.*ds_radial_pf")

    def test_dtype_grammar_declares_runtime_u8_execution_field(self):
        catalog = self.read("dataframes.json")
        self.assertEqual(
            catalog["dtype_grammar"]["primitives"]["u8"],
            {
                "arrow": "UInt8",
                "parquet": "INT32/UINT_8",
                "logical": "Unsigned 8-bit integer",
            },
        )
        target_terminal = next(
            column
            for column in catalog["result_frames"]["execution_trace"]["contract"]["columns"]
            if column["name"] == "target_terminal"
        )
        self.assertEqual(target_terminal["dtype"], "u8")

    def test_rejects_malformed_dtype_expression(self):
        catalog = self.read("dataframes.json")
        catalog["frames"]["bus"]["contract"]["columns"][0]["dtype"] = "list<f64"
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"invalid dtype syntax list<f64.*frames\.bus\.id")

    def test_rejects_base_schema_conflicting_column_override(self):
        catalog = self.read("dataframes.json")
        inherited = catalog["result_frames"]["bus_voltage"]["contract"]["columns"][0].copy()
        catalog["qsts_outputs"]["bus_voltage"]["contract"]["columns"].append(inherited)
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"base_schema column conflict.*qsts_outputs\.bus_voltage.*bus")

    def test_rejects_prose_only_referenced_schema(self):
        catalog = self.read("dataframes.json")
        del catalog["frames"]["relay"]["contract"]
        catalog["frames"]["relay"]["note"] = "See the Rust parser."
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"prose-only or incomplete schema.*frames\.relay.*ds_radial_qsts")

    def test_real_catalog_has_zero_completeness_diagnostics(self):
        dataframes = self.read("dataframes.json")
        facades = self.read("study_facades.json")
        stats = self.validator.validate_catalog_contracts(dataframes, facades)
        self.assertEqual(stats["facades"], len(facades["facades"]))
        self.assertEqual(stats["models"], 105)
        self.assertEqual(stats["structs"], 10)
        self.assertEqual(stats["results"], 136)
        self.assertEqual(stats["diagnostics"], 0)

    def test_rejects_discriminated_schema_without_variants(self):
        catalog = self.read("dataframes.json")
        del catalog["frames"]["relay"]["contract"]["variants"]
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"discriminated schema requires discriminator and non-empty variants.*frames\.relay")

    def test_rejects_variant_with_unknown_field(self):
        catalog = self.read("dataframes.json")
        catalog["analysis_inputs"]["dynamic_event"]["contract"]["variants"][0]["required"].append("missing")
        self.write("dataframes.json", catalog)
        self.assert_invalid(r"variant fault_on references unknown fields.*missing.*dynamic_event")

    def test_display_text_is_not_required_by_schema_execution_contract(self):
        catalog = self.read("dataframes.json")
        catalog["frames"]["bus"]["note"] = "display-only text may change"
        self.write("dataframes.json", catalog)
        with mock.patch.multiple(
            self.validator,
            FUNCTIONS=self.catalog_dir / "functions.json",
            DATAFRAMES=self.catalog_dir / "dataframes.json",
            STUDY_FACADES=self.catalog_dir / "study_facades.json",
            CASE_PROJECTIONS=self.catalog_dir / "case_projections.json",
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(self.validator.main(), 0)


class UnifiedExecutionCatalogTests(unittest.TestCase):
    def test_dynamic_managed_result_selection_matches_declared_bindings(self):
        profile = {"targetFunction": "ds_network_dynamics", "bundleResultMap": {"bus_voltage": "bus_voltage", "monitor": "monitor"}}
        inputs = [{"alias": "para"}]
        left = "[result_bus_voltage, result_monitor]"
        call = left + " = ds_network_dynamics(selected_para);"
        valid = 'selected_para = with_columns(alias("bus_voltage,monitor", result), para);\n' + call
        self.assertTrue(self.validator.managed_call_matches(valid, left, profile, inputs, None))
        for selection in ["bus_voltage", "monitor,bus_voltage", "bus_voltage,unknown"]:
            with self.subTest(selection=selection):
                script = f'selected_para = with_columns(alias("{selection}", result), para);\n' + call
                self.assertFalse(self.validator.managed_call_matches(script, left, profile, inputs, None))
        self.assertFalse(self.validator.managed_call_matches(call, left, profile, inputs, None))

    @classmethod
    def setUpClass(cls):
        cls.validator = load_validator()

    def read(self, name):
        return json.loads((CATALOG_DIR / name).read_text(encoding="utf-8"))

    def test_unified_execution_catalog_has_exact_public_names(self):
        functions = self.read("functions.json")["dsa_functions"]
        execution = [
            item
            for item in functions
            if any("execution_plan" in name or "dss_plan" in name for name in item["names"])
            and not any("harmonic" in name or "dynamic" in name for name in item["names"])
        ]
        self.assertEqual(
            [item["names"] for item in execution],
            [["ds_dss_execution_plan"], ["ds_execution_plan"]],
        )
        self.assertEqual(execution[0]["allowed_arities"], [1, 2])
        self.assertEqual(execution[1]["arity"], 40)
        self.assertEqual(execution[0]["default_result"], "bus_phase")
        self.assertEqual(execution[1]["default_result"], "bus_phase")
        self.assertEqual(execution[0]["results"][-2:], ["island_status", "solve_attempt"])
        self.assertEqual(execution[1]["results"], execution[0]["results"])

    def test_execution_availability_includes_normal_and_algorithm_dependent_route(self):
        functions = self.read("functions.json")
        by_function = {name: item for item in functions["dsa_functions"] for name in item["names"]}
        source = by_function["ds_dss_execution_plan"]["result_availability"]
        target = by_function["ds_execution_plan"]["result_availability"]
        facade = next(item for item in self.read("study_facades.json")["facades"] if item["function"] == "ds_execution_plan")["resultAvailability"]
        self.assertEqual(source, target)
        self.assertEqual(target, facade)
        self.assertNotIn("solverDefault", source)
        self.assertEqual(source["solverWhenOmitted"], {
            "algorithmInput": "para.algorithm", "algorithmNormalization": "trim_ascii_case_insensitive",
            "radial": "radial", "otherwise": "newton",
        })
        for name in ("ordinary", "directFault"):
            self.assertEqual(source[name]["solver"], ["normal", "radial", "newton"])
        for name in ("island_status", "solve_attempt", "authoritativeBuffered"):
            self.assertEqual(source[name]["solver"], ["normal", "newton"])
        self.assertEqual(source["authoritativeBuffered"]["unavailableResults"], ["execution_trace"])

    def test_unified_execution_para_publishes_solver_card(self):
        para = self.read("dataframes.json")["execution_inputs"]["para"]
        columns = {item["name"]: item for item in para["contract"]["columns"]}
        self.assertEqual(para["optional"]["solver"], "str")
        self.assertEqual(columns["solver"], {
            "name": "solver",
            "dtype": "str",
            "required": False,
            "nullable": False,
            "unit": "not_applicable",
            "card": {
                "default": {"state": "omitted"},
                "unit": {"state": "not_applicable"},
                "range": {"state": "not_applicable"},
                "enum": {
                    "state": "values",
                    "values": ["normal", "radial", "newton"],
                    "caseInsensitive": True,
                },
                "visibleWhen": {"state": "always"},
                "enabledWhen": {"state": "always"},
            },
        })

    def test_unified_execution_island_status_matches_psa_schema(self):
        status = self.read("dataframes.json")["execution_outputs"]["island_status"]["contract"]
        expected = [
            ("epoch", "u64", False),
            ("step", "u64", False),
            ("time", "f64", False),
            ("island", "u64", False),
            ("outcome", "str", False),
            ("energized", "bool", False),
            ("converged", "bool", False),
            ("reference_kind", "str", False),
            ("reference_devices", "list<str>", False),
            ("reason", "str", True),
            ("p_limited", "bool", False),
            ("q_limited", "bool", False),
            ("s_limited", "bool", False),
            ("i_limited", "bool", False),
            ("model_identity", "str", True),
        ]
        self.assertEqual(
            [(item["name"], item["dtype"], item["nullable"]) for item in status["columns"]],
            expected,
        )
        self.assertEqual(status["columnPolicy"], {"mode": "closed", "unknownColumns": "forbidden"})
        self.assertEqual(status["stableKeys"], ["epoch", "step", "island"])
        self.assertEqual(status["sortKeys"], ["epoch", "step", "island"])
        self.assertEqual(status["columns"][2]["unit"], "s")
        self.assertIn("psa/src/dsa/parse/dss_import/execution/model.rs", status["source"])

    def test_unified_execution_solve_attempt_matches_public_schema(self):
        attempt = self.read("dataframes.json")["execution_outputs"]["solve_attempt"]["contract"]
        expected = [
            ("epoch", "u64", False),
            ("solve_event_sequence", "u64", False),
            ("step", "u64", False),
            ("time", "f64", False),
            ("outcome", "str", False),
            ("electrical_rows", "str", False),
            ("state_commit", "str", False),
            ("continued", "bool", False),
            ("recovery_mode", "str", False),
            ("continuation_source_epoch", "u64", True),
            ("continuation_source_step", "u64", True),
            ("reason", "str", True),
            ("diagnostic_code", "str", True),
        ]
        self.assertEqual(
            [(item["name"], item["dtype"], item["nullable"]) for item in attempt["columns"]],
            expected,
        )
        self.assertEqual(attempt["stableKeys"], ["epoch", "solve_event_sequence", "step"])
        self.assertEqual(attempt["sortKeys"], ["epoch", "solve_event_sequence", "step"])
        rules = {rule.get("field"): rule for rule in attempt["rules"] if rule["type"] == "enum"}
        self.assertEqual(rules["outcome"]["values"], ["SOLVED", "CLASSIFIED_TERMINAL"])
        self.assertEqual(
            rules["recovery_mode"]["values"],
            ["INITIAL", "CONTINUATION", "REMAPPED_CHECKPOINT", "COLD_START"],
        )

    def test_unified_execution_profile_is_the_only_execution_profile(self):
        profiles = self.read("case_projections.json")["profiles"]
        execution = [item for item in profiles if item["projector"] == "project_dss_execution_plan"]
        self.assertEqual(len(execution), 1)
        profile = execution[0]
        self.assertEqual(profile["id"], "dss_execution")
        self.assertEqual(profile["sourceFunction"], "ds_dss_execution_plan")
        self.assertEqual(profile["targetFunction"], "ds_execution_plan")
        self.assertEqual(profile["defaultResult"], "bus_phase")
        self.assertEqual(profile["frozenInputOverrides"], ["para"])
        self.assertEqual(profile["frozenInputContracts"]["para"]["values"], {
            "solver": "manifest.study.solver: radial|normal|newton-raphson -> radial|newton|newton",
            "line_model": "exact",
            "result": "ordered profile.bundleResultMap(manifest.study.results)",
            "algorithm": "可选的显式算法：current_injection 或 newton；省略时保留逐时段源设置",
            "tol": "可选的显式求解精度：有限正数；由生成器合并到参数表",
        })
        self.assertEqual(profile["frozenInputContracts"]["para"]["optionalColumns"], [
            {"name": "algorithm", "dtype": "str", "rustDtype": "String"},
            {"name": "tol", "dtype": "f64", "rustDtype": "Float64"},
        ])
        self.assertEqual(profile["resultAvailability"]["island_status"], {
            "solver": ["newton"],
            "mode": ["snapshot", "daily", "yearly", "duty", "peakday", "ld1", "ld2"],
            "solveKind": ["SnapshotOrQsts"],
            "buffering": "authoritative",
        })
        self.assertEqual(profile["resultAvailability"]["solve_attempt"], {
            "solver": ["newton"],
            "mode": ["snapshot", "daily", "yearly", "duty", "peakday", "ld1", "ld2"],
            "solveKind": ["SnapshotOrQsts"],
            "buffering": "authoritative",
        })
        self.assertEqual(profile["resultAvailability"]["directFault"]["results"], [
            "bus_voltage", "bus_phase", "branch_flow", "fault_state",
            "execution_trace", "diagnostics", "events",
        ])
        self.assertEqual(
            profile["resultAvailability"]["authoritativeBuffered"]["unavailableResults"],
            ["execution_trace"],
        )

    def test_unified_execution_rejects_non_para_frozen_override(self):
        profile = next(
            item
            for item in self.read("case_projections.json")["profiles"]
            if item["projector"] == "project_dss_execution_plan"
        )
        with self.assertRaisesRegex(AssertionError, "projector-owned alias bus"):
            self.validator.validate_projector_input_overrides(
                "fixture", {"inputs": [{"name": "bus"}]}, profile
            )
        manifest = {"inputs": [{
                "name": "para",
                "path": "inputs/para.parquet",
                "format": "parquet",
                "sha256": "a" * 64,
                "schema_sha256": "5922f11efa74938db8c9776c8844ef1e0aefcb48416195a51d936ad85c4bd7de",
            }]}
        self.validator.validate_projector_input_overrides("fixture", manifest, profile)
        bad_schema = copy.deepcopy(manifest)
        bad_schema["inputs"][0]["schema_sha256"] = "b" * 64
        with self.assertRaisesRegex(AssertionError, "schema hash differs"):
            self.validator.validate_projector_input_overrides("fixture", bad_schema, profile)

        with tempfile.TemporaryDirectory() as directory:
            bundle_dir = Path(directory)
            para_path = bundle_dir / "inputs/para.parquet"
            para_path.parent.mkdir()
            para_path.write_bytes(b"PAR1not-a-parquet-footerPAR1")
            fake = copy.deepcopy(manifest)
            fake["inputs"][0]["sha256"] = hashlib.sha256(para_path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(AssertionError, "invalid Parquet"):
                self.validator.validate_projector_input_overrides(
                    "fixture", fake, profile, bundle_dir
                )
            contents = base64.b64decode(
                "UEFSMRUEFRQVJkwVAhUAAAAotS/9IApRAAAGAAAAcmFkaWFsFQAVEBUiLBUCFRAVBhUGHDYAKAZyYWRpYWwYBnJhZGlhbAAAACi1L/0gCEEAAAIAAAACAQADFQwZNQAGEBkYBnNvbHZlchUMFgIWiAEWrAEmSCYIHDYAKAZyYWRpYWwYBnJhZGlhbAAAFQQVEhUkTBUCFQAAACi1L/0gCUkAAAUAAABleGFjdBUAFRAVIiwVAhUQFQYVBhw2ACgFZXhhY3QYBWV4YWN0AAAAKLUv/SAIQQAAAgAAAAIBAAMVDBk1AAYQGRgKbGluZV9tb2RlbBUMFgIWggEWpgEm2AImmgIcNgAoBWV4YWN0GAVleGFjdAAAFQQVGhUsTBUCFQAAACi1L/0gDWkAAAkAAABidXNfcGhhc2UVABUQFSIsFQIVEBUGFQYcNgAoCWJ1c19waGFzZRgJYnVzX3BoYXNlAAAAKLUv/SAIQQAAAgAAAAIBAAMVDBk1AAYQGRgGcmVzdWx0FQwWAhaaARa+ASb0BCauBBw2ACgJYnVzX3BoYXNlGAlidXNfcGhhc2UAABkRAhkYBnJhZGlhbBkYBnJhZGlhbBUAGRYAABkRAhkYBWV4YWN0GRgFZXhhY3QVABkWAAAZEQIZGAlidXNfcGhhc2UZGAlidXNfcGhhc2UVABkWAAAZHBZIFWwWAAAAGRwW2AIVaBYAAAAZHBb0BBV4FgAAABUCGUxIBHJvb3QVBgAVDCUCGAZzb2x2ZXIlAEwcAAAAFQwlAhgKbGluZV9tb2RlbCUATBwAAAAVDCUCGAZyZXN1bHQlAEwcAAAAFgIZHBk8JvQBHBUMGTUABhAZGAZzb2x2ZXIVDBYCFogBFqwBJkgmCBw2ACgGcmFkaWFsGAZyYWRpYWwAABaMCBUUFuIGFTYAJv4DHBUMGTUABhAZGApsaW5lX21vZGVsFQwWAhaCARamASbYAiaaAhw2ACgFZXhhY3QYBWV4YWN0AAAWoAgVFhaYBxUyACayBhwVDBk1AAYQGRgGcmVzdWx0FQwWAhaaARa+ASb0BCauBBw2ACgJYnVzX3BoYXNlGAlidXNfcGhhc2UAABa2CBUWFsoHFUIAFqQDFgImCBaQBBQAABkcGAxBUlJPVzpzY2hlbWEYnAIvLy8vLzhzQUFBQUVBQUFBOHYvLy94UUFBQUFFQUFFQUFBQUtBQXNBQ0FBS0FBUUErUC8vL3d3QUFBQUlBQWdBQUFBRUFBTUFBQUJnQUFBQU1BQUFBQVFBQUFDWS8vLy9HQUFBQUJBQUFBQUlBQUFBQVJnQUFBQUFBQUNZLy8vL0JnQUFBSEpsYzNWc2RBQUF3UC8vL3hnQUFBQVFBQUFBQ0FBQUFBRVlBQUFBQUFBQXdQLy8vd29BQUFCc2FXNWxYMjF2WkdWc0FBRHMvLy8vTEFBQUFDQUFBQUFZQUFBQUFSZ0FBQkFBRWdBRUFCQUFFUUFJQUFBQURBQUFBQUFBL1AvLy93UUFCQUFHQUFBQWMyOXNkbVZ5QUE9PQAYBlBvbGFycxk8HAAAHAAAHAAAAHMCAABQQVIx"
            )
            para_path.write_bytes(contents)
            verified = copy.deepcopy(manifest)
            verified["inputs"][0]["sha256"] = hashlib.sha256(contents).hexdigest()
            verified["study"] = {
                "kind": "execution_plan",
                "solver": "radial",
                "results": ["voltage"],
            }
            self.validator.validate_projector_input_overrides(
                "fixture", verified, profile, bundle_dir
            )
            wrong_values = copy.deepcopy(verified)
            wrong_values["study"]["solver"] = "newton-raphson"
            with self.assertRaisesRegex(AssertionError, "frozen para values differ"):
                self.validator.validate_projector_input_overrides(
                    "fixture", wrong_values, profile, bundle_dir
                )
            verified["inputs"][0]["sha256"] = "0" * 64
            with self.assertRaisesRegex(AssertionError, "hash is stale"):
                self.validator.validate_projector_input_overrides(
                    "fixture", verified, profile, bundle_dir
                )


if __name__ == "__main__":
    unittest.main()
