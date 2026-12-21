#!/usr/bin/env python3
"""Validate the public RSDss documentation catalogs against the dispatch source."""

import copy
import json
import hashlib
import re
import struct
import math
import itertools
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


# 参考条件执行器可独立分发；导入时不探测 Rust 源码，浅目录也能安全构造校验路径。
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
DOCS = ROOT / "sparrowzz/dss/docs"
FUNCTIONS = DOCS / "catalog/functions.json"
DATAFRAMES = DOCS / "catalog/dataframes.json"
STUDY_FACADES = DOCS / "catalog/study_facades.json"
STUDY_FACADE_SCHEMA_VERSION = 2
CASE_PROJECTIONS = DOCS / "catalog/case_projections.json"
RSSBUNDLES = ROOT / "sparrowzz/dss/rssbundle"
TENSOREVAL = ROOT / "mems/src/bin/tensoreval.rs"
RUNTIME_SRC = TENSOREVAL.parents[1]
TRANSLATE = RUNTIME_SRC / "ml/expr_df/translate.rs"
FRAME_OPS = RUNTIME_SRC / "ml/expr_df/frame_ops.rs"
QSTS_OUTPUT = RUNTIME_SRC / "ml/expr_df/frame_ops/qsts_output.rs"
NATIVE_DSS = RUNTIME_SRC / "ml/expr_df/frame_ops/dsa/native_dss.rs"

RESULT_CONSTANTS = {
    "MOTOR_DYNAMIC_RESULT_NAMES": {"ds_motor_dynamics"},
    "NETWORK_DYNAMIC_RESULT_NAMES_V14": {"ds_network_dynamics", "ds_dss_dynamic_plan"},
    "PROTECTION_COORDINATION_RESULT_NAMES": {"ds_protection_coordination"},
    "DSS_PLAN_RESULT_NAMES": {
        "ds_dss_execution_plan",
        "ds_execution_plan",
    },
    "QSTS_RESULT_NAMES": {"ds_qsts", "ds_radial_qsts", "ds_newton_raphson_qsts"},
    "MONTE_CARLO_RESULT_NAMES": {"ds_monte_carlo"},
    "RESTORE_RESULT_NAMES": {"ds_restore"},
    "HARMONIC_RESULT_NAMES": {"ds_harmonic_study", "ds_harmonic_execution_plan"},
    "FAULT_RESULT_NAMES": {"ds_fault_study"},
    "POWER_FLOW_RESULT_NAMES": {"ds_pf", "ds_radial_pf", "ds_newton_raphson_pf"},
}

NATIVE_DSS_RESULT_CONSTANTS = {
    "HARMONIC_RESULTS": {"ds_dss_harmonic_plan"},
    "AUTO_ADD_RESULTS": {"ds_dss_auto_add"},
    "RELCALC_RESULTS": {"ds_dss_relcalc"},
}

INPUT_KIND_BY_SCHEMA = {
    "frames.para": "struct",
    "frames.solution": "struct",
    "frames.load_shape": "data",
    "frames.shape_assignment": "model",
    "frames.storage_controller": "model",
    "frames.switch_control": "model",
    "analysis_inputs.dynamic_handoff_bus_phase": "data",
    "analysis_inputs.dynamic_handoff_storage_state": "data",
    "analysis_inputs.dynamic_handoff_control_state": "data",
    "analysis_inputs.dynamic_prelude_island_status": "data",
    "analysis_inputs.dynamic_handoff": "data",
    "frames.tcc_curve": "data",
    "frames.fuse": "model",
    "frames.recloser": "model",
    "frames.relay": "model",
    "frames.monitor": "model",
    "frames.energy_meter": "model",
    "frames.fault": "data",
    "frames.strategy": "data",
    "analysis_inputs.state_estimation_measurement": "data",
    "analysis_inputs.monte_carlo_spec": "struct",
    "analysis_inputs.monte_carlo_multipliers": "data",
    "analysis_inputs.protection_fault_case": "data",
    "analysis_inputs.protection_current_sample": "data",
    "analysis_inputs.protection_pair": "data",
    "analysis_inputs.protection_observed_action": "data",
    "analysis_inputs.protection_para": "struct",
    "analysis_inputs.fault_location_measurement": "data",
    "analysis_inputs.fault_location_hypothesis_switch": "data",
    "analysis_inputs.fault_location_hypothesis_line": "data",
    "analysis_inputs.fault_location_para": "struct",
    "analysis_inputs.dynamic_timeline": "data",
    "analysis_inputs.dynamic_event": "data",
    "analysis_inputs.dynamic_spec": "struct",
    "analysis_inputs.harmonic_para": "struct",
    "analysis_inputs.restore_fault": "data",
    "analysis_inputs.dynamic_fault": "data",
}

SUPPORTED_RULE_TYPES = {
    "compare",
    "conditional_compare",
    "conditional_empty_input",
    "conditional_enabled",
    "conditional_ignored",
    "conditional_required",
    "contiguous_zero_based",
    "cross_table_dense_matrix",
    "enum",
    "equal_length",
    "exactly_one_variant",
    "finite",
    "forbidden",
    "length",
    "length_equal",
    "mutually_exclusive",
    "mutually_exclusive_groups",
    "nonnegative",
    "paired_presence",
    "positive",
    "positive_contiguous",
    "range",
    "requires",
    "strictly_increasing",
    "unique",
    "unique_csv_items",
    "unique_items",
}

UNSIGNED_INTEGER_DTYPES = {"u8", "u32", "u64", "u32_semantics"}

QSTS_STRATEGY_RESULT_BUILDERS = {
    "strategy_summary": "strategy_summary_frame",
    "strategy_step": "strategy_step_frame",
    "strategy_audit": "strategy_audit_frame",
    "strategy_source": "strategy_source_frame",
}

QSTS_RESULT_BUILDERS = {
    "storage_state": ("qsts_storage_state_frame", []),
    "storage_controller_state": ("qsts_storage_controller_state_frame", []),
    "switch_control_state": ("qsts_switch_control_state_frame", ["phases", "phase_states"]),
    "fuse_state": ("qsts_fuse_state_frame", ["phases", "phase_states"]),
    "recloser_state": ("qsts_recloser_state_frame", ["phases", "phase_states"]),
    "relay_state": ("qsts_relay_state_frame", ["phases", "phase_states"]),
    "fault_state": ("qsts_fault_state_frame", ["phases"]),
    "execution_trace": ("qsts_execution_trace_frame", []),
}

QSTS_METER_RESULT_BUILDERS = {
    "qsts_monitor": ("psa/src/dsa/monitor_output.rs", "monitor_output_frame"),
    "qsts_monitor_save": ("psa/src/dsa/pf/metering/frames.rs", "monitor_save_frame"),
    "qsts_energy_meter": ("psa/src/dsa/pf/metering/frames.rs", "meter_frame"),
    "qsts_meter_loss_breakdown": ("psa/src/dsa/pf/metering/frames.rs", "meter_loss_frame"),
    "qsts_reliability": ("psa/src/dsa/pf/metering/frames.rs", "reliability_frame"),
    "qsts_meter_zone": ("psa/src/dsa/pf/metering/frames.rs", "meter_zone_frame"),
    "meter_phase_voltage": ("psa/src/dsa/pf/metering/frames.rs", "meter_phase_voltage_frame"),
    "qsts_meter_save": ("psa/src/dsa/pf/metering/frames.rs", "meter_frame"),
    "qsts_load_duration": ("psa/src/dsa/pf/time_series/load_duration.rs", "load_duration_frame"),
}

PSA_RESULT_BUILDERS = {
    "load_state": ("psa/src/dsa/output/power_flow.rs", "load_state_result_df"),
    "generator_state": ("psa/src/dsa/output/device_state.rs", "generator_state_result_df"),
    "branch_flow": ("psa/src/dsa/output/power_flow.rs", "branch_flow_result_df"),
    "source_flow": ("psa/src/dsa/output/power_flow.rs", "source_flow_result_df"),
    "transformer_winding_flow": ("psa/src/dsa/output/power_flow.rs", "transformer_winding_flow_df"),
    "conductor_flow": ("psa/src/dsa/output/line_conductor.rs", "line_conductor_flow_frame"),
    "regulator_state": ("psa/src/dsa/output/device_state.rs", "regulator_state_result_df"),
    "capacitor_state": ("psa/src/dsa/output/device_state.rs", "capacitor_state_result_df"),
    "reactor_state": ("psa/src/dsa/output/device_state.rs", "reactor_state_result_df"),
    "ibr_state": ("psa/src/dsa/output/device_state.rs", "ibr_state_result_df"),
    "gfm_state": ("psa/src/dsa/output/device_state.rs", "gfm_state_result_df"),
    "violations": ("psa/src/dsa/output/power_flow.rs", "violation_result_df"),
    "harmonic_bus_voltage": ("psa/src/dsa/harmonics/api.rs", "bus_voltage_frame"),
    "harmonic_branch_flow": ("psa/src/dsa/harmonics/api.rs", "branch_flow_frame"),
    "harmonic_bus_sequence": ("psa/src/dsa/harmonics/api.rs", "bus_sequence_frame"),
    "harmonic_branch_sequence": ("psa/src/dsa/harmonics/api.rs", "branch_sequence_frame"),
    "harmonic_monitor": ("psa/src/dsa/harmonics/monitor.rs", "monitor_frame"),
    "meter_phase_voltage": ("psa/src/dsa/pf/metering/frames.rs", "meter_phase_voltage_frame"),
}

HARMONIC_EXECUTION_RESULT_COLUMNS = {
    "harmonic_execution_bus_voltage": [
        "bus", "phase", "harmonic", "voltage_mag", "voltage_angle", "thd",
    ],
    "harmonic_execution_branch_flow": [
        "kind", "element", "terminal", "bus", "phase", "harmonic",
        "voltage_re", "voltage_im", "voltage_mag", "voltage_angle",
        "current_re", "current_im", "current_mag", "current_angle", "p", "q",
    ],
    "harmonic_execution_conductor_flow": [
        "element", "kind", "conductor", "terminal_from", "terminal_to",
        "bus_from", "bus_to", "harmonic", "v_from_re", "v_from_im",
        "v_from_mag", "v_to_re", "v_to_im", "v_to_mag", "i_from_re",
        "i_from_im", "i_from_mag", "i_to_re", "i_to_im", "i_to_mag",
    ],
    "harmonic_execution_bus_sequence": [
        "bus", "harmonic", "sequence", "voltage_re", "voltage_im",
        "voltage_mag", "voltage_angle",
    ],
    "harmonic_execution_branch_sequence": [
        "kind", "element", "terminal", "bus", "harmonic", "sequence",
        "voltage_re", "voltage_im", "voltage_mag", "voltage_angle",
        "current_re", "current_im", "current_mag", "current_angle", "p", "q",
    ],
    "harmonic_execution_monitor": [
        "monitor", "harmonic", "mode", "element", "terminal", "phase",
        "channel", "value", "v_re", "v_im", "v_mag", "v_angle_deg",
        "i_re", "i_im", "i_mag", "i_angle_deg", "p", "q", "s_va",
        "s_angle_deg", "p_loss", "q_loss",
    ],
    "harmonic_execution_monitor_save": [
        "save_harmonic", "save_frequency_hz", "monitor", "harmonic", "mode",
        "element", "terminal", "phase", "channel", "value", "v_re", "v_im",
        "v_mag", "v_angle_deg", "i_re", "i_im", "i_mag", "i_angle_deg",
        "p", "q", "s_va", "s_angle_deg", "p_loss", "q_loss",
    ],
}

HARMONIC_EXECUTION_IDENTITY_COLUMNS = [
    "frequency_order", "frequency_hz", "step_index", "time_s",
]


def fail(message):
    raise AssertionError(message)


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"cannot read {path.relative_to(ROOT)}: {error}")


def catalog_dsa_entries(functions):
    by_name = {}  # type: Dict[str, dict]
    duplicates = set()  # type: Set[str]
    for entry in functions["dsa_functions"]:
        for name in entry["names"]:
            if name in by_name:
                duplicates.add(name)
            by_name[name] = entry
    return by_name, duplicates


def expanded_arguments(contract, network_order):
    result = []
    for argument in contract.get("arguments", []):
        if argument == "network[20]":
            result.extend(network_order)
        else:
            result.append(argument)
    return result


def dataframe_study_names(dsa_by_name):
    result = set()
    for name, contract in dsa_by_name.items():
        if not name.startswith("ds_"):
            continue
        arguments = contract.get("arguments", [])
        accepts_location = any("path" in argument or "url" in argument for argument in arguments)
        if accepts_location or name.startswith("ds_dss_") or "_dss_plan" in name:
            continue
        result.add(name)
    return result


def schema_at(dataframes, reference):
    value = dataframes  # type: Any
    for component in reference.split("."):
        if not isinstance(value, dict) or component not in value:
            fail(f"unknown schemaRef {reference}")
        value = value[component]
    if not isinstance(value, (dict, list)):
        fail(f"schemaRef {reference} does not identify a schema object")
    return value


def schema_fields(schema):
    fields = set()
    contract = schema.get("contract") if isinstance(schema, dict) else None
    if isinstance(contract, dict) and isinstance(contract.get("columns"), list):
        fields.update(
            item.get("name")
            for item in contract["columns"]
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        )
    for key in (
        "required",
        "optional",
        "defaults",
        "required_additional",
        "optional_additional",
    ):
        value = schema.get(key) if isinstance(schema, dict) else None
        if isinstance(value, dict):
            fields.update(value)
    if isinstance(schema, dict):
        for key in ("columns", "columns_before_time_metadata", "prefix_columns"):
            value = schema.get(key)
            if isinstance(value, list):
                fields.update(item for item in value if isinstance(item, str))
    return fields


