# LayeredOcclusionMap

Given a published set of segments, identify the nearest visible segment at every horizontal position. The leader and validators independently download the full commit-pinned scene, check its SHA-256, and agree on every normalized endpoint and label. The exact geometry determines the stored visibility diagram. [GenLayer web access](https://docs.genlayer.com/developers/intelligent-contracts/features/web-access)

`compile_scene(coordinate, digest)` takes a pinned GitHub path in `owner/repo/commit/file.json` form and a lowercase SHA-256. The JSON contains 1–12 rows of `[label, x0, depth0, x1, depth1]`. Coordinates are integers from 0 to 1,000, x endpoints must differ, and labels must be unique. Smaller depth is nearer the viewer. A digest identifies an immutable compiled scene.

`get_scene(digest)` returns the segments and the diagram. Each event is `[x_numerator, x_denominator, labels_at_x, labels_after_x]`. The final array describes the open interval up to the next event. The builder checks endpoints and pairwise crossings with rational arithmetic and removes events that never change visibility. Shared endpoints, ties, coincident spans, and gaps are represented explicitly. [Lower envelope diagrams](https://doc.cgal.org/6.0/Envelope_2/index.html)

`visible_at(digest, numerator, denominator)` evaluates the compiled diagram at an exact rational coordinate. In the synthetic fixtures a foreground screen covers a crossing at `7/2`. Moving only the screen behind the other segments exposes both labels at that position.

```sh
python -m pip install -r requirements-dev.txt
genvm-lint check contracts/LayeredOcclusionMap.py
python -m pytest tests -q
```

[StudioNet contract](https://explorer-studio.genlayer.com/address/0x3eb70186D2f829E448C97B14496d5DE3C9940e0c) · [Live verification](LIVE_PROOFS.md) · [Submission](SUBMISSION.md)
