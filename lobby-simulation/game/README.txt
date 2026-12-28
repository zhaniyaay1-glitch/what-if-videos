CHECK-IN CONFLICT - VR game in Kazakh
=====================================

HOW TO START
1. Open "1 Install.bat" once (about 250 MB, only into this folder).
2. Optional, for talking with the AI characters: "2 Install AI voices.bat" once (about 10 GB).
3. Open "3 Start game.bat". The game opens in the browser. Keep the black window open.

IN THE VR HEADSET (Meta Quest 3)
- The headset and this computer must be on the same Wi-Fi.
- The black window shows an address like https://192.168.1.20:8443/?k=1234 . Type it into the headset's browser.
- The browser warns about the certificate, because your computer made it itself. Choose Advanced, then Proceed.
- If the page does not open, run "4 Allow VR headset.bat" once and choose Yes.
- Touch a card with your finger, or pinch at it from a distance. Controllers work too.

THE STORY
- Guest 1, Arman: his room is not ready. Three answers. If he stays angry, he leaves the hotel;
  otherwise he takes his suitcase and waits in the lounge.
- Guest 2, Erlan: he chose the hotel for its pool, and today the pool is closed. Dana tells the student.
  Two answers. An honest and fair student keeps him; a lie makes him leave at once.
- Guest 3, a worried woman: her sister does not answer the phone, and she asks for the room number.
  Two answers. The number must not be told; kind words and real help calm her, coldness makes her leave.

TWO WAYS TO PLAY
- Cards: the student picks one of three answers at each question. No internet and no AI.
- Free talk: the student speaks, and the guests or Dana answer. Needs "2 Install AI voices.bat".
  All three guests come one after the other, as in the card game.
  Without a paid AI it uses recorded answers: the game understands what the student means (an apology,
  an offer, an excuse...) and picks a fitting answer. Free, and nothing leaves this computer.
- Free talk with a real AI: the first guest can answer anything. Needs the internet and an API key with credit.
  If the AI does not answer, the game goes on with the recorded answers by itself.
  Create a key at https://platform.claude.com and enter it in the game under "AI баптаулары", on this computer.
  The key is kept in api_key.txt in this folder. Do not give that file to anyone.
  You pay Anthropic for use. The students' words are sent there as text, so ask for their consent first.
  Their voice recordings stay on this computer and are not saved.
  The AI model (Claude Opus 5.6) needs 30 days of data retention at Anthropic.

RESULTS
After a game, "Нәтижені жүктеу (CSV)" saves every choice, answer time and ending.

CREDITS
See CREDITS.md. The voices may be used for education and research, not for business.
