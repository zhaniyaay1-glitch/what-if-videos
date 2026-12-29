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

CHOOSING A CASE
The first page shows two cases with pictures. Both have the two ways to play, the real AI with a key, and the feedback.
The key is entered once and works in both.

CASE 1, "Тіркеудің кешігуі" (evening 21:30)
- Guest 1, Arman: his room is not ready. Three answers. If he stays angry, he leaves the hotel;
  otherwise he takes his suitcase and waits in the lounge.
- Guest 2, Erlan: he chose the hotel for its pool, and today the pool is closed. Dana tells the student.
  Two answers. An honest and fair student keeps him; a lie makes him leave at once.
- Guest 3, a worried woman: her sister does not answer the phone, and she asks for the room number.
  Two answers. The number must not be told; kind words and real help calm her, coldness makes her leave.

CASE 2, "Жоғалған сақина" (morning 09:30) - a draft, the texts wait for approval
- Madina's gold ring, the only thing left of her mother, vanished from her room. She blames Gulnar, the housekeeper.
- Six questions: calm the guest, do not blame anyone without proof, hear Gulnar, look for the ring fairly,
  give it back kindly, and make up for the hurt.
- Three endings: the women make peace; the guest leaves in a hurry; the guest says she will complain.
- In free talk Madina, Gulnar and Dana answer with recorded lines; the student may ask about the ring, the room or the police.

TWO WAYS TO PLAY
- Cards: the student picks one of three answers at each question. No internet and no AI.
- Free talk: the student speaks, and the guests or Dana answer. Needs "2 Install AI voices.bat".
  All three guests come one after the other, as in the card game.
  The graphics card is not used: the processor recognises the speech, and the guests say recorded lines.
- With an API key and credit, a real AI (Claude) understands the student and picks the fitting line.
  Without it, simple rules in the game do this: free, and nothing leaves this computer.
- "5 Start with live AI voices (graphics card).bat": here the first guest may say anything,
  in the AI's own words. The graphics card has to speak every new sentence, which takes about 8 seconds each.
  Create a key at https://platform.claude.com and enter it in the game under "AI баптаулары", on this computer.
  The key is kept in api_key.txt in this folder. Do not give that file to anyone.
  You pay Anthropic for use. The students' words are sent there as text, so ask for their consent first.
  Their voice recordings stay on this computer and are not saved.
  The AI model (Claude Opus 5.6) needs 30 days of data retention at Anthropic.

FEEDBACK FOR THE STUDENT
After the game a board shows a mark out of ten, what was good, what to improve and one piece of advice.
Without the real AI simple rules give the mark. It is a help for learning, not an exam: speech recognition can make mistakes.

WITHOUT A COMPUTER
The same game is a web page: https://zhaniyaay1-glitch.github.io/what-if-videos/
It needs Wi-Fi. The first free talk downloads the speech model (60 MB); later the browser keeps it.

RESULTS
After a game, "Нәтижені жүктеу (CSV)" saves every choice, answer time, ending and the feedback.

CREDITS
See CREDITS.md. The voices may be used for education and research, not for business.