def validate_base_schemas(dataframes):
    references = {}  # type: Dict[str, str]

    def collect(value, path):
        if isinstance(value, dict):
            if "base_schema" in value:
                reference = value["base_schema"]
                if not isinstance(reference, str) or not reference or "." not in reference:
                    fail(f"{path}.base_schema must use a complete catalog path")
                try:
                    target = schema_at(dataframes, reference)
                except AssertionError:
                    fail(f"unknown base_schema {reference} at {path}")
                if not isinstance(target, dict):
                    fail(f"{path}.base_schema must reference a schema object, got {reference}")
                components = reference.split(".")
                if len(components) != 2 or any(not component for component in components):
                    fail(
                        f"{path}.base_schema must use "
                        f"<catalogSection>.<schemaName>, got {reference}"
                    )
                references[path] = reference
            for key, item in value.items():
                collect(item, f"{path}.{key}" if path else key)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                collect(item, f"{path}[{index}]")

    collect(dataframes, "")

    visited = set()  # type: Set[str]
    active = []

    def visit(path):
        if path in active:
            cycle = active[active.index(path) :] + [path]
            fail("circular base_schema reference: " + " -> ".join(cycle))
        if path in visited:
            return
        active.append(path)
        target = references.get(path)
        if target in references:
            visit(target)
        active.pop()
        visited.add(path)

    for path in references:
        visit(path)



_DTYPE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_DTYPE_GENERIC = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)<(.+)>$")


def validate_dtype_grammar(dataframes):
    grammar = dataframes.get("dtype_grammar")
    if not isinstance(grammar, dict) or grammar.get("version") != 1:
        fail("dataframes.dtype_grammar must use version 1")
    for key in ("primitives", "constructors", "semantic_types", "upload_conversions"):
        if not isinstance(grammar.get(key), dict):
            fail(f"dtype_grammar.{key} must be an object")
    names = set(grammar["primitives"]) | set(grammar["semantic_types"])
    if len(names) != len(grammar["primitives"]) + len(grammar["semantic_types"]):
        fail("dtype grammar primitive and semantic names must be disjoint")
    for name, definition in grammar["primitives"].items():
        if not _DTYPE_NAME.fullmatch(name) or not isinstance(definition, dict):
            fail(f"invalid primitive dtype definition {name}")
        for field in ("arrow", "parquet", "logical"):
            if not isinstance(definition.get(field), str) or not definition[field]:
                fail(f"primitive dtype {name} lacks {field}")
    for name, definition in grammar["constructors"].items():
        if not _DTYPE_NAME.fullmatch(name) or not isinstance(definition, dict):
            fail(f"invalid dtype constructor definition {name}")
        if definition.get("arity") != 1:
            fail(f"dtype constructor {name} must declare arity 1")
        for field in ("arrow", "parquet"):
            if not isinstance(definition.get(field), str) or "{element}" not in definition[field]:
                fail(f"dtype constructor {name} lacks a machine {field} template")
        if not isinstance(definition.get("nullableElements"), bool):
            fail(f"dtype constructor {name} must declare nullableElements")
    for name, definition in grammar["semantic_types"].items():
        if not _DTYPE_NAME.fullmatch(name) or not isinstance(definition, dict):
            fail(f"invalid semantic dtype definition {name}")
        if not isinstance(definition.get("accepts"), list) or not definition["accepts"]:
            fail(f"semantic dtype {name} must declare accepted physical dtypes")
        for field in ("canonicalArrow", "canonicalParquet"):
            if not isinstance(definition.get(field), str) or not definition[field]:
                fail(f"semantic dtype {name} lacks {field}")
    return grammar


def parse_dtype(dtype, grammar, location):
    if not isinstance(dtype, str) or not dtype:
        fail(f"{location} dtype must be a non-empty string")
    names = set(grammar["primitives"]) | set(grammar["semantic_types"])
    if dtype in names:
        return
    match = _DTYPE_GENERIC.fullmatch(dtype)
    if match is None:
        if any(token in dtype for token in "<>"):
            fail(f"invalid dtype syntax {dtype} at {location}")
        fail(f"undeclared dtype {dtype} at {location}")
    constructor, inner = match.groups()
    if constructor not in grammar["constructors"]:
        fail(f"undeclared dtype constructor {constructor} at {location}")
    # The grammar is unary. Reject commas and malformed nesting rather than
    # accepting an undocumented multi-argument expression.
    depth = 0
    for char in inner:
        if char == "<":
            depth += 1
        elif char == ">":
            depth -= 1
            if depth < 0:
                fail(f"invalid dtype syntax {dtype} at {location}")
        elif char == "," and depth == 0:
            fail(f"invalid dtype syntax {dtype} at {location}")
    if depth != 0:
        fail(f"invalid dtype syntax {dtype} at {location}")
    parse_dtype(inner, grammar, location)


def _top_level_schema(dataframes, reference):
    components = reference.split(".")
    if len(components) != 2 or any(not component for component in components):
        fail(f"schema reference must use <catalogSection>.<schemaName>, got {reference}")
    schema = schema_at(dataframes, reference)
    if not isinstance(schema, dict):
        fail(f"schemaRef {reference} does not identify a schema object")
    return schema


def resolve_contract_columns(dataframes, reference, active=None):
    active = [] if active is None else active
    if reference in active:
        cycle = active[active.index(reference):] + [reference]
        fail("circular base_schema reference: " + " -> ".join(cycle))
    schema = _top_level_schema(dataframes, reference)
    contract = schema.get("contract")
    if not isinstance(contract, dict):
        fail(f"prose-only or incomplete schema {reference}: missing contract")
    local = contract.get("columns")
    if not isinstance(local, list):
        fail(f"prose-only or incomplete schema {reference}: contract.columns must be a list")
    local_names = []
    for index, column in enumerate(local):
        if not isinstance(column, dict) or not isinstance(column.get("name"), str) or not column["name"]:
            fail(f"{reference}.contract.columns[{index}] must define a name")
        local_names.append(column["name"])
    if len(local_names) != len(set(local_names)):
        fail(f"{reference} contract has duplicate local columns")
    base = schema.get("base_schema")
    if not base:
        return list(local)
    base_columns = resolve_contract_columns(dataframes, base, active + [reference])
    base_names = {column["name"] for column in base_columns}
    conflicts = [name for name in local_names if name in base_names]
    if conflicts:
        fail(f"base_schema column conflict in {reference}: {', '.join(conflicts)}")
    merge = contract.get("baseMerge")
    if not isinstance(merge, dict) or merge.get("override") != "forbidden":
        fail(f"{reference}.contract.baseMerge must forbid overrides")
    order = merge.get("order")
    if order == "base_then_local":
        return base_columns + list(local)
    if order == "local_then_base":
        return list(local) + base_columns
    fail(f"{reference}.contract.baseMerge.order is invalid")


def _facade_references(study_facades):
    direct = {}
    for facade in study_facades["facades"]:
        function = facade["function"]
        for role, entries in (("input", facade["inputs"]), ("result", facade["results"])):
            for entry in entries:
                direct.setdefault(entry["schemaRef"], set()).add((function, role))
    return direct


def _affected_text(affected, reference):
    rows = affected.get(reference, set())
    return ", ".join(sorted(function for function, _ in rows)) or "none"


def _contract_error(affected, reference, detail):
    fail(f"{detail}; schema={reference}; affected facades=[{_affected_text(affected, reference)}]")


def _rule_field_references(rule):
    values = []
    for key in ("field", "left", "rightField", "lengthField"):
        value = rule.get(key)
        if isinstance(value, str):
            values.append(value)
    for key in ("fields", "required", "optional", "enabled"):
        value = rule.get(key)
        if isinstance(value, list):
            values.extend(item for item in value if isinstance(item, str))
    when = rule.get("when")
    if (
        isinstance(when, dict)
        and "input" not in when
        and isinstance(when.get("field"), str)
    ):
        values.append(when["field"])
    return values


def _validate_card(reference, column, all_fields, affected):
    name = column["name"]
    card = column.get("card")
    expected = {"default", "unit", "range", "enum", "visibleWhen", "enabledWhen"}
    if not isinstance(card, dict) or set(card) != expected:
        _contract_error(affected, reference, f"Struct card metadata incomplete at {reference}.{name}")
    default = card["default"]
    if not isinstance(default, dict) or default.get("state") not in {"value", "required", "omitted"}:
        _contract_error(affected, reference, f"invalid default state at {reference}.{name}")
    if default["state"] == "value" and "value" not in default:
        _contract_error(affected, reference, f"default value missing at {reference}.{name}")
    if default["state"] != "value" and "value" in default:
        _contract_error(affected, reference, f"non-value default carries a value at {reference}.{name}")
    for key in ("unit", "range", "enum"):
        value = card[key]
        if not isinstance(value, dict) or value.get("state") not in {"value", "bounded", "values", "not_applicable"}:
            _contract_error(affected, reference, f"invalid {key} metadata at {reference}.{name}")
    bounded = card["range"]
    if bounded["state"] == "bounded":
        for key in ("minimumInclusive", "maximumInclusive"):
            if not isinstance(bounded.get(key), bool):
                _contract_error(affected, reference, f"range {key} missing at {reference}.{name}")
        if "minimum" not in bounded or "maximum" not in bounded:
            _contract_error(affected, reference, f"range bounds missing at {reference}.{name}")
    enum = card["enum"]
    if enum["state"] == "values" and (not isinstance(enum.get("values"), list) or not enum["values"]):
        _contract_error(affected, reference, f"enum values missing at {reference}.{name}")
    for key in ("visibleWhen", "enabledWhen"):
        value = card[key]
        if not isinstance(value, dict) or value.get("state") not in {"always", "condition"}:
            _contract_error(affected, reference, f"invalid {key} at {reference}.{name}")
        if value["state"] == "condition":
            when = value.get("when")
            if not isinstance(when, dict) or when.get("field") not in all_fields:
                _contract_error(affected, reference, f"{key} references unknown field at {reference}.{name}")


def _validate_rule(reference, rule, rule_index, columns_by_name, affected):
    kind = rule.get("type")
    if kind not in SUPPORTED_RULE_TYPES:
        _contract_error(affected, reference, f"unsupported rule type {kind} at rule {rule_index}")
    if kind != "contiguous_zero_based":
        return
    unknown = set(rule) - {"type", "field"}
    if unknown:
        _contract_error(
            affected,
            reference,
            f"contiguous_zero_based rule {rule_index} has unknown fields {sorted(unknown)}",
        )
    field = rule.get("field")
    if not isinstance(field, str) or not field:
        _contract_error(affected, reference, f"contiguous_zero_based rule {rule_index} requires field")
    column = columns_by_name.get(field)
    if column is None:
        _contract_error(
            affected,
            reference,
            f"contiguous_zero_based rule {rule_index} references unknown field {field}",
        )
    if column.get("dtype") not in UNSIGNED_INTEGER_DTYPES:
        _contract_error(
            affected,
            reference,
            f"contiguous_zero_based requires an unsigned integer field, got {field}:{column.get('dtype')}",
        )


