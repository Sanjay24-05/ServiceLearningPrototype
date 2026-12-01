# Slide Proof in Kannada, Tamil and Malayalam: short design

Requested 2026-12-01. This replaces the idea of building a regional screen-reader voice.

**Intent.** Slide Proof's pages, findings, fixes, change log and summaries can be read in English, Kannada, Tamil or Malayalam. Slide Proof only writes clean Unicode text with the right `lang` markup. NVDA then reads it in the user's chosen language with whatever voice they already use. NVDA's menus and its built-in eSpeak voice already support all three languages.

**Approaches.**
- **Translate the finished English text** (word swap or machine translation). Rejected.
  - Slide Proof builds English sentences from small pieces ("picture "X"", "in the top left", "about a third"). Those pieces don't carry over to languages that use another word order and attach endings to nouns.
  - Machine translation services would send the deck's text off the computer.
- **Per-language sentence builders plus a phrase catalogue. Picked.**
  - Each language has its own module that builds whole sentences from the measurements.
  - Fixed interface text comes from one catalogue per language.
  - Tests check that every language covers every key and placeholder.
- **Translate only the interface, keep findings in English.** Rejected: the findings are what the user needs to understand.

**Decided (Claude's calls, to confirm).**
- **Choosing a language:** a choice on the start page, written in each language's own script. It is remembered in a cookie, and `?lang=` overrides it. The default is English.
- **Page markup:** every page has `<html lang="xx">`. The language choices carry their own `lang`.
- **Deck text stays unchanged.** Names and words taken from the user's deck are left in quotation marks as they are, and never translated or inflected. The sentences are written so a quoted name stands alone, rather than taking a case ending.
- **Numbers and units:** Western digits and "%", which NVDA and eSpeak read correctly. Counts like "eleven things" become digits outside English.
- **Translation status:**
  - Claude drafts the Kannada, Tamil and Malayalam text.
  - Every non-English page says that the translation is a draft awaiting review by native speakers.
  - Nothing claims the translations are verified.
- **Plain-text report:** a new "Download this report as text" link, in the chosen language, saved as UTF-8. It is for sharing or reading in Notepad.
- **Progress messages** are stored as keys and arguments, so the live status reads in the page's language.

**Non-goals.**
- A screen-reader voice or speech engine.
- Machine translation, or any network use.
- Translating deck content.
- Right-to-left scripts.
- Other languages, although the design allows adding them.

**Constraints.**
- English output must not change. The existing golden transcripts are the guard.
- No new dependencies.
- Everything stays on the computer.

**Left to the builder.** Catalogue key names, the module layout inside `slideproof/i18n/`, and the exact draft wording in each language.
