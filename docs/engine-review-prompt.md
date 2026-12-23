# Prompt for a Non-Claude Model

Use a fresh session. Send step 1 with `engine-code.txt`. Send step 2 only after it has answered, so that our list of
doubts does not steer its own.

## Step 1

> You are reviewing the physics of a simulator that decides whether a plan for building the Great Pyramid is physically possible.
> The attached file holds the engine's source code, its constants and three plans that currently pass. Another AI model wrote
> all of it. Treat comments and docstrings as claims to check, not as facts.
>
> Find errors that could change a verdict. Look for wrong equations, wrong units, missing loads or failure modes, limits without a
> basis, and rules that are too strict as well as too lenient. Redo the arithmetic for the important checks yourself.
>
> List at most ten findings, most serious first. For each give: file and function; what the code does; what it should do and why;
> whether it is too strict or too lenient; which plan's verdict could change; and how sure you are. Separate what you
> verified from what you suspect. Cite a source only if you are certain it exists. If a check is sound, say so.

## Step 2

> Now read the attached `engine-review-package.md`. Answer its nine questions in the table at the end. Where the authors' doubts
> differ from your own findings, say which you think matters more. Do not change a step 1 finding just to agree with them.