def _validate_contract(dataframes, reference, expected_kind, grammar, affected):
    schema = _top_level_schema(dataframes, reference)
    contract = schema.get("contract")
    if not isinstance(contract, dict):
        _contract_error(affected, reference, f"prose-only or incomplete schema {reference}")
    required_contract_fields = {
        "kind", "rowCount", "columnPolicy", "columns", "stableKeys", "sortKeys",
        "columnAliases", "allowedConversions", "rules", "source", "shape"
    }
    missing = required_contract_fields - set(contract)
    if missing:
        _contract_error(affected, reference, f"prose-only or incomplete schema {reference}: missing {sorted(missing)}")
    if contract.get("kind") != expected_kind:
        _contract_error(affected, reference, f"contract kind differs: expected {expected_kind}, got {contract.get('kind')}")
    valid_rows = {"zero", "one", "zero_or_one", "zero_or_more", "one_or_more"}
    if contract.get("rowCount") not in valid_rows:
        _contract_error(affected, reference, f"invalid rowCount {contract.get('rowCount')}")
    policy = contract.get("columnPolicy")
    if not isinstance(policy, dict) or policy.get("mode") not in {"closed", "open", "dynamic"}:
        _contract_error(affected, reference, "columnPolicy must declare closed, open or dynamic mode")
    if policy["mode"] in {"closed", "open"} and policy.get("unknownColumns") not in {"forbidden", "ignored"}:
        _contract_error(affected, reference, "columnPolicy must declare unknownColumns behavior")
    if policy["mode"] == "dynamic" and not isinstance(policy.get("rules"), list):
        _contract_error(affected, reference, "dynamic columnPolicy requires machine rules")
    for key in ("stableKeys", "sortKeys", "allowedConversions", "rules", "source"):
        if not isinstance(contract.get(key), list):
            _contract_error(affected, reference, f"contract.{key} must be a list")
    if not contract["source"] or any(not isinstance(value, str) or not value for value in contract["source"]):
        _contract_error(affected, reference, "contract.source must cite parser, builder or test evidence")
    for source in contract["source"]:
        source_path = source.split("::", 1)[0]
        if "://" not in source_path and not (ROOT / source_path).exists():
            _contract_error(affected, reference, f"contract.source does not exist: {source}")
    if not isinstance(contract.get("columnAliases"), dict):
        _contract_error(affected, reference, "contract.columnAliases must be an object")
    try:
        columns = resolve_contract_columns(dataframes, reference)
    except AssertionError as error:
        _contract_error(affected, reference, str(error))
    if not columns:
        _contract_error(affected, reference, "prose-only or incomplete schema has no resolved columns")
    names = [column["name"] for column in columns]
    columns_by_name = {column["name"]: column for column in columns}
    for index, column in enumerate(columns):
        name = column["name"]
        for key in ("dtype", "required", "nullable", "unit"):
            if key not in column:
                _contract_error(affected, reference, f"column metadata missing {key} at {reference}.{name}")
        if not isinstance(column["required"], bool) or not isinstance(column["nullable"], bool):
            _contract_error(affected, reference, f"required/nullable must be boolean at {reference}.{name}")
        if not isinstance(column["unit"], str) or not column["unit"]:
            _contract_error(affected, reference, f"unit must be explicit at {reference}.{name}")
        try:
            parse_dtype(column["dtype"], grammar, f"{reference}.{name}")
        except AssertionError as error:
            _contract_error(affected, reference, str(error))
        if expected_kind != "struct" and "card" in column:
            _contract_error(
                affected,
                reference,
                f"non-Struct schema cannot declare card at {reference}.{name}",
            )
    for key in ("stableKeys", "sortKeys"):
        unknown = set(contract[key]) - set(names)
        if unknown:
            _contract_error(affected, reference, f"contract.{key} references unknown fields {sorted(unknown)}")
    for alias, canonical in contract["columnAliases"].items():
        if not isinstance(alias, str) or canonical not in names:
            _contract_error(affected, reference, f"column alias {alias} has unknown target {canonical}")
    unknown_conversions = set(contract["allowedConversions"]) - set(grammar["upload_conversions"])
    if unknown_conversions:
        _contract_error(affected, reference, f"unknown upload conversions {sorted(unknown_conversions)}")
    virtual_fields = set()
    discriminator = contract.get("discriminator")
    if isinstance(discriminator, dict) and discriminator.get("synthetic") is True:
        virtual_fields.add(discriminator.get("field"))
    for rule_index, rule in enumerate(contract["rules"]):
        if not isinstance(rule, dict) or not isinstance(rule.get("type"), str):
            _contract_error(affected, reference, f"rule {rule_index} must have a machine type")
        _validate_rule(reference, rule, rule_index, columns_by_name, affected)
        unknown = set(_rule_field_references(rule)) - set(names) - virtual_fields
        if unknown:
            _contract_error(affected, reference, f"rule {rule_index} references unknown fields {sorted(unknown)}")
    if expected_kind == "struct":
        if contract["rowCount"] not in {"zero", "one", "zero_or_one"}:
            _contract_error(affected, reference, "Struct rowCount must be zero, one or zero_or_one")
        for column in columns:
            _validate_card(reference, column, set(names), affected)
    shape = contract.get("shape")
    if shape not in {"uniform", "discriminated"}:
        _contract_error(affected, reference, "contract.shape must be uniform or discriminated")
    discriminator = contract.get("discriminator")
    variants = contract.get("variants")
    if shape == "uniform":
        if discriminator is not None or variants is not None:
            _contract_error(affected, reference, "uniform schema must not declare discriminator or variants")
    else:
        if not isinstance(discriminator, dict) or not isinstance(variants, list) or not variants:
            _contract_error(affected, reference, "discriminated schema requires discriminator and non-empty variants")
        field = discriminator.get("field")
        source = discriminator.get("source")
        if source not in {"column", "presence", "external_struct"}:
            _contract_error(affected, reference, "discriminator.source must be column, presence or external_struct")
        if source == "column" and field not in names:
            _contract_error(affected, reference, f"discriminator references unknown field {field}")
        if source == "presence" and discriminator.get("synthetic") is not True:
            _contract_error(affected, reference, "presence discriminator must be explicitly synthetic")
        if not isinstance(field, str) or not field:
            _contract_error(affected, reference, "discriminator must define a field")
        ids = []
        for variant in variants:
            if not isinstance(variant, dict) or not isinstance(variant.get("id"), str) or not variant["id"]:
                _contract_error(affected, reference, "variant must define a stable id")
            ids.append(variant["id"])
            when = variant.get("when")
            if not isinstance(when, dict) or not any(key in when for key in ("equals", "notEquals", "in", "present")):
                _contract_error(affected, reference, f"variant {variant['id']} lacks a machine when clause")
            present = when.get("present", [])
            if present and (not isinstance(present, list) or any(item not in names for item in present)):
                _contract_error(affected, reference, f"variant {variant['id']} presence discriminator references unknown fields")
            unknown = set(_rule_field_references(variant)) - set(names)
            if unknown:
                _contract_error(affected, reference, f"variant {variant['id']} references unknown fields {sorted(unknown)}")
            for side_schema in variant.get("sideSchemas", []):
                try:
                    _top_level_schema(dataframes, side_schema)
                except AssertionError as error:
                    _contract_error(affected, reference, f"variant {variant['id']} has invalid side schema: {error}")
        if len(ids) != len(set(ids)):
            _contract_error(affected, reference, "variant ids must be unique")
    return columns


def validate_catalog_contracts(dataframes, study_facades, case_projections=None):
    grammar = validate_dtype_grammar(dataframes)
    direct = _facade_references(study_facades)
    affected = {reference: set(rows) for reference, rows in direct.items()}
    # Propagate facade context through every base_schema edge so a low-level
    # diagnostic names each public facade whose effective contract is broken.
    changed = True
    while changed:
        changed = False
        for reference, rows in list(affected.items()):
            schema = _top_level_schema(dataframes, reference)
            base = schema.get("base_schema")
            if base:
                before = len(affected.setdefault(base, set()))
                affected[base].update(rows)
                changed |= len(affected[base]) != before
    model_refs = {entry["schemaRef"] for facade in study_facades["facades"] for entry in facade["inputs"] if entry["inputKind"] == "model"}
    data_refs = {entry["schemaRef"] for facade in study_facades["facades"] for entry in facade["inputs"] if entry["inputKind"] == "data"}
    struct_refs = {entry["schemaRef"] for facade in study_facades["facades"] for entry in facade["inputs"] if entry["inputKind"] == "struct"}
    result_refs = {entry["schemaRef"] for facade in study_facades["facades"] for entry in facade["results"]}
    expected = {}
    for kind, refs in (("model", model_refs), ("data", data_refs), ("struct", struct_refs), ("result", result_refs)):
        for reference in refs:
            if reference in expected and expected[reference] != kind:
                _contract_error(affected, reference, f"schema used as both {expected[reference]} and {kind}")
            expected[reference] = kind
    if case_projections is not None:
        for profile in expand_case_projection_profiles(case_projections, study_facades).values():
            for output in profile.get("projectorOutputs", []):
                reference = output["schemaRef"]
                kind = output["inputKind"]
                affected.setdefault(reference, set()).add((profile["sourceFunction"], "projector output"))
                if reference in expected and expected[reference] != kind:
                    _contract_error(affected, reference, f"schema used as both {expected[reference]} and {kind}")
                expected[reference] = kind
    # Include base schemas using the consuming schema kind; incompatible use is rejected.
    queue = list(expected)
    while queue:
        reference = queue.pop()
        schema = _top_level_schema(dataframes, reference)
        base = schema.get("base_schema")
        if not base:
            continue
        kind = expected[reference]
        if base in expected and expected[base] != kind:
            _contract_error(affected, base, f"base schema kind conflict {expected[base]} versus {kind}")
        if base not in expected:
            expected[base] = kind
            queue.append(base)
    def inheritance_depth(reference, active=None):
        active = set() if active is None else active
        if reference in active:
            return 0
        base = _top_level_schema(dataframes, reference).get("base_schema")
        return 0 if not base else 1 + inheritance_depth(base, active | {reference})

    # Validate roots before derived contracts so an invalid shared base is
    # diagnosed at its authoritative schema and names every affected facade.
    for reference in sorted(expected, key=lambda value: (inheritance_depth(value), value)):
        _validate_contract(dataframes, reference, expected[reference], grammar, affected)
    return {
        "facades": len(study_facades["facades"]),
        "models": len(model_refs),
        "data": len(data_refs),
        "structs": len(struct_refs),
        "results": len(result_refs),
        "resolvedResults": len({reference for reference, kind in expected.items() if kind == "result"}),
        "diagnostics": 0,
    }

def validate_result_constraints(function, facade, dataframes, result_names, recommended):
    constraints = facade.get("resultConstraints")
    if not isinstance(constraints, list) or not constraints:
        fail(f"{function} must define resultConstraints")

    inputs = facade["inputs"]
    inputs_by_id = {item["id"]: item for item in inputs}
    inputs_by_alias = {item["alias"]: item for item in inputs}
    defaults = []
    selection_count = 0

    def result_list(constraint, kind):
        results = constraint.get("results")
        if not isinstance(results, list) or not results:
            fail(f"{function} {kind}.results must be a non-empty list")
        if any(not isinstance(name, str) or not name for name in results):
            fail(f"{function} {kind}.results must contain non-empty strings")
        if len(results) != len(set(results)):
            fail(f"{function} {kind}.results must be unique")
        unknown = set(results) - set(result_names)
        if unknown:
            fail(f"{function} {kind} references unknown results {sorted(unknown)}")
        return results

    for index, constraint in enumerate(constraints):
        if not isinstance(constraint, dict):
            fail(f"{function} resultConstraints[{index}] must be an object")
        kind = constraint.get("type")
        if not isinstance(kind, str):
            fail(f"{function} resultConstraints[{index}].type must be a string")

        if kind == "ordered_stage_selection":
            selection_count += 1
            if function != "ds_study_sequence" or constraint.get("selector") != "sequence_request.result" or constraint.get("stageField") != "study_index":
                fail(f"{function} invalid ordered stage selection")
            if constraint.get("minimum") != 1 or constraint.get("bindingCount") != "selected_result_count":
                fail(f"{function} invalid ordered stage selection binding count")
        elif kind == "ordered_unique_selection":
            selection_count += 1
            selector = constraint.get("selector")
            if not isinstance(selector, str) or not selector.strip() or "." not in selector:
                fail(f"{function} ordered_unique_selection.selector must be a dotted string")
            minimum = constraint.get("minimum")
            if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 1:
                fail(f"{function} ordered_unique_selection.minimum must be an integer >= 1")
            if constraint.get("bindingCount") != "selected_result_count":
                fail(
                    f"{function} ordered_unique_selection.bindingCount "
                    "must equal selected_result_count"
                )
            components = selector.split(".")
            if len(components) != 2 or any(not component for component in components):
                fail(
                    f"{function} ordered_unique_selection selector must use "
                    "<structAlias>.<field>"
                )
            selector_input = inputs_by_alias.get(components[0])
            if selector_input is None or selector_input["inputKind"] != "struct":
                fail(
                    f"{function} ordered_unique_selection selector must start with a Struct input alias"
                )
            selector_schema = schema_at(dataframes, selector_input["schemaRef"])
            if components[-1] not in schema_fields(selector_schema):
                fail(
                    f"{function} ordered_unique_selection selector has unknown schema field "
                    f"{components[-1]}"
                )
        elif kind == "default_results":
            defaults.append(kind)
            selected = result_list(constraint, kind)
            if not set(selected).issubset(recommended):
                fail(f"{function} recommended results do not include its default result set")
        elif kind == "fixed_results":
            defaults.append(kind)
            selected = result_list(constraint, kind)
            binding_count = constraint.get("bindingCount")
            if isinstance(binding_count, bool) or not isinstance(binding_count, int):
                fail(f"{function} fixed_results.bindingCount must be an integer")
            if binding_count != len(selected):
                fail(
                    f"{function} fixed_results.bindingCount must equal its result count "
                    f"{len(selected)}"
                )
            if selected != result_names:
                fail(f"{function} fixed_results must equal the facade result list")
            if not set(selected).issubset(recommended):
                fail(f"{function} recommended results do not include its fixed result set")
        elif kind == "conditional_unavailable":
            unknown = set(constraint) - {"type", "result", "when", "unless"}
            if unknown:
                fail(f"{function} conditional_unavailable has unknown fields {sorted(unknown)}")
            result = constraint.get("result")
            if not isinstance(result, str) or not result:
                fail(f"{function} conditional_unavailable.result must be a non-empty string")
            if result not in result_names:
                fail(f"{function} conditional_unavailable references unknown result {result}")
            when = constraint.get("when")
            if not isinstance(when, dict):
                fail(f"{function} conditional_unavailable.when must be an object")
            if set(when) != {"input", "nonEmpty"}:
                fail(f"{function} conditional_unavailable.when must contain exactly input and nonEmpty")
            input_id = when.get("input")
            if not isinstance(input_id, str) or not input_id:
                fail(f"{function} conditional_unavailable.when.input must be a non-empty string")
            if input_id not in inputs_by_id:
                fail(f"{function} conditional_unavailable references unknown input {input_id}")
            if not isinstance(when.get("nonEmpty"), bool):
                fail(f"{function} conditional_unavailable.when.nonEmpty must be boolean")
            if "unless" in constraint:
                unless = constraint["unless"]
                if not isinstance(unless, dict) or set(unless) != {"input", "anyEnabledRow"}:
                    fail(f"{function} conditional_unavailable.unless must contain exactly input and anyEnabledRow")
                unless_input = unless["input"]
                if not isinstance(unless_input, str) or unless_input not in inputs_by_id:
                    fail(f"{function} conditional_unavailable.unless references unknown input {unless_input}")
                predicate = unless["anyEnabledRow"]
                if not isinstance(predicate, dict) or set(predicate) != {"field", "default"}:
                    fail(f"{function} anyEnabledRow must contain exactly field and default")
                if not isinstance(predicate["default"], bool):
                    fail(f"{function} anyEnabledRow.default must be boolean")
                schema = schema_at(dataframes, inputs_by_id[unless_input]["schemaRef"])
                columns = {column["name"]: column for column in schema["contract"]["columns"]}
                field = predicate["field"]
                if not isinstance(field, str) or field not in columns:
                    fail(f"{function} anyEnabledRow references unknown field {field}")
                if columns[field]["dtype"] != "bool":
                    fail(f"{function} anyEnabledRow.field must reference a boolean column")
        else:
            fail(f"{function} has unknown result constraint {kind}")

    if len(defaults) != 1:
        fail(f"{function} must define exactly one default_results or fixed_results constraint")
    if defaults[0] == "default_results" and selection_count != 1:
        fail(
            f"{function} selectable result mode requires exactly one "
            "ordered_unique_selection and one default_results constraint"
        )
    if defaults[0] == "fixed_results" and selection_count != 0:
        fail(
            f"{function} fixed result mode requires exactly one fixed_results constraint "
            "and no ordered_unique_selection"
        )


