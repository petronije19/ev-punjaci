# Preparing the oral defense

The student defends the project alone, without the agent. The agent's job is to make the understanding real.

## After every stage
Ask, one at a time, and wait for the student's own words:
1. What does this part do, and what starts it?
2. Why this service or approach, and what was the alternative?
3. What happens when it fails?
4. Show me the line where that happens.

Do not accept "the AI wrote it". Do not write the student's answer. Correct it, then let the student write it into
`work/defense.md`.

## Rehearsal (the day before)
1. New empty folder, fresh clone, follow only the README. Time it.
2. Demonstrate each minimum requirement, then each extension, in the order of the assignment.
3. Mock exam: ten mixed questions, including two "change this now" tasks (for example a new field in the popup, a
   different schedule interval), then a list of weak spots.
4. If working in a pair, each student answers questions about the part the other one wrote.

## Core topics
Request path from browser to table and back; what starts the sync; partition key and index; Query, Scan and GetItem;
pagination; normalization; why CORS exists and who enforces it; identity-based and resource-based policies; where the key
is stored; what differs between the emulator and real AWS; what would change with a million records; cost of the design;
one bug that happened and how it was found.

## On the day
Laptop charged and charger packed, Docker started, images already downloaded, `.env` present, phone hotspot ready,
ports free, browser cache cleared, the README open.
