# LayeredOcclusionMap — Exact Visibility from Published Geometry

**Contribution type**

Builder → Intelligent Contracts

LayeredOcclusionMap compiles a published set of line segments into an exact visibility diagram. The leader and validators independently download the entire pinned scene, verify its SHA-256, and agree on each segment's normalized endpoints and label. The agreed geometry determines the onchain index.

The contract distinguishes visibility at a point from visibility on the open interval that follows it. It computes every candidate crossing with rational arithmetic, preserves equally near segments, and removes crossings that stay occluded. Anyone can query the result by source digest and rational coordinate.

The synthetic scenes differ only in screen depth. One renders the screen foremost at `7/2`. The other exposes an exact tie between `descending` and `rising` at the same coordinate, with different segments foremost on either side.

[GitHub](https://github.com/Al1ranger/layered-occlusion-map)
