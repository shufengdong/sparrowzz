"""对实际共同案例和八表交付验证版本化机器合同、主键和运行身份。"""
import argparse
import os
import json
from pathlib import Path

import pyarrow.parquet as pq
from jsonschema import Draft202012Validator
from referencing import Registry, Resource


def verify(case, run, schemas):
    schemas = schemas.resolve()
    definitions = {path.name: json.loads(path.read_text()) for path in schemas.glob("*.schema.json")}
    registry = Registry().with_resources((str(schemas / name), Resource.from_contents(value)) for name, value in definitions.items())
    def validate(name, path):
        schema = {**definitions[name + ".schema.json"], "$id": str(schemas / (name + ".schema.json"))}
        value = json.loads(path.read_text())
        Draft202012Validator(schema, registry=registry).validate(value)
        return value
    manifest = validate("case", case / "case.json")
    validate("links", case / "links.json")
    for feeder in manifest["feeders"]:
        validate("feeder", case / feeder["root"] / "manifest.json")
    metadata = validate("result", run / "metadata.json")
    if not metadata["complete"] or metadata["case_digest"] != manifest["case_digest"]:
        raise ValueError("不是指定案例的完整联合交付")
    for line in (run / "steps.jsonl").read_text().splitlines():
        step_path = run / json.loads(line)["path"]
        step = validate("step", step_path)
        validate("master", step_path.parent / step["master"]["path"])
    tables = json.loads((schemas / "tables.catalog.json").read_text())
    outputs = json.loads((schemas / "outputs.catalog.json").read_text())["tables"]
    sizes = {}
    for name in tables["outputs"]:
        table = pq.read_table(run / (name + ".parquet"))
        actual = [{"name": f.name, "dtype": str(f.type), "nullable": f.nullable} for f in table.schema]
        if actual != outputs[name]:
            raise ValueError(f"{name} 的实际列或类型与机器合同不同")
        if set(table.column("run_id").to_pylist()) != {metadata["run_id"]}:
            raise ValueError(f"{name} 混入其他运行身份")
        keys = list(zip(*(table.column(key).to_pylist() for key in tables["keys"][name]), strict=True))
        if len(keys) != len(set(keys)) or any(any(value is None for value in key) for key in keys):
            raise ValueError(f"{name} 主键重复或为空")
        if name == "metadata" and table.column("complete").to_pylist() != [True]:
            raise ValueError("八表元数据未声明完整")
        sizes[name] = table.num_rows
    return dict(passed=True, case_digest=manifest["case_digest"], run_id=metadata["run_id"], rows=sizes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--schemas", type=Path, default=Path(os.environ["EIG_RS_ROOT"]) / "psa/schemas/td/v1")
    args = parser.parse_args()
    print(json.dumps(verify(args.case, args.run, args.schemas), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
