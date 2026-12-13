"""薄启动器：冻结执行前身份后仅 exec 一次 tensoreval，无优化或物理计算。"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = ROOT.parents[3]
DEFAULT_BIN = REPOSITORY / 'target/psa-full-regression-cache-20261204/release/tensoreval'
IDENTITY_SCHEMA = 'ieee123-restoration-native-execution-v1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_paths():
    paths = [ROOT / 'README.md', ROOT / 'source-lock.json']
    for folder in ['native', 'scripts', 'aoes', 'inputs', 'source']:
        paths.extend(path for path in (ROOT / folder).rglob('*') if path.is_file() and '__pycache__' not in path.parts)
    sources = {str(path.relative_to(ROOT)):path for path in sorted(paths)}
    sources['shared_sources/aoe_build.py'] = ROOT.parents[1]/'tools/aoe_build.py'
    return sources


def prepare_execution(binary, output):
    binary, output = Path(binary).resolve(), Path(output).resolve()
    if output.exists() and any(output.iterdir()):
        raise RuntimeError('结果目录非空，拒绝覆盖')
    entry = ROOT / 'native/main.rss'
    binary_sha256 = digest(binary.read_bytes())
    sources = {name: path.read_bytes() for name,path in source_paths().items()}
    output.mkdir(parents=True, exist_ok=True)
    snapshot = output / 'input_snapshot'
    for name, data in sources.items():
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    manifest = {name: digest(data) for name, data in sources.items()}
    argv = [str(binary), '--df', str(entry), '--result-dir', str(output)]
    identity = {'schema': IDENTITY_SCHEMA, 'prepared_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'binary': str(binary), 'binary_sha256': binary_sha256,
                'entry': 'native/main.rss', 'entry_sha256': manifest['native/main.rss'],
                'working_directory': str(REPOSITORY), 'argv': argv,
                'snapshot_directory': 'input_snapshot', 'source_sha256': manifest}
    (output / 'execution_identity.json').write_text(json.dumps(identity, ensure_ascii=False, indent=2) + '\n')
    return binary, argv


def validate_execution_identity(output):
    output = Path(output).resolve()
    path = output / 'execution_identity.json'
    assert path.is_file(), '缺少启动前执行身份；正式运行须用 scripts/run.py，裸 CLI 诊断须显式 --allow-probe'
    identity = json.loads(path.read_text())
    assert identity.get('schema') == IDENTITY_SCHEMA, '执行身份不是受支持的启动前记录'
    current_sources = source_paths()
    expected = set(current_sources)
    manifest = identity['source_sha256']
    assert set(manifest) == expected, '执行前源码快照清单不完整'
    assert identity['snapshot_directory'] == 'input_snapshot'
    for name, expected_digest in manifest.items():
        snapshot = output / 'input_snapshot' / name
        assert snapshot.is_file() and digest(snapshot.read_bytes()) == expected_digest, '执行前快照损坏：' + name
        assert digest(current_sources[name].read_bytes()) == expected_digest, '执行后案例源码或输入变化：' + name
    assert identity['entry'] == 'native/main.rss'
    assert identity['entry_sha256'] == manifest['native/main.rss'], '运行入口身份不一致'
    binary = Path(identity['binary'])
    assert binary.is_file() and digest(binary.read_bytes()) == identity['binary_sha256'], '实际运行二进制身份变化或丢失'
    assert identity['working_directory'] == str(REPOSITORY), '运行工作目录身份不一致'
    argv = identity['argv']
    assert len(argv) == 5 and argv[:4] == [str(binary), '--df', str(ROOT / 'native/main.rss'), '--result-dir'], '原生 CLI 启动参数身份不一致'
    return identity


def run(binary, output):
    binary, argv = prepare_execution(binary, output)
    os.chdir(REPOSITORY)
    os.execv(str(binary), argv)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tensoreval-bin', type=Path, default=DEFAULT_BIN)
    parser.add_argument('--output', type=Path, default=ROOT / ('results_native_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
    args = parser.parse_args()
    run(args.tensoreval_bin, args.output)
