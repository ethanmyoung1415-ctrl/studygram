# StudyGram Studio

Local, zero-subscription production engine; existing website remains unchanged.

## First benchmark
Chapter 9: action potentials. A vertical 1080x1920, 30 fps H.264/AAC reel with expressive local narration, timed captions, accurate animated membrane and voltage graph, and a recall prompt. No generated anatomy used as scientific evidence.

## Architecture
- Local planner: Ollama structured output from source notes, with source IDs and a coverage checklist.
- Scene types: mechanism, structure, comparison, recall. Use deterministic diagrams for factual visuals; optional ComfyUI for decorative imagery.
- Kokoro narration and word alignment; Remotion composition; FFmpeg mobile-compatible encoding and ffprobe validation.
- Output: MP4, caption file, quiz JSON, source coverage report. Keep private notes and credentials outside the public repository.
- Publication remains opt-in until playback and factual quality are checked.

## Acceptance gate
No missing source objectives; no unsupported factual claims; diagrams checked against source; no clipped captions; narration audible; 1080x1920 H.264 yuv420p AAC with faststart; test playback on iPhone and desktop. Human review of the benchmark before batch publishing.

## Status
Architecture only. Local dependencies, renderer, and automated planner are not yet installed or tested. The existing study site is not modified.
