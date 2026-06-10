"""Tests for terminal foreground/background guidance heuristics."""

from tools.terminal_tool import _foreground_background_guidance


def _guidance(command: str) -> str | None:
    return _foreground_background_guidance(command)


class TestForegroundBackgroundGuidance:
    def test_vite_package_manager_update_is_bounded(self):
        assert _guidance("npm update vite lodash axios") is None

    def test_vite_package_manager_install_is_bounded(self):
        assert _guidance("npm install vite") is None
        assert _guidance("pnpm add vite") is None
        assert _guidance("yarn add vite") is None
        assert _guidance("bun add vite") is None

    def test_vite_standalone_command_is_long_lived(self):
        assert _guidance("vite") is not None
        assert _guidance("vite --host 0.0.0.0") is not None

    def test_vite_exec_launchers_are_long_lived(self):
        assert _guidance("npx vite --host 0.0.0.0") is not None
        assert _guidance("npm exec vite -- --host 0.0.0.0") is not None
        assert _guidance("pnpm dlx vite --host 0.0.0.0") is not None
        assert _guidance("bunx vite --host 0.0.0.0") is not None

    def test_npm_run_dev_still_long_lived(self):
        assert _guidance("npm run dev") is not None
        assert _guidance("pnpm dev") is not None
        assert _guidance("yarn start") is not None

    def test_nodemon_package_install_is_still_not_a_server(self):
        assert _guidance("npm install nodemon") is None
        assert _guidance("npm update nodemon") is None
