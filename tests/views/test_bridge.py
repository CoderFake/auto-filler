from autofill.views.bridge import Bridge


def test_request_run_emits_run_requested_signal(qtbot):
    bridge = Bridge()
    with qtbot.waitSignal(bridge.run_requested, timeout=1000) as blocker:
        bridge.requestRun("a@b.com", "hunter2", "Jane Doe", "https://example.com/register")
    assert blocker.args == [
        "a@b.com",
        "hunter2",
        "Jane Doe",
        "https://example.com/register",
    ]


def test_append_log_updates_log_text_and_emits_notify(qtbot):
    bridge = Bridge()
    with qtbot.waitSignal(bridge.logTextChanged, timeout=1000):
        bridge.append_log("hello")
    assert bridge.logText == "hello"

    with qtbot.waitSignal(bridge.logTextChanged, timeout=1000):
        bridge.append_log("world")
    assert bridge.logText == "hello\nworld"


def test_clear_log_empties_log_text_and_emits_notify(qtbot):
    bridge = Bridge()
    bridge.append_log("something")
    with qtbot.waitSignal(bridge.logTextChanged, timeout=1000):
        bridge.clearLog()
    assert bridge.logText == ""


def test_set_running_updates_running_property(qtbot):
    bridge = Bridge()
    with qtbot.waitSignal(bridge.runningChanged, timeout=1000):
        bridge.set_running(True)
    assert bridge.running is True


def test_populate_sets_saved_properties(qtbot):
    bridge = Bridge()
    bridge.populate(
        email="a@b.com",
        password="hunter2",
        urls_text="https://example.com/register",
        user_info_text="Jane Doe",
    )
    assert bridge.savedEmail == "a@b.com"
    assert bridge.savedPassword == "hunter2"
    assert bridge.savedUrlsText == "https://example.com/register"
    assert bridge.savedUserInfoText == "Jane Doe"
