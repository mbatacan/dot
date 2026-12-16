---
name: reframe
description: >-
  Explain an idea simply, teach the words experts use for it, and rewrite the user's description with
  them, so they can learn, search, and ask better. Adapted from pstack's reframe skill (MIT).
  Usage: /reframe <what you mean, or a term or topic> | /reframe simple <topic>
disable-model-invocation: true
---

Reframe: $ARGUMENTS

No argument: reframe the idea or problem the conversation is about.

Examples:
- `/reframe`
- `/reframe the model's scores slowly get worse after launch`
- `/reframe simple calibration`

`simple` gives only step 1, for a topic the user wants to understand. Otherwise do all the steps. Start from the user's own words, files, and data, not from a textbook.

If the description could be more than one problem, first list the two or three it could be, each with its name and the sign that would tell it apart. Then go on with the likeliest, and say why you picked it.

1. **Explain it simply.** One or two sentences a smart person outside the field would follow. Then one small worked example with real numbers, from the user's own project if it has one. Then the mistake people most often make with it.
2. **Teach the words.** 5 to 8 terms, the ones that would most change what gets built first. For each: what it means in one plain sentence, which part of the user's description it names, a source that uses it that way, and what it lets them ask for.
3. **Borrow from a neighbour.** One other field that solved the same kind of problem under another name: what carries over, and where the comparison breaks.
4. **Name what they did not mention** but should care about, in one to three lines.
5. **Rewrite their description** with the new words, ready to paste into a search or a prompt, and say what got more precise.

Open every source and confirm it uses the term that way. Leave out any you could not open, and say so. If a term is contested or used in two ways, say which meaning you use.

To go further: `/learn <topic>` teaches it over several sessions with quizzes, and `/wtf` re-explains the last message.
