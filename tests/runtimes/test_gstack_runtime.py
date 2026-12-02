"""D-055: gstack's /qa and browse are installed inside Agylite's home, never in ~/.claude/skills."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agylite.runtimes import gstack


class TestGstackLocation(unittest.TestCase):
    def test_install_lives_in_agylite_home_and_setup_uses_its_own_config_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, user = Path(tmp) / "agy", Path(tmp) / "user"
            self.assertEqual(gstack.install_dir(home), home / "runtimes" / "gstack" / "skills" / "gstack")
            self.assertNotIn(".claude", str(gstack.install_dir(home).relative_to(tmp)))
            calls = []

            def run(cmd, **kw):
                calls.append((cmd, kw.get("env") or {}))
                if cmd[:2] == ["git", "clone"]:
                    (Path(cmd[-1]) / ".git").mkdir(parents=True)
                return mock.Mock(returncode=0, stdout="", stderr="")
            with mock.patch.object(gstack, "bun_version", return_value=(9, 9, 9)), \
                    mock.patch.object(gstack, "pin", return_value="abc1234"), \
                    mock.patch.object(gstack.subprocess, "run", side_effect=run):
                out = gstack.install(home, user_home=user, log=lambda *_: None)
            setup = [env for cmd, env in calls if cmd[0] == "./setup"]
            self.assertEqual(setup[0]["CLAUDE_CONFIG_DIR"], str(home / "runtimes" / "gstack"))
            self.assertEqual(out["settings_json"], {"added": [], "removed": []})
            self.assertFalse((user / ".claude").exists())


if __name__ == "__main__":
    unittest.main()
