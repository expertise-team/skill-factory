---
name: product-vision
description: "Builds or reviews a product vision: a one-page persuasive story and a detailed appendix that contrasts today with the future for each core question, with solutions moved to the strategy."
disable-model-invocation: true
---

# Product Vision

STARTER_CHARACTER = 🔭

A vision is a *persuasive* picture of the future the product creates, written for the people who must want it: the customer's decision makers first, the team second. It is a leap of faith, not a spec. Its strength comes from *contrast*: the reader recognises their own today, then sees the future that removes it.

Three documents come out of this, kept apart:
- **One-pager**: the story, to send or present.
- **Appendix**: every core question in detail, today and future.
- **Strategy**: the path, the solution ideas and the internal problems; it stays with the product team.

## 1. Frame

Agree with the user, before writing any prose:
- **Audience**: who must be persuaded (e.g. buying centres, not the dev team). Everything is written from their side.
- **Core questions**: the handful of questions the product answers for them, in their words ("How much should I order?"). These are the vision's pillars; each gets a section.
- **Purpose**: one or two sentences on why the product exists, in terms of the people it helps. Everything else follows from it.
- **Horizon**: one year in the story, 3–5 years out. A range belongs only in the framing note. Too near reads unrealistic to the people who know the delivery; too far stops inspiring.
- **One customer quote** that pictures the outcome from the end customer's side, if the user has one.
- **Trends and constants**: the outside changes the vision rides on (labour, customer behaviour, competitors, technology as context), and what will still be true at the horizon (ownership, contracts, central functions). These calibrate how fast the story may move; they come from the user, who knows the market.

Done when the user has confirmed audience, purpose, every question, the year, and the trends and constants.

## 2. Interview, one question at a time

For each core question ask the user for *today*: what the audience does now, what hurts, what already works. Ask for concrete specifics (who does what, with which tool, how often), never a generic pain. Then ask what the future should be. Offer candidates you already know from the conversation or sources, marked as candidates, and let the user confirm or correct.

Expect uncertainty on some questions (a function the audience does not control, a today the user only half remembers). Keep those sections short, tie the future to what the audience itself can do, and tell the user; an honest gap beats a confident invention.

Done when every core question has a user-confirmed today and future.

## 3. Write the appendix

Per core question two paragraphs: **today**, then **in <year>**, the second answering the first point by point. Write in the audience's words and from their side: what they do, what they cannot see, what it costs them. Keep what already works in today: credibility comes from it.

Sort every sentence:
- **Outcome** (what the audience experiences) stays in the vision.
- **Means** (technology, models, data sources, product or vendor names, how it will be built) moves to the strategy as a note. The vision may say *what* the product knows ("it knows how a price change moves other products' demand"), never *how*.
- **Internal problems** (a stalled interface, poor master data, features in test) move to the strategy as notes, then today is rephrased as the audience lives it ("the fresh range is still ordered by hand").

Done when every paragraph passes the sort and every moved sentence is a note in the strategy.

## 4. Write the one-pager

In this order, one printed page:
1. The quote, then the purpose.
2. Today and the horizon year, one short paragraph each, across all questions; the horizon paragraph names the trends it rides on.
3. **A day in <year>**: one scene with the main user (a morning, a decision), showing several questions working together, ending on what they now do with the time won. Mark the scene as yours for the user to check.
4. The core questions as headings or bold lead-ins with one sentence each, no more.
5. Why it matters: for the end customer, for the business, for the people.
6. A pointer to the appendix.

Ideas that hold for every question (data access, sharing good practice across units) go into the horizon paragraph once, not under one question.

Done when it fits one page and every sentence traces back to the appendix or the interview.

## 5. Review

Read the whole of both documents and check each item; fix, then read again:
- **Contradictions** between the opening and the sections (e.g. "decisions are made by spreadsheet" while one question is already automated; "makes the decisions" while most sections only propose).
- **Repetition**: one meaning in one place.
- **Actor consistency**: one name per actor, one grammatical subject style (the product, not alternately "we").
- **Means and internal problems** that slipped through step 3.
- **Ambition**: every future sentence should be out of reach within a year. One the team could ship in months (an interface, a report) is a milestone: lift it to the outcome it serves ("no store runs out, whichever supplier"), and move the milestone to the strategy.
- **Self-disruption**: at least one future makes part of today's product or the audience's current work obsolete. If none does, ask the user what should.
- **Prose**: full sentences in the document's language. Anti-examples, all rewritten in the session that produced this skill:
  - a bold label, a colon and a fragment list in place of sentences;
  - slogan headings ("Six questions, one system", "One team");
  - "AI-assisted list review" or a named data platform in a vision sentence;
  - a today paragraph listing the vendor's own backlog.
- **Sensitivity**: sentences the audience could read as criticism (contracts they signed, central functions they report to).

Done when a full read finds nothing on the list.

## 6. Spread

Recommend, in this order: written feedback from one friendly, engaged customer (with two or three concrete questions: do you recognise today, is the scene believable, what would read badly); then present it in person to the wider audience; send the one-pager afterwards as a leave-behind. Remove internal pointers (ticket links, tool names, draft notes) from anything that leaves the house.

After that, the vision is *evangelized*, not delivered: tell the user to bring it back at every customer meeting and to answer doubts early. Feedback changes the appendix and the strategy freely; the purpose and the horizon picture change only when the user decides the destination itself was wrong.
