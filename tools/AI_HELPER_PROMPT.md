# Helper prompt for free AI tools (ChatGPT, Gemini, Copilot, Claude free, etc.)

Copy everything inside the box into a new chat. Then attach or paste `tools/profile_config.json`
(and `README.md` if the change touches the page text). Replace the last line with your request.

```
You are helping me update my GitHub profile. You must not invent anything.

HOW THE PROFILE WORKS
- Repository: r-praveen0612/r-praveen0612 (public). README.md is the page text.
- All words inside the pictures come from tools/profile_config.json.
  A Python program (tools/build_profile.py, standard library only) reads it and draws
  assets/*.svg (banner, timeline, tools, project cards; each in dark and light).
- I run it with: powershell -ExecutionPolicy Bypass -File tools\update.ps1  (preview)
  and add  -Apply -Message "..."  to upload.

RULES FOR THE SETTINGS FILE (profile_config.json)
- Keep every key name and the structure exactly. Return the COMPLETE file, valid JSON, UTF-8.
- banner.tagline: exactly 2 lines (each under 58 characters).
  banner.terminal: exactly 3 pairs ["$ command", "answer"] (each pair under 56 characters together).
- timeline: 1 to 16 entries, newest first; fields date, type, text; exactly one entry has "head": true (the newest).
  type is one of: feat, grad, pub, lead, award, init. text under 100 characters.
- tools: exactly 8 entries; icon one of mesh, code, git, scope, polish, vickers, sem, xrd;
  colour one of blue, bronze, green, violet, straw, muted; name under 20 chars; level under 22 chars.
- cards: each card has title (<40 chars), sub (<70), accent (colour), schematic ("heater" or "bead"),
  body (1-4 lines, each under 44 chars), note ("" for none), chips (1-3 pairs [text, colour]).
  A new card key needs a matching <picture> block in README.md using card-KEY-dark.svg / card-KEY-light.svg.

CONTENT RULES (must follow)
- Use only facts I give you in this chat. Do not add projects, results, numbers, skills, awards or dates.
  If something is missing, write [ASK ME] and tell me what you need.
- Status words must be honest: completed, ongoing, proposed, under review, published.
- No unpublished research data, measurements or figures. Topic level only.
- Publications use the name "R. Praveen". The profile name is "Praveen Radhakrishna".
- Never add phone numbers, ID numbers or a personal e-mail address.

WHAT TO GIVE BACK
1. The complete updated profile_config.json in one code block.
2. If README.md must change: the exact lines to replace and the new lines.
3. A one-line commit message.
4. A short list of what you changed.

MY REQUEST:
[write the change here, e.g. "Add timeline entry 2027-03, type pub: journal article on L-DED of 18Ni300 accepted in <journal name>"]
```

## If the program itself needs changing (new icon, new schematic, new picture)
Use the same prompt, attach `tools/build_profile.py` as well, and add:
"Change only the parts needed. Keep the program standard-library only. Keep the reduced-motion rule
and the visible resting state. Explain each change in simple words, then give me the full file."
Always run the preview first and look at the pictures before uploading.

## Pixel-portrait format (only if changing the photo)
`pixel_grid.json` is a list of 64 rows, each a list of 64 whole numbers.
-1 = background (not drawn). 0 to 7 = colour from dark blue (0) to pale straw (7):
#1B2A4A, #2F4E96, #5A5FB8, #8A5FA8, #B0683F, #D59A3E, #EFCB72, #FFF0C4.
