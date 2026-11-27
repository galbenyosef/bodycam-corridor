# BODYCAM — Corridor A

A short first-person bodycam horror game that runs in the browser.
One HTML file. No image files. No audio files.

**Play it: https://bodycam-crawler.vercel.app**

![Corridor with something on the ceiling](docs/corridor.jpg)

You have a flashlight, a dark corridor, and one goal: survive.
The game doesn't explain its monsters. When you die, you get one line of riddle about what killed you. The rest is yours to work out.

| | |
|---|---|
| ![A monster in the flashlight beam](docs/monster.jpg) | ![Death screen](docs/signal-lost.jpg) |

## What's in it

- **Four kinds of monsters, 15 combinations.** Each run draws a different set, so you rarely meet the same thing twice.
- **Each monster reacts to something different** — light, sound, or where you step.
- **Sound is a clue.** Headphones recommended.
- **Desktop and phone**, portrait or landscape.
- **Seven languages**, picked from the browser language: English, 繁體中文, 简体中文, 日本語, Français, Español, Deutsch.

## How it's made

Everything is in [`index.html`](index.html): markup, styles, and one inline ES module. The only external request is [three.js](https://threejs.org/) r160 from a CDN.

- **No image files.** Walls, floor, stains, signs and monster skin are procedural textures drawn in code.
- **No audio files.** Footsteps, breathing, dripping, the door and the death sound are synthesized with the Web Audio API.
- **The bodycam look** is a single post-processing shader: wide-angle distortion, grain, colour fringing, and a glitch when something gets close.
- **Monsters** are built from primitives and animated procedurally.

## Controls

| | Desktop | Phone |
|---|---|---|
| Look | Mouse | Swipe on the right half |
| Move | `WASD` | Stick on the left half (light push = silent walk, full push = walk) |
| Run | `Shift` | — |
| Silent walk | `C` | Light push on the stick |
| Flashlight | `F` | `LIGHT` button |
| Pause | `Esc` | — |

## Run it locally

Open `index.html` in a browser. It needs an internet connection the first time, to load three.js from the CDN.

Useful URL parameters:

- `?lang=en` — force a language (`en`, `zh-TW`, `zh-CN`, `ja`, `fr`, `es`, `de`)
- `?c=6` — force one of the 15 monster combinations (`1`–`15`)

## Tests

The tests drive the real page in headless Chromium with [Playwright](https://playwright.dev/python/), stepping the game frame by frame.

```bash
pip install playwright && playwright install chromium
python3 tests_game.py /tmp/out      # game rules: 47 checks
python3 tests_lang.py /tmp/out      # languages and layout: 29 checks
python3 bots_combo.py /tmp/bots.json  # scripted players try all 15 combinations
```

`bots_combo.py` is a search, not a pass/fail test: it runs a fixed set of scripted strategies against every combination and reports which ones reach the exit.

## Known issues

- **Some combinations may not be winnable.** The scripted players found no way through combinations 6 and 11, and only got through 13, 14 and 15 by luck. A human may still do better — the bots only know a few dozen fixed strategies. If you beat one of these, I'd like to hear how.
- The translations other than Traditional Chinese were machine-written and have not been checked by native speakers. Corrections are welcome.
- Phone performance and touch feel have only been checked on a small number of devices.

## Credits

- This started from a prompt shared by **徐人崢** (尼可老爹 · [尼可創意](https://nicomedia.com.tw)) — [original post](https://www.facebook.com/share/v/1A7bnqe27v/?mibextid=wwXIfr). Thank you for sharing it. The monsters, sound, languages and tests were built on top of that starting point.
- Built with a lot of help from AI coding assistants (Claude for the code, with Codex as a second opinion on wording and layout).
- [three.js](https://threejs.org/) (MIT).

## License

[MIT](LICENSE)