def unavailable_results(study_facades, dataframes, function, input_rows):
    """供宿主使用的结果条件参考执行器；输入为按输入 id 索引的行字典列表。

    调用方须先按 DataFrame schema 校验完整输入；此处仅执行结果可用性条件，
    并拒绝启用列中的 null、非布尔值和不齐全的行。它不替代求解器或输入校验器。
    """
    if study_facades.get("schema_version") != STUDY_FACADE_SCHEMA_VERSION:
        fail("study_facades.json must use schema_version 2")
    facade = next((item for item in study_facades["facades"] if item["function"] == function), None)
    if facade is None:
        fail(f"unknown study facade function {function}")
    names = [item["name"] for item in facade["results"]]
    recommended = {item["name"] for item in facade["results"] if item.get("recommended")}
    validate_result_constraints(function, facade, dataframes, names, recommended)

    def rows_for(input_id):
        rows = input_rows.get(input_id, [])
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            fail(f"{function} input {input_id} must be a list of row objects")
        return rows

    unavailable = set()
    for constraint in facade["resultConstraints"]:
        if constraint["type"] != "conditional_unavailable":
            continue
        when = constraint["when"]
        matches = bool(rows_for(when["input"])) == when["nonEmpty"]
        excepted = False
        if "unless" in constraint:
            unless = constraint["unless"]
            rows = rows_for(unless["input"])
            predicate = unless["anyEnabledRow"]
            field = predicate["field"]
            has_column = any(field in row for row in rows)
            values = [row.get(field) for row in rows] if has_column else [predicate["default"]] * len(rows)
            if any(not isinstance(value, bool) for value in values):
                fail(f"{function} {unless['input']}.{field} must contain non-null boolean values in every row")
            excepted = any(values)
        if matches and not excepted:
            unavailable.add(constraint["result"])
    return unavailable


def validate_ignored_parameters(function, facade, dataframes):
    """检查门面声明的忽略字段，保留既有 Struct 和结果选择合同。"""
    ignored = facade.get("ignoredParameters", {})
    if not isinstance(ignored, dict):
        fail(f"{function} ignoredParameters must be an object")
    inputs_by_id = {item["id"]: item for item in facade["inputs"]}
    selectors = {constraint.get("selector") for constraint in facade.get("resultConstraints", [])
        if isinstance(constraint.get("selector"), str)}
    for input_id, fields in ignored.items():
        item = inputs_by_id.get(input_id)
        if item is None:
            fail(f"{function} ignoredParameters has unknown input {input_id}")
        if item["inputKind"] != "struct":
            fail(f"{function} ignoredParameters requires a Struct input: {input_id}")
        if not isinstance(fields, list) or any(not isinstance(field, str) or not field.strip() for field in fields):
            fail(f"{function} ignoredParameters.{input_id} must be an array of non-empty field names")
        if len(fields) != len(set(fields)):
            fail(f"{function} ignoredParameters.{input_id} has duplicate field names")
        known = {column["name"] for column in resolve_contract_columns(dataframes, item["schemaRef"])}
        for field in fields:
            if field not in known:
                fail(f"{function} ignoredParameters.{input_id} has unknown field {field}")
            if {f"{input_id}.{field}", f"{item['alias']}.{field}"} & selectors:
                fail(f"{function} ignoredParameters.{input_id}.{field} conflicts with a result selector")


def validate_study_facades(functions, dataframes, study_facades, dsa_by_name):
    if study_facades.get("schema_version") != STUDY_FACADE_SCHEMA_VERSION:
        fail("study_facades.json must use schema_version 2")
    semantics = study_facades.get("input_kind_semantics")
    if not isinstance(semantics, dict) or set(semantics) != {"model", "data", "struct"}:
        fail("study_facades input_kind_semantics must define model, data and struct")
    facades = study_facades.get("facades")
    if not isinstance(facades, list):
        fail("study_facades.facades must be a list")

    facade_ids = [facade.get("id") for facade in facades]
    facade_functions = [facade.get("function") for facade in facades]
    if any(not isinstance(value, str) or not value for value in facade_ids):
        fail("every study facade must have a non-empty string id")
    if len(facade_ids) != len(set(facade_ids)):
        fail("study facade ids must be unique")
    if len(facade_functions) != len(set(facade_functions)):
        fail("each DataFrame study function must have its own facade")

    expected_functions = dataframe_study_names(dsa_by_name)
    actual_functions = set(facade_functions)
    if actual_functions != expected_functions:
        fail(
            "study facade function mismatch: "
            f"missing={sorted(expected_functions - actual_functions)}, "
            f"extra={sorted(actual_functions - expected_functions)}"
        )

    network_order = functions["network_argument_order"]
    for facade in facades:
        function = facade["function"]
        if function.startswith("import_") or "_dss_plan" in function or function.startswith("ds_dss_"):
            fail(f"path, URL or import facade is forbidden: {function}")
        contract = dsa_by_name.get(function)
        if contract is None:
            fail(f"unknown study facade function {function}")
        if any("path" in argument or "url" in argument for argument in contract.get("arguments", [])):
            fail(f"location-based function entered study facade catalog: {function}")
        for field in ("family", "title", "description"):
            if not isinstance(facade.get(field), str) or not facade[field].strip():
                fail(f"{function} must define a non-empty {field}")
        if not isinstance(facade.get("differences"), list) or not facade["differences"]:
            fail(f"{function} must explain its differences")

        expected_arguments = expanded_arguments(contract, network_order)
        inputs = facade.get("inputs")
        if not isinstance(inputs, list):
            fail(f"{function}.inputs must be a list")
        canonical_arity = contract.get("arity", contract.get("complete_arity"))
        if canonical_arity != len(inputs):
            fail(f"{function} arity differs: catalog={canonical_arity}, facade={len(inputs)}")
        positions = [item.get("position") for item in inputs]
        if positions != list(range(1, len(inputs) + 1)):
            fail(f"{function} input positions must be contiguous from 1")
        aliases = [item.get("alias") for item in inputs]
        if len(aliases) != len(set(aliases)) or any(not isinstance(value, str) or not value for value in aliases):
            fail(f"{function} input aliases must be non-empty and unique")
        input_ids = [item.get("id") for item in inputs]
        if input_ids != expected_arguments:
            fail(f"{function} input ids differ: expected={expected_arguments}, facade={input_ids}")
        if "network[20]" in contract.get("arguments", []):
            if input_ids[:20] != network_order or "network[20]" in input_ids:
                fail(f"{function} must expand network[20] in canonical order")
        if len(input_ids) != len(set(input_ids)) or any(not isinstance(value, str) or not value for value in input_ids):
            fail(f"{function} input ids must be non-empty and unique")
        for item in inputs:
            missing = {"id", "alias", "inputKind", "schemaRef", "required", "position", "description"} - set(item)
            if missing:
                fail(f"{function} input {item.get('id')} lacks fields {sorted(missing)}")
            if item["inputKind"] not in {"model", "data", "struct"}:
                fail(f"{function}.{item['id']} has invalid inputKind {item['inputKind']}")
            expected_kind = INPUT_KIND_BY_SCHEMA.get(item["schemaRef"])
            if item["schemaRef"].startswith("frames.") and item["schemaRef"].split(".", 1)[1] in network_order:
                expected_kind = "model"
            if item["schemaRef"].startswith("execution_inputs."):
                schema_name = item["schemaRef"].split(".", 1)[1]
                expected_kind = (
                    "struct"
                    if schema_name == "para"
                    else (
                        "model"
                        if schema_name in set(network_order) | {
                            "shape_assignment", "storage_controller", "switch_control",
                            "fuse", "recloser", "relay", "monitor", "energy_meter",
                        }
                        else "data"
                    )
                )
            if item["schemaRef"] == "harmonic_execution_inputs.monitor":
                expected_kind = "model"
            if item["schemaRef"] in {
                "harmonic_execution_inputs.frequency_axis",
                "harmonic_execution_inputs.frequency_spectrum",
            }:
                expected_kind = "data"
            if item["schemaRef"] == "harmonic_execution_inputs.plan":
                expected_kind = "struct"
            if item["schemaRef"].startswith("harmonic_snapshot_inputs."):
                expected_kind = (
                    "data"
                    if item["schemaRef"] == "harmonic_snapshot_inputs.snapshot"
                    else "model"
                )
            if item["schemaRef"].startswith("sequence_inputs."):
                schema_name = item["schemaRef"].split(".", 1)[1]
                expected_kind = ("struct" if schema_name == "para" else
                    "model" if schema_name in set(network_order) | {
                        "shape_assignment", "storage_controller", "switch_control",
                        "fuse", "recloser", "relay", "monitor", "energy_meter",
                    } else "data")
            if expected_kind is None:
                fail(f"{function}.{item['id']} has no audited inputKind for {item['schemaRef']}")
            if item["inputKind"] != expected_kind:
                fail(
                    f"{function}.{item['id']} inputKind differs for {item['schemaRef']}: "
                    f"expected={expected_kind}, facade={item['inputKind']}"
                )
            if item["required"] is not True:
                fail(f"{function}.{item['id']} is positional and must set required=true")
            if not isinstance(item["description"], str) or not item["description"].strip():
                fail(f"{function}.{item['id']} must have a description")
            schema_at(dataframes, item["schemaRef"])

        expected_results = contract.get("results", contract.get("returns"))
        results = facade.get("results")
        if not isinstance(results, list):
            fail(f"{function}.results must be a list")
        names = [item.get("name") for item in results]
        if names != expected_results:
            fail(f"{function} results differ: expected={expected_results}, facade={names}")
        result_ids = [item.get("id") for item in results]
        if len(result_ids) != len(set(result_ids)) or any(not isinstance(value, str) or not value for value in result_ids):
            fail(f"{function} result ids must be non-empty and unique")
        recommended = set()
        for item in results:
            missing = {"id", "name", "schemaRef", "description", "recommended"} - set(item)
            if missing:
                fail(f"{function} result {item.get('id')} lacks fields {sorted(missing)}")
            if item["recommended"] is not True and item["recommended"] is not False:
                fail(f"{function}.{item['id']} recommended must be boolean")
            if item["recommended"]:
                recommended.add(item["name"])
            if not isinstance(item["description"], str) or not item["description"].strip():
                fail(f"{function}.{item['id']} must have a description")
            schema_at(dataframes, item["schemaRef"])
        if not recommended:
            fail(f"{function} must recommend at least one result")
        for alias in sorted(set(aliases) & set(names)):
            fail(f"{function} input alias {alias} collides with a result name")

        validate_result_constraints(function, facade, dataframes, names, recommended)
        validate_ignored_parameters(function, facade, dataframes)

    by_function = {facade["function"]: facade for facade in facades}
    for group in [
        ("ds_pf", "ds_radial_pf", "ds_newton_raphson_pf"),
        ("ds_qsts", "ds_radial_qsts", "ds_newton_raphson_qsts"),
        ("ds_wls_se", "ds_mnmr_se", "ds_mce_se"),
        ("ds_network_dynamics", "ds_motor_dynamics"),
    ]:
        if len({by_function[name]["id"] for name in group}) != len(group):
            fail(f"related algorithms must remain separate facades: {group}")


def validate_study_sequence_catalog(functions, dataframes, study_facades, case_projections):
    """Audit the fixed physical ABI and family-specific public selector mapping."""
    profile = next((p for p in case_projections["profiles"] if p["id"] == "dss_study_sequence_v1"), None)
    facade = next((f for f in study_facades["facades"] if f["function"] == "ds_study_sequence"), None)
    if profile is None or facade is None:
        fail("missing study sequence v1 profile/facade")
    source = (ROOT / "psa/src/dsa/parse/dss_sequence_schema.rs").read_text()
    schemas = re.findall(r'\(\s*"([^"\n]+)",\s*&\[(.*?)\],?\s*\)', source, re.S)
    renamed = {"transition": "sequence_transition", "request": "sequence_request",
        "diagnostic": "sequence_diagnostic", "monitor": "harmonic_monitor",
        "snapshot": "harmonic_snapshot", "epoch": "execution_epoch",
        "setting": "execution_setting", "mutation": "execution_mutation", "event": "execution_event"}
    expected = [name.split(".")[1] if "." in name else renamed.get(name, name) for name, _ in schemas]
    contract = next(c for c in functions["dsa_functions"] if "ds_study_sequence" in c["names"])
    if len(schemas) != 48 or contract.get("arity") != 48 or contract["arguments"] != expected:
        fail("study sequence fixed v1 arity/order differs")
    for owner in (facade, profile):
        inputs = owner["inputs"]
        if [item["id"] for item in inputs] != expected:
            fail("study sequence fixed v1 input order differs")
        for item, (name, body) in zip(inputs, schemas):
            reference = "sequence_inputs." + item["id"]
            if item["schemaRef"] != reference:
                fail("study sequence fixed input schema differs at " + item["id"])
            columns = resolve_contract_columns(dataframes, reference)
            if item["id"] == "para":
                optional = {c["name"]: c["dtype"] for c in columns if not c["required"]}
                if optional != {"solver": "str", "algorithm": "str", "max_iter": "u32", "max_control_iter": "u32", "tol": "f64"}:
                    fail("study sequence optional power-flow parameters differ")
                columns = [c for c in columns if c["required"]]
            actual = [(c["name"], c["dtype"]) for c in columns]
            physical = re.findall(r'\("([^\"]+)", "([^\"]+)"\)', body)
            if actual != physical:
                fail("study sequence physical schema differs at " + reference)
    frame_ops = FRAME_OPS.read_text()
    execution = [n for n in result_constant(frame_ops, "DSS_PLAN_RESULT_NAMES") if n not in {"execution_trace", "diagnostics", "events", "island_status", "solve_attempt"}]
    harmonic = result_constant(frame_ops, "HARMONIC_RESULT_NAMES")
    expected_results = (["execution." + n for n in execution] + ["fault_study.fault_result"] +
                        ["harmonic." + n for n in harmonic] + ["study_status"])
    if [r["name"] for r in facade["results"]] != expected_results:
        fail("study sequence results must cover every typed result family")
    for item in facade["results"]:
        schema_at(dataframes, item["schemaRef"])
        name = item["name"]
        if name == "study_status":
            expected_ref = "result_frames.sequence_status"
            template = "study_status"
        else:
            family, public = name.split(".", 1)
            expected_ref = ("execution_outputs." + public if family == "execution" else
                            "result_frames.fault" if family == "fault_study" else
                            "result_frames.harmonic_execution_" + public)
            template = "<index>." + public
        if item["schemaRef"] != expected_ref or item.get("selectorTemplate") != template:
            fail("study sequence result schema/selector mapping differs at " + name)
    if profile["results"] != facade["results"]:
        fail("study sequence profile results differ from facade")


