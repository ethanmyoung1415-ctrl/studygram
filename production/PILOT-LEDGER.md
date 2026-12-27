# Production pilot ledger

2026-12-17 UTC

| Commit | Evidence | State |
| --- | --- | --- |
| `ac2588d82e9474ab075163d581601c44ccfc116e` | Single-job pilot | Implemented |
| `16ccc654f8b9b88649caa5158f561ffa7ca382cd` | Run [50106895962](https://github.com/ethanmyoung1415-ctrl/studygram/actions/runs/50106895962) | Failed during narration (torch.jit.script compatibility) |
| `80e5e6ab5f8a6257cca5c14c01a8fa473edfa99d` | Run [50119433817](https://github.com/ethanmyoung1415-ctrl/studygram/actions/runs/50119433817), job 154537337730 | Dependency install, pip check, CPU torch assertion and Python compilation step passed; narration/render step in progress as of 18:54 UTC |

Job logs retrieval returned HTTP 404 BlobNotFound while the job was running; job-step API provided the evidence above. No final render or visual approval yet. No artifact uploads or publication. Standard public-repository runners are free per https://docs.github.com/en/actions/concepts/billing-and-usage; artifact allowance and RTX 5080 access remain unverified.

Next: inspect completed job logs and quality report; add contact sheets and safe evidence retention; verify caption fit, audio/video duration, labels, motion and anatomy before publication. Existing accepted hearing video remains untouched. Do not mark lesson 2 complete until technical and visual gates pass. No measured unit turnaround yet.

## 2026-12-17 20:54 UTC

Run 50119433817, job 154537337730: completed successfully. Job API confirms narration/render/composition and final FFmpeg decode/ffprobe/quality report steps all passed. Lesson 2 status: technically rendered, visual review pending; not published. No artifacts retained by design. No timing benchmark or actual frames retrieved. Validator commit b5b94f10e099f59016ecba38130442eb4fa666af remains unintegrated. Next: test timing validator, retain review evidence without paid storage, inspect actual frames before approval.

## 2026-12-26 13:54 UTC

Default-branch manifest parsed: 49 unique lesson IDs; status counts {"queued":45,"rendered-review-pending":3,"deployed-v8-user-accepted":1}. Compositor source audit passed staging, encoded-frame check and invisible-anchor rejection ordering before master promotion. Source blobs: manifest `d9b3a5ad0a383d7a89f6996619886f33eff6864e`, compositor `703d19d21a201fd9fbacb968d066a2a28d4d7a79`. Static checks only; no new render, visual approval, GPU access or compute launch. Next: retain contact sheets from a free local pilot and review actual frames.

## 2026-12-27 08:54 UTC

Inspected compositor and contact-sheet smoke test. Fixed stale quality approval surviving malformed timing input (commit `12d7aba85a019c5d61e11d710b2fd5ace40748b2`); added malformed-input regression preserving master and contact sheet (`80533f68c02a24110286088a52cdd037936ea3d2`). Source ordering assertion passed; Python integration test not executed. No render, publication, GPU use or paid compute launched. Next: execute full smoke suite and retain actual anatomy review frames.
