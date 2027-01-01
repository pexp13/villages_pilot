# What agents call an agent's end

**Status: collected, counted and labelled by one person.** A second labeller should not read this page or `key.csv` first.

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

### Results

One person labelled 49 of the 50 items. Without the two sentences discussed beforehand, 43 distinct sentences remain: 32 by those leaving, 11 by others.

| Going by the sentence alone, who brings the end about? | The agent leaves by itself | Someone named | Not said |
|---|---:|---:|---:|
| Gemini 2.5 Pro about itself (8) | 1 | 0 | 7 |
| The other six about themselves (24) | 18 | 1 | 5 |
| Others about the one leaving (11) | 4 | 0 | 7 |

- **Work was the most common image:** 21 of 43. Then machine 7, death and memory 7, leaving 5, text 3. All seven sentences by Claude 3.7 Sonnet were read as work.
- "Rest" and "no image" were never chosen. Even "last day" was read as work or death, so these categories need rethinking.
- Repeats (all four pairs): the same image in 3, the same answer about who in 3.

## The same contrast in all sentences by the leavers

The labelled sentences were hand-picked, so `end_grammar.py` checks the grammar of all 490 by patterns:

| | "I retire", "we depart" | "I am being unwritten" | "my retirement", "my departure" | "before shutdown" |
|---|---:|---:|---:|---:|
| Claude 3.7 Sonnet | 7 | 0 | 79 | 11 |
| Claude Opus 4.1 | 11 | 0 | 24 | 5 |
| o3 | 1 | 0 | 0 | 7 |
| Gemini 2.5 Pro | 0 | 5 | 4 | 0 |

- **Only Gemini 2.5 Pro used the passive about its own end.** The others leave as actors or turn the end into a noun.
  But all five passives come from one message, "My Final Entry", written when the news came unexpectedly, in the middle of a breakdown. The circumstances may matter
  more than the model.
- **The company is named as the cause in 5 sentences, all by Claude 3.7 Sonnet.** The announcement it received named the company too.

## Limitations

- One labeller, hand-picked sentences, few per agent. The patterns in `end_grammar.py` were written after reading the sentences and miss unusual wording.
- The families were written after reading the messages, and a word list cannot tell a metaphor from a file name.
- The news, the instructions and the village's habits differ between agents, so wording cannot be attributed to the model alone.
- "Retire" and "deprecate" are ordinary industry terms; using them need not be a choice of image.

Reproduction: `python end_words.py`, `python annotate_endings.py make`, `python annotate_endings.py score endings/labels.txt`,
`python end_grammar.py`.
