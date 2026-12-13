import hashlib
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
PREFIX = "Al1ranger/layered-occlusion-map/" + "a" * 40 + "/fixtures/"
HOST = "https://raw.githubusercontent.com/"


@pytest.fixture
def visibility(direct_deploy, monkeypatch):
    contract = direct_deploy(str(ROOT / "contracts/LayeredOcclusionMap.py"))
    module = sys.modules[type(contract._instance).__module__]
    vm = module.gl.vm

    def direct_sandbox(callback):
        # Supply the sandbox result envelope missing from the direct harness.
        try:
            return vm.Return(callback())
        except vm.UserError as error:
            return error

    monkeypatch.setattr(vm, "spawn_sandbox", direct_sandbox)
    return contract, module


def mock_scene(vm, name, body=None):
    body = (ROOT / "fixtures" / name).read_bytes() if body is None else body
    coordinate = PREFIX + name
    vm.clear_mocks()
    vm.mock_web(re.escape(HOST + coordinate) + "$", {
        "method": "GET", "response": {"status": 200, "headers": {}, "body": body},
    })
    return coordinate, hashlib.sha256(body).hexdigest()


def test_crossing_changes_from_hidden_to_visible(visibility, direct_vm):
    contract, _ = visibility
    for name, labels in (("screen-down.json", ["screen"]), ("screen-up.json", ["descending", "rising"])):
        args = mock_scene(direct_vm, name)
        scene = contract.compile_scene(*args)
        assert direct_vm.run_validator()
        assert contract.get_scene(args[1]) == scene
        assert contract.compile_scene(*args) == scene
        assert contract.visible_at(args[1], 7, 2) == {"status": "VISIBLE", "labels": labels}
        assert contract.visible_at(args[1], 14, 4)["labels"] == labels
        assert contract.visible_at(args[1], 7, 1) == {"status": "CLEAR", "labels": []}
        assert contract.visible_at(args[1], 8, 1)["labels"] == ["island"]
        assert ([7, 2] in [row[:2] for row in scene["diagram"]]) == (len(labels) == 2)


def test_validator_rejects_changed_geometry(visibility, direct_vm):
    contract, _ = visibility
    args = mock_scene(direct_vm, "screen-down.json")
    contract.compile_scene(*args)
    mock_scene(direct_vm, "screen-down.json", (ROOT / "fixtures/screen-up.json").read_bytes())
    assert not direct_vm.run_validator()


def test_reversed_and_coincident_segments(visibility, direct_vm):
    contract, _ = visibility
    body = json.dumps([["long", 0, 0, 10, 10], ["short", 8, 8, 2, 2]]).encode()
    args = mock_scene(direct_vm, "coincident.json", body)
    scene = contract.compile_scene(*args)
    assert scene["segments"][1] == ["short", 2, 2, 8, 8]
    assert contract.visible_at(args[1], 2, 1)["labels"] == ["long", "short"]
    assert contract.visible_at(args[1], 8, 1)["labels"] == ["long", "short"]
    assert contract.visible_at(args[1], 81, 10)["labels"] == ["long"]


def test_all_event_and_interval_answers_match_direct_interpolation(visibility):
    _, module = visibility
    rng = random.Random(165)
    for _ in range(64):
        segments = []
        for index in range(10):
            x0, x1 = sorted(rng.sample(range(20), 2))
            segments.append([str(index), x0, rng.randrange(20), x1, rng.randrange(20)])
        diagram = module.visibility_diagram(segments)
        events = [Fraction(n, d) for n, d, *_ in diagram]
        samples = events + [(left + right) / 2 for left, right in zip(events, events[1:])]
        samples.extend(Fraction(numerator, 11) for numerator in range(220))
        for x in samples:
            depths = {
                label: (z0 * (x1 - x) + z1 * (x - x0)) / (x1 - x0)
                for label, x0, z0, x1, z1 in segments if x0 <= x <= x1
            }
            expected = sorted(label for label, depth in depths.items() if depth == min(depths.values()))
            assert module.labels_at(diagram, x.numerator, x.denominator) == expected
