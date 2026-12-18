# YouTube channels

Everything for two faceless YouTube channels run from one Google account: plans, voice guides,
episode source code that renders finished videos, thumbnails, an upload checklist and a content
tracker.

| Channel | Handle | What it is | Status |
| --- | --- | --- | --- |
| Pocket Stories | [@PocketStoriesKids](https://www.youtube.com/@PocketStoriesKids) | 45–60 s animated stories for ages 3–7, each with a gentle lesson. Set as **made for kids**. | Live. Episode 1 published Dec 18, 2026 |
| The World Minute | @TheWorldMinuteHQ (handle checked free Dec 18, 2026) | Daily "what happened and why it matters" world-news Shorts. **Not** made for kids. | Waiting on YouTube's one-time verification |

## Layout

```
docs/                    strategy, per-channel plans, upload checklist
voice/                   how each channel sounds; every script and title follows these
channels/
  pocket-stories/
    characters.md        the recurring cast (Pip, Bun, ...)
    episodes/epNN-slug/  script, upload metadata, thumbnails, and the code that renders it
  the-world-minute/
    format.md            episode format, sourcing and fact-check rules
    episodes/            one folder per daily episode
tools/                   setup scripts (voice model download)
tracker/                 content-tracker.csv: every episode, its status and its numbers
skills/                  the youtube-agent-skill pack (git submodule, MIT)
```

## Rebuild an episode

```bash
pip install -r requirements.txt        # Python 3.10+, plus ffmpeg on your PATH
bash tools/setup_tts.sh                # once: downloads the Kokoro voice model (~350 MB)
cd channels/pocket-stories/episodes/ep01-pip-says-hello
python3 build.py                       # -> build/final.mp4 (narrated)
python3 build.py --silent              # music only, no voice model needed
python3 thumb.py                       # -> cover_vertical.png, thumb_16x9.png
```

Rendering takes about 20 seconds on two CPU cores. Videos and audio are build output and are not
committed (see `.gitignore`).

## Rules that keep both channels monetizable

1. Every script is original. Nothing is read out of a website or a news feed word for word.
2. No clips from TV, films or other creators, and no famous cartoon characters.
3. Formats vary from episode to episode; nothing that looks mass-produced from one template.
4. Pocket Stories: always set **made for kids**. The World Minute: always **not** made for kids.
5. Nothing is published without a person looking at it first.

See `docs/strategy.md` for the why behind each rule.