def expand_case_projection_profiles(case_projections, study_facades):
    profiles = {profile["id"]: copy.deepcopy(profile) for profile in case_projections["profiles"]}
    aliases = case_projections.get("profileAliases", {})
    facades = {facade["function"]: facade for facade in study_facades["facades"]}
    for alias, definition in aliases.items():
        if (
            not isinstance(alias, str)
            or not alias
            or alias in profiles
            or not isinstance(definition, dict)
            or set(definition) != {"base", "contract", "projectorOutputExtensions"}
            or definition.get("base") not in profiles
            or definition.get("contract") != "current_facade"
        ):
            fail(f"invalid current-facade case projection alias {alias}")
        base = profiles[definition["base"]]
        facade = facades.get(base.get("targetFunction"))
        if facade is None:
            fail(f"current-facade case projection alias {alias} has no target facade")
        base_inputs = base.get("inputs")
        if not isinstance(base_inputs, list) or facade["inputs"][:len(base_inputs)] != base_inputs:
            fail(f"current-facade case projection alias {alias} base inputs are not a facade prefix")
        missing_inputs = facade["inputs"][len(base_inputs):]
        expected_extensions = [
            {
                "id": item["id"],
                "alias": item["alias"],
                "inputKind": item["inputKind"],
                "schemaRef": item["schemaRef"],
                "required": item["required"],
                "position": item["position"],
                "disposition": "facade_input",
                "targetInput": item["id"],
            }
            for item in missing_inputs
        ]
        if definition["projectorOutputExtensions"] != expected_extensions:
            fail(f"current-facade case projection alias {alias} projector extensions differ from the facade tail")
        outputs = base.get("projectorOutputs")
        if not isinstance(outputs, list):
            fail(f"current-facade case projection alias {alias} base has no projector outputs")
        diagnostics = [output for output in outputs if output.get("disposition") == "diagnostic"]
        facade_outputs = [output for output in outputs if output.get("disposition") != "diagnostic"]
        if len(diagnostics) != 1 or outputs[-1] != diagnostics[0]:
            fail(f"current-facade case projection alias {alias} requires one trailing diagnostic output")
        diagnostic = copy.deepcopy(diagnostics[0])
        diagnostic["position"] = len(facade["inputs"]) + 1
        profile = copy.deepcopy(base)
        profile["id"] = alias
        profile["inputs"] = copy.deepcopy(facade["inputs"])
        profile["results"] = copy.deepcopy(facade["results"])
        result_names = [result["name"] for result in facade["results"]]
        profile["sourceResults"] = result_names
        profile["resultMap"] = {name: name for name in result_names}
        profile["bundleResultMap"] = {name: name for name in result_names}
        profile["projectorOutputs"] = facade_outputs + copy.deepcopy(expected_extensions) + [diagnostic]
        profiles[alias] = profile
    return profiles


def validate_case_projections(case_projections, study_facades, dataframes, dsa_by_name, frame_ops, translate):
    if case_projections.get("schema_version") != 2:
        fail("case_projections.json must use schema_version 2")
    profiles = case_projections.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        fail("case_projections.profiles must be a non-empty list")
    facade_by_function = {facade["function"]: facade for facade in study_facades["facades"]}
    profile_aliases = case_projections.get("profileAliases", {})
    if not isinstance(profile_aliases, dict):
        fail("case_projections.profileAliases must be an object")
    expected_sources = {
        "ds_pf",
        "ds_radial_pf",
        "ds_newton_raphson_pf",
        "ds_dss_execution_plan",
        "ds_dss_fault_study",
        "ds_dss_harmonic_plan",
        "ds_dss_dynamic_plan",
        "ds_dss_auto_add",
        "ds_dss_relcalc",
        "ds_dss_study_sequence",
    }
    ids = [profile.get("id") for profile in profiles]
    sources = [profile.get("sourceFunction") for profile in profiles]
    if any(not isinstance(value, str) or not value for value in ids) or len(ids) != len(set(ids)):
        fail("case projection profile ids must be non-empty and unique")
    if len(sources) != len(set(sources)):
        # 显式调用方请求只改变导入器和身份，复用完整执行计划契约。
        execution = [profile for profile in profiles if profile.get("sourceFunction") == "ds_dss_execution_plan"]
        original = next((profile for profile in execution if profile.get("id") == "dss_execution"), None)
        expected = []
        for identity, projector in [("dss_execution", "project_dss_execution_plan"),
                                    ("dss_snapshot_execution", "project_dss_snapshot_execution_plan"),
                                    ("dss_requested_execution", "project_dss_requested_execution_plan")]:
            profile = copy.deepcopy(original)
            if profile is not None:
                profile.update(id=identity, projector=projector)
            expected.append(profile)
        if len(sources) != len(set(sources)) + 2 or len(execution) != 3 or any(profile not in execution for profile in expected):
            fail("each path study function must have exactly one case projection profile except the bounded caller requests")

    if set(sources) != expected_sources:
        fail(
            "case projection source mismatch: "
            f"missing={sorted(expected_sources - set(sources))}, "
            f"extra={sorted(set(sources) - expected_sources)}"
        )
    expanded_profiles = expand_case_projection_profiles(case_projections, study_facades)
    for profile in expanded_profiles.values():
        source = profile["sourceFunction"]
        target = profile.get("targetFunction")
        projector = profile.get("projector")
        if source not in dsa_by_name:
            fail(f"case projection {profile['id']} references unknown source function {source}")
        compatibility = profile.get("compatibility")
        if not isinstance(compatibility, dict) or compatibility.get("failClosed") is not True:
            fail(f"case projection {profile['id']} must be fail-closed")
        if compatibility.get("status") not in {"enabled", "disabled"}:
            fail(f"case projection {profile['id']} has invalid compatibility status")
        if not isinstance(compatibility.get("stableDiagnostic"), str) or not compatibility["stableDiagnostic"]:
            fail(f"case projection {profile['id']} lacks a stable diagnostic")
        if profile.get("managedEntry") != "managed.rss":
            fail(f"case projection {profile['id']} must publish managed.rss")
        if compatibility["status"] == "disabled":
            if (
                target
                or projector != "unsupported"
                or profile.get("inputs")
                or profile.get("results")
                or profile.get("projectorOutputs")
            ):
                fail(f"disabled case projection {profile['id']} cannot advertise an executable target")
            continue
        if target not in facade_by_function:
            fail(f"case projection {profile['id']} references unknown DataFrame facade {target}")
        if not isinstance(projector, str) or f'"{projector}"' not in frame_ops or f'"{projector}"' not in translate:
            fail(f"case projection {profile['id']} references unknown projector {projector}")
        facade = facade_by_function[target]
        legacy_dynamic = profile["id"] == "dss_dynamic_plan_v1"
        expected_inputs = facade["inputs"][:30] if legacy_dynamic else facade["inputs"]
        expected_results = facade["results"][:16] if legacy_dynamic else facade["results"]
        if profile.get("inputs") != expected_inputs:
            fail(f"case projection {profile['id']} input contract differs from {target}")
        if profile.get("results") != expected_results:
            fail(f"case projection {profile['id']} result contract differs from {target}")
        projector_outputs = profile.get("projectorOutputs")
        if not isinstance(projector_outputs, list) or not projector_outputs:
            fail(f"case projection {profile['id']} projectorOutputs must be a non-empty list")
        positions = [item.get("position") for item in projector_outputs]
        if positions != list(range(1, len(projector_outputs) + 1)):
            fail(f"case projection {profile['id']} projectorOutputs positions must be contiguous from 1")
        output_ids = [item.get("id") for item in projector_outputs]
        output_aliases = [item.get("alias") for item in projector_outputs]
        if (
            any(not isinstance(value, str) or not value for value in output_ids + output_aliases)
            or len(output_ids) != len(set(output_ids))
            or len(output_aliases) != len(set(output_aliases))
        ):
            fail(f"case projection {profile['id']} projectorOutputs ids and aliases must be unique")
        inputs_by_id = {item["id"]: item for item in profile["inputs"]}
        facade_mappings = []
        for output in projector_outputs:
            required_fields = {
                "id", "alias", "inputKind", "schemaRef", "required", "position", "disposition",
            }
            missing = required_fields - set(output)
            if missing:
                fail(
                    f"case projection {profile['id']} projector output {output.get('id')} "
                    f"lacks fields {sorted(missing)}"
                )
            if output["inputKind"] not in {"model", "data", "struct"}:
                fail(
                    f"case projection {profile['id']} projector output {output['id']} "
                    f"has invalid inputKind {output['inputKind']}"
                )
            schema = _top_level_schema(dataframes, output["schemaRef"])
            contract = schema.get("contract")
            if not isinstance(contract, dict) or contract.get("kind") != output["inputKind"]:
                fail(
                    f"case projection {profile['id']} projector output {output['id']} schema kind differs"
                )
            if not isinstance(output["required"], bool):
                fail(f"case projection {profile['id']} projector output {output['id']} required must be boolean")
            disposition = output["disposition"]
            if disposition == "facade_input":
                if set(output) != required_fields | {"targetInput"}:
                    fail(
                        f"case projection {profile['id']} facade_input {output['id']} "
                        "must contain exactly the projector output fields plus targetInput"
                    )
                target_input = output.get("targetInput")
                target_contract = inputs_by_id.get(target_input)
                if target_contract is None:
                    fail(
                        f"case projection {profile['id']} facade_input {output['id']} "
                        f"references unknown targetInput {target_input}"
                    )
                for key in ("id", "alias", "inputKind", "schemaRef", "required"):
                    if output[key] != target_contract[key]:
                        fail(
                            f"case projection {profile['id']} facade_input {output['id']} "
                            f"differs from target input {target_input} at {key}"
                        )
                facade_mappings.append(target_input)
            elif disposition == "diagnostic":
                if set(output) != required_fields:
                    fail(
                        f"case projection {profile['id']} diagnostic {output['id']} "
                        "must not declare targetInput or unknown fields"
                    )
            else:
                fail(
                    f"case projection {profile['id']} projector output {output['id']} "
                    f"has unknown disposition {disposition}"
                )
        expected_mappings = [item["id"] for item in profile["inputs"]]
        if facade_mappings != expected_mappings:
            fail(f"case projection {profile['id']} must map each facade input exactly once and in facade order")
        source_results = profile.get("sourceResults")
        result_map = profile.get("resultMap")
        if not isinstance(source_results, list) or not source_results or len(source_results) != len(set(source_results)):
            fail(f"case projection {profile['id']} sourceResults must be non-empty and unique")
        if not isinstance(result_map, dict) or set(result_map) != set(source_results):
            fail(f"case projection {profile['id']} resultMap must cover every source result")
        target_results = {result["name"] for result in facade["results"]}
        unknown = set(result_map.values()) - target_results
        if unknown:
            fail(f"case projection {profile['id']} maps unknown target results {sorted(unknown)}")
        bundle_result_map = profile.get("bundleResultMap")
        if not isinstance(bundle_result_map, dict) or not bundle_result_map:
            fail(f"case projection {profile['id']} must declare bundleResultMap")
        unknown = set(bundle_result_map.values()) - target_results
        if unknown:
            fail(f"case projection {profile['id']} bundleResultMap references unknown target results {sorted(unknown)}")
        selector = profile.get("resultSelector")
        expected_selector = ({"input": "sequence_request", "field": "result", "stageField": "study_index", "valueSource": "manifest.study_sequence.results"} if profile["id"] == "dss_study_sequence_v1" else {"input": "para", "field": "result", "valueSource": "profile.resultMap(manifest.projection.results)"})
        if selector != expected_selector:
            fail(f"case projection {profile['id']} must declare the para.result manifest mapping")


class _CompactProtocolReader:
    """Minimal Thrift compact reader for the Parquet footer metadata we audit."""
    STOP = 0
    BOOL_TRUE = 1
    BOOL_FALSE = 2
    BYTE = 3
    I16 = 4
    I32 = 5
    I64 = 6
    DOUBLE = 7
    BINARY = 8
    LIST = 9
    SET = 10
    MAP = 11
    STRUCT = 12

    def __init__(self, data):
        self.data = data
        self.position = 0

    def byte(self):
        value = self.data[self.position]
        self.position += 1
        return value

    def varint(self):
        value = 0
        shift = 0
        while True:
            byte = self.byte()
            value |= (byte & 0x7f) << shift
            if byte < 0x80:
                return value
            shift += 7
            if shift > 70:
                raise ValueError("invalid compact-protocol varint")

    def zigzag(self):
        value = self.varint()
        return (value >> 1) ^ -(value & 1)

    def value(self, kind):
        if kind in (self.BOOL_TRUE, self.BOOL_FALSE):
            return kind == self.BOOL_TRUE
        if kind == self.BYTE:
            return struct.unpack("b", bytes([self.byte()]))[0]
        if kind in (self.I16, self.I32, self.I64):
            return self.zigzag()
        if kind == self.DOUBLE:
            value = struct.unpack_from("<d", self.data, self.position)[0]
            self.position += 8
            return value
        if kind == self.BINARY:
            length = self.varint()
            value = self.data[self.position:self.position + length]
            if len(value) != length:
                raise ValueError("truncated compact-protocol binary")
            self.position += length
            return value
        if kind in (self.LIST, self.SET):
            header = self.byte()
            length = header >> 4
            element_kind = header & 0xf
            if length == 15:
                length = self.varint()
            return [self.value(element_kind) for _ in range(length)]
        if kind == self.MAP:
            length = self.varint()
            if length == 0:
                return []
            kinds = self.byte()
            return [
                (self.value(kinds >> 4), self.value(kinds & 0xf))
                for _ in range(length)
            ]
        if kind == self.STRUCT:
            return self.read_struct()
        raise ValueError(f"unsupported compact-protocol type {kind}")

    def read_struct(self):
        fields = {}
        previous_id = 0
        while True:
            header = self.byte()
            if header == self.STOP:
                return fields
            delta = header >> 4
            kind = header & 0xf
            field_id = previous_id + delta if delta else self.zigzag()
            previous_id = field_id
            fields[field_id] = self.value(kind)


