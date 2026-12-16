"""通信方式に依存しない、デバイスクラス名からのクライアント生成ファクトリ。"""
import sys
from types import ModuleType
from typing import Any, Callable, Dict, Iterator, List, NamedTuple


class DeviceProxyEntry(NamedTuple):
    device_class: str
    creator: Callable[..., Any]


_REGISTRY: Dict[str, DeviceProxyEntry] = {}


def _loaded_frames() -> Iterator[ModuleType]:
    """機器パッケージが読み込んだ登録モジュールだけを参照する。"""
    for name in ("ese774_frame.clients.device_proxy", "grpc_frame.device_proxy"):
        frame = sys.modules.get(name)
        if frame is not None:
            yield frame


def register_device_proxy(device_class: str, creator: Callable[..., Any]) -> None:
    """フレームに登録されていない生成処理を共通側に登録する。"""
    if (
        not isinstance(device_class, str)
        or not device_class.strip()
        or device_class != device_class.strip()
    ):
        raise ValueError("device_class must be a nonempty, trimmed string")
    if not callable(creator):
        raise TypeError("creator must be callable")
    try:
        get_device_proxy_entry(device_class)
    except KeyError:
        _REGISTRY[device_class] = DeviceProxyEntry(device_class, creator)
        return
    raise ValueError(f"device class already registered: {device_class}")


def unregister_device_proxy(device_class: str) -> None:
    """共通側の直接登録だけを解除する。フレーム側の登録は変更しない。"""
    del _REGISTRY[device_class]


def get_device_proxy_entry(device_class: str) -> DeviceProxyEntry:
    """登録名または別名を解決し、登録元の生成処理を返す。"""
    entry = _REGISTRY.get(device_class)
    for frame in _loaded_frames():
        try:
            frame.get_device_proxy_entry(device_class)
        except KeyError:
            continue
        if entry is not None:
            raise ValueError(f"ambiguous device class: {device_class}")
        entry = DeviceProxyEntry(device_class, frame.create_device_proxy(device_class))
    if entry is None:
        raise KeyError(device_class)
    return entry


def list_device_proxies() -> List[str]:
    """共通側とフレーム側の登録名・別名を辞書順で返す。"""
    names = set(_REGISTRY)
    for frame in _loaded_frames():
        for name in frame.list_device_proxies():
            if name in names:
                raise ValueError(f"ambiguous device class: {name}")
            names.add(name)
    return sorted(names)


def DeviceProxy(device_class: str, *args: Any, **kwargs: Any) -> Any:
    """登録済み creator を呼び出す。引数は一切解釈せず転送する。"""
    return get_device_proxy_entry(device_class).creator(*args, **kwargs)


def create_device_proxy(device_class: str) -> Callable[..., Any]:
    """デバイスクラス名を固定したローカルファクトリを返す。"""
    def proxy(*args: Any, **kwargs: Any) -> Any:
        return DeviceProxy(device_class, *args, **kwargs)
    return proxy
