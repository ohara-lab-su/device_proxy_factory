# Integrate a device package with DeviceProxy

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/integration-contract.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/integration-contract.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

The common `DeviceProxy` can use existing registrations in `grpc_frame` and
`ese774_frame`. Applications import the device registration module and pass
the registered name and device configuration to the factory.

## Register a client in the device package

This excerpt shows how `wi5000.server_grpc` registers the WI-5000 client.
The registration runs once when Python loads the module.

```python
from grpc_frame.device_proxy import register_device_proxy
from .client import WI5000GrpcClient

register_device_proxy(
    "WI5000Ctrl",
    sync_client_cls=WI5000GrpcClient,
    default_async_mode=False,
    aliases=["wi5000"],
)
```

Both `WI5000Ctrl` and `wi5000` select the same synchronous client.
For COBOTTA, `cobotta2.server_fastapi` registers both clients with ese774
and defaults to the asynchronous client. Pass `async_mode=False` for the
synchronous client. Delegating construction to the original framework
also preserves its log subscription settings.

For a device without a supported framework registration, pass a factory
function or client class to the common `register_device_proxy(name, creator)`
during device package initialization. Use `make_async_sync_factory` to
select between synchronous and asynchronous clients.

## Check registrations from an application

```python
import cobotta2.server_fastapi
import wi5000.server_grpc
from device_proxy_factory import list_device_proxies

names = list_device_proxies()
```

With only these devices registered, the result is
`['CobottaCtrl', 'WI5000Ctrl', 'cobotta', 'wi5000']`.
Listing names creates no clients. If a name is missing, check that the
registration module was imported in the same process. Duplicate names
across registries, including aliases, raise `ValueError`.

The [WI-5000 and COBOTTA example](howto.md) shows how to load existing
YAML files into device-specific `Config` objects and pass them via `config=`.

## Dependencies and type completion

Declare `device-proxy-factory>=0.0.2` alongside the transport framework in the
device package's `pyproject.toml`. If remote access is optional, include
both in the same extra to preserve the dependencies for local use.
Version 0.0.2 introduced `update_device_stub` for per-device type updates.

For dynamically bound methods, call the framework's `make_pyi` modules from
the device package's generation script. Ship the resulting stubs with the
dedicated clients. The generated `device_proxy_factory-stubs/core.pyi` references the client type for each
name and mode. After changing registrations, follow the
[type completion instructions](howto.md).

## Device-specific type update module

Ship `install-pyi.py` at the import root of each device package. In this example, importing
`cap_inspector.server_grpc` registers CapInspector with gRPC without opening
a device connection or starting a server.

```python
import cap_inspector.server_grpc
from grpc_frame import get_device_proxy_entry

if __name__ == "__main__":
    from device_proxy_factory.make_pyi import update_device_stub

    name = "CapInspector"
    update_device_stub(name, get_device_proxy_entry(name))
```

For devices with aliases, pass each alias and its entry to the same function.
Users need no arguments or paths.

Use the transport framework's `get_device_proxy_entry` here. The common
Factory function of the same name returns only the name and creator, without
the client classes needed for typing. Before release, check the wheel contents
and run the installed module outside the source tree. For this example, use
`python -m cap_inspector.install-pyi`.
