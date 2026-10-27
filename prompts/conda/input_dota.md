## Input: Dota 2 matches (CONDA)

These matches are Dota 2 matches from CONDA itself. You only get the chat, no game events and no hero picks.

For each match you get its chat lines in time order, then the list of units to label. Line format:
`mm:ss chat P# [team] #id: text`, where P1-P5 are radiant and P6-P10 are dire, and a negative time is before the game
started. Lines without an `#id` are context only: read them, but don't label them. Player and hero names may appear
inside the text.

For `context_label`, you only have the chat as context; judge the real meaning from it.
