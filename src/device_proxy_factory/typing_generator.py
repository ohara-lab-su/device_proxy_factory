"""指定した機器のフレーム登録または従来の JSON から共通スタブを生成する。"""
import argparse
import ast
import importlib
import json
import keyword
from pathlib import Path


def _device_info(name, entry):
    """通信フレームの登録を型生成用の入力に変換する。"""
    device = {
        "device_class": name,
        "default_async_mode": entry.default_async_mode,
    }
    for key, cls in (
        ("sync_client", entry.sync_client_cls),
        ("async_client", entry.async_client_cls),
    ):
        if cls is not None:
            device[key] = f"{cls.__module__}.{cls.__name__}"
    return device


def _registered_devices(modules):
    """明示された入口を読み込み、クライアントを生成せず登録内容を取得する。"""
    from device_proxy_factory.core import _loaded_frames

    for module in modules:
        importlib.import_module(module)

    devices = []
    for frame in _loaded_frames():
        for name in frame.list_device_proxies():
            entry = frame.get_device_proxy_entry(name)
            device = _device_info(name, entry)
            # 汎用クライアントだけの登録には機器固有の型を付けない。
            if "sync_client" in device or "async_client" in device:
                devices.append(device)
    if not devices:
        raise ValueError("専用クライアントの登録がありません。機器の公開入口を確認してください。")
    return devices


def _identifier(value):
    return isinstance(value, str) and value.isidentifier() and not keyword.iskeyword(value)


def _qualified_class(value):
    if not isinstance(value, str) or "." not in value:
        raise ValueError("クライアント型は 'package.module.ClassName' 形式で指定してください")
    module, cls = value.rsplit(".", 1)
    for part in module.split("."):
        if not _identifier(part):
            break
    else:
        if _identifier(cls):
            return module, cls
    raise ValueError("クライアント型のモジュール名またはクラス名が不正です: " + value)


def _literal_value(annotation):
    value = annotation.slice
    # Python 3.7 と 3.8 では添字が Index で包まれる。
    if type(value).__name__ == "Index":
        value = value.value
    return ast.literal_eval(value)


def _read_devices(path):
    """生成済みの型宣言を実行せず、登録名ごとの戻り型だけを復元する。"""
    if not path.exists():
        return {}
    imports = {}
    devices = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.asname:
                    imports[alias.asname] = f"{node.module}.{alias.name}"
            continue
        if not isinstance(node, ast.FunctionDef) or node.name != "DeviceProxy":
            continue
        annotation = node.args.args[0].annotation
        if isinstance(annotation, ast.Name) and annotation.id == "str":
            continue
        name = _literal_value(annotation)
        client = imports[node.returns.id]
        device = devices.setdefault(name, {"device_class": name})
        if not node.args.kwonlyargs:
            device["client"] = client
            continue
        mode = node.args.kwonlyargs[0].annotation
        if not isinstance(mode, ast.Subscript) and ast.literal_eval(mode) is None:
            device["default_async_mode"] = device.get("async_client") == client
        elif _literal_value(mode):
            device["async_client"] = client
            device.setdefault("default_async_mode", False)
        else:
            device["sync_client"] = client
            device.setdefault("default_async_mode", True)
    return devices


def generate_device_proxy_pyi(devices, output):
    """デバイス名→専用クライアント型の対応を含む core.pyi を生成する。

    devices は明示的な辞書の配列。専用クライアントの .pyi はコピーしない。
    """
    if not isinstance(devices, list):
        raise ValueError("devices は配列で指定してください")
    names = set()
    imports = {}
    definitions = []
    for device in devices:
        if not isinstance(device, dict):
            raise ValueError("各デバイスは辞書で指定してください")
        name = device.get("device_class")
        if not isinstance(name, str) or not name.strip() or name != name.strip() or name in names:
            raise ValueError("デバイスクラス名が不正または重複しています: {!r}".format(name))
        names.add(name)
        single = device.get("client")
        async_cls = device.get("async_client")
        sync_cls = device.get("sync_client")
        if (single is None) == (async_cls is None and sync_cls is None):
            raise ValueError("{}: client または async_client/sync_client を指定してください".format(name))
        key = repr(name)
        if single is not None:
            module, cls = _qualified_class(single)
            alias = imports.setdefault((module, cls), f"_Client_{len(imports)}")
            definitions.append(
                f"@overload\ndef DeviceProxy(device_class: Literal[{key}], "
                f"*args: Any, **kwargs: Any) -> {alias}: ...",
            )
        else:
            default = device.get("default_async_mode", True)
            if not isinstance(default, bool):
                raise ValueError("default_async_mode は bool で指定してください")
            aliases = {}
            for mode, qualified in ((True, async_cls), (False, sync_cls)):
                if qualified is None:
                    continue
                module, cls = _qualified_class(qualified)
                alias = imports.setdefault((module, cls), f"_Client_{len(imports)}")
                aliases[mode] = alias
                definitions.append(
                    f"@overload\ndef DeviceProxy(device_class: Literal[{key}], "
                    f"*args: Any, async_mode: Literal[{mode}], **kwargs: Any) -> {alias}: ...",
                )
            if default in aliases:
                definitions.append(
                    f"@overload\ndef DeviceProxy(device_class: Literal[{key}], "
                    f"*args: Any, async_mode: None = None, **kwargs: Any) -> {aliases[default]}: ...",
                )
    import_lines = []
    for (module, cls), alias in imports.items():
        import_lines.append(f"from {module} import {cls} as {alias}")

    lines = [
        '"""生成ファイル。専用クライアント型は各デバイスパッケージの .pyi に従う。"""',
        "from typing import Any, Callable, List, NamedTuple, Dict",
        "from typing_extensions import Literal, overload",
        *import_lines,
        "",
        "class DeviceProxyEntry(NamedTuple):",
        "    device_class: str",
        "    creator: Callable[..., Any]",
        "",
        "def register_device_proxy(device_class: str, creator: Callable[..., Any]) -> None: ...",
        "def unregister_device_proxy(device_class: str) -> None: ...",
        "def get_device_proxy_entry(device_class: str) -> DeviceProxyEntry: ...",
        "def list_device_proxies() -> List[str]: ...",
        "",
        *definitions,
    ]
    if definitions:
        lines.append("@overload")
    lines += [
        "def DeviceProxy(device_class: str, *args: Any, **kwargs: Any) -> Any: ...",
        "def create_device_proxy(device_class: str) -> Callable[..., Any]: ...",
        "",
    ]
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description="共通 DeviceProxy の型定義を生成")
    parser.add_argument("manifest", nargs="?", help="従来のデバイス型対応 JSON")
    parser.add_argument("output", help="生成先 core.pyi")
    parser.add_argument("--modules", nargs="+", help="登録を実行する機器モジュール名")
    args = parser.parse_args()
    if args.modules:
        if args.manifest:
            parser.error("JSON と --modules は同時に指定できません。")
        devices = _registered_devices(args.modules)
    elif args.manifest:
        data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        devices = data["devices"]
    else:
        parser.error("--modules または JSON を指定してください。")
    generate_device_proxy_pyi(devices, args.output)


if __name__ == "__main__":
    main()
