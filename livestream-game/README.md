# Последний этаж: a TikTok LIVE game

A courier rides up an endless house while its lights go out from the bottom. On each of eight floors viewers choose what he does, and their gifts decide. Three endings, then the story starts again by itself.

## Start it

1. Install Node.js (LTS) from https://nodejs.org. This is needed once.
2. Open `start.bat` (on a Mac: `sh start.sh`). The game opens at http://localhost:3000. Keep the black window open.
3. Try it with the test buttons first. No live stream is needed for that.
4. Type your TikTok nickname and press «Начать игру». The panel hides; press **H** to bring it back.
5. In TikTok LIVE Studio or OBS add a **window capture** of the browser, or a **browser source** with the address `http://localhost:3000/?live=1` at 1080 x 1920. Use one of the two, not both, because each open page plays its own story. The browser source starts by itself with the settings you saved in step 4.
6. Go live. The game finds the stream by itself, and reconnects if the connection drops.

## How gifts decide

- The two gifts picked in the panel are votes for choice 1 and choice 2. The side with more coins wins.
- Any other gift goes to the side its sender wrote in chat (1 or 2). With no such comment it lights the house: every 10 coins relight one dark lamp.
- A gift sent between votes counts in the next vote.
- With no gifts, or equal coins, comments with 1 or 2 decide. If the chat is silent too, the courier decides himself.
- Taps on the screen make the lift ride faster.
- Four helped people unlock the secret ending.

## Good to know

- TikTok has no official way to read gifts, so the game uses the unofficial [tiktok-live-connector](https://github.com/zerodytrash/TikTok-Live-Connector). It connects through a third-party service (Euler Stream) and can stop working when TikTok changes something. Updating it usually helps: `npm install tiktok-live-connector@latest`.
- Check that both gifts exist in your country's gift list. The panel shows the English name of the last gift received.
- Nicknames are filtered, but no filter is perfect, and TikTok holds the streamer responsible for what is on screen. Look at the stream now and then.
- Gifts buy a vote in the story and nothing else: there are no prizes.

## Changing it

- `public/story.js`: all lines, choices and endings.
- `public/art.js`: all pictures. `public/engine.js`: the voting rules. `public/game.js`: the show itself.
- `public/voice/`: one mp3 per line, named after the line's id. A missing file is replaced by a pause for reading. `tools/make-voice.py` makes them with the open Qwen3-TTS model.
- `npm test` checks the rules and the TikTok reader.
- Fonts: Inter and Cormorant Garamond, SIL Open Font License.
