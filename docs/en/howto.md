# How-to

## Install from source

Run the following command from the repository root. Install the device packages
and transport frameworks you use separately.

```bash
python -m pip install .
```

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
