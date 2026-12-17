# How-to

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/device_proxy_factory/en/howto.html) [![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/device_proxy_factory/ja/howto.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fdevice__proxy__factory-181717?logo=github)](https://github.com/ohara-lab-su/device_proxy_factory/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/device_proxy_factory/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

## Install from source

Run the following command from the repository root. Install the device packages
and transport frameworks you use separately.

```bash
python -m pip install .
```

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

### Check the result

The device declarations previously bundled with 0.0.1 now live in
`device_proxy_factory-stubs/core.pyi` in the environment you updated.
Inspect the types of these expressions in your IDE. Evaluating them constructs
clients, so you can check completion without running the code.

```python
import cap_inspector.server_grpc
from device_proxy_factory import DeviceProxy

camera = DeviceProxy("CapInspector")  # AsyncCapInspectorClient
```

Passing `async_mode=True` gives the same type. Passing `async_mode=False`
selects `SyncCapInspectorClient`. The device registration sets the default.

If Python cannot find `cap_inspector.install-pyi`, check whether the device
package loaded by that interpreter includes the module. If it cannot import
`update_device_stub`, check the Factory version and import location.
The function is available starting with Factory 0.0.2.

## Use WI-5000 and COBOTTA together

Import the device modules to register WI-5000 with gRPC and COBOTTA with
ese774. The common `DeviceProxy` uses those registrations directly.
The example assumes `wi_config` and `cobotta_config` loaded from the existing
device YAML files and a shared application `logger`.

Run `examples/wi5000_cobotta.py` with Python 3.9+ alongside the `wi5000`
and `cobotta2` projects. Start both servers first. Run the client on the
WI-5000 server PC if it listens on loopback.

Move COBOTTA +5 mm along the base Z axis from its current position. Once
the move finishes, WI-5000 measures once. The server selects the interpolation
mode. Check the path and speed before running with the motor on. Configure
WI-5000 for normal capture and an external Ethernet trigger. The server retains
arm control. The robot stays at the new position and moves another +5 mm
on each run.

```python
import logging
from pathlib import Path

import cobotta2.server_fastapi
import wi5000.server_grpc
from cobotta2 import Config as CobottaConfig
from device_proxy_factory import DeviceProxy
from wi5000.config import Config as WI5000Config
from x_logger import XLogger

save_dir = Path(__file__).parent / "results"
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = XLogger(log_level="info", logger_name="device_client")
projects = Path(__file__).resolve().parents[2]
wi_config = WI5000Config(projects / "wi5000/example/config_wi5000.yml")
cobotta_config = CobottaConfig(
    projects / "cobotta2/examples/config_cobotta2_server1.yaml",
)

wi = DeviceProxy("WI5000Ctrl", config=wi_config, logger=logger)

cobotta = DeviceProxy("CobottaCtrl", config=cobotta_config, logger=logger, async_mode=False)

if not cobotta.take_arm():
    raise RuntimeError("COBOTTA take_arm failed")

start = cobotta.get_current_position()
if not start:
    raise RuntimeError("COBOTTA get_current_position failed")

if not cobotta.move(target=start, offset=(0, 0, 5), path_blend="@E", is_async=False):
    raise RuntimeError("COBOTTA move failed")

result = wi.meas(save_dir)
logger.info(f"Measurement #{result['measurement_number']} passed={result['result']}")
```

WI-5000 defaults to synchronous calls. COBOTTA defaults to asynchronous
calls, so this example selects `async_mode=False`.
For devices without a supported registry, use
`register_device_proxy(name, creator)` directly.

## One device

Import just the registration module for the device you need and use the shared `DeviceProxy`.
