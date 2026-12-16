# Limitations

1. **Registry support** covers loaded ese774 and gRPC registrations. Packages
   without a supported registry, including Tango, can register a creator directly.
2. **No automatic registration.** `pip install` alone does not register devices. Explicit import or initialization is required by design.
3. **Collisions** across sources, including aliases, raise `ValueError` when
   resolving that name or listing names. Each frame controls its own overwrites.
4. **Static typing** falls back to `Any` for unknown names or modes. Runtime
   registration does not update installed stubs.
5. **No hardware tests.** HTTP/gRPC/Tango connection and device lifecycle have not been integration-tested.
6. **Arguments unchanged.** The core does not transform constructor arguments. `async_mode` is supported only by factories that explicitly implement it.
7. **Process/thread behavior.** Registry is process-local and not shared across processes. Strict synchronization between registration, removal, and construction is not provided.
8. **Python support.** The common package targets Python 3.7 and later.
   Python 3.7 execution is unverified. Check each device package separately.
