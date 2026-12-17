# How to update my GitHub profile (without Claude)

Version 1.0 · 17 Dec 2026 · repository `r-praveen0612/r-praveen0612`

This folder lets me change the profile myself, with only Git, Python and a text editor.
Nothing here needs Claude or any paid tool.

## What is where

| File | What it is | Do I edit it? |
|---|---|---|
| `README.md` (main folder) | The page text: links, `whoami`, publications, footnote | Yes, directly |
| `tools/profile_config.json` | All words inside the pictures: name, terminal lines, timeline, tools, project cards | Yes — this is the main file |
| `tools/build_profile.py` | The program that draws the pictures from the settings file | No |
| `tools/pixel_grid.json` | My pixel portrait (64 × 64 numbers, made from my photo) | No |
| `tools/update.ps1` | One command: rebuild pictures → show changes → upload | No |
| `assets/*.svg` | The pictures (made by the program — never edit by hand) | No |
| `tools/AI_HELPER_PROMPT.md` | A prompt to paste into any free AI tool if I need help | — |

Every picture has a dark and a light version. The program always makes both.

## The two kinds of change

**A. Text on the page** (a new publication, a new link, a sentence in `whoami`)
→ edit `README.md` only. Easiest way: on github.com open the repository → click `README.md` → pencil icon → edit → **Commit changes**. No laptop needed.

**B. Words inside the pictures** (timeline, tools, project cards, banner lines)
→ edit `tools/profile_config.json`, then run the update command on the laptop (step-by-step below).
Editing the settings file on github.com alone does **not** redraw the pictures.

## Step by step for kind B (about 5 minutes)

Run each line separately in PowerShell.

1. Open the folder and get the latest copy:
   ```
   cd C:\GitHub\r-praveen0612
   git pull
   ```
2. Open the settings file in VS Code (or Notepad):
   ```
   code tools\profile_config.json
   ```
   Change the words. Keep every `"`, `,`, `[ ]` and `{ }` exactly as the pattern shows. Save.
3. Check and preview (nothing is uploaded):
   ```
   powershell -ExecutionPolicy Bypass -File tools\update.ps1
   ```
   - `ERROR` lines → fix what they say and run again.
   - `WARNING` lines → text is probably too long and may overlap; shorten it.
   - Look at the new pictures: drag `assets\timeline-dark.svg` (etc.) into a Chrome tab.
4. Upload:
   ```
   powershell -ExecutionPolicy Bypass -File tools\update.ps1 -Apply -Message "Timeline: add Jan 2027 entry"
   ```
5. Open https://github.com/r-praveen0612 and refresh. GitHub can take 1–5 minutes to show new pictures.

## Common changes (copy the pattern)

### 1. Add a timeline entry (newest goes first)
Add a block at the **top** of `"timeline"`, move `"head": true` to it, and delete `"head": true` from the old top entry:
```json
"timeline": [
  {"date": "2027-03", "type": "pub", "text": "Journal article — L-DED of 18Ni300 on SS304 (as R. Praveen)", "head": true},
  {"date": "2026-12", "type": "feat", "text": "Q-Sadhana 2026 intern — MNCF, CeNSE, IISc"},
```
Types and their colours: `feat` blue (research/work) · `grad` green (degree) · `pub` violet (publication) · `lead` bronze (leadership) · `award` straw (award) · `init` grey (start of something).
Up to 16 entries. Keep each text under about 100 characters.

### 2. Change a project's status chip
The first chip of each card is its status. Example when A1-N1 becomes public:
```json
"chips": [["public · v1.0", "green"], ["public data · CC BY 4.0", "green"], ["Python", "violet"]]
```
Use only true status words: **ongoing**, **completed**, **proposed**, **under review**, **published**.
Also update the matching line in `README.md` if the card links somewhere (for example add the repository link under the picture).

### 3. Change a tool or its level
```json
{"icon": "code", "name": "Python", "level": "intermediate", "colour": "blue"}
```
Exactly 8 tools. Colours by meaning: blue = intermediate · green = hands-on · bronze = data analysis · violet = learning. If the meanings change, also edit `"tools_legend"`.
Icons available: `mesh` (FE mesh), `code`, `git`, `scope` (microscope), `polish`, `vickers`, `sem`, `xrd`. A new icon needs a change to the program (ask an AI with the helper prompt).

### 4. Add a third project card
a) In `"cards"` add a block with a new short key (letters, digits, `-` only), for example `"agentlab"`:
```json
"agentlab": {
  "title": "Research agents for materials work",
  "sub": "AI tools · Python",
  "accent": "violet",
  "schematic": "bead",
  "body": ["One-line description, max 44 characters", "second line", "third line"],
  "note": "",
  "chips": [["proposed", "muted"], ["Python", "violet"]]
}
```
`schematic` can only be `heater` or `bead` for now. `body` 1–4 lines, each under 44 characters.
b) Run step 3. The program makes `assets/card-agentlab-dark.svg` and `-light.svg`.
c) In `README.md`, under `$ ls ~/projects`, copy one existing `<picture> … </picture>` block and change `card-lded` to `card-agentlab` in all three places. Add `<br><br>` between cards.

### 5. Change the banner lines
`"banner"` → `"tagline"` (exactly 2 lines) and `"terminal"` (exactly 3 pairs `["$ command", "answer"]`). Keep each terminal line under 56 characters.

### 6. Remove something
Delete its block **and** the comma before or after it so the list stays valid. The check in step 3 tells you if a comma is wrong (it says the file cannot be read and gives a line number).

## Rules I keep (same as when Claude built it)

- No unpublished IISc data, numbers, figures or code — topic level only until published and approved by Prof. Suwas.
- Q-Sadhana / MNCF work only at the level MNCF allows.
- Nothing invented: every entry must be true and checkable; say clearly what is completed, ongoing or proposed.
- Name on publications: **R. Praveen**. Profile name: **Praveen Radhakrishna**.
- Schematics are drawings, never data. Keep the words "schematic · not data".
- Never put phone number, ID numbers or personal e-mail on the profile.

## If something goes wrong

| Problem | What to do |
|---|---|
| `Python 3 not found` | Install from python.org, tick "Add python.exe to PATH", reopen PowerShell. Check with `py --version`. |
| `cannot read profile_config.json ... line N` | A comma, quote or bracket is wrong near line N. Compare with the patterns above. |
| I want to throw away my unsaved edits to the settings file | `git checkout -- tools\profile_config.json` (this restores the last uploaded version; my unsaved edits are lost) |
| `git pull` failed | Run `git status`. If I edited the same file on github.com and on the laptop, keep one version, then try again. Or ask an AI with the exact message. |
| Pictures did not change on GitHub | Wait 5 minutes and refresh with Ctrl+F5. GitHub caches images. |
| An upload was wrong | On github.com → repository → **History** (clock icon) → open the earlier commit to see the old text, copy it back, and upload again. Or on the laptop: `git revert HEAD` then `git push` (undoes the last upload by adding a new commit). |
| Push asks for a password | The browser sign-in window from Git Credential Manager opens; sign in to GitHub there. Never paste a password into a terminal or a website other than github.com. |

## Changing the portrait photo
The portrait in `pixel_grid.json` was made from my photo with image-processing steps (cut-out, colour shift, 8 temper colours). Those steps are not in this kit. Keeping the current portrait is fine. To change it later, ask an AI tool to turn a new photo into a 64 × 64 grid of numbers −1 to 7 in the same format (the helper prompt explains the format).

## Website
The portfolio website (r-praveen0612.github.io) is not built yet. When it is, its own update steps will be added here.
