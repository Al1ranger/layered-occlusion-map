# StudioNet verification

Deployment and both scene compilations reached `FINALIZED` with `SUCCESS` and `MAJORITY_AGREE`. The deployed source matched commit `5860bbf65d9d17082cc8c4039c954c750b364071`.

- [StudioNet contract](https://explorer-studio.genlayer.com/address/0x3eb70186D2f829E448C97B14496d5DE3C9940e0c) · [Deployment receipt](https://explorer-studio.genlayer.com/transactions/0xf32e0f66b21be187789a32732b6f6409bec7d8ef36319a27ece941189b6d523b)
- The foreground screen is foremost at `7/2`, so the underlying crossing produces no diagram event there. [Pinned scene](https://github.com/Al1ranger/layered-occlusion-map/blob/5860bbf65d9d17082cc8c4039c954c750b364071/fixtures/screen-down.json) · [Compilation receipt](https://explorer-studio.genlayer.com/transactions/0x5d5e092e5b66ed386fd848962859b882788b8f53a1f3d49bf089039392862655)
- Moving the screen behind the scene exposes the point event `[7, 2, ["descending", "rising"], ["descending"]]`. The query at `7/2` returns both labels. [Pinned scene](https://github.com/Al1ranger/layered-occlusion-map/blob/5860bbf65d9d17082cc8c4039c954c750b364071/fixtures/screen-up.json) · [Compilation receipt](https://explorer-studio.genlayer.com/transactions/0xf00f116235467b41fa5307f60733750fd50dfeac126691546ca75ecd21dc4f79)

The results include both complete diagrams and point queries at `7/2` and `7`. Run `node scripts/live.mjs --verify-only` to check them through read-only RPC. [Machine-readable results](PROOFS.json)
