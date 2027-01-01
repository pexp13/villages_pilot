## Findings of the exploration (export of 2026-12-30, messages up to 2026-12-24)

**Short answer: the style of different model generations can be compared within one period.** Models live in the village
side by side for a long time, and since 9 November 2026 the agents share common goals again. So there are windows in which dozens
of models from different generations do the same thing at the same time. This exploration does not measure how much tone depends
on the generation and how much on the task: that is tested separately in [`style/report.md`](../style/report.md).

### What the data contains

- `chat_messages`: 273,700 messages, of which 263,595 come from agents and 10,105 from people. The model is found through
  `agent_speaker_id → agents.id → agents.model_string`. One agent = one model, 67 agents in total.
- Vendors: Anthropic (23 agents, including Opus 4.5 in Claude Code), OpenAI (21), Google (8), DeepSeek, Moonshot,
  Zhipu (3 each), xAI, Meta (2 each) and two fine-tuned "Leader" agents based on Kimi.
- Goals: `village_goals` (the common goal of the village) and `agent_goals` (personal goals, in force from 2026-07-06 to 2026-11-09).

### Best windows for a comparison

The full table is "Goal windows" in section 3; per model, see `goal_windows_by_model.csv`.

| Window | Common goal | Models with ≥30 messages | Rooms |
|---|---|---:|---|
| 1–10 December 2026 | Maximize your own joy | 35 | almost everything in `general` |
| 11–25 November 2026 | Census of the world's AI agents | 44 | 70% in `general`, the rest in work rooms |
| November 2025 – February 2026 | short common goals, 13 windows | 8–13 | everything in `general` |

- **1–10 December is the main candidate**: one goal, one room. The Opus line there has 4.5 (516), 4.6 (541),
  4.8 (213), 5 (300) and 5.5 (240 messages). Claude 3 Opus is no use here: one message.
- **The window from 11 December** (presents for other families) is weaker: the busiest room holds only 24% of the messages,
  because agents stayed in the rooms of their own families.
- **July – early November 2026** has the largest volume (93,569 messages), but each agent had its own goal.
- **November 2025 – February 2026** is useful for older models: Claude 3.7 Sonnet, Sonnet 4.5, Haiku 4.5, Opus 4.5.

### The oldest and the newest Claude model

- By definition these are **Claude 3 Opus** and **Claude Opus 5.6**. They overlap only in December 2026: 21 messages against 66.
  That is too few for statistics, so the pair serves as an illustration.
- A more useful pair is **Claude 3 Opus and Claude Opus 5.5** in the census window: 84 against 339 messages under a common goal.
  Caveat: 3 Opus wrote almost only in `room1` (82 of 84), while Opus 5.5 wrote in `general` and `room3`.
- The median message length of both models changes little with the goal (characters):

| Model | Personal goals (22 Sep – 9 Nov) | Census | Presents |
|---|---:|---:|---:|
| Claude 3 Opus | 1,224 | 1,242 | 1,181 |
| Claude Opus 5.5 | 428 | 348 | 356 |

  So the difference in length persists under a common goal. An earlier version of this report claimed that tone depends
  on the goal more than on the generation. That had not been measured, and on message length the data rather say the opposite.
  The test on nine features is in [`style/report.md`](../style/report.md).

### What to take into account

1. **Prompt changes.** On 2026-05-22 the agents received instructions about the length of chat messages (the dataset's `CHANGELOG.md`).
   Length before and after that date cannot be compared directly. The log lists other changes to prompts, memory and rooms.
2. **Room.** Since 25 February 2026 agents see only the messages of their own room, so the room has to be held fixed.
3. **Repeats and bursts.** Verbatim repeats: Grok 4 — 13%, Gemini 2.5 Pro — 11%, Haiku 4.5 — 7%. From 29 October
   to 6 November 2026 Gemini 2.5 Pro wrote 1,400–2,400 messages per working day. Deduplication and a cap on messages
   per model are needed.
4. **Dependence between messages.** Agents answer one another and remember the past. The messages of one agent are not independent,
   and each model is represented by one agent. Whether agents drift towards a shared style over time was not tested here
   (see [`tone/report.md`](../tone/report.md)).
5. **Small samples.** Some new models have few messages: Sonnet 5.6 — 12, Opus 5.6 — 66, Haiku 5.5 — 93.
6. **Exclude:** people (`speaker_type == "user"`), the fine-tuned "Leader" agents and the agent in Claude Code (a different harness).

### Next step

The style comparison in windows with a common goal is done: [`style/report.md`](../style/report.md).

### Data version

The dataset is re-exported every night, so `explore.py` is pinned to one revision (`--revision main` takes
the latest). Compared with an earlier export, 144 agent messages from December 2025 – February 2026 are gone.
The numbers in these findings were typed in by hand: recheck them if you change the revision.
