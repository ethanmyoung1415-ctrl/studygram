# Production pilot ledger

2026-12-17 UTC

| Commit | Evidence | State |
| --- | --- | --- |
| `ac2588d82e9474ab075163d581601c44ccfc116e` | Single-job pilot | Implemented |
| `16ccc654f8b9b88649caa5158f561ffa7ca382cd` | Run [50106895962](https://github.com/ethanmyoung1415-ctrl/studygram/actions/runs/50106895962) | Failed during narration (torch.jit.script compatibility) |
| `80e5e6ab5f8a6257cca5c14c01a8fa473edfa99d` | Run [50119433817](https://github.com/ethanmyoung1415-ctrl/studygram/actions/runs/50119433817), job 154537337730 | Dependency install, pip check, CPU torch assertion and Python compilation step passed; narration/render step in progress as of 18:54 UTC |

Job logs retrieval returned HTTP 404 BlobNotFound while the job was running; job-step API provided the evidence above. No final render or visual approval yet. No artifact uploads or publication. Standard public-repository runners are free per https://docs.github.com/en/actions/concepts/billing-and-usage; artifact allowance and RTX 5080 access remain unverified.

Next: inspect completed job logs and quality report; add contact sheets and safe evidence retention; verify caption fit, audio/video duration, labels, motion and anatomy before publication. Existing accepted hearing video remains untouched. Do not mark lesson 2 complete until technical and visual gates pass. No measured unit turnaround yet.
