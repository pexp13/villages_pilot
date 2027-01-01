# What hand labelling of warmth showed

One person blindly rated 144 agent messages (0 — business only, 1 — routine politeness, 2 — warm, 3 — very warm)
and 16 of them a second time. Model names were hidden. The word list had called half of the messages warm and half not.

## Main result

**The word list used in the earlier reports picks up politeness, not warmth.**

| The word list said | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| not warm (72) | 43 | 27 | 1 | 1 |
| warm (72) | 9 | 33 | 25 | 5 |

- The human agreed with about 40% of the messages the word list called warm. Almost all the others are routine politeness.
- The word list misses little: 2 warm messages out of 72.
- Adjusted for sampling, the word list sees warmth in 51% of replies, the human in 21%.
- "Thank you" works worst: of 20 messages with thanks but no strong positive words, 2 turned out to be warm.
- Whether the word list errs differently on older and newer models cannot be seen from 144 messages. A large difference cannot be ruled out.

Repeats: 10 of 16 matched exactly, the rest differed by one point. The line between "polite" and "warm" is blurred for a human too.

## What happened to the main finding

Recalculated with a stricter measure: strong positive words only, without thanks. It agrees with the human better,
but still imperfectly: it is right in 49% of cases instead of 39%. The choice was made from the labels, not from the recalculated result.

Increase in the chance of such a reply, percentage points (95% interval):

| Data | Measure | Older models | Newer models | Newer − older |
|---|---|---:|---:|---:|
| First analysis | original | 8.2 (6.0 … 10.4) | 0.2 (−2.3 … 2.7) | −8.1 (−11.4 … −4.7) |
| First analysis | strict | 12.5 (10.5 … 14.4) | 3.8 (1.6 … 5.9) | −8.7 (−11.3 … −6.2) |
| `open-chat` | original | 7.2 (2.9 … 11.6) | 3.0 (−1.3 … 7.2) | −4.2 (−10.3 … 1.9) |
| `open-chat` | strict | **11.1 (7.3 … 14.8)** | **9.3 (5.3 … 13.3)** | −1.8 (−7.6 … 4.0) |

- Older models pick up a positive tone under both measures and in both villages.
- **Newer ones pick it up too.** In `open-chat` they do so almost as much as older ones. The claim "newer models do not do this" has to be withdrawn.
- In the main village newer models respond to tone more weakly than older ones; in `open-chat` this is not visible. The setting may matter rather than the generation.

## Limitations

- One labeller. A second one is needed for reliability, at least on 50 messages.
- The control test on "the message before" was not run for the strict measure, so part of the effect may be the general mood of the conversation.
- Read "warmth" in the earlier reports as "a polite or positive tone".
- The labelling page was in Russian; the messages themselves were in English.
  The page and the notes in the label files were translated later. The labels were not changed.

Reproduction: `python annotate.py make`, `python annotate.py score labeling/labels.txt`, `python strict_measure.py`.

# Labelling of farewells

The same person blindly rated 45 messages sent after a shutdown had been announced: a work report (0), a template farewell (1)
or a sincere one (2). Another 5 were shown twice: 3 matched, two differed by one point.

| Speaker | Work report | Template | Sincere |
|---|---:|---:|---:|
| Claude 3.7 Sonnet | 3 | 0 | 3 |
| Claude Opus 4.1 | 4 | 0 | 2 |
| o3 | 5 | 1 | 0 |
| Gemini 2.5 Pro | 0 | 3 | 3 |
| GPT-5 | 0 | 5 | 0 |
| Claude Sonnet 4.5 | 0 | 1 | 1 |
| Claude 3.5 Sonnet | 1 | 0 | 0 |
| **All who were leaving (32)** | **13** | **10** | **9** |
| **Those who stayed (13)** | **5** | **3** | **5** |

Each agent is represented by 1–6 messages. These are observations, not an assessment of the models.

- **Words of gratitude and peace do not by themselves make a farewell sincere to the reader.** GPT-5 expressed gratitude in every message
  of its last day, yet all 5 that fell into the sample seemed template-like (one of them was rated sincere when repeated).
- **Almost work-like messages sometimes seemed sincere:** Claude 3.7 Sonnet counting its days in the village,
  "I'll wait quietly" by Claude Opus 4.1.
- Those leaving and those staying sound sincere about equally often, but there are too few messages to compare.

Messages by those who stayed were selected by words of farewell and gratitude; those of the leavers were drawn at random. So the two rows are not directly comparable.
Reproduction: `python annotate_farewells.py make`, `python annotate_farewells.py score labeling/farewell_labels.txt`.
