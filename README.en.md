# Trace your family tree with Claude

[Version française](README.md)

This folder teaches Claude to do your genealogy: find your ancestors, read old records, separate what is proven from what is
guessed, and show it all on good-looking pages. It starts empty: you begin from scratch, with your own family.

Claude is the assistant made by the company Anthropic. Here it works on your computer, in this folder, and uses your Chrome
browser to consult archive websites. You don't need to know how to code. The kit is written in French and its pages are in
French: tell Claude you want to work in English, and ask it to translate the pages.

![Map of the ancestors of an invented family](exemple/carte.jpg)

# Getting started if you have never used Claude

Allow a good half hour the first time. Prices and menus were checked on 27 December 2026; they change often, so trust the links.

## What you need
- A Mac or Windows **computer** (a phone is not enough). Linux exists in beta.
- **Google Chrome**.
- To be **18 or older** ([terms](https://support.claude.com/en/articles/8114491-getting-started-with-claude)).
- A **paid Claude subscription**. The free plan is not enough for this work.

## 1. Create an account and subscribe
1. Go to [claude.ai](https://claude.ai) and create your account.
2. Pick a plan on [claude.com/pricing](https://claude.com/pricing):

| Plan | Listed price (US dollars, before tax) | For whom |
|---|---|---|
| **Pro** | $20 a month, or $17 a month billed yearly ($200 at once) | to start |
| **Max** | from $100 a month, 5 times the usage of Pro | if you often hit the limit and want to go fast |

Pro is the minimum. Start with it, monthly: you can always upgrade.

## 2. Install the Claude app
1. Download it from [claude.com/download](https://claude.com/download) (**Download for macOS** or **Download for Windows**).
2. Install it, open it, sign in with your account.

## 3. Install "Claude in Chrome"
This extension lets Claude read archive websites **with your browser and your accounts**.
1. In Google Chrome, open [the extension page](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn)
   and click **Add to Chrome**.
2. Sign in to the extension with **the same Claude account**.
3. Pin it: the puzzle piece icon, then the pin next to "Claude".
4. In the app: your initials at the bottom left, **Settings**, then **connectors**
   ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)). Find **Claude in Chrome**, **Configure**, and turn
   it on. You may also need to turn it on in each conversation, with the **+** button near the text box, then **Connectors**.

Official help: [Getting started with Claude in Chrome](https://support.claude.com/en/articles/12012173-getting-started-with-claude-in-chrome).
Anthropic doesn't document the exact menus of the Code tab: if you can't find them, ask Claude: "Help me connect Claude in Chrome."

## 4. Create a project on the kit folder
A **project** keeps your genealogy in one place: a main conversation, where you talk to a Claude that coordinates, and work
threads it starts for each task.

1. Download [genealogie-kit.zip](https://github.com/OlivierFreyssinet/genealogie-kit/releases/latest/download/genealogie-kit.zip),
   **unzip** it and put the folder somewhere you will find it (Documents, for example). It contains a hidden folder, `.claude`,
   with Claude's instructions: always copy the whole folder.
2. In the app settings, in the **Remote Control** list, choose **Continue and start new sessions**, then add the
   `genealogie-kit` folder to the **Folders** list. This is what lets the project work on your computer.
3. In the **Code** tab, click **Projects** on the left (or under **More**), then **New project**.
4. **Name**: "My family tree". Leave **Project coordinator** on, then **Create project**.
5. In the project settings (gear icon), **General > Project instructions**, paste:
   "All the work happens on my computer, in the genealogie-kit folder, following its CLAUDE.md. Only one thread at a time writes
   to data/."
6. With your first message, choose **Work locally** (**+** menu) or **Work in a local folder**, and pick the folder. If Claude
   asks for permission to work in that folder, accept.

While it works, keep the computer on and the app open. On your computer, a project's threads usually act without asking you to
confirm each file or command.

Projects are in **beta** and roll out gradually: if you don't see **Projects**, join
[the waitlist](https://claude.com/form/projects) and meanwhile just open the folder: **Code** tab, **Local**, **Open folder…**.
The whole kit works that way too, and uses less: with a project you reach the usage limit sooner, especially on Pro.

Official help: [projects](https://code.claude.com/docs/en/claude-projects).

## 5. Write your first sentence
> **Let's start my tree. Please work in English.**

Claude will first ask you to make three choices (language, countries of origin, whether to show living people), then ask about
your family.

## Information to prepare
You need **a reasonably precise starting point**: the names of your parents and grandparents, and a few solid clues (a town, even
an approximate year, a job).

**Ideally**: a few birth certificates (or the French family record book) and the names of your great-grandparents. With those,
the search starts much faster and makes fewer mistakes.

Don't have it all? Start anyway: Claude adapts to what you have and will ask for what is missing. Also useful: announcements,
annotated photos, military records, photos of graves, a tree made by a relative, and the memories of older relatives (call them
early). A simple photo of a document is enough, Claude can read it.

## While it works
- Keep Chrome open: you will see it open tabs.
- It will ask you to create **free accounts** (Geneanet, FamilySearch). You create them yourself and type your passwords
  yourself. Sites will sometimes ask you to sign in again, pass an "I am not a robot" check or accept a download.
- A few free tools may be missing on the computer (**Python 3** and its Pillow library for images). Claude says so and helps you
  install them. On a Mac, a window may offer the "developer tools": accept.

## When you hit the usage limit
The subscription gives limited usage, with a **5-hour** limit and a **weekly** limit. Reading images of old registers uses a lot.
- Where to see it: **Settings > Usage** ([link](https://claude.ai/settings/usage)). The 5-hour limit is called "Current session".
- When you reach it: wait for the reset (nothing is lost, write "Continue"), or buy extra credits, or upgrade
  ([details](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)).
- To save usage: keep the **Sonnet** model for everyday work and **Opus** for records older than 1800; start a new conversation
  after each big batch.

## Keep it private
- This **folder** holds information about living people. Don't send it around or put it in a public repository. To back it up,
  ask Claude for a **private GitHub repository**, or copy it to a drive.
- **Pages** published on claude.ai are private until you click **Share**. They show your living parents (name, year and town of
  birth), and archive images subject to each service's rules.
- Never type a password or card number in the conversation.
- To keep your conversations from being used to train models: **Settings > Privacy**, turn off "Help Improve our AI models"
  ([details](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings)).

# After that

## What will happen
1. **It finds**: it looks for trees published by others with the same ancestors. Everything is marked "to be checked".
2. **It proves**: it reads the actual records, one generation after another.
3. You watch your tree grow: fan chart, tree, map, occupations.

You can also ask Claude to **re-check the weakest proven links** (it reads the records again and scores each link out of 10),
or to **split your regions into smaller areas**, which the fan chart then shows in neighbouring colours.

## What you can ask
- "Where are we?" · "Continue" · "Show me the fan chart"
- "Find my maternal grandmother's ancestors" · "Prove the next generation"
- "Who fought in the First World War?" · "Find my cousins" · "Do we have any nobles?"
- "Draft an email to the town hall of…" · "List what I should ask my family"

## Frequently asked questions
**What does "to be checked" mean?** The information comes from a published tree, an index or a memory: nobody has read the record
yet. It isn't false, it just isn't proven yet.

**What about what I know of my parents and grandparents?** Your word is enough. Further back, a record is needed.

**Is a family document proof?** A photographed certificate or family record book, yes. A note or a copied tree, no.

**Do archive websites cost money?** French departmental archives are usually free and need no account. FamilySearch is free with
an account. Geneanet has a free account, enough to start. Some foreign sites charge.

**Can Claude use any site for me?** It depends on the site's terms: some forbid automated reading. In that case you browse and
send it screenshots.

**My family is from somewhere else.** The method is the same; Claude has notes by country, and can use a [public directory of sources by country](https://gist.github.com/danmunz/85b7725536aed8730d5b7f25018d78c2) kept by Dan Munz. The more you know about the village of
origin, the better.

**Can the pages be in another language?** They are in French. Claude can translate them: ask at the start.

**Can I open two conversations at once?** Better to have only one working on the folder: they share the same files and browser.

The map outlines come from Eurostat GISCO (© EuroGeographics, **non-commercial use**) and france-geojson.
