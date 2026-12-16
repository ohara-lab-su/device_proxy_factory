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
- No discovery, entry points, database, or protocol selector.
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

## Guides

- [Use WI-5000 and COBOTTA together](docs/en/howto.md)
- [Integrate a device package with DeviceProxy](docs/en/integration-contract.md)
- [Registration and client creation](docs/en/specification.md)

Keep names and aliases unique across registries. Conflicts raise `ValueError`.
Runtime registration does not update type hints. See [limitations](docs/en/limitations.md).

[Apache License 2.0](LICENSE)

## Type completion for the common DeviceProxy

The shared stub covers 35 names and aliases across 15 packages. For WI-5000 and COBOTTA the default
types are `WI5000GrpcClient` and `AsyncCobottaClient` respectively.
For COBOTTA, `async_mode=False` selects `SyncCobottaClient`. Method completion
uses the existing device stubs. No JSON file is needed.

When dynamically bound operations change, run the device package's generation
script. It imports the framework's `make_pyi` modules to generate the device stubs.

After a registration change, run the following command in an environment
where all target device packages are importable. Supply every target because
the output is replaced. Use trusted modules only, as import runs their code.

```bash
PYTHONPATH=src python -m device_proxy_factory.typing_generator \
    src/device_proxy_factory/core.pyi \
    --modules \
        aandd_reader.server_fastapi cobotta2.server_fastapi \
        dobot.server log_ctrl.server_grpc \
        mini_pix.server_grpc pm2cd.server_fastapi \
        smartlab_studio_ctrl.server_grpc.client ur.server \
        wi5000.server_grpc xdm1000.server_fastapi \
        cap_inspector.server_grpc n10w02.grpc_server \
        powder_level_monitor.server_grpc image_server.server_grpc \
        glyph_motion.server_fastapi aandd_reader.server_grpc \
        cobotta2.server_grpc
```

Ship the regenerated stub with the common package. The PyCharm environment
needs that version and the relevant device packages. Legacy JSON input remains available.
