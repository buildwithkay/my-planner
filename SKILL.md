---
name: my-planner
description: My Planner. Builds someone their own daily planner page in Claude, with a new photo behind it every day (travel places, a hobby, nature or their own photos). Use when someone asks for a planner, journal, daily planner, habit tracker or "the planner Kalpana built".
---

# My Planner

Builds a personal planner as a Claude artifact. Each day shows a different background photo the
person chose. The first screen holds their top 3 for the day, today's calendar and their habits.
Below are the week, an hours split, sleep and mood, and a weekly look back. A second page keeps
yearly goals, books, a vision board, a breathing timer and their week of backgrounds.
Everything saves to their own Claude account and is private to them.

Made by Kalpana Kethineedi. Keep the credit line in README.md if you share a changed copy.

## Before you build: ask these questions

Ask them in one go (a question card if you have one). Keep the wording plain. Don't build until you
have answers to 1, 2, 3, 7 and 8; use the defaults in brackets for anything they skip.

1. **What should I call you?** The planner greets them by this name every morning.
2. **What's it for?** Personal life, work, or both together. [both]
3. **What do you want on your day?** Pick any: top 3 for the day, plan tomorrow, calendar,
   habits, hours split, sleep and mood, weekly look back. [all of them]
4. **Which habits do you want to check off each day?** 2 to 5, like drink water, walk, read 10 pages.
   [drink water, move your body]
5. **Do you split your time between two kinds of work?** For example 70% my shop, 30% side project.
   Ask for the two names and the split. [no split: one work area]
6. **Any projects or hobbies to track?** The planner has a knitting tracker built in (rows, yarn,
   needles). For other hobbies, say so: goals and the vision board work for anything. [none]
7. **What would you like behind your planner each day?** Suggest examples: travel (a new place
   each day, like Iceland one day and Japan the next), a hobby (gardens, cooking, knitting, books),
   nature (beaches, mountains, forests), art, or their own photos. Then ask which places or subjects,
   and whether they want sunny photos.
8. **Connect Google Calendar?** Read only: their events show in the week, nothing is changed.
   Only offer this if Google Calendar is connected to their Claude. [no]
9. **The look:** day, night or a switch (the planner has a Night look button). [a switch]

## Build it

Work in a folder of your own, for example `planner/`.

### 1. Find the photos (10 to 20)

- Use free photos from Unsplash (unsplash.com), which allows this use. Write down, for each one:
  the photo id (the end of its link, like `vlUceP_3T6I`), the photographer's name, and a short
  plain caption (like "a houseboat on the backwaters").
- Pick bright, sharp photos with the main subject on one side, so the planner card can sit on the other.
- Their own photos are fine too. Then `by` is their name and `u` is empty.
- Download each photo at full size. Use a browser if you have one; if downloads are blocked,
  give the person the links, ask them to download them and attach them here.

### 2. Get them ready

Make `list.json`: `[{"src": "<downloaded file name>", "f": "<short-name>"}, ...]`, then run

    python3 scripts/prep_photos.py <download folder> <planner folder> list.json > colors.json

It writes each photo and a small copy into the planner folder, suggests the four colors per photo
and saves `contact.png`. **Look at contact.png** and, for each photo, set:
- `x` (0 to 100): where the main subject is across the photo. Used on phones.
- `y` (0 to 100): which part of the photo to keep on wide screens (10 = top, 90 = bottom).
- `z` (1.0 to 1.5): zoom, so the subject sits beside the card on the right. Start at 1.2.

### 3. Write config.json

    {
      "name": "Alex",
      "year": 2027,
      "start": "2026-12-28",
      "areas": ["My shop", "Side project", "Personal"],
      "split": 70,
      "habits": [{"name": "Drink water", "link": "water", "target": 8},
                 {"name": "Walk", "icon": "shoe"}],
      "knitting": false,
      "calendar": false,
      "hide": [],
      "words": {...},
      "backgrounds": [...]
    }

- `start`: today's date. Backgrounds go in order from this day.
- `areas`: their parts of life, up to 3: [main work, second work, personal]. With one work area,
  give `["Work"]` and the hours split hides itself. `split` is the share of the first area (50 to 95).
- `habits`: added once, on the first visit. Icons: drop, shoe, yarn, book, heart, sun, moon, star.
  `"link": "water"` counts glasses up to `target`; `"link": "knit"` ticks itself when they log a row.
- `hide`: sections they don't want: `you` (sleep and mood), `lookback`, `week`, `plan`,
  `goals`, `shelf` (books), `vision`, `breathe`, `places` (week of backgrounds).
- `words`: how the page talks about the backgrounds. `{name}` is the background's name, `{line}`
  its caption, `{day}` a day name.

  Travel:

      {"where": "You're in {name}: {line}.", "ahead": "{day} you'll be in {name}: {line}.",
       "done": "All done. {name} is stamped.", "noun": "place", "nouns": "places",
       "week": "Your week of places", "move": "Go somewhere else"}

  Anything else (gardens, art, nature):

      {"where": "Today: {name}, {line}.", "ahead": "{day}: {name}, {line}.",
       "done": "All done. {name} is yours today.", "noun": "view", "nouns": "views",
       "week": "Your week of views", "move": "Show me another"}

- `backgrounds`: one per photo, in the order they should come:

      {"n": "Kerala", "hi": "Namaskaram", "f": "kerala", "line": "a houseboat on the backwaters",
       "by": "Photographer Name", "u": "29ezCWtMtnM", "j": "#2f6b2f", "a": "#9bd975",
       "sky": "#dcebd6", "base": "#2a3a1e", "z": 1.2, "x": 60, "y": 60}

  `hi` is the greeting. For travel, use hello in the local language; otherwise a plain
  "Good morning" or a short line that fits the photo. Copy `j`, `a`, `sky` and `base` from
  colors.json. Change them only if a color looks wrong next to the photo.

### 4. Build the page

    python3 scripts/fill.py config.json <planner folder>

This writes `index.html` next to the photos. Fix anything it reports as missing.

### 5. Publish

Publish the whole planner folder (index.html and every .jpg, not contact.png) as one new artifact,
private to the person, titled like "My 2027 planner". Declare these capabilities:
- `db` with one rule: path "", read "owner", write "owner"
- `assets`
- `mcp` with Google Calendar, tool `list_events`, only if they said yes to the calendar.

Then open it for them. If they can't publish artifacts here, send the folder as a zip and say that
saving only works when the page runs inside Claude.

### 6. Check and hand over

Open the page and check: their name and the first background show, their habits are there,
ticking a box saves, and a phone-width view has no sideways scrolling. Tell them in a few lines:
- It's private to them and saves on its own.
- "Plan tomorrow" sets up the next day; Sunday asks for a two minute look back.
- To change anything later (habits, sections, photos), ask Claude in a chat.

## Rules

- Use only photos the person can use: Unsplash, other free-license sites, or their own. Always keep the credit.
- Never put anything personal in this skill's files. Each person's details live only in their own config.json and artifact.
- Ask before connecting any app.
