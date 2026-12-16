# Integrate a device package with DeviceProxy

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

Declare `device-proxy-factory>=0.0.1,!=0.2.0` alongside the transport framework in the
device package's `pyproject.toml`. If remote access is optional, include
both in the same extra to preserve the dependencies for local use.

For dynamically bound methods, call the framework's `make_pyi` modules from
the device package's generation script. Ship the resulting stubs with the
dedicated clients. The shared `core.pyi` references the client type for each
name and mode. After changing registrations, follow the
[type completion instructions](howto.md).
