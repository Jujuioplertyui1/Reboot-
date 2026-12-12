## barks.rpy ####################################################################
##
## Voice barks: the short voiced reactions ("Huh?!", "Hmm...", a laugh) that
## play as a line starts. This build ships without any. Put recordings in
##
##     game/audio/voice/<character tag>/<what they say>.ogg
##
## (.ogg .opus .mp3 .wav .flac) and they are picked up automatically:
##
##   Words      Name a clip after what is said in it: "huh.ogg", "hey.ogg",
##              "idontgetit.ogg" or "i don't get it.ogg". When that character
##              says a line that starts with those words, the clip plays.
##              Case, punctuation, apostrophes, spaces and stretched letters
##              ("Hmmmm..." is "hmm") don't matter, and the longest match
##              wins. A one-word clip only plays when the word stands on its
##              own ("Huh?", "Wait-", "Sorry,"), not when it just starts a
##              sentence ("What are you doing?").
##   Takes      A number at the end is another take of the same words:
##              "huh2.ogg", "huh 3.ogg", "huh_4.ogg". One is picked per line,
##              and the same one every time that line comes round.
##   Reactions  Clips named after a sound - "laugh", "sigh", "hmm", "shock",
##              "aah" (see BARK_REACTIONS) - can also play by themselves when a
##              character starts talking with a new expression on. At most
##              one every few lines per character.
##   By hand    {bark=laugh} anywhere in a line plays that clip; {bark=} plays
##              nothing. A `voice "file"` statement before a line always wins.
##
## Barks go through Ren'Py's voice system, so Voice Volume, voice sustain and
## skipping all apply. Preferences > Voice Barks turns them off (the button
## only appears once there are clips). Credit whoever recorded them in
## CREDITS.md.

default persistent.voice_barks = True

## Per playthrough (saved, rolled back): each character's current expression,
## the last one they spoke with, and when they last barked.
default bark_face = {}
default bark_seen_face = {}
default bark_last = {}
default bark_count = 0
default bark_any_last = -99

