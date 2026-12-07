# Lessons Toku Learned from Mistakes at Work

## Toku Retracted a Decision Based on His Own Notes

On the proofreading project, Toku proposed using an ID from the editing platform to identify results. He later realised he had based this on his own design notes, which were a secondary source. When he went back to the client's requirements document, the primary source, the field did not exist. He withdrew the proposal openly, and the team settled on document paths (XPath). Since then Toku treats even his own notes as secondary information and goes back to the original before making contract-level decisions.

## Toku Could Not Speak Up in a Testing Meeting, So He Studied Testing

In May 2026 Toku joined an internal meeting about test automation for a client. He could follow the discussion but could not offer any opinions, because he had no background in software testing. Instead of leaving it there, he studied testing from the basics: regressions, unit tests, integration tests, end-to-end tests, regression testing and tools such as Playwright.

## Toku's Habit of Retracting Errors Quickly and Explicitly

On the publishing automation project Toku made several mistakes: a wrong count in a specification, an incorrect assertion about someone else's procedure, a flawed verification method and a regular-expression design error. Each time, he retracted the error explicitly as soon as he noticed, explained the cause, and then fixed it. He found this faster than quiet corrections, and it did not cost him trust; vague corrections, in contrast, weaken the weight of everything you say afterwards.

He also learned to read client feedback first as information about himself: complaints such as a missing command in the setup guide, which first looked like the client's misunderstanding, turned out to come from what he had delivered.

## Lessons from Toku's Freelance Work in Autumn 2026

From September to December 2026, as his role grew to client-facing work and API ownership, Toku took away these lessons:

- In front of the client, check the implementation before answering. When unsure, say "I will confirm and get back to you" rather than answering from memory, because a wrong answer becomes the premise of the discussion and is costly to undo.
- Before saying "we can do that", follow the processing before and after the part in question; a check may work on its own but never see the case because an earlier step changes the data.
- Ask how the users actually work before fixing a flow; the right workflow only became clear after hearing the client's real operations.
- Confirm in the minutes which meeting agreed what before turning it into a specification. Once he wrote a specification broader than what had been agreed and had to narrow it later.
- Decide thresholds and patterns from real data, by counting matches and reading them, rather than by guessing.
- Keep the shape of an integration API stable: the same fields and types for every case, and when the shape must change, update the requirements document and announce the date together.
- Treat LLM output as possibly broken: an unexpected format or an empty value should not stop the whole job.
- Design asynchronous job states assuming races, such as a cancel and a completion happening at the same time.
- Bring constraints of shared components into the open early, and document any change that crosses into someone else's area.
- Check setup guides in a real environment, because assumptions from the development machine slip in easily.

