import unittest
from unittest.mock import patch, call
import engine


class Routing(unittest.TestCase):
    def setUp(self):
        self.devices = dict(auto="auto", cpu="cpu")
        self.devices.update({"gpu:1":"dedicated", "gpu:0":"integrated"})

    def test_cpu_only(self):
        with patch.object(engine, "options", {"auto":"auto","cpu":"cpu"}), patch.object(engine,"infer") as run:
            engine.run_device(None,"auto")
            run.assert_called_once_with(None,"cpu")

    def test_retry(self):
        with patch.object(engine,"options",self.devices), patch.object(engine,"failed",set()), patch.object(engine,"infer",side_effect=[RuntimeError(), RuntimeError(), 1, 2, 3]) as run:
            result, label = engine.run_device(None, "auto")
            self.assertTrue(label.startswith("CPU"))
            self.assertEqual(result, 1)
            engine.run_device(None, "auto")
            self.assertEqual(engine.run_device(None,"gpu:1"), (3,"dedicated"))
            self.assertEqual(run.call_args_list,[call(None,k) for k in ("gpu:1","gpu:0","cpu","cpu","gpu:1")])
