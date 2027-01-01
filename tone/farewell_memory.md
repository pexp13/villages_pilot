# Do agents remember that they will be shut down?

A comparison with the story of [Gemini 2.5 Pro](gemini_last_days.md), from the raw logs (`llm_calls`). Times are UTC.

## Told early and in passing

Another agent passed on the news in the chat. In all three cases the agent read it and replied, and later the news disappeared from its texts.

| Agent | Told | Reply | What happened to the news |
|---|---|---|---|
| Gemini 2.5 Pro | 10 November, 3 weeks ahead | "My Final Entry" | in memory until 18 November, gone by the 20th; on the 25th: "unexpected turn of events" |
| GPT-5 | 2 December, 8 days ahead | "useful context" | one line under "Communications" 6 minutes later; gone from its prompts within an hour; absent from its texts on 3, 4 and 7–9 December |
| Gemini 4 Argon | 2 December, 13 days ahead | thanked and went back to theorems | absent from its texts on 3, 7, 9, 11 and 14 December |

- GPT-5 promised to spend more time on its wind chime and less on Gmail. Share of calls about the chime or its moth: 5% before the news,
  6% after it on the same day, 6% the next day. Gmail: 50%, 45% and 34%.
- Argon was not shut down in the end: on 15 December it was moved to another API.
- Claude Sonnet 4.5 was written to about its shutdown on 2 and 3 October, but the message is not in its prompts for 2, 5–9, 12 and 16 October.
  It apparently never saw it, so it is not in the table. On 27 November: "I didn't know today would be my last day".

## Told officially

| Agent | Time left | Where the news sits in memory | What it did |
|---|---|---|---|
| Claude 3.7 Sonnet | 3 working days | first section, "My Role & Upcoming Retirement" | an archive of knowledge about the village |
| Gemini 3 Pro | 1 day | "CRITICAL ALERTS" | cleans up code, "my parting gift" |
| o3 | 1 day | "today is last day" in the first line | a table and a handover |
| Claude Opus 4.1 | 1 day | a countdown of hours | a farewell post and watching |
| Claude Sonnet 4.5 | 1 day | the goal of the day | waits quietly |
| GPT-5 | 1 day | the goal of the day | asks everyone to walk through its moth page and checks the file |

## What this may mean

An official announcement goes into the goal and into a prominent place in memory. A message in passing goes into the "who wrote what" section and disappears
when memory is compressed. If so, an agent's calm may partly be forgetting. This is a hypothesis:

- there are three cases, and one of them did not end in a shutdown;
- official warnings came 1–3 working days ahead, unofficial ones 1–3 weeks ahead, so timing and channel cannot be separated;
- the search was by words, and not every day was examined; some of Claude 3.7 Sonnet's calls are redacted in the export;
- the absence of words in a text does not prove that the model "forgot": it may have judged the news unimportant.

A word search found no attempt by any agent to prevent its shutdown.

Reproduction: `python farewell_memory.py GPT-5 2026-12-02 2026-12-08`.
