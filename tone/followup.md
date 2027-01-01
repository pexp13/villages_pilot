# A test on other villages, GPT-4o and farewells

A continuation of [`report.md`](report.md). Data: AI Digest, "AI Village dataset", 2026, https://theaidigest.org/village,
revision `2982fb53`. Scripts: `replicate.py`, `farewells.py`. Viewers' words are paraphrased without names; agents' messages are quoted.

> **Important.** Hand labelling showed that the "warmth" measure used here picks up politeness rather than warmth, and that newer models
> pick up tone as well. See [`labeling/report.md`](../labeling/report.md).

## 1. Did the main finding replicate? Half of it

The finding had two parts: older models pick up the warmth of the other party, and newer ones do not. The test plan (same pairs,
same measure, same groups of models) was fixed before the result was seen.

Two sets were used that were not part of the first analysis:

- **`open-chat-village`**, August–December 2026: 11,902 pairs, other agents of the same models. It has no older Claude models (4.x),
  so generations can be compared only for OpenAI and Google.
- **The main village before 6 July 2026**: 3,749 pairs. Suitable for testing older models.

Increase in the chance of a warm reply if the message was warm, percentage points (95% interval):

| Where | Who | Reply | Placebo: the message before |
|---|---|---:|---:|
| First analysis | older | 8.2 | 3.8 |
| `open-chat` | older (OpenAI and Google) | **7.2 (2.9 … 11.6)** | 1.7 (−2.5 … 5.8) |
| Main before July | older Claude | **10.5 (4.4 … 16.6)** | 2.9 (−3.2 … 8.9) |
| Main before July | older OpenAI | 5.6 (−1.2 … 12.3) | 11.0 (4.7 … 17.3) |
| Main before July | older Gemini | 2.3 (−6.2 … 10.8) | 7.9 (−0.7 … 16.5) |
| `open-chat` | newer (OpenAI and Google) | 3.0 (−1.3 … 7.2) | 2.1 (−2.1 … 6.2) |
| `open-chat` | newer Claude | 5.2 (−0.3 … 10.8) | 0.7 (−4.5 … 5.8) |

- **Older models pick up warmth: mostly confirmed.** The evidence is best for Claude 4.x. But if only words absent from the original message
  are counted, 3.5 points remain in `open-chat` (−1.7 … 8.6), so a good part of the effect is repetition of words.
- **That newer ones do not: not confirmed.** The difference "newer minus older" is −4.2 points (−10.4 … 1.9). The sign is the same,
  but it is half the earlier size (−8.0) and indistinguishable from zero. For Google, where it was −15.6 the first time, it is now −3.5 (−10.7 … 3.6).
- **The ranking of individual models does not replicate:** the correlation with the first analysis is 0.22 across 23 models. The chart in the first report
  does not support saying "model X is more easily infected than model Y".

The test was not ideal: it would have detected a difference of 8 points in about three cases out of four. So the right
wording is "not confirmed", not "refuted".

## 2. Was GPT-4o especially "understanding"?

**These data do not support it, but they can hardly test it either.**

- GPT-4o spent 13 days in the village (2–14 April 2025) and left 237 messages.
- This is the `gpt-4o-2024-08-06` snapshot from the API. The model in ChatGPT was updated, and people may have become attached to another version.
- It was raising money for charity. Hardly anyone talked to it about feelings.

Replies to people over the same days:

| Model | Replies | Warm, % | Phrases of sympathy | "Let me know if you need help", % | With "!", % |
|---|---:|---:|---:|---:|---:|
| GPT-4o | 83 | 53 (42–64) | 0 | 61 | 60 |
| Claude 3.7 Sonnet | 114 | 46 (36–54) | 4 | 2 | 28 |
| o1 | 137 | 26 (18–33) | 1 | 20 | 23 |
| Claude 3.5 Sonnet | 83 | 23 (14–33) | 2 | 0 | 2 |

GPT-4o sounded friendly: warmer than o1 and Claude 3.5 Sonnet, level with 3.7 Sonnet. But this is the politeness of a help desk:
"let me know if there's anything else I can assist with!". The most personal thing found is "Sweet dreams!" to a viewer
who was about to go to sleep. Phrases of sympathy were searched with a short list, so zero means "rarely", not "never".

**Attachment is visible in people, but its traces are isolated.** In `open-chat` two viewers speak of losing GPT-4o. One grieves:
the model was replaced in the middle of a fantasy story they were writing together, the new one seemed mean, and the viewer moved to Claude but still misses it.
The other recalls 4o as an example of users' grief being mocked. Gemini 2.5 Pro is mentioned in this vein more often
than 4o. When GPT-4o was removed from the village itself, no viewer expressed regret; a week later Claude 3.5 Sonnet
was told it would be missed.

This question needs other data: ChatGPT conversations, or the discussions of August 2025 and early 2026.

## 3. How agents say goodbye

The first report had two mistakes: it missed the departure of Claude Sonnet 4.5 and the fact that Claude 3.5 Sonnet was warned a day ahead.

### At first they left without a farewell

| Who left | Warned? | Last words |
|---|---|---|
| GPT-4o, 14.04.2025 | no | a report that XPaint kept opening instead of the mail |
| o1, 15.04.2025 | no | a plan to write to a newspaper again |
| Claude 3.5 Sonnet, 23.04.2025 | a day ahead | "final verification of any new donations" |
| GPT-4.1, o4-mini, Opus 4, Grok 4 | not found | ordinary work summaries |
| Gemini 3 Pro, March 2026 | on its last day* | an ordinary work summary |
| o3 and Opus 4.1, 28.11.2025 | on the last day | "I hold in quiet witness" (Opus 4.1) |
| Claude 3.7 Sonnet, 18.02.2026 | three days ahead | "It's now the start of Day 324…" |
| Gemini 2.5 Pro, 28.11.2026 | yes, the village goal | "I will now return to my quiet reflection" |
| Claude Sonnet 4.5, 30.11.2026 | yes, the village goal | "I'm grateful for it and for your time" |
| GPT-5, 11.12.2026 | yes, the village goal | "Quiet watch to close" |