def execution_para_values(path, label):
    """直接读取单行字符串参数及可选数值精度，不依赖可选的 Parquet 软件包。"""
    contents = path.read_bytes()
    if len(contents) < 12 or contents[:4] != b"PAR1" or contents[-4:] != b"PAR1":
        fail(f"{label} frozen para input is not a Parquet file")
    footer_length = int.from_bytes(contents[-8:-4], "little")
    footer_start = len(contents) - 8 - footer_length
    if footer_start < 4:
        fail(f"{label} frozen para input has an invalid Parquet footer")
    try:
        reader = _CompactProtocolReader(contents[footer_start:-8])
        metadata = reader.read_struct()
    except (IndexError, struct.error, ValueError) as error:
        fail(f"{label} frozen para input has invalid Parquet metadata: {error}")
    if reader.position != footer_length or metadata.get(3) != 1:
        fail(f"{label} frozen para input must contain exactly one row")
    schema = metadata.get(2)
    expected_schema = [(b"solver", 6, 1), (b"line_model", 6, 1), (b"result", 6, 1)]
    actual_schema = [] if not isinstance(schema, list) else [
        (field.get(4), field.get(1), field.get(3))
        for field in schema[1:]
        if isinstance(field, dict)
    ]
    if len(actual_schema) > len(expected_schema) and actual_schema[len(expected_schema)] == (b"algorithm", 6, 1):
        expected_schema.append((b"algorithm", 6, 1))
    if len(actual_schema) > len(expected_schema) and actual_schema[len(expected_schema)] == (b"tol", 5, 1):
        expected_schema.append((b"tol", 5, 1))
    if (
        not isinstance(schema, list)
        or not schema
        or schema[0].get(4) != b"root"
        or schema[0].get(5) != len(expected_schema)
        or actual_schema != expected_schema
    ):
        fail(f"{label} frozen para input has an invalid solver/line_model/result schema")
    row_groups = metadata.get(4)
    if not isinstance(row_groups, list) or len(row_groups) != 1 or row_groups[0].get(3) != 1:
        fail(f"{label} frozen para input must contain one one-row row group")
    chunks = row_groups[0].get(1)
    if not isinstance(chunks, list) or len(chunks) != len(expected_schema):
        fail(f"{label} frozen para input column chunks differ from the schema")
    values = {}
    for chunk in chunks:
        column = chunk.get(3) if isinstance(chunk, dict) else None
        path_parts = column.get(3) if isinstance(column, dict) else None
        statistics = column.get(12) if isinstance(column, dict) else None
        if (
            not isinstance(column, dict)
            or column.get(1) not in (5, 6)
            or column.get(5) != 1
            or not isinstance(path_parts, list)
            or len(path_parts) != 1
            or not isinstance(path_parts[0], bytes)
            or not isinstance(statistics, dict)
            or statistics.get(3, 0) != 0
        ):
            fail(f"{label} frozen para column metadata differs from the one-row String contract")
        minimum = statistics.get(6, statistics.get(2))
        maximum = statistics.get(5, statistics.get(1))
        if not isinstance(minimum, bytes) or minimum != maximum:
            fail(f"{label} frozen para column lacks exact one-row statistics")
        try:
            name = path_parts[0].decode("utf-8")
            if column.get(1) == 5:
                if name != "tol" or len(minimum) != 8:
                    fail(f"{label} frozen numeric parameter must be Float64 tol")
                value = struct.unpack("<d", minimum)[0]
                if not math.isfinite(value) or value <= 0:
                    fail(f"{label} frozen tol must be finite and positive")
                values[name] = value
            else:
                values[name] = minimum.decode("utf-8")
        except UnicodeDecodeError:
            fail(f"{label} frozen para column value is not UTF-8")
    if list(values) != [name.decode("utf-8") for name, _, _ in expected_schema]:
        fail(f"{label} frozen para column values differ from the schema")
    return values, contents


def validate_projector_input_overrides(label, manifest, profile, bundle_dir=None):
    """执行计划只允许冻结参数表，并校验可选的显式算法。"""
    if profile.get("projector") not in {"project_dss_execution_plan", "project_dss_snapshot_execution_plan", "project_dss_requested_execution_plan"}:
        return
    allowed = profile.get("frozenInputOverrides")
    if allowed != ["para"]:
        fail(f"{profile.get('id')} must allow only the para frozen input override")
    projector_aliases = {
        output.get("alias")
        for output in profile.get("projectorOutputs", [])
        if output.get("disposition") == "facade_input"
    }
    inputs = manifest.get("inputs")
    if not isinstance(inputs, list):
        fail(f"{label} inputs must be a list")
    para_inputs = []
    for item in inputs:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            fail(f"{label} bundle input must declare a name")
        name = item["name"]
        if name in projector_aliases and name not in allowed:
            fail(f"{label} bundle input replaces projector-owned alias {name}")
        if name == "para":
            para_inputs.append(item)
    if len(para_inputs) != 1:
        fail(f"{label} unified execution bundle must freeze exactly one para input")
    para = para_inputs[0]
    contract = profile.get("frozenInputContracts", {}).get("para")
    if not isinstance(contract, dict):
        fail(f"{profile.get('id')} must publish the frozen para contract")
    if para.get("path") != contract.get("path") or para.get("format") != contract.get("format"):
        fail(f"{label} frozen para input must be inputs/para.parquet in parquet format")
    for field in ("sha256", "schema_sha256"):
        value = para.get(field)
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            fail(f"{label} frozen para input has invalid {field}")
    required = contract.get("columns", [])
    schemas = {}
    optional = contract.get("optionalColumns", [])
    layouts = [required + list(subset) for size in range(len(optional) + 1) for subset in itertools.combinations(optional, size)]
    for columns in layouts:
        schema_hasher = hashlib.sha256()
        for column in columns:
            name = column.get("name") if isinstance(column, dict) else None
            dtype = column.get("rustDtype") if isinstance(column, dict) else None
            if not isinstance(name, str) or not isinstance(dtype, str):
                fail(f"{profile.get('id')} frozen para contract has an invalid column")
            schema_hasher.update(len(name).to_bytes(8, "big"))
            schema_hasher.update(name.encode("utf-8"))
            schema_hasher.update(len(dtype).to_bytes(8, "big"))
            schema_hasher.update(dtype.encode("utf-8"))
        schemas[schema_hasher.hexdigest()] = [column["name"] for column in columns]
    if para["schema_sha256"] not in schemas:
        fail(f"{label} frozen para input schema hash differs from the catalog contract")
    if bundle_dir is not None:
        para_path = bundle_dir / para["path"]
        if not para_path.is_file():
            fail(f"{label} is missing frozen para input {para['path']}")
        values, contents = execution_para_values(para_path, label)
        if list(values) != schemas[para["schema_sha256"]]:
            fail(f"{label} frozen para input schema hash differs from its columns")
        actual_hash = hashlib.sha256(contents).hexdigest()
        if actual_hash != para["sha256"]:
            fail(f"{label} frozen para input hash is stale")
        solver = manifest.get("study", {}).get("solver")
        expected_solver = {"radial": "radial", "normal": "newton", "newton-raphson": "newton"}.get(solver)
        study_results = manifest.get("study", {}).get("results")
        result_map = profile.get("bundleResultMap", {})
        if expected_solver is None or not isinstance(study_results, list):
            fail(f"{label} frozen para input lacks execution study solver/results")
        try:
            expected_result = ",".join(result_map[result] for result in study_results)
        except KeyError as error:
            fail(f"{label} frozen para input cannot map study result {error.args[0]}")
        expected_values = {
            "solver": expected_solver,
            "line_model": "exact",
            "result": expected_result,
        }
        if "algorithm" in values:
            expected_algorithm = {"normal": "current_injection", "newton-raphson": "newton"}.get(solver)
            if expected_algorithm is None:
                fail(f"{label} frozen algorithm requires a matrix power-flow method")
            expected_values["algorithm"] = expected_algorithm
        if "tol" in values:
            tolerance = values["tol"]
            if not isinstance(tolerance, float) or not math.isfinite(tolerance) or tolerance <= 0:
                fail(f"{label} frozen tol must be finite and positive")
            expected_values["tol"] = tolerance
        if values != expected_values:
            fail(f"{label} frozen para values differ: expected={expected_values}, actual={values}")


def psa_island_status_columns():
    source = (ROOT / "psa/src/dsa/parse/dss_import/execution/model.rs").read_text(encoding="utf-8")
    match = re.search(
        r"struct\s+DssIslandStatusRow\s*\{(.*?)\n\}",
        source,
        re.DOTALL,
    )
    if match is None:
        fail("missing PSA DssIslandStatusRow schema")
    fields = re.findall(r"pub\(crate\)\s+([a-z_]+):\s*([^,]+),", match.group(1))
    dtypes = {
        "usize": "u64",
        "f64": "f64",
        "bool": "bool",
        "DssIslandSolveOutcome": "str",
        "&'static str": "str",
        "Vec<String>": "list<str>",
        "Option<&'static str>": "str",
        "Option<String>": "str",
    }
    columns = []
    for name, rust_type in fields:
        rust_type = rust_type.strip()
        dtype = dtypes.get(rust_type)
        if dtype is None:
            fail(f"unsupported PSA island-status type {name}:{rust_type}")
        columns.append((name, dtype, rust_type.startswith("Option<")))
    return columns