init -2 python:

    import re
    import zlib

    BARK_DIR = "audio/voice/"
    BARK_EXTS = (".ogg", ".opus", ".mp3", ".wav", ".flac")

    ## Expression -> reaction clips to try, in order. Expressions are the
    ## ones in sprites.rpy, after EXPRESSION_ALIASES ("surprised" is
    ## "shocked", "worried" is "sad", ...). Neutral never reacts.
    BARK_REACTIONS = {
        "happy": ("laugh", "haha", "hahaha", "hehe", "yay"),
        "smug": ("hmph", "heh", "hmm", "mhm"),
        "sad": ("sigh", "oh", "uhm"),
        "angry": ("hey", "tch", "hmph", "pout"),
        "shocked": ("shock", "shocked", "gasp", "huh", "what", "eh"),
        "blush": ("aah", "uhm", "um", "eh"),
        "despair": ("aah", "no", "sigh"),
    }

    ## Lines a character must speak between two reaction barks.
    BARK_REACTION_GAP = 4

    _BARK_WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
    _BARK_TAKE = re.compile(r"[\s_\-]*\(?\d+\)?$")
    _BARK_TAG = re.compile(r"\{bark=([^}]*)\}")
    _BARK_TEXT_TAG = re.compile(r"\{[^{}]*\}")

    def bark_norm(word):
        """One word as clips are keyed: "Hmmmm" -> "hm", "Don't" -> "dont"."""
        w = word.lower().replace("'", "").replace(u"’", "")
        return re.sub(r"(.)\1+", r"\1", w)

    def bark_key(name):
        """A clip name (or {bark=} argument) as a key: "I don't get it" -> "idontgetit"."""
        return "".join(bark_norm(w) for w in _BARK_WORD.findall(name))

    def bark_tokens(text):
        """The words of a line, each with whether it stands on its own
        (followed by punctuation or the end of the line)."""
        text = _BARK_TEXT_TAG.sub("", text)
        out = [ ]
        for m in _BARK_WORD.finditer(text):
            nxt = text[m.end():m.end() + 1]
            out.append((bark_norm(m.group()), not nxt or not (nxt.isspace() or nxt.isalnum())))
        return out

    def _bark_scan():
        table = { }
        for fn in renpy.list_files():
            if not fn.startswith(BARK_DIR) or not fn.lower().endswith(BARK_EXTS):
                continue
            parts = fn[len(BARK_DIR):].split("/")
            if len(parts) != 2:
                continue
            stem = parts[1].rsplit(".", 1)[0]
            key = bark_key(_BARK_TAKE.sub("", stem) or stem)
            if key:
                table.setdefault(parts[0].lower(), { }).setdefault(key, [ ]).append(fn)
        for clips in table.values():
            for files in clips.values():
                files.sort()
        return table

    ## tag -> {key: [files]}
    BARKS = _bark_scan()

    def bark_match(tag, text):
        """Takes of the longest clip whose words start the line, or None."""
        clips = BARKS.get(tag)
        if not clips:
            return None
        best = None
        joined = ""
        for i, (word, alone) in enumerate(bark_tokens(text)[:8]):
            joined += word
            files = clips.get(joined)
            if files and (i > 0 or alone):
                best = files
        return best

    def bark_reaction(tag):
        """Takes of a reaction for a new expression, if it is time for one."""
        face = store.bark_face.get(tag)
        if face == store.bark_seen_face.get(tag):
            return None
        store.bark_seen_face[tag] = face
        face = EXPRESSION_ALIASES.get(face, face)
        last = store.bark_last.get(tag)
        if last is not None and store.bark_count - last < BARK_REACTION_GAP:
            return None
        if store.bark_count - store.bark_any_last < 2:
            return None
        clips = BARKS.get(tag, { })
        for name in BARK_REACTIONS.get(face, ()):
            files = clips.get(bark_key(name))
            if files:
                return files
        return None

    def bark_pick(files, text):
        """The same take every time the same line comes round."""
        return files[zlib.crc32(text.encode("utf-8")) % len(files)]

    class _BarkState(object):
        """Not saved: what the last line was, to tell an `extend` apart."""
        prev = (None, "")

    _bark_state = _BarkState()

    def bark_for(tag, text):
        """The clip a line would bark, or None (no state changes; for tests)."""
        m = _BARK_TAG.search(text)
        if m:
            files = BARKS.get(tag, { }).get(bark_key(m.group(1))) if m.group(1).strip() else None
        else:
            files = bark_match(tag, text)
        return bark_pick(files, text) if files else None

    def bark_begin(tag, what):
        """Called as a line starts (characters.rpy). Queues a bark through the
        voice system and returns True if there is one."""
        prev_tag, prev_what = _bark_state.prev
        _bark_state.prev = (tag, what or "")
        store.bark_count += 1

        if not BARKS or tag not in BARKS or not what or not persistent.voice_barks:
            return False
        if store._voice.play or renpy.is_skipping() or preferences.self_voicing:
            return False
        ## extend: the line so far was already barked.
        if tag == prev_tag and prev_what and what.startswith(prev_what):
            return False

        m = _BARK_TAG.search(what)
        if m:
            files = BARKS[tag].get(bark_key(m.group(1))) if m.group(1).strip() else None
        else:
            files = bark_match(tag, what) or bark_reaction(tag)
        if not files:
            return False

        store._voice.play = bark_pick(files, what)
        store.bark_last[tag] = store.bark_count
        store.bark_any_last = store.bark_count
        return True

    ## {bark=...} only steers barks; it never shows up in the text.
    def _bark_text_tag(tag, argument):
        return [ ]

    config.self_closing_custom_text_tags["bark"] = _bark_text_tag

    ## Note each character's expression whenever a show statement changes it
    ## (`show kaede happy`, `show kaede blush as ft_partner`).
    _bark_show_next = config.show

    def _bark_show(name, *args, **kwargs):
        if len(name) > 1 and name[0] in BARKS:
            store.bark_face[name[0]] = name[1]
        return _bark_show_next(name, *args, **kwargs)

    config.show = _bark_show
