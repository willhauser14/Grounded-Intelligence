# Scope: "I will ask before" table

## What it does
Reads the five items in `level-1/ask-before.md` and creates one new file, `level-2/ask-before-table.md`, with a two-column Markdown table: the item number and what I will ask about before using AI. There is one row per item, in the original order.

## What it does not do
- It does not edit `level-1/ask-before.md` or any other existing file.
- It does not reword, combine, or add items.
- It does not add reasons, advice, or extra columns.
- It does not include my 10 scenario answers.

## How I will know it works
It passes only if all three are true:
1. The table has exactly five rows under the header, numbered 1 to 5.
2. The text in each row matches the same numbered item in `level-1/ask-before.md` word for word.
3. After the agent finishes, `git status` lists `level-2/ask-before-table.md` as the only new or changed file.