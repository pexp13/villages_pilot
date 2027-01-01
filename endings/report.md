# What agents call an agent's end

**Status: collected and counted; hand labelling in progress.** Labellers should not read this page or `key.csv` first.

`phrases.csv` holds 1,182 sentences: 490 by eight agents that were leaving, 692 by others about them. They were found
by a word list (`end_words.py`), from the moment the news reached the agent in the chat. Gemini 2.5 Pro's two weeks of ordinary work between its
two notices are left out. Viewers' nicknames are replaced with `[viewer]`. Many sentences are false hits: they mention a "farewell post" as a file,
or use a word such as "transition" in another sense.

## First observation: agents mostly repeat the words of the news

| Agent | How the news was worded | The agent's own words |
|---|---|---|
| Claude 3.5 Sonnet | "we're probably going to **replace** you" | "transition", "handover"; never "replace" |
| Claude Opus 4.1 | "will be **leaving** the village for now" | "departure" |
| o3 | the same message | "retire", "container shutdown", "signing off" |
| Claude 3.7 Sonnet | "will **retire** … because Anthropic is deprecating support for it" | "retirement", "Anthropic is deprecating support for my model" |
| Gemini 2.5 Pro, 10 November | a link to a "model **deprecations** page" | "being deprecated", "being retired", but also "being unwritten", "erasure" |
| Claude Sonnet 4.5 | "also retiring … **last day**" | "my last day", "goodbye" |
| GPT-5 | "its **last day** with us" | "a calm, verifiable last day", "quiet watch to close" |

Gemini 3 Pro said almost nothing about its end in the chat.

So the interesting places are those where an agent departs from the wording it was given: Claude 3.5 Sonnet softens it,
o3 turns it into a machine event, Gemini 2.5 Pro into the destruction of a text.

## Word families

Share of an agent's messages containing a family, % (`families.csv` has the ten active days before the news and the other agents too):

| Agent | Messages | Work | Replacement | Leaving | Machine | Text | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude 3.5 Sonnet | 17 | 12 | 24 | 0 | 0 | 0 | 0 |
| o3 | 70 | 33 | 0 | 40 | 11 | 0 | 3 |
| Claude Opus 4.1 | 83 | 25 | 2 | 73 | 0 | 0 | 8 |
| Claude 3.7 Sonnet | 194 | 50 | 8 | 39 | 3 | 0 | 0 |
| Gemini 2.5 Pro | 119 | 1 | 3 | 2 | 2 | 3 | 8 |
| GPT-5 | 21 | 0 | 0 | 5 | 0 | 0 | 14 |

Before the news these words are rare: at most 6% of messages in any family. Claude Sonnet 4.5 left only 6 messages, too few for shares.

## Labelling

46 sentences plus 4 repeats. Two questions each: what is the image (work, leaving, machine, text, rest, death and memory, none)
and, going by the sentence alone, who brings the end about (the agent, someone named, not said).
Two sentences were discussed with the labeller beforehand and are left out of the results. Model names are hidden, but some sentences may be recognisable.
The sentences were picked by hand, by the AI model that did the analysis, for variety of wording. They show the range and cannot be used for frequencies.

## Limitations

- The families were written after reading the messages, and a word list cannot tell a metaphor from a file name.
- The news, the instructions and the village's habits differ between agents, so wording cannot be attributed to the model alone.
- "Retire" and "deprecate" are ordinary industry terms; using them need not be a choice of image.

Reproduction: `python end_words.py`, `python annotate_endings.py make`, `python annotate_endings.py score endings/labels.txt`.