def psa_solve_attempt_columns():
    return [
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


def validate_unified_execution_catalog(functions, dataframes, study_facades, case_projections):
    old_names = {
        "ds_" + suffix
        for suffix in (
            "radial_dss_plan", "newton_raphson_dss_plan",
            "newton_raphson_dss_plan_v2", "radial_dss_plan_url",
            "newton_raphson_dss_plan_url", "newton_raphson_dss_plan_v2_url",
            "radial_execution_plan", "newton_raphson_execution_plan",
            "newton_raphson_execution_plan_v2",
        )
    }
    entries = functions["dsa_functions"]
    active_names = {name for entry in entries for name in entry["names"]}
    if active_names & old_names:
        fail(f"removed execution facade names remain active: {sorted(active_names & old_names)}")
    source = next((entry for entry in entries if entry["names"] == ["ds_dss_execution_plan"]), None)
    target = next((entry for entry in entries if entry["names"] == ["ds_execution_plan"]), None)
    if source is None or source.get("allowed_arities") != [1, 2]:
        fail("ds_dss_execution_plan must be the sole 1|2-argument source execution facade")
    if target is None or target.get("arity") != 40:
        fail("ds_execution_plan must be the sole 40-input projected execution facade")
    if source.get("default_result") != "bus_phase" or target.get("default_result") != "bus_phase":
        fail("unified execution default result must be bus_phase")

    facade = next(item for item in study_facades["facades"] if item["function"] == "ds_execution_plan")
    availability = source.get("result_availability", {})
    if availability != target.get("result_availability") or availability != facade.get("resultAvailability"):
        fail("unified execution result availability must match source, projected function and facade")
    if "solverDefault" in availability or availability.get("solverWhenOmitted") != {
        "algorithmInput": "para.algorithm", "algorithmNormalization": "trim_ascii_case_insensitive",
        "radial": "radial", "otherwise": "newton",
    }:
        fail("unified execution omitted solver must resolve from para.algorithm")
    for name, solvers in [
        ("ordinary", ["normal", "radial", "newton"]), ("directFault", ["normal", "radial", "newton"]),
        ("island_status", ["normal", "newton"]), ("solve_attempt", ["normal", "newton"]),
        ("authoritativeBuffered", ["normal", "newton"]),
    ]:
        if availability.get(name, {}).get("solver") != solvers:
            fail(f"unified execution {name} must publish its supported solver routes")

    para = dataframes["execution_inputs"]["para"]
    solver = next((column for column in para["contract"]["columns"] if column["name"] == "solver"), None)
    if (
        para.get("optional", {}).get("solver") != "str"
        or solver is None
        or solver.get("required") is not False
        or solver.get("nullable") is not False
        or solver.get("card", {}).get("default") != {"state": "omitted"}
        or solver.get("card", {}).get("enum") != {
            "state": "values", "values": ["normal", "radial", "newton"], "caseInsensitive": True,
        }
    ):
        fail("execution_inputs.para must publish the exact normal|radial|newton solver card with omitted default")

    status = dataframes["execution_outputs"].get("island_status", {}).get("contract")
    expected_columns = psa_island_status_columns()
    actual_columns = [] if not isinstance(status, dict) else [
        (column.get("name"), column.get("dtype"), column.get("nullable"))
        for column in status.get("columns", [])
    ]
    if actual_columns != expected_columns:
        fail("execution_outputs.island_status differs from the PSA frame schema")
    if status.get("stableKeys") != ["epoch", "step", "island"] or status.get("sortKeys") != ["epoch", "step", "island"]:
        fail("execution_outputs.island_status must publish canonical stable and sort keys")

    attempt = dataframes["execution_outputs"].get("solve_attempt", {}).get("contract")
    actual_attempt_columns = [] if not isinstance(attempt, dict) else [
        (column.get("name"), column.get("dtype"), column.get("nullable"))
        for column in attempt.get("columns", [])
    ]
    if actual_attempt_columns != psa_solve_attempt_columns():
        fail("execution_outputs.solve_attempt differs from the public frame schema")
    attempt_keys = ["epoch", "solve_event_sequence", "step"]
    if attempt.get("stableKeys") != attempt_keys or attempt.get("sortKeys") != attempt_keys:
        fail("execution_outputs.solve_attempt must publish canonical stable and sort keys")

    facades = [item for item in study_facades["facades"] if item.get("family") == "execution_plan"]
    profiles = [item for item in case_projections["profiles"] if item.get("projector") == "project_dss_execution_plan"]
    if len(facades) != 1 or facades[0].get("function") != "ds_execution_plan":
        fail("catalog must publish exactly one projected execution facade")
    if len(profiles) != 1 or profiles[0].get("id") != "dss_execution":
        fail("catalog must publish exactly one dss_execution projection profile")
    profile = profiles[0]
    if profile.get("sourceFunction") != "ds_dss_execution_plan" or profile.get("targetFunction") != "ds_execution_plan":
        fail("dss_execution profile must bind the unified source and target functions")
    if profile.get("frozenInputOverrides") != ["para"]:
        fail("dss_execution profile must allow only the para frozen input override")
    if profile.get("frozenInputContracts", {}).get("para") != {
        "path": "inputs/para.parquet",
        "format": "parquet",
        "rowCount": "one",
        "columns": [
            {"name": "solver", "dtype": "str", "rustDtype": "String"},
            {"name": "line_model", "dtype": "str", "rustDtype": "String"},
            {"name": "result", "dtype": "str", "rustDtype": "String"},
        ],
        "optionalColumns": [{"name": "algorithm", "dtype": "str", "rustDtype": "String"},
                            {"name": "tol", "dtype": "f64", "rustDtype": "Float64"}],
        "values": {
            "solver": "manifest.study.solver: radial|normal|newton-raphson -> radial|newton|newton",
            "line_model": "exact",
            "result": "ordered profile.bundleResultMap(manifest.study.results)",
            "algorithm": "可选的显式算法：current_injection 或 newton；省略时保留逐时段源设置",
            "tol": "可选的显式求解精度：有限正数；由生成器合并到参数表",
        },
    }:
        fail("dss_execution frozen para contract differs from the generator contract")
    availability = profile.get("resultAvailability", {})
    island = availability.get("island_status", {})
    if (
        island.get("solver") != ["newton"]
        or island.get("solveKind") != ["SnapshotOrQsts"]
        or island.get("buffering") != "authoritative"
    ):
        fail("dss_execution island_status availability differs from the runtime")
    attempt_availability = availability.get("solve_attempt", {})
    if (
        attempt_availability.get("solver") != ["newton"]
        or attempt_availability.get("solveKind") != ["SnapshotOrQsts"]
        or attempt_availability.get("buffering") != "authoritative"
    ):
        fail("dss_execution solve_attempt availability differs from the runtime")
    direct = availability.get("directFault", {})
    if direct.get("results") != [
        "bus_voltage", "bus_phase", "branch_flow", "fault_state",
        "execution_trace", "diagnostics", "events",
    ]:
        fail("dss_execution DirectFault result availability differs from the runtime")
    buffered = availability.get("authoritativeBuffered", {})
    if buffered.get("unavailableResults") != ["execution_trace"]:
        fail("dss_execution buffered result availability differs from the runtime")


def validate_sequence_manifest_contract(label, manifest, profile):
    if manifest.get("schema_version") != 3:
        fail(f"{label} study_sequence bundles must use bundle schema_version 3")
    study = manifest.get("study")
    if not isinstance(study, dict) or study.get("kind") != "study_sequence":
        fail(f"{label} bundle schema_version 3 is reserved for study_sequence")
    if profile.get("id") != "dss_study_sequence_v1":
        fail(f"{label} schema_version 3 must use dss_study_sequence_v1")
    if study.get("compatibility") != "opendss-native":
        fail(f"{label} study_sequence must remain opendss-native")

    selected_results = study.get("results")
    if (
        not isinstance(selected_results, list)
        or not selected_results
        or any(
            not isinstance(result, str)
            or re.fullmatch(r"[A-Za-z0-9_]+", result) is None
            for result in selected_results
        )
        or len(selected_results) != len(set(selected_results))
    ):
        fail(f"{label} study.results must contain unique identifier bindings")

    stages = study.get("stages")
    if not isinstance(stages, list) or not stages:
        fail(f"{label} study_sequence requires at least one ordered stage")
    stage_ids = set()
    for expected_index, stage in enumerate(stages):
        if not isinstance(stage, dict) or stage.get("index") != expected_index:
            fail(f"{label} stage indexes must be contiguous and ordered from zero")
        stage_id = stage.get("id")
        if not isinstance(stage_id, str) or not stage_id or stage_id in stage_ids:
            fail(f"{label} stage ids must be non-empty and unique")
        stage_ids.add(stage_id)
        if stage.get("kind") not in ("snapshot", "direct", "fault_study", "harmonic"):
            fail(f"{label} stage {stage_id} has an unsupported kind")
        if stage.get("compatibility") != "opendss-native":
            fail(f"{label} stage {stage_id} must remain opendss-native")
        stage_results = stage.get("results")
        if (
            not isinstance(stage_results, list)
            or any(
                not isinstance(result, str)
                or re.fullmatch(r"[A-Za-z0-9_]+", result) is None
                for result in stage_results
            )
            or len(stage_results) != len(set(stage_results))
        ):
            fail(f"{label} stage {stage_id} results must be unique identifier names")
        if not isinstance(stage.get("input_state"), str) or not stage["input_state"]:
            fail(f"{label} stage {stage_id} requires an input state identity")
        if not isinstance(stage.get("output_state"), str) or not stage["output_state"]:
            fail(f"{label} stage {stage_id} requires an output state identity")

    aggregates = study.get("compatibility_aggregates", [])
    if not isinstance(aggregates, list):
        fail(f"{label} compatibility_aggregates must be a list")
    aggregate_names = set()
    for aggregate in aggregates:
        name = aggregate.get("name") if isinstance(aggregate, dict) else None
        sources = aggregate.get("sources") if isinstance(aggregate, dict) else None
        if (
            not isinstance(name, str)
            or not name
            or name in aggregate_names
            or not isinstance(sources, list)
            or not sources
        ):
            fail(f"{label} compatibility aggregates require unique names and sources")
        aggregate_names.add(name)
        for source in sources:
            match = re.fullmatch(r"([0-9]+)\.([A-Za-z0-9_]+)", source) if isinstance(source, str) else None
            if match is None:
                fail(f"{label} compatibility aggregate {name} has an invalid source")
            stage_index = int(match.group(1))
            stage_result = match.group(2)
            if stage_index >= len(stages) or stage_result not in stages[stage_index]["results"]:
                fail(f"{label} compatibility aggregate {name} uses an undeclared source {source}")

    projected_results = manifest.get("projection", {}).get("results")
    if (
        not isinstance(projected_results, list)
        or len(projected_results) != len(selected_results)
        or any(not isinstance(result, dict) for result in projected_results)
    ):
        fail(f"{label} sequence projection results must match study.results")
    public_results = {
        (result.get("stageFamily"), result.get("publicName"))
        for result in profile.get("results", [])
    }
    projected_sources = set()
    projected_bindings = set()
    for expected_public, result in zip(selected_results, projected_results):
        source = result.get("source")
        target = result.get("target")
        binding = result.get("binding")
        if (
            not isinstance(binding, str)
            or re.fullmatch(r"[A-Za-z0-9_]+", binding) is None
            or binding in projected_bindings
        ):
            fail(f"{label} sequence projection bindings must be non-empty unique identifiers")
        projected_bindings.add(binding)
        if not isinstance(source, str) or not source or source in projected_sources:
            fail(f"{label} sequence projection sources must be unique")
        projected_sources.add(source)
        if source == "study_status":
            if target != "study_status" or binding != "study_status":
                fail(f"{label} study_status must retain its public target and binding")
            continue
        if source in aggregate_names:
            if source != expected_public or not isinstance(target, str) or not target:
                fail(f"{label} compatibility aggregate {source} requires a public target")
            continue
        match = re.fullmatch(r"([0-9]+)\.([A-Za-z0-9_]+)", source)
        if match is None:
            fail(f"{label} sequence result source {source} is undeclared")
        stage_index = int(match.group(1))
        stage_result = match.group(2)
        if (
            stage_index >= len(stages)
            or stage_result not in stages[stage_index]["results"]
        ):
            fail(f"{label} sequence result source {source} is not declared by its stage")
        stage_kind = stages[stage_index]["kind"]
        stage_family = "execution" if stage_kind in ("snapshot", "direct") else stage_kind
        if target != stage_result or (stage_family, target) not in public_results:
            fail(f"{label} cannot map sequence result {source} through {profile['id']}")


def managed_call_matches(script, left, profile, inputs, solver):
    """参数覆盖和调用必须一起匹配，不能只放行一个中间变量名。"""
    aliases = [item["alias"] for item in inputs]
    target = profile["targetFunction"]
    direct = f"{left} = {target}({', '.join(aliases)});"
    if direct in script:
        return True
    if target == "ds_network_dynamics":
        # 由已验证的结果绑定推导选择，不能漏掉Monitor或静默重排结果。
        sources = re.findall(r"\bresult_([A-Za-z0-9_]+)\b", left)
        if not sources or any(source not in profile["bundleResultMap"] for source in sources):
            return False
        selector = json.dumps(",".join(sources))
        arguments = ", ".join("selected_para" if name == "para" else name for name in aliases)
        call = f"{left} = {target}({arguments});"
        return f"selected_para = with_columns(alias({selector}, result), para);\n{call}" in script
    sequence = target == "ds_study_sequence"
    matrix_route = sequence or target == "ds_execution_plan"
    if not matrix_route and target not in {"ds_pf", "ds_newton_raphson_pf"}:
        return False
    overrides = []
    for method, algorithm in (("normal", "current_injection"), ("newton-raphson", "newton")):
        if sequence or solver == method:
            columns = [f"alias({algorithm}, algorithm)"]
            if matrix_route:
                columns.append("alias(newton, solver)")
            overrides.append(columns)
    if matrix_route and (sequence or solver == "radial"):
        overrides.append(["alias(radial, solver)"])
    arguments = ", ".join("selected_para" if name == "para" else name for name in aliases)
    call = f"{left} = {target}({arguments});"
    return any(
        f"selected_para = with_columns({', '.join(columns)}, para);\n{call}" in script
        for columns in overrides
    )


def validate_rssbundles(case_projections, study_facades, dataframes):
    profiles = expand_case_projection_profiles(case_projections, study_facades)
    facades = {facade["function"]: facade for facade in study_facades["facades"]}
    manifests = sorted(RSSBUNDLES.glob("**/manifest.json"))
    if not manifests:
        fail("rssbundle library contains no manifests")
    for path in manifests:
        manifest = load_json(path)
        label = str(path.relative_to(RSSBUNDLES))
        schema_version = manifest.get("schema_version")
        if schema_version not in (2, 3):
            fail(f"{label} must use bundle schema_version 2 or 3")
        projection = manifest.get("projection")
        if not isinstance(projection, dict):
            fail(f"{label} lacks a projection contract")
        profile_id = projection.get("profile")
        profile = profiles.get(profile_id)
        if profile is None:
            fail(f"{label} references unknown projection profile {profile_id}")
        validate_projector_input_overrides(label, manifest, profile, path.parent)
        for manifest_key, profile_key in (
            ("source_function", "sourceFunction"),
            ("projector", "projector"),
            ("target_function", "targetFunction"),
            ("managed_entry", "managedEntry"),
        ):
            if projection.get(manifest_key) != profile.get(profile_key):
                fail(f"{label} projection {manifest_key} differs from {profile['id']}")
        if projection.get("status") != "enabled" or projection.get("stable_diagnostic") != profile["compatibility"]["stableDiagnostic"]:
            fail(f"{label} projection must publish the enabled fail-closed profile status")
        facade = facades[profile["targetFunction"]]
        for item in profile["inputs"] + profile["results"]:
            schema_at(dataframes, item["schemaRef"])
        source_results = manifest.get("study", {}).get("results")
        projected_results = projection.get("results")
        if schema_version == 3:
            validate_sequence_manifest_contract(label, manifest, profile)
        else:
            if (
                manifest.get("study", {}).get("kind") == "study_sequence"
                or profile["id"] == "dss_study_sequence_v1"
            ):
                fail(f"{label} study_sequence fields require bundle schema_version 3")
            validate_manifest_result_contract(label, profile, source_results, projected_results)
            expected_map = profile["bundleResultMap"]
            for result in projected_results:
                source = result.get("source")
                if result.get("target") != expected_map.get(source):
                    fail(f"{label} cannot map published result {source} through {profile['id']}")
                if result.get("binding") != f"result_{source}":
                    fail(f"{label} uses a non-canonical managed result binding for {source}")
        managed = path.parent / projection["managed_entry"]
        if not managed.is_file():
            fail(f"{label} is missing {projection['managed_entry']}")
        script = managed.read_text(encoding="utf-8")
        if any(token in script.lower() for token in (".dss", "import_dss", "source_root", "http://", "https://")):
            fail(f"{label} managed entry contains a forbidden path or import token")
        managed_inputs = profile["inputs"]
        if (
            profile["id"] == "dss_dynamic_plan_v1"
            and source_results == [result["name"] for result in profile["results"][:-1]]
            and profile["results"][-1]["name"] == "monitor"
            and profile["inputs"][-1]["id"] == "monitor"
        ):
            managed_inputs = profile["inputs"][:-1]
        if schema_version == 3:
            aggregates = {
                aggregate["name"]: aggregate["sources"]
                for aggregate in manifest["study"].get("compatibility_aggregates", [])
            }
            call_bindings = []
            aggregate_statements = []
            for result in projected_results:
                sources = aggregates.get(result["source"])
                if sources is None:
                    call_bindings.append(result["binding"])
                    continue
                parts = [
                    f"compat_{result['source']}_{index}"
                    for index in range(len(sources))
                ]
                call_bindings.extend(parts)
                aggregate_statements.append(
                    f"{result['binding']} = concat(\"diagonal\", {', '.join(parts)});"
                )
            expected_left = f"[{', '.join(call_bindings)}]"
        else:
            expected_bindings = ", ".join(result["binding"] for result in projected_results)
            expected_left = expected_bindings if len(projected_results) == 1 else f"[{expected_bindings}]"
            aggregate_statements = []
        if not managed_call_matches(script, expected_left, profile, managed_inputs, manifest["study"].get("solver")):
            fail(f"{label} managed entry differs from its DataFrame facade contract")
        for statement in aggregate_statements:
            if statement not in script:
                fail(f"{label} managed entry omits compatibility aggregate assembly")
        declared = [item for item in manifest.get("files", []) if item.get("path") == projection["managed_entry"]]
        if len(declared) != 1 or declared[0].get("role") != "managed-rss":
            fail(f"{label} must declare managed.rss with role managed-rss")
        actual_hash = hashlib.sha256(managed.read_bytes()).hexdigest()
        if declared[0].get("sha256") != actual_hash:
            fail(f"{label} managed entry hash is stale")
    return len(manifests)


def is_ordered_subset(values, canonical):
    remaining = iter(canonical)
    return all(any(candidate == value for candidate in remaining) for value in values)


def validate_manifest_result_contract(label, profile, source_results, projected_results):
    if (
        not isinstance(source_results, list)
        or not source_results
        or any(not isinstance(source, str) or not source for source in source_results)
        or len(source_results) != len(set(source_results))
    ):
        fail(f"{label} study.results must contain unique non-empty strings")
    canonical_sources = list(profile["bundleResultMap"])
    if not is_ordered_subset(source_results, canonical_sources):
        fail(f"{label} study.results must be an ordered subset of the native result contract")
    if profile["id"] == "dss_dynamic_plan_v1":
        legacy_v12 = canonical_sources[:-1] if canonical_sources[-1] == "monitor" else []
        if source_results not in (canonical_sources, legacy_v12):
            fail(f"{label} dynamic study.results must be the complete V13 or legacy V12 contract")
    if profile["id"] == "dss_dynamic_plan_v14" and source_results != canonical_sources:
        fail(f"{label} dynamic V14 study.results must publish the complete V14 contract")
    if not isinstance(projected_results, list) or not projected_results or any(not isinstance(result, dict) for result in projected_results):
        fail(f"{label} projection.results must be a non-empty list of mappings")
    projected_sources = [result.get("source") for result in projected_results]
    if (
        any(not isinstance(source, str) or not source for source in projected_sources)
        or len(projected_sources) != len(set(projected_sources))
    ):
        fail(f"{label} projection.results sources must be unique non-empty strings")
    if not is_ordered_subset(projected_sources, source_results):
        fail(f"{label} projection.results must be an ordered subset of study.results")


def result_constant(source, name):
    match = re.search(
        rf"const\s+{re.escape(name)}\s*:\s*&\[&str\]\s*=\s*&\[(.*?)\];",
        source,
        re.DOTALL,
    )
    if match is None:
        fail(f"missing Rust result constant {name}")
    return re.findall(r'"([^"]+)"', match.group(1))


def dataframe_builder_columns(source, function_name):
    start = source.find("fn " + function_name + "(")
    if start < 0:
        fail("missing DataFrame builder " + function_name)
    end = source.find("\n#[cfg", start)
    body = source[start : end if end >= 0 else len(source)]
    frame_start = body.find("df![")
    if frame_start < 0:
        fail("missing df! body in " + function_name)
    ends = [
        position
        for position in (
            body.find("\n    .map_err", frame_start),
            body.find("\n    .ok()", frame_start),
            body.find("\n    ]\n}", frame_start),
        )
        if position >= 0
    ]
    if not ends:
        fail("cannot delimit df! body in " + function_name)
    frame_end = min(ends)
    return re.findall(r'"([^"]+)"\s*=>', body[frame_start:frame_end])


def registered_dsa_names(source):
    start = source.find("pub(super) fn is_dsa_function(")
    if start < 0:
        fail("missing is_dsa_function registry")
    end = source.find('#[cfg(not(feature = "with_dsa"))]', start)
    if end < 0:
        fail("cannot delimit is_dsa_function registry")
    names = set(re.findall(r'"([^"]+)"', source[start:end]))
    return {name for name in names if name.startswith("ds_") or name.startswith("import_")}


def validate_local_links():
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for markdown in DOCS.rglob("*.md"):
        for target in link_pattern.findall(markdown.read_text(encoding="utf-8")):
            path_text = target.split("#", 1)[0]
            if not path_text or "://" in path_text or path_text.startswith("mailto:"):
                continue
            target_path = (markdown.parent / path_text).resolve()
            if not target_path.exists():
                fail(f"broken link in {markdown.relative_to(ROOT)}: {target}")


def main():
    functions = load_json(FUNCTIONS)
    dataframes = load_json(DATAFRAMES)
    study_facades = load_json(STUDY_FACADES)
    case_projections = load_json(CASE_PROJECTIONS)
    if functions.get("schema_version") != 2:
        fail("functions.json must use schema_version 2")
    if dataframes.get("schema_version") != 4:
        fail("dataframes.json must use schema_version 4")

    translate = TRANSLATE.read_text(encoding="utf-8")
    frame_ops = FRAME_OPS.read_text(encoding="utf-8")
    qsts_output = QSTS_OUTPUT.read_text(encoding="utf-8")
    native_dss = NATIVE_DSS.read_text(encoding="utf-8")
    registered_dsa = registered_dsa_names(frame_ops)

    dsa_by_name, duplicates = catalog_dsa_entries(functions)
    if duplicates:
        fail(f"duplicate DSA catalog names: {sorted(duplicates)}")
    actual_dsa = set(dsa_by_name)
    if actual_dsa != registered_dsa:
        fail(
            "DSA catalog mismatch: "
            f"missing={sorted(registered_dsa - actual_dsa)}, "
            f"extra={sorted(actual_dsa - registered_dsa)}"
        )

    validate_base_schemas(dataframes)
    validate_study_sequence_catalog(functions, dataframes, study_facades, case_projections)
    validate_study_facades(functions, dataframes, study_facades, dsa_by_name)
    contract_stats = validate_catalog_contracts(dataframes, study_facades, case_projections)
    validate_case_projections(case_projections, study_facades, dataframes, dsa_by_name, frame_ops, translate)
    validate_unified_execution_catalog(functions, dataframes, study_facades, case_projections)
    bundle_count = validate_rssbundles(case_projections, study_facades, dataframes)

    for name in sorted(registered_dsa):
        quoted = f'"{name}"'
        if quoted not in translate:
            fail(f"{name} is cataloged but missing from translate.rs arity dispatch")
        if quoted not in frame_ops:
            fail(f"{name} is cataloged but missing from frame_ops.rs dispatch")

    for constant, function_names in RESULT_CONSTANTS.items():
        rust_results = result_constant(frame_ops, constant)
        for function_name in function_names:
            contract = dsa_by_name[function_name]
            conditional_results = contract.get("conditional_results", [])
            expected_results = rust_results + conditional_results
            catalog_results = contract.get("results")
            if catalog_results != expected_results:
                fail(
                    f"{function_name} result list differs from {constant}: "
                    f"catalog={catalog_results}, rust={expected_results}"
                )
            if len(conditional_results) != len(set(conditional_results)) or set(conditional_results) & set(rust_results):
                fail(f"{function_name} conditional_results must be unique and disjoint from native results")

    for constant, function_names in NATIVE_DSS_RESULT_CONSTANTS.items():
        rust_results = result_constant(native_dss, constant)
        for function_name in function_names:
            catalog_results = dsa_by_name[function_name].get("results")
            if catalog_results != rust_results:
                fail(
                    f"{function_name} result list differs from {constant}: "
                    f"catalog={catalog_results}, rust={rust_results}"
                )

    for result_name, builder in QSTS_RESULT_BUILDERS.items():
        function_name, appended = builder
        rust_columns = dataframe_builder_columns(qsts_output, function_name) + appended
        key = "columns" if result_name == "execution_trace" else "columns_before_time_metadata"
        catalog_columns = dataframes["result_frames"][result_name][key]
        if catalog_columns != rust_columns:
            fail(
                f"{result_name} columns differ from {function_name}: "
                f"catalog={catalog_columns}, rust={rust_columns}"
            )

    appended = list(dataframes["qsts_result_frames"]["common_appended_columns"])
    for result_name in result_constant(frame_ops, "POWER_FLOW_RESULT_NAMES"):
        expected = dataframes["result_frames"][result_name]["columns"] + appended
        actual = dataframes["qsts_outputs"][result_name]["columns"]
        if actual != expected:
            fail(f"qsts_outputs.{result_name} does not compose the static result with QSTS metadata")
    for result_name in QSTS_RESULT_BUILDERS:
        if result_name == "execution_trace":
            continue
        expected = dataframes["result_frames"][result_name]["columns_before_time_metadata"] + appended
        actual = dataframes["qsts_outputs"][result_name]["columns"]
        if actual != expected:
            fail(f"qsts_outputs.{result_name} does not compose the state result with QSTS metadata")
    for result_name, function_name in QSTS_STRATEGY_RESULT_BUILDERS.items():
        rust_columns = dataframe_builder_columns(qsts_output, function_name)
        catalog_columns = [column["name"] for column in dataframes["qsts_outputs"][result_name]["contract"]["columns"]]
        if catalog_columns != rust_columns:
            fail(
                f"{result_name} columns differ from {function_name}: "
                f"catalog={catalog_columns}, rust={rust_columns}"
            )
    for result_name, contract in dataframes["qsts_outputs"].items():
        if "base_schema" in contract:
            schema_at(dataframes, contract["base_schema"])

    for result_name, (source_path, function_name) in QSTS_METER_RESULT_BUILDERS.items():
        source = (ROOT / source_path).read_text(encoding="utf-8")
        rust_columns = dataframe_builder_columns(source, function_name)
        catalog_columns = dataframes["result_frames"][result_name]["columns"]
        if catalog_columns != rust_columns:
            fail(
                f"{result_name} columns differ from {function_name}: "
                f"catalog={catalog_columns}, rust={rust_columns}"
            )

    for result_name, builder in PSA_RESULT_BUILDERS.items():
        source_path, function_name = builder
        source = (ROOT / source_path).read_text(encoding="utf-8")
        rust_columns = dataframe_builder_columns(source, function_name)
        catalog_columns = dataframes["result_frames"][result_name]["columns"]
        if catalog_columns != rust_columns:
            fail(
                f"{result_name} columns differ from {function_name}: "
                f"catalog={catalog_columns}, rust={rust_columns}"
            )

    harmonic_execution_refs = [
        f"result_frames.{name}" for name in HARMONIC_EXECUTION_RESULT_COLUMNS
    ]
    harmonic_execution_facade = next(
        facade for facade in study_facades["facades"]
        if facade["function"] == "ds_harmonic_execution_plan"
    )
    if [result["schemaRef"] for result in harmonic_execution_facade["results"]] != harmonic_execution_refs:
        fail("ds_harmonic_execution_plan must use the dedicated ordered execution result schemas")
    harmonic_projection = next(
        profile for profile in case_projections["profiles"]
        if profile["id"] == "dss_harmonic_plan_v1"
    )
    if [result["schemaRef"] for result in harmonic_projection["results"]] != harmonic_execution_refs:
        fail("dss_harmonic_plan_v1 results must match the harmonic execution facade schemas")
    for result_name, base_columns in HARMONIC_EXECUTION_RESULT_COLUMNS.items():
        reference = f"result_frames.{result_name}"
        schema = _top_level_schema(dataframes, reference)
        contract = schema.get("contract", {})
        columns = contract.get("columns", [])
        actual_names = [column.get("name") for column in columns]
        expected_names = base_columns + HARMONIC_EXECUTION_IDENTITY_COLUMNS
        if actual_names != expected_names or schema.get("columns") != expected_names:
            fail(f"{reference} must publish the stable execution column order {expected_names}")
        if contract.get("columnPolicy") != {"mode": "closed", "unknownColumns": "forbidden"}:
            fail(f"{reference} must remain a closed result contract")
        by_name = {column["name"]: column for column in columns}
        harmonic = by_name.get("harmonic", {})
        if harmonic.get("dtype") != "u32" or harmonic.get("nullable") is not True:
            fail(f"{reference}.harmonic must be nullable u32")
        expected_identity = {
            "frequency_order": ("f64", False, "not_applicable"),
            "frequency_hz": ("f64", False, "Hz"),
            "step_index": ("u32", False, "not_applicable"),
            "time_s": ("f64", False, "s"),
        }
        for column_name, (dtype, nullable, unit) in expected_identity.items():
            column = by_name.get(column_name, {})
            if (column.get("dtype"), column.get("nullable"), column.get("unit")) != (dtype, nullable, unit):
                fail(f"{reference}.{column_name} has an invalid execution identity contract")

    network_order = [row["name"] for row in dataframes["network_order"]]
    if network_order != functions["network_argument_order"]:
        fail("network argument order differs between catalogs")
    if [row["position"] for row in dataframes["network_order"]] != list(range(1, 21)):
        fail("network_order positions must be 1..20")
    if [row["position"] for row in dataframes["qsts_extension_order"]] != list(range(21, 34)):
        fail("qsts_extension_order positions must be 21..33")

    for name, contract in dataframes["analysis_inputs"].items():
        for context in contract.get("context", []):
            if context not in registered_dsa:
                fail(f"analysis input {name} references unknown function {context}")

    for group in dataframes["result_frames"].values():
        source = group.get("schema_source")
        if source and "://" not in source and not (ROOT / source).exists():
            fail(f"missing schema_source: {source}")

    validate_local_links()
    print(
        f"validated {len(actual_dsa)} DSA functions, "
        f"{contract_stats['facades']} DataFrame study facades, "
        f"{contract_stats['models']} model, {contract_stats['data']} data, "
        f"{contract_stats['structs']} struct and {contract_stats['results']} direct "
        f"result schemas ({contract_stats['resolvedResults']} including inherited bases), "
        f"{bundle_count} projected bundles, zero completeness diagnostics"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as error:
        print(f"catalog validation failed: {error}", file=sys.stderr)
        sys.exit(1)
