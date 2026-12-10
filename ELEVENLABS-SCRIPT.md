# Assistant Voice: ElevenLabs Scripts

Two recordings: the one-minute intro (done, voice: Lauren, Friendly, Comforting and Soft), and short lines Beam says on each screen.

# Part 1: Intro

One intro for all four departments. (Recorded with "Hi, I'm Beam."; the build uses a copy with "I'm Beam" cut out. The original is in assets/raw/.)

One intro for all four departments. It plays on the welcome screen, before people pick a department. The close date is not in the recording; the page shows it in text, so the audio never goes out of date.

## Script to paste

Paste everything between the lines into ElevenLabs Text to Speech, keeping the blank lines between paragraphs. The pauses at those breaks are how the captions get timed.

---

Hi! Sure Steel is starting something new, and we want your help shaping it.

We're planning to work with AI Champions in each department. These are people who will help us quickly build automations that make our work easier, more efficient, and higher quality.

To decide where to start, we need to hear from the people who do the work every day. That's you.

Think about the parts of your job that are repetitive, slow, or frustrating. The things you do over and over. The stuff that eats up your week.

Nothing is off the table. Don't worry about whether AI can actually fix it. If something should be simpler, faster, or less painful than it is today, put it on the list.

Here's how it works. Pick your department, list your ideas, and sort them by how much time they take. That's it. We'll dig into the details later.

Your name stays with your ideas, so we can follow up with you. Thanks for helping. Let's get started.

---

Runs about 55 to 65 seconds at a normal pace.

## Suggested settings

- **Voice:** friendly, warm, conversational, mid-range. Avoid announcer or movie-trailer voices; The voice should sound like a helpful coworker.
- **Model:** Eleven Multilingual v2 is the safest pick for clean narration. Eleven v3 is more expressive but can drift between takes.
- **Stability:** about 50. **Similarity:** about 75. **Style:** 0 to 15. **Speed:** 1.0.
- **Pauses:** if the breaks between paragraphs sound short, put `<break time="0.8s" />` at the end of each paragraph (works on v2 models, not v3). The captions need a clear pause between paragraphs.
- **Output:** MP3, 128 kbps or higher.
- Listen through before downloading. If one word comes out wrong (for example "Sure Steel"), regenerate, or spell it out the way it should sound.

## Handing it back

- Attach the MP3 to the chat with Claude.
- Claude saves it as `assets/intro.mp3`, rebuilds, and the captions are timed to the recording automatically (stored in `assets/intro-cues.json` for fine-tuning).
- If the wording changes during recording, send the final wording too, so the captions match what's said.

# Part 2: Screen lines

The assistant says one short line the first time each screen loads. Record them all in one take, with the same voice and settings as the intro, then send back the single MP3. Claude cuts it into one clip per screen (`python3 tools/split_voice.py recording.mp3`).

Paste everything between the lines, keeping the blank lines:

---

Which department are you in? Each one has its own list, so we can sort ideas by group.

First, who's sharing these ideas? Your name stays with your ideas, so we can follow up with you.

Thanks! So, what would you love to see automated? List every idea you have. A few words each is plenty.

Now let's sort them. How much time does each one eat up in a typical week? Drag each idea into a bucket.

Nice work. If you've got a couple more minutes, we'd love a little more on each idea. Short on time? You can send your ideas as they are.

Two quick questions for each idea. Answer what you can. Both are optional.

Last thing. Would you want to help as an AI Champion? Pick one, then send your ideas.

Sent! Thank you so much. We'll group similar ideas and follow up on the ones with the most impact.

---

The wording lives in `assets/voice-lines.json`. If a line changes, change it there too, so the cutter can line the recording up.
