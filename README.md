# device-proxy-factory

[![en](https://img.shields.io/badge/lang-en-red.svg)](README.md)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

A small Python package that maps unique device-class names to callable client factories. It does **not** abstract HTTP
(`ese774_frame`), gRPC (`grpc_frame`), or Tango (`tango_frame`) transport. Its purpose is to instantiate device-specific
clients through one common `DeviceProxy`.

## Installation

```bash
pip install device-proxy-factory
```

[Setup and examples](https://ohara-lab-su.github.io/device_proxy_factory/en/howto.html) · [Changelog](CHANGELOG.md)

## Contract

- Registry key: unique device-class name; duplicate registration raises `ValueError`.
- Registry value: callable `creator`, including a client class directly.
- `DeviceProxy(device_class, *args, **kwargs)` forwards arguments unchanged to `creator` and does not interpret
  `async_mode`, `config`, `api_spec`, or transport.
- Optional `make_async_sync_factory` handles an async/sync client pair and interprets `async_mode` inside that factory.
- Runtime calls do not discover devices, read entry points or access a database.
- For a single device, import its registration module and use the shared `DeviceProxy`.

## Use WI-5000 and COBOTTA together

Import the device modules to register WI-5000 with gRPC and COBOTTA with
ese774. The common `DeviceProxy` uses those registrations directly.
The example assumes `wi_config` and `cobotta_config` loaded from the existing
device YAML files and a shared application `logger`.

```python
import cobotta2.server_fastapi
import wi5000.server_grpc
from device_proxy_factory import DeviceProxy

wi = DeviceProxy("WI5000Ctrl", config=wi_config, logger=logger)
cobotta = DeviceProxy("CobottaCtrl", config=cobotta_config, logger=logger, async_mode=False)
```

WI-5000 defaults to synchronous calls. COBOTTA defaults to asynchronous
calls, so this example selects `async_mode=False`.
For devices without a supported registry, use
`register_device_proxy(name, creator)` directly.

See the [complete example](examples/wi5000_cobotta.py) for the offset move and measurement.

## Public API

`DeviceProxy`, `DeviceProxyEntry`, `register_device_proxy`, `unregister_device_proxy`, `get_device_proxy_entry`,
`list_device_proxies`, `create_device_proxy`, `make_async_sync_factory`.

## Type completion for the common DeviceProxy

Factory 0.0.2 introduces per-device type completion. Install a device package
that includes `install-pyi.py`. For completion, run its module once per package
with the Python interpreter your IDE uses. For CapInspector, run this command.

```bash
python -m cap_inspector.install-pyi
```

The command updates synchronous and asynchronous return types from the device
registration. It preserves existing declarations without importing other
devices. It selects the destination for `device_proxy_factory-stubs`
automatically. Method signatures come from the device package.

pip does not run the command automatically. Repeat it when registrations change.
Applications still import the registration module at runtime. They do not
need to regenerate stubs at startup.

## Guides

- [Use WI-5000 and COBOTTA together](docs/en/howto.md)
- [Integrate a device package with DeviceProxy](docs/en/integration-contract.md)
- [Registration and client creation](docs/en/specification.md)

Keep names and aliases unique across registries. Conflicts raise `ValueError`.
Runtime registration does not update type hints. See [limitations](docs/en/limitations.md).

[Apache License 2.0](LICENSE)

## Author

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

K.OHARA (ohara@mat.shimane-u.ac.jp)
