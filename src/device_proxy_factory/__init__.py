"""デバイスクラス名に基づく共通クライアントファクトリ。"""
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
from .version import __version__ as __version__

from .core import (
    DeviceProxy, DeviceProxyEntry, create_device_proxy,
    get_device_proxy_entry, list_device_proxies,
    register_device_proxy, unregister_device_proxy,
)
from .factories import make_async_sync_factory

__all__ = [
    "DeviceProxy", "DeviceProxyEntry", "create_device_proxy",
    "get_device_proxy_entry", "list_device_proxies",
    "register_device_proxy", "unregister_device_proxy", "make_async_sync_factory",
]
