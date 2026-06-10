"""Regression tests for CLI output flushing."""

import builtins
from types import SimpleNamespace

import cli


class _FakeLoop:
    def __init__(self):
        self.scheduled = 0

    def is_running(self):
        return True

    def call_soon_threadsafe(self, fn):
        self.scheduled += 1
        fn()


def test_cprint_flushes_after_prompt_toolkit_print(monkeypatch):
    printed = []
    flushed = []

    import prompt_toolkit.application as pt_app

    monkeypatch.setattr(pt_app, "get_app_or_none", lambda: None)
    monkeypatch.setattr(cli, "_pt_print", lambda value: printed.append(value))
    monkeypatch.setattr(cli.sys.stdout, "flush", lambda: flushed.append(True))

    cli._cprint("streamed token")

    assert printed
    assert flushed == [True]


def test_cprint_fallback_print_uses_flush_true(monkeypatch):
    calls = []

    import prompt_toolkit.application as pt_app

    monkeypatch.setattr(pt_app, "get_app_or_none", lambda: None)
    monkeypatch.setattr(cli, "_pt_print", lambda _value: (_ for _ in ()).throw(OSError("no console")))

    def fake_print(*args, **kwargs):
        calls.append((args, kwargs))

    monkeypatch.setattr(builtins, "print", fake_print)

    cli._cprint("fallback output")

    assert calls == [(('fallback output',), {"flush": True})]


def test_cprint_flushes_inside_run_in_terminal_callback(monkeypatch):
    printed = []
    flushed = []
    loop = _FakeLoop()
    app = SimpleNamespace(_is_running=True, loop=loop)

    import prompt_toolkit.application as pt_app

    def fake_run_in_terminal(fn):
        fn()
        return None

    monkeypatch.setattr(pt_app, "get_app_or_none", lambda: app)
    monkeypatch.setattr(pt_app, "run_in_terminal", fake_run_in_terminal)
    monkeypatch.setattr(cli, "_pt_print", lambda value: printed.append(value))
    monkeypatch.setattr(cli.sys.stdout, "flush", lambda: flushed.append(True))

    cli._cprint("background output")

    assert loop.scheduled == 1
    assert printed
    assert flushed == [True]
