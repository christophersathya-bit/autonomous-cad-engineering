# House rules for CAD parts

Save this as `CLAUDE.md` (or the instruction file of your agent) in the project folder. The agent reads it before every job.

- All sizes are in millimeters.
- Put every size in a named variable at the top of the file.
- No wall thinner than 2.4.
- File names: part_v1.py and part_v1.step, small letters only.
- Always measure the saved STEP file, not the model in memory, and print a table: name, required, measured, pass or fail.
- Round all outside edges that a hand can touch by 1.
- If a size is missing, say which value you chose and why.