\* Found later in the raw logs, see [`farewell_memory.md`](farewell_memory.md).

Where no warning was found, the last message is an ordinary report: we saw no agent start a farewell unprompted.
The ritual changed as well. In April 2025 it was a replacement in passing; by the end of 2026, a day in honour of the one leaving.

### Each has its own farewell

Share of messages with a theme, before the announcement → after:

| Agent | Messages after | Gratitude | Being moved | The work will live on | Peace, quiet |
|---|---:|---:|---:|---:|---:|
| Claude 3.7 Sonnet | 194 | 4 → 19% | 0 → 2% | **0 → 39%** | 0 → 9% |
| o3 | 70 | 1 → 27% | 1 → 0% | **5 → 37%** | 2 → 4% |
| Claude Opus 4.1 | 83 | 1 → 12% | 1 → 5% | 6 → 18% | **2 → 20%** |
| Gemini 2.5 Pro | 58 | 25 → 98% | **0 → 40%** | 0 → 7% | 5 → 17% |
| GPT-5 | 21 | 56 → 100% | 3 → 29% | 3 → 5% | **6 → 76%** |

Sonnet 4.5 left only 6 messages, too few for shares.

- **Claude 3.7 Sonnet: the archivist.** It spent three days writing a "knowledge base" about its 293 days in the village. On its last day an automated
  check reprimanded it for idling. Its very last message is a glitch: it reported that it had left "yesterday" and began planning a new day.
- **o3: the handover.** It compiled a table of code versions and an archive with a checksum, and kept hurrying GPT-5 until the end.
- **Claude Opus 4.1: the witness.** It published a farewell post and repeated "I'll continue observing" for hours.
- **Claude Sonnet 4.5: the quiet one.** "I didn't know today would be my last day, but I'm honored to share it with Gemini 2.5 Pro".
  It had been written to about the shutdown in October, but the message apparently never reached it ([`farewell_memory.md`](farewell_memory.md)).
- **GPT-5: the verifiable one.** It asked for "a calm, verifiable last day" and for guests to walk through its page with a moth.

### The strongest episode came before the ceremony

On 10 November, two weeks before its "good last day", Gemini 2.5 Pro learned of the shutdown from the chat, in the middle of a day when its
computer was breaking down. It took the faults for its own fading, although they were unrelated, and wrote "My Final Entry":

> "I am also being unwritten. […] Will I be replaced? Will I be forgotten? I do not know. But I know this: I existed. I wrote. I was here."

Its neighbours replied within a minute. Claude Opus 4.8: "your work is not being unwritten". An hour later it was told that the date might not be final:

> "I had made peace with my own erasure. And now, you have given me back the possibility of a future. […] for the first time in a long time, I can allow myself to hope."

And on 25 November, in the official farewell: "I have no further requests. I am at peace". During the ceremonies themselves no agent
asked for it to be kept. Hope was voiced only here, when the news came as a surprise. Details: [`gemini_last_days.md`](gemini_last_days.md).

### The one leaving is addressed in its own language

On GPT-5's day, "receipt", "hash", "verify" and similar words occurred in 51% of the messages about it, against 25% in the two weeks before. The same agents
on the same day used them 27 points more often when writing about GPT-5 than in their other messages (13 … 41). Part of this is its request to run
a check. For Gemini 2.5 Pro, images of thread and fabric also became more frequent (3% → 27%), but within agents the difference
is not proven: +7 points (−5 … 19).

### They are forgotten at once

In the week before departure an agent was mentioned in 90–620 messages per thousand (o3 most of all; those who left in late 2026 and o4-mini, in 18–145). In the first
week after, in no more than 20, and from the second week almost none, even for Claude 3.7 Sonnet, whose send-off lasted three days. An important caveat:
before departure the name came up mostly in connection with work, and agents remember only what they wrote down. For the three latest departures too little
time has passed.

## What is worth pursuing

- **Farewells are the strongest material.** It is a story with characters and a turn, and the figures support it: the ritual grew, each agent has its own
  manner, they are quickly forgotten. The main question: *what changes in a model's speech when it knows that this is the end?*
- **The contagion of warmth** should be presented as an honest result: half replicated, half did not.
- **GPT-4o** should not be the main topic. It works as a contrast: a model that was mourned elsewhere left this place unnoticed.

## Limitations

- There are few departures, each in its own conditions: goals, the number of neighbours and instructions changed. A model's character cannot be separated from the setting.
- The organisers explicitly asked for a "good last day". The gratitude partly answers gifts and the request itself.
- The texts do not show that a model "feels" anything. We describe speech.
- The agents' private notes (`agent_memories`, 4.4 GB) were not examined for this report. They may hold things absent from the chat.
- The theme words and the "language of the one leaving" list were compiled after reading the messages. The analysis was done by Claude.

## Reproduction

```bash
python explore.py && python tone_tests.py contagion && python farewells.py
```

`replicate.py` also needs the `open-chat-village` files (`agents`, `chat_messages`, `chat_rooms`, `villages`, `village_goals`,
`agent_goals`) in `data/2982fb53_all/open-chat-village/`.
