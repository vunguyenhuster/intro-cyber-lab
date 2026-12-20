"""Windows-compatible runner for this lab's unittest suite.

The supplied timeout_decorator depends on SIGALRM, which Windows does not
provide. This runner replaces only the timeout wrapper with an identity
decorator; test assertions and cryptographic implementation are unchanged.
"""
import sys
import types
import unittest

shim = types.ModuleType("timeout_decorator")
shim.timeout = lambda seconds: (lambda function: function)
sys.modules["timeout_decorator"] = shim
sys.path.insert(0, "tests")
import test_messenger  # noqa: E402

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(test_messenger.TestFramework)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
