# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import hashlib
import json
import re
from fractions import Fraction
from itertools import combinations

from genlayer import *


PATH = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/[0-9a-f]{40}/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.json")
DIGEST = re.compile(r"[0-9a-f]{64}")
LABEL = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")


def acquire_scene(url, digest):
    response = gl.nondet.web.get(url)
    body = response.body
    if response.status != 200 or body is None or not 1 <= len(body) <= 4096:
        raise gl.vm.UserError("Pinned scene unavailable or oversized")
    if hashlib.sha256(body).hexdigest() != digest:
        raise gl.vm.UserError("Pinned scene digest mismatch")
    try:
        segments = json.loads(body.decode("utf-8"))
    except (ValueError, RecursionError) as error:
        raise gl.vm.UserError("Expected a JSON scene") from error
    if type(segments) is not list or not 1 <= len(segments) <= 12:
        raise gl.vm.UserError("Expected 1 to 12 segments")

    labels = set()
    normalized = []
    for entry in segments:
        if (type(entry) is not list or len(entry) != 5 or type(entry[0]) is not str
                or not LABEL.fullmatch(entry[0]) or any(
                    type(value) is not int or not 0 <= value <= 1000 for value in entry[1:]
                )):
            raise gl.vm.UserError("Expected a label and two bounded coordinate pairs")
        label, x0, z0, x1, z1 = entry
        if label in labels or x0 == x1:
            raise gl.vm.UserError("Expected unique labels and nonvertical segments")
        labels.add(label)
        if x0 > x1:
            x0, z0, x1, z1 = x1, z1, x0, z0
        normalized.append([label, x0, z0, x1, z1])
    return sorted(normalized)


def foremost(lines, x):
    depth = None
    labels = []
    for label, start, end, slope, intercept in lines:
        if start <= x <= end:
            current = slope * x + intercept
            if depth is None or current < depth:
                depth, labels = current, [label]
            elif current == depth:
                labels.append(label)
    return sorted(labels)


def visibility_diagram(segments):
    lines = []
    events = set()
    for label, x0, z0, x1, z1 in segments:
        slope = Fraction(z1 - z0, x1 - x0)
        lines.append((label, x0, x1, slope, z0 - slope * x0))
        events.update((Fraction(x0), Fraction(x1)))

    for first, second in combinations(lines, 2):
        _, left_a, right_a, slope_a, intercept_a = first
        _, left_b, right_b, slope_b, intercept_b = second
        if slope_a == slope_b:
            continue
        crossing = (intercept_b - intercept_a) / (slope_a - slope_b)
        if max(left_a, left_b) <= crossing <= min(right_a, right_b):
            events.add(crossing)

    ordered = sorted(events)
    diagram = []
    before = []
    for index, x in enumerate(ordered):
        at = foremost(lines, x)
        after = foremost(lines, (x + ordered[index + 1]) / 2) if index + 1 < len(ordered) else []
        if at != before or at != after:
            diagram.append([x.numerator, x.denominator, at, after])
        before = after
    return diagram


def labels_at(diagram, numerator, denominator):
    after = []
    for n, d, at, right in diagram:
        target = numerator * d
        event = n * denominator
        if target == event:
            return at
        if target < event:
            break
        after = right
    return after


class LayeredOcclusionMap(gl.Contract):
    diagrams: TreeMap[str, str]

    def __init__(self):
        pass

    @gl.public.write
    def compile_scene(self, coordinate: str, digest: str) -> dict:
        if (len(coordinate) > 240 or not PATH.fullmatch(coordinate)
                or coordinate.split("/")[1] in (".", "..") or not DIGEST.fullmatch(digest)):
            raise gl.vm.UserError("Expected a commit-pinned scene path and lowercase SHA-256")
        if digest in self.diagrams:
            return json.loads(self.diagrams[digest])
        url = "https://raw.githubusercontent.com/" + coordinate

        def acquire():
            return acquire_scene(url, digest)

        segments = gl.eq_principle.strict_eq(acquire)
        result = {"url": url, "sha256": digest, "segments": segments, "diagram": visibility_diagram(segments)}
        self.diagrams[digest] = json.dumps(result, sort_keys=True, separators=(",", ":"))
        return result

    @gl.public.view
    def get_scene(self, digest: str) -> dict:
        if not DIGEST.fullmatch(digest):
            raise gl.vm.UserError("Expected lowercase SHA-256")
        return json.loads(self.diagrams.get(digest, "{}"))

    @gl.public.view
    def visible_at(self, digest: str, numerator: u64, denominator: u32) -> dict:
        if denominator == 0:
            raise gl.vm.UserError("Expected a positive denominator")
        scene = self.get_scene(digest)
        if not scene:
            return {"status": "UNKNOWN_SCENE"}
        labels = labels_at(scene["diagram"], numerator, denominator)
        return {"status": "VISIBLE" if labels else "CLEAR", "labels": labels}
