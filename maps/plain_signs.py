"""Signs that only described the scenery are lifted out of the finished map (Jay, 2026-12-28, on the spring's sign in Toad
Pond's cave: "there is no point for the sign unless this is tied to a quest or something like that. i spent a few minutes
trying to figure out what it was thinking maybe it was a secret"). A sign leads to something: directions, a warning, a
shop, a grave, a quest, a secret.

They are still laid while the map is built and taken away last: left out from the start, the next things built moved,
and Floor 1's houses came out in other places under other numbers (caught before it went live, 2026-12-28)."""


def words():
    import caves, country, stories
    return list(caves.FEATURE_WORDS.values()) + list(country.RUMOURS.values()) + list(stories.WORDS.values()) + [
        "A smugglers' cache, half emptied in a hurry.", "A waystone where the track gives out."]


def lift(m):
    """Take them out; how many went."""
    texts, n = [w.encode() for w in words()], 0
    for k in list(m.items):
        keep = [(i, a) for i, a in m.items[k] if not (a and any(w in a for w in texts))]
        if len(keep) != len(m.items[k]):
            n += len(m.items[k]) - len(keep)
            if keep:
                m.items[k] = keep
            else:
                del m.items[k]
    return n
