#!/usr/bin/env python3
"""Portuguese and Spanish for the replies to the player commands (!pvp, !house, !arena...), and the sweep that finds the
ones still in English (roadmap 6.3, 2026-12-22: "!pvp" answered a Portuguese player in English).

ROWS and ITEMS below are merged into tools/gen_i18n.py's tables like tools/i18n_recent.py's rows, with
the same marks (see that file's header): <1>, <2>... a part the script adds; <t1> in a translation: that part is translated
too, from ITEMS; {braces} and the command words a player types stay English; so do names (Q159). Lines that differ
only in a word that changes the grammar are written out one by one; a loop is used only where whole phrases stand side by
side unchanged (a ground's title, then how crowded it is).

    python tools/i18n_commands.py sweep [-v] [!command ...]   every command's replies; exit 1 if one is untranslated
    python tools/i18n_commands.py selftest                    plants an untranslated line and proves the sweep reports it

How the sweep reads: the scripts are parsed (a small Lua reader below) and each command's onSay is walked with every
branch taken, through the local helpers and the library functions it calls, so a text is followed from where it is
written ("return false, 'You need ...'") to where it is sent. What only the running game knows (a name, a number) becomes a
mark <1>. A text of which nothing could be read is listed under "could not read", never guessed.
"""
from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
LIB = ROOT / "server/data-spirebound/lib/spirebound"
SCRIPTS = ROOT / "server/data-spirebound/scripts/spirebound"

# Lines the sweep may leave in English, with the reason. The key is the line as the sweep prints it, or one of the things
# a part of it can be (the "only with" list).
SKIP: dict[str, str] = {
    # nothing but names (names stay English, Q159)
    "Company Board": "a name",
    "Stair Camp [<1><2>] <3> / <4>": "a name and numbers", "Stair Camp [<1><2>] <3> / 1200": "a name and numbers",
    "Stair Camp [<1><2>] <3> / 2400": "a name and numbers",
    "Spire Coins: <1>": "a name and a number", "Spire Coins: 0": "a name and a number",
    "- <1> portal (!portal)": "\"1 portal\" is the same in all three languages",
    "<1> - <2> (<3> Spire Coins)": "a look's or a house's own name with its price; plain descriptions are translated (_WARES)",
    # not for the player who typed the command
    "Report #<1> from <2> about <3>: <4>": "for gamemasters only",
    "A player may need help: <1>, through report. See the top of the day's report.": "for gamemasters only",
    "A player may need help: <1>, through petition. See the top of the day's report.": "for gamemasters only",
    # written elsewhere, already in the reader's language or impossible to know here
    "The Day's Ledger: <1>": "the news itself is written in English each night (tools/arbiter/arbiter.py); half a line is never translated",
    '      a riddle from a bottle: "<1>."': "the riddles of the open floors (1 and 2) are translated, row_problems checks them; Floors 3 to 10 are not open",
    # things the reader puts together that the game never sends; BY_HAND holds the real ones
    "Level <1>! ": "always followed by the hunting advice",
    "Your Memorial place:  - <1>": "the script takes the \" - \" away before it sends the line",
    "This house has <1>": "the reader mixes 1 portal and 2 portals",
    "<1> in the remains! Light a fire bowl in town with it.": "the reader mixes one Ember and several",
    "<1> needs <2>.": "a dish and an ingredient: one row for each dish",
    "A discovery: <1> goes in your Cookbook. <2> needs <3>.": "a dish and an ingredient: one row for each dish",
    "The ledger points the way: <1> (levels <2>-<3>), to the <4> suits you well: stay and climb.": "\"stay\" is only said on the spot",
    "The ledger points the way: <1> (levels <2>-<3>) suits you well: stay and climb.": "\"stay\" is only said on the spot",
    "The ledger points the way: <1> (levels <2>-<3>), where you stand, suits you.": "on the spot it always says \"well: stay and climb\"",
    **{half: "half a direction (north-east is known whole)" for half in ("north-", "south-", "-east", "-west", "-")},
    **{one: "north-east is written with a hyphen" for one in ("northeast", "northwest", "southeast", "southwest")},
    **{kind: "every kind of discovery has its label" for kind in (
        "secret", "beast", "elite", "chest", "fish", "stone", "roamer", "keepsake", "record", "groundlore", "cookbook", "deed")},
}
SKIP |= dict.fromkeys((   # the pond lists each fish by its name
    "Hearth Minnow", "River Perch", "Silver Carp", "Mudskipper", "Golden Trout", "Moonscale Eel", "Old Whiskers",
    "Highland Trout", "Stone Loach", "Ridge Char", "Wind Minnow", "Silverjaw", "Dusk Grayling", "Old Hornback",
    "Fog Perch", "Root Eel", "Mossfin", "Lantern Carp", "Bog Pike", "Glowscale", "The Drowned Log", "Lake Bream",
    "Castle Carp", "Reed Pike", "Tide Shrimp", "Moat Eel", "Bellfish", "Queen of the Lake", "Cistern Minnow",
    "Sandgill", "Arena Carp", "Brass Perch", "Pit Loach", "Champion's Koi", "The Gilded One", "Ash Minnow",
    "Ember Carp", "Sulfur Eel", "Coal Perch", "Slagfin", "Firegill", "The Smelter", "Glass Minnow", "Marsh Pike",
    "Reed Eel", "Crystal Carp", "Bog Catfish", "Prismfin", "The Glass King", "Ice Cod", "Frost Char", "Snow Salmon",
    "Glacier Pike", "Rime Eel", "Aurora Trout", "Old Iceback", "Gutter Minnow", "Coin Carp", "Canal Eel",
    "Ledger Perch", "Velvet Pike", "Goldfin", "The Banker", "Cobalt Minnow", "Azure Perch", "Sapphire Eel",
    "Blue Carp", "Lapis Pike", "Starfin", "The Cerulean Leviathan"), "a fish's name")
SKIP |= dict.fromkeys((
    "Bulwark", "Reaver", "Marksman", "Huntwarden", "Emberwright", "Stormbinder", "Wildcaller", "Lifebinder",
    "Ironwall", "Bladeward", "Bloodedge", "Stormbreaker", "Deadeye", "Volley Captain", "Snareweaver", "Pathfinder",
    "Cinderheart", "Ashwalker", "Tempest", "Spellbreaker", "Blightcaller", "Frostwarden", "Dawnmender",
    "Briarmender"), "a style's name")
SKIP |= dict.fromkeys(("Vanguard:", "Ranger:", "Arcanist:", "Mystic:"), "a path's name")
SKIP |= {line: "distress.lua picks the player's own language itself" for line in (
    "Isso parece muito sério, e que bom que você falou. Um jogo não pode ajudar com isso, mas pessoas podem: fale com alguém de confiança e, se você ou outra pessoa estiver em perigo, ligue agora para o número de emergência local ou para uma linha de apoio emocional.",
    "Eso suena muy serio, y me alegra que lo hayas dicho. Un juego no puede ayudar con esto, pero las personas sí: habla con alguien de confianza y, si tú u otra persona están en peligro, llama ahora al número de emergencias local o a una línea de ayuda en crisis.",
    "That sounds really serious, and I'm glad you said it. A game can't help with this, but people can: please talk to someone you trust, and if you or anyone else might be in danger, call your local emergency number or a crisis line now.",)}

# Names that hold ordinary words: they are no sign of a half-translated line.
KEPT = ("Bread for the Road", "Iron for the Stair", "Rider of the Downs", "Keeper of the Shelf", "Axe-Lord of the Stair", "strong health potions", "Wanderer of the Plains", "Cartographer of the Plains", "Keeper of Spire Manor")

# What the reader cannot follow (a text put together over several steps, or read from the database), read by hand: a real
# line of each, checked like the others.
BY_HAND = [
    "This house has 1 portal: say !portal set 1.",
    "This house has 6 portals: say !portal set 1 to 6.",
    "A Beacon Ember smoulders in the remains! Light a fire bowl in town with it.",
    "3 Beacon Embers smoulder in the remains! Light a fire bowl in town with it.",
    "Grilled Minnow needs a River Perch.",
    "A discovery: Hunter's Roast goes in your Cookbook. Hunter's Roast needs Cooking 7. You are Cooking 3.",
    "A discovery: Bramble Tart goes in your Cookbook. You cook Bramble Tart, Masterwork. (You have outgrown this dish: no experience.)",
    "Cooking 4 (120 of 300 experience to Cooking 5).\nWell fed: Boar Roast, 12 minutes of play left.\nCookbook: 3 of 13 Floor 1 dishes found.\nStand at a cooking station (a camp fire, the Hearth, an oven or a fireplace) to cook.\n\nPick a dish and press Cook, or try new ingredients together to find a recipe.",
    "Cooking 20 (the highest).\nCookbook: 13 of 13 Floor 1 dishes found.\n\nPick a dish and press Cook, or try new ingredients together to find a recipe.",
    "Your Memorial place: black marble stone",
    "5. Zorvak, level 7 with no class yet - fell to Meadow Wolf (2026-12-22)",
    'Your Memorial place: black marble stone, "He climbed. He fell.", a ring of candles burns, a small statue stands by it',
    'Your Memorial place: "He climbed.", a small statue stands by it',
    '3. Zorvak, level 24 Vanguard - fell to Gate Hound (2026-12-22) - weathered granite stone, "He climbed."',
    "Lindenhall 3 (town estate)", "Harbour Lane 3 (house)",
    "a name change: 2", "  an epitaph in your own words: 1", "-- House pieces --", "  gardener",
    "service_name_change - a name change (200 Spire Coins)",
    "outfit_gilded_duelist - Gilded Duelist outfit (1500 Spire Coins) [art coming]",
    "You bought the deed to Reedbank Estate (Highrest, garden estate). It is in your Store Inbox (the box in your equipment).",
    "look_x - the Moon Garden room set (900 Spire Coins)", "look_x - the Music Room set (900 Spire Coins)",
    # one and several, each its own form
    "ember - Ember wings (returnable for 1 more hour)", "ember - Ember wings (returnable for 5 more hours)",
    "You tried that one on today. Again in 1 hour 1 minute.", "You tried that one on today. Again in 3 hours 20 minutes.",
    "You bought Festival ribbons (for a mount you tamed) as a gift for Zorvak. They wait for them at their next login.",
    "Your account already has Glass wings: they are kept for good.",
    "Emberstag mount is now your account's for good: every character on it, every season.",
    "Your Memorial place: white stone with gilt letters",
    "(1 more trophy waits for a bigger house: this one has 2 stands)", "- 1 trophy stand (!trophies)",
    "Duskfang comes out of the dusk in Wolf Copse!", "Lanternless Kett comes out of the dusk on The Bandit Road!", "look_x - Name colour: amber (100 Spire Coins)",
    "You bought a name change. It is kept on your account until you use it.",
    "You bought Ember wings. They are in your Store Inbox (the box in your equipment).",
    "  22 Dec 18:30  First steps: The ledger points the way: Wolf Copse (levels 12-18), to the north-west suits you.",
    "  22 Dec 18:30  Noticed: Meadow Wolf came for you",
    "  22 Dec 18:30  Milestone: Recorded: your hundredth Field Rat. The ledger notes it beside your name.",
    "Recorded: your first secret of the Spire. There are more.",
    "You wander far and find little. Recorded, and answered: something waits to the south-east.",
    "A rare shoal passes beneath you. Patience is recorded: you net Golden Trout.",
    "Recorded: another climber keeps pace with you at level 14. The ledger will note who pulls ahead.",
    "Two stand ready for the Gate Hound; a third would not be turned away. (!company)",
    "One stands ready for the Stonehorn Ram (Stair Key); a second would not be turned away. (!company)",
    "You are on the Company Board for the Stonehorn Ram (Stair Key) (first time, go easy). Anyone can join you from the board; your entry ends when you log out, unlist, or your company is full.",
    "Zorvak's record: Title: Wanderer of the Plains. Trophies: Old Tusk's Tusk, Hollowfang's Pelt. Secrets found: 5. First finder (2). Brother Tam: took his pendant to the archive. Oathroom: took the Scout's chest.",
    "Zorvak's record: Secrets found: 5.",
    "Zorvak's record: Title: Keeper of the Shelf. Oathroom: took the Healer's chest.",
    "No plumber works in this house.",
    "Your Dusk writ for Wolf Copse has run out. The light comes back to the wilds.",
    "Dusk writs open at level 30 (Quartermaster Reyne at the Stair Camp). Dusk Marks: 0 this week, 0 in all.",
    "Dusk writ: Wolf Copse, 12 minutes left; Duskfang is out. Dusk Marks: 2 this week, 5 in all.",
    "Level 14! For experience: Meadow Wolf and Thornsnap and Grey Alpha (The Bramble Run, levels 14-20): leave Hearthgate by the west gate, follow the road west about 60 steps, then follow the road north about 25 steps to its south entrance. For money: Reed Snapper (Reedmarsh, levels 14-19): leave Hearthgate by the south gate, walk south about 30 steps. Next step at level 17: Field Shardling (Shard Fields, levels 17-24): leave Hearthgate by the east gate, follow the road east about 80 steps.",
    "Wolf Copse: rush (31 players, every extra group is out, twice over for launch week)",
    "Next: choose Bulwark or Reaver. Your class trainer runs the Path Trial for each, then you choose (say calling to them). (Journal: Upgrade tab, or !upgrade)",
    "Reach level 10, then see Captain Dorrow at Hearthgate's north gate and ask for a weapon. (Journal: Upgrade tab, or !upgrade)",
]

ROWS: list[tuple[str, str, str]] = []
ROWS += [   # the Fortune Hall is closed for Season 1 (FB7)
    ("The Fortune Hall is closed this season.", "O Salão da Fortuna está fechado nesta temporada.", "El Salón de la Fortuna está cerrado esta temporada."),
]
# HB6b gardens at home and the pond's daily fish (Jay, Q186). The crop names are spelled out (the sweep walks each).
_CROPS = [("truffle", "trufa", "trufa"), ("sling herb", "erva-de-funda", "hierba de honda"),
          ("bramble berry", "amora-silvestre", "mora silvestre"), ("honeycomb", "favo de mel", "panal"), ("?", "?", "?")]
ROWS += [
    ("Stand inside a house to see its garden.", "Fique dentro de uma casa para ver o jardim dela.", "Quédate dentro de una casa para ver su jardín."),
    ("This house has no garden. Estates, grand gold mansions and Spire Manor have one.",
     "Esta casa não tem jardim. As propriedades, as grandes mansões de ouro e a Mansão da Torre têm um.",
     "Esta casa no tiene jardín. Las fincas, las grandes mansiones de oro y la Mansión de la Torre tienen uno."),
    ("Only the owner tends the garden.", "Só o dono cuida do jardim.", "Solo el dueño cuida el jardín."),
    ("Plant what? !garden plant truffle, herb, berry or honeycomb.",
     "Plantar o quê? !garden plant truffle, herb, berry ou honeycomb.",
     "¿Plantar qué? !garden plant truffle, herb, berry o honeycomb."),
    ("Every planter is in use. Pick what is ripe first.", "Todos os canteiros estão em uso. Colha primeiro o que está maduro.",
     "Todas las jardineras están en uso. Recoge primero lo que esté maduro."),
    ("A seed costs 15 gold.", "Uma semente custa 15 de ouro.", "Una semilla cuesta 15 de oro."),
    ("Nothing is ripe yet (or your backpack is full).", "Nada está maduro ainda (ou sua mochila está cheia).",
     "Nada está maduro todavía (o tu mochila está llena)."),
    ("You pick 1 ripe crop from the garden.", "Você colhe 1 planta madura do jardim.", "Recoges 1 cosecha madura del jardín."),
    ("You pick 0 ripe crops from the garden.", "Você colhe 0 plantas maduras do jardim.", "Recoges 0 cosechas maduras del jardín."),
    ("You pick <1> ripe crops from the garden.", "Você colhe <1> plantas maduras do jardim.", "Recoges <1> cosechas maduras del jardín."),
    ("The garden of <1>", "O jardim de <1>", "El jardín de <1>"),
    ("Planter <1>: empty", "Canteiro <1>: vazio", "Jardinera <1>: vacía"),
    ("Owner: '!garden plant <crop>' (truffle, herb, berry or honeycomb; a seed costs 15 gold), ripe 20 hours later; '!garden pick' takes everything ripe.",
     "Dono: '!garden plant <planta>' (truffle, herb, berry ou honeycomb; uma semente custa 15 de ouro), madura 20 horas depois; '!garden pick' colhe tudo o que está maduro.",
     "Dueño: '!garden plant <planta>' (truffle, herb, berry o honeycomb; una semilla cuesta 15 de oro), madura 20 horas después; '!garden pick' recoge todo lo maduro."),
    ("Only the owner nets the pond's fish.", "Só o dono pesca os peixes do lago.", "Solo el dueño pesca los peces del estanque."),
    ("Stock the pond first: '!pond stock' adds every fish kind you've caught.",
     "Abasteça o lago primeiro: '!pond stock' coloca cada tipo de peixe que você já pescou.",
     "Llena el estanque primero: '!pond stock' añade cada tipo de pez que has pescado."),
    ("You have netted today's fish. The pond has another after the morning server save.",
     "Você já pescou o peixe de hoje. O lago tem outro depois do salvamento matinal do servidor.",
     "Ya has pescado el pez de hoy. El estanque tiene otro tras el guardado matutino del servidor."),
    ("You net a fish from the pond: <1>.", "Você pesca um peixe do lago: <1>.", "Pescas un pez del estanque: <1>."),
    ("Owner: '!pond bait' once a day for worms, and '!pond fish' once a day for a fish to cook.",
     "Dono: '!pond bait' uma vez por dia para minhocas, e '!pond fish' uma vez por dia para um peixe para cozinhar.",
     "Dueño: '!pond bait' una vez al día para gusanos, y '!pond fish' una vez al día para un pez para cocinar."),
    ("- a fish pond, with a fish a day (!pond)", "- um lago de peixes, com um peixe por dia (!pond)", "- un estanque de peces, con un pez al día (!pond)"),
    ("- a garden of 1 planter (!garden)", "- um jardim de 1 canteiro (!garden)", "- un jardín de 1 jardinera (!garden)"),
    ("- a garden of 0 planters (!garden)", "- um jardim de 0 canteiros (!garden)", "- un jardín de 0 jardineras (!garden)"),
] + [(f"- a garden of {n} planters (!garden)", f"- um jardim de {n} canteiros (!garden)", f"- un jardín de {n} jardineras (!garden)") for n in (2, 3, 4)]
for _en, _pt, _es in _CROPS:
    ROWS += [
        (f"You plant {_en} in planter <1> for 15 gold. It is ripe in 20 hours.",
         f"Você planta {_pt} no canteiro <1> por 15 de ouro. Fica madura em 20 horas.",
         f"Plantas {_es} en la jardinera <1> por 15 de oro. Estará madura en 20 horas."),
        (f"Planter <1>: {_en}, ripe", f"Canteiro <1>: {_pt}, madura", f"Jardinera <1>: {_es}, madura"),
        (f"Planter <1>: {_en}, ripe in 1 hour", f"Canteiro <1>: {_pt}, madura em 1 hora", f"Jardinera <1>: {_es}, madura en 1 hora"),
        (f"Planter <1>: {_en}, ripe in <2> hours", f"Canteiro <1>: {_pt}, madura em <2> horas", f"Jardinera <1>: {_es}, madura en <2> horas"),
    ]
ITEMS: list[tuple[str, str, str]] = []

# ---------------------------------------------------------------- one or several (lib/spirebound/words.lua): the parts of a
# line that hold a count of their own, each form written out
ITEMS += [
    ("1 day", "1 dia", "1 día"), ("<1> days", "<1> dias", "<1> días"),
    ("1 event", "1 evento", "1 evento"), ("<1> events", "<1> eventos", "<1> eventos"),
    ("1 hour 1 minute", "1 hora e 1 minuto", "1 hora y 1 minuto"),
    ("1 hour <1> minutes", "1 hora e <1> minutos", "1 hora y <1> minutos"),
    ("<1> hours 1 minute", "<1> horas e 1 minuto", "<1> horas y 1 minuto"),
    ("<1> hours <2> minutes", "<1> horas e <2> minutos", "<1> horas y <2> minutos"),
]
ROWS += [
    ("You tried that one on today. Again in <1>.", "Você já provou esse hoje. De novo em <t1>.", "Ya te probaste ese hoy. De nuevo en <t1>."),
    ("The chest is empty. It fills again in about 1 hour.",
     "O baú está vazio. Ele se enche de novo em cerca de 1 hora.",
     "El cofre está vacío. Se vuelve a llenar en aproximadamente 1 hora."),
    ("A gamemaster has muted you for 1 minute. Say !rules to read the rules.",
     "Um gamemaster silenciou você por 1 minuto. Diga !rules para ler as regras.",
     "Un gamemaster te ha silenciado durante 1 minuto. Di !rules para leer las reglas."),
    ("A gamemaster has muted you for <1> minutes. Say !rules to read the rules.",
     "Um gamemaster silenciou você por <1> minutos. Diga !rules para ler as regras.",
     "Un gamemaster te ha silenciado durante <1> minutos. Di !rules para leer las reglas."),
    # a road has "on", every other ground "in"
    ("<1> comes out of the dusk on <2>!", "<1> sai do crepúsculo em <2>!", "¡<1> sale del crepúsculo en <2>!"),
    ("<1> comes out of the dusk in <2>!", "<1> sai do crepúsculo em <2>!", "¡<1> sale del crepúsculo en <2>!"),
]

#<TABLES
# ---------------------------------------------------------------- !answer
ROWS += [
    ("There is no Tower Quiz right now. On weekends one comes every few hours.",
     "Não há Tower Quiz agora. Nos fins de semana, aparece um a cada poucas horas.",
     "Ahora mismo no hay Tower Quiz. Los fines de semana sale uno cada pocas horas."),
    ("You've had your three guesses at this one. Wait for the next quiz.",
     "Você já usou os seus três palpites nesta. Espere o próximo quiz.",
     "Ya usaste tus tres intentos en esta. Espera al próximo quiz."),
    ("Not quite. Try again!", "Quase. Tente de novo!", "Casi. ¡Inténtalo de nuevo!"),
]

# ---------------------------------------------------------------- !arena (and the arena's own lines)
ROWS += [
    ("No Arena event is open. Sign-ups open daily at <1>:00 server time.",
     "Nenhum evento da Arena está aberto. As inscrições abrem todo dia às <1>:00, horário do servidor.",
     "No hay ningún evento de la Arena abierto. Las inscripciones abren cada día a las <1>:00, hora del servidor."),
    ("You deserted an arena event. You may fight again in 1 day.",
     "Você desertou de um evento da arena. Poderá lutar de novo em 1 dia.",
     "Desertaste de un evento de la arena. Podrás luchar de nuevo en 1 día."),
    ("You deserted an arena event. You may fight again in <1> days.",
     "Você desertou de um evento da arena. Poderá lutar de novo em <1> dias.",
     "Desertaste de un evento de la arena. Podrás luchar de nuevo en <1> días."),
    ("You are signed up for the Siege. Stay online!",
     "Você está inscrito no Cerco. Fique online!",
     "Estás inscrito en el Asedio. ¡Sigue conectado!"),
    ("You are signed up for <1>. Stay online!",
     "Você está inscrito em <1>. Fique online!",
     "Estás inscrito en <1>. ¡Sigue conectado!"),
    ("Sign-ups are closed.", "As inscrições estão encerradas.", "Las inscripciones están cerradas."),
    ("You are already signed up.", "Você já está inscrito.", "Ya estás inscrito."),
    ("You need level 20 to fight in the Arena.",
     "Você precisa do nível 20 para lutar na Arena.",
     "Necesitas el nivel 20 para luchar en la Arena."),
    ("The Arena is full.", "A Arena está cheia.", "La Arena está llena."),
    ("The Arena opens sign-ups daily at <1>:00 server time. Today: <2>.",
     "A Arena abre inscrições todo dia às <1>:00, horário do servidor. Hoje: <2>.",
     "La Arena abre inscripciones cada día a las <1>:00, hora del servidor. Hoy: <2>."),
    ("Last Man Standing: <1>, <2> signed up.", "Last Man Standing: <t1>; inscritos: <2>.", "Last Man Standing: <t1>; inscritos: <2>."),
    ("Team Rush: <1>, <2> signed up.", "Team Rush: <t1>; inscritos: <2>.", "Team Rush: <t1>; inscritos: <2>."),
    ("Capture the Banner: <1>, <2> signed up.", "Capture the Banner: <t1>; inscritos: <2>.", "Capture the Banner: <t1>; inscritos: <2>."),
    ("Wild PvP: <1>, <2> signed up.", "Wild PvP: <t1>; inscritos: <2>.", "Wild PvP: <t1>; inscritos: <2>."),
    ("<1> begins!", "<1> começou!", "¡Comienza <1>!"),
    ("You are on the West team.", "Você está no time Oeste.", "Estás en el equipo Oeste."),
    ("You are on the East team.", "Você está no time Leste.", "Estás en el equipo Este."),
    ("Everyone has <1> health and the same hits and heals.",
     "Todos têm <1> de vida e o mesmo dano e cura.",
     "Todos tienen <1> de vida y los mismos golpes y curas."),
    ("Spire Pressure rises! +<1>% damage, <2> health.",
     "A Spire Pressure aumenta! +<1>% de dano, <2> de vida.",
     "¡La Spire Pressure aumenta! +<1>% de daño, <2> de vida."),
    ("You stood still too long, so the arena moved you. Idle for 2 minutes and you are a deserter.",
     "Você ficou parado tempo demais, então a arena moveu você. Se ficar 2 minutos parado, será considerado desertor.",
     "Estuviste quieto demasiado tiempo, así que la arena te movió. Si pasas 2 minutos quieto, serás un desertor."),
    ("You stood idle for 2 minutes: deserter. No rewards, and no arena events for 7 days.",
     "Você ficou 2 minutos parado: desertor. Sem recompensas, e sem eventos da arena por 7 dias.",
     "Estuviste 2 minutos quieto: desertor. Sin recompensas y sin eventos de la arena durante 7 días."),
]
ITEMS += [   # the state of an arena or a Siege
    ("signup", "inscrições abertas", "inscripciones abiertas"),
    ("running", "em andamento", "en curso"),
    ("over", "encerrado", "terminado"),
    ("cancelled", "cancelado", "cancelado"),
]

# ---------------------------------------------------------------- !siege
ROWS += [
    ("Siege sign-ups open Sundays at 19:45 server time.",
     "As inscrições do Cerco abrem aos domingos às 19:45, horário do servidor.",
     "Las inscripciones del Asedio abren los domingos a las 19:45, hora del servidor."),
    ("Only guild members can join the Siege.",
     "Só membros de guilda podem participar do Cerco.",
     "Solo los miembros de un gremio pueden participar en el Asedio."),
    ("You need level 20 to fight in the Siege.",
     "Você precisa do nível 20 para lutar no Cerco.",
     "Necesitas el nivel 20 para luchar en el Asedio."),
    ("The Spire Siege runs Sundays at 20:00 server time (sign-ups from 19:45).",
     "O Cerco da Spire acontece aos domingos às 20:00, horário do servidor (inscrições a partir das 19:45).",
     "El Asedio de la Spire es los domingos a las 20:00, hora del servidor (inscripciones desde las 19:45)."),
    ("The keep is held by <1> (+5% experience and loot for its members).",
     "A fortaleza está nas mãos de <1> (+5% de experiência e saque para os seus membros).",
     "La fortaleza está en manos de <1> (+5% de experiencia y botín para sus miembros)."),
    ("Right now: <1>, <2> signed up.", "Agora: <t1>; inscritos: <2>.", "Ahora mismo: <t1>; inscritos: <2>."),
]

# ---------------------------------------------------------------- !aura
ROWS += [
    ("Your aura is off. Say !aura and a name to show one again.",
     "Sua aura está desligada. Diga !aura e um nome para mostrar uma de novo.",
     "Tu aura está apagada. Di !aura y un nombre para volver a mostrar una."),
    ("You have no aura yet. Auras come from the tower's secrets and from being first.",
     "Você ainda não tem nenhuma aura. As auras vêm dos segredos da torre e de ser o primeiro.",
     "Aún no tienes ninguna aura. Las auras vienen de los secretos de la torre y de ser el primero."),
    ("Your auras: <1>. Showing: none. Say !aura <name> or !aura off.",
     "Suas auras: <1>. Mostrando: nenhuma. Diga !aura <nome> ou !aura off.",
     "Tus auras: <1>. Mostrando: ninguna. Di !aura <nombre> o !aura off."),
    ("Your auras: <1>. Showing: <2>. Say !aura <name> or !aura off.",
     "Suas auras: <1>. Mostrando: <2>. Diga !aura <nome> ou !aura off.",
     "Tus auras: <1>. Mostrando: <2>. Di !aura <nombre> o !aura off."),
    ("You don't have that aura.", "Você não tem essa aura.", "No tienes esa aura."),
    ("Now showing: <1>.", "Mostrando agora: <1>.", "Mostrando ahora: <1>."),
]

# ---------------------------------------------------------------- !beacon (and the fire bowls)
ROWS += [
    ("Floor <1> Beacon: dark. Bring a Beacon Ember to a fire bowl in town.",
     "Beacon do Andar <1>: apagado. Leve um Beacon Ember a uma tigela de fogo na cidade.",
     "Beacon del Piso <1>: apagado. Lleva un Beacon Ember a un cuenco de fuego del pueblo."),
    ("Floor <1> Beacon: 1 of 4 fires lit (+<2>% experience and loot), lit by <3>. Next fire goes out in <4> min.",
     "Beacon do Andar <1>: 1 de 4 fogos aceso (+<2>% de experiência e saque), aceso por <3>. O próximo fogo se apaga em <4> min.",
     "Beacon del Piso <1>: 1 de 4 fuegos encendido (+<2>% de experiencia y botín), encendido por <3>. El próximo fuego se apaga en <4> min."),
    ("Floor <1> Beacon: <2> of 4 fires lit (+<3>% experience and loot, apex spawn refilling fast), lit by <4>. Next fire goes out in <5> min.",
     "Beacon do Andar <1>: <2> de 4 fogos acesos (+<3>% de experiência e saque, os monstros mais fortes voltam depressa), acesos por <4>. O próximo fogo se apaga em <5> min.",
     "Beacon del Piso <1>: <2> de 4 fuegos encendidos (+<3>% de experiencia y botín, los monstruos más fuertes vuelven deprisa), encendidos por <4>. El próximo fuego se apaga en <5> min."),
    ("Floor <1> Beacon: <2> of 4 fires lit (+<3>% experience and loot), lit by <4>. Next fire goes out in <5> min.",
     "Beacon do Andar <1>: <2> de 4 fogos acesos (+<3>% de experiência e saque), acesos por <4>. O próximo fogo se apaga em <5> min.",
     "Beacon del Piso <1>: <2> de 4 fuegos encendidos (+<3>% de experiencia y botín), encendidos por <4>. El próximo fuego se apaga en <5> min."),
    ("That is not part of the Beacon.", "Isso não faz parte do Beacon.", "Eso no es parte del Beacon."),
    ("This fire burns for 1 more minute. Light another bowl.",
     "Este fogo arde por mais 1 minuto. Acenda outra tigela.",
     "Este fuego arderá 1 minuto más. Enciende otro cuenco."),
    ("This fire burns for <1> more minutes. Light another bowl.",
     "Este fogo arde por mais <1> minutos. Acenda outra tigela.",
     "Este fuego arderá <1> minutos más. Enciende otro cuenco."),
    ("Your guild already keeps 2 of this Beacon's fires. Let other climbers light the rest.",
     "Sua guilda já mantém 2 dos fogos deste Beacon. Deixe outros escaladores acenderem o resto.",
     "Tu gremio ya mantiene 2 de los fuegos de este Beacon. Deja que otros escaladores enciendan el resto."),
    ("The bowl is cold. A Beacon Ember would light it: field bosses, elites and hidden beasts drop them.",
     "A tigela está fria. Um Beacon Ember a acenderia: chefes de campo, elites e feras ocultas os deixam cair.",
     "El cuenco está frío. Un Beacon Ember lo encendería: los sueltan los jefes de campo, las élites y las bestias ocultas."),
    ("This floor is still sealed.", "Este andar ainda está selado.", "Este piso sigue sellado."),
    ("Use the Ember on a fire bowl of a town's Beacon.",
     "Use o Ember numa tigela de fogo do Beacon de uma cidade.",
     "Usa el Ember en un cuenco de fuego del Beacon de un pueblo."),
    ("A Beacon Ember smoulders in the remains! Light a fire bowl in town with it.",
     "Um Beacon Ember arde em brasa nos restos! Acenda com ele uma tigela de fogo na cidade.",
     "¡Un Beacon Ember arde entre los restos! Enciende con él un cuenco de fuego del pueblo."),
    ("<1> Beacon Embers smoulder in the remains! Light a fire bowl in town with it.",
     "<1> Beacon Embers ardem em brasa nos restos! Acenda com eles uma tigela de fogo na cidade.",
     "¡<1> Beacon Embers arden entre los restos! Enciende con ellos un cuenco de fuego del pueblo."),
]

# ---------------------------------------------------------------- !bestiary (and the bestiary's rewards)
ROWS += [
    ("Floor 1 bestiary: <1> of <2> entries complete (<3> of 3 thirds). The whole page: Journal (J), Bestiary tab.",
     "Bestiário do Andar 1: <1> de <2> registros completos (<3> de 3 terços). A página inteira: Diário (J), aba Bestiary.",
     "Bestiario del Piso 1: <1> de <2> entradas completas (<3> de 3 tercios). La página entera: Diario (J), pestaña Bestiary."),
    ("Bestiary: the <1> entry is complete (<2> of <3>).",
     "Bestiário: o registro de <1> está completo (<2> de <3>).",
     "Bestiario: la entrada de <1> está completa (<2> de <3>)."),
    ('Bestiary, <1> of 3: you earned the title "<2>".',
     'Bestiário, <1> de 3: você ganhou o título "<2>".',
     'Bestiario, <1> de 3: has ganado el título "<2>".'),
    ('Bestiary, <1> of 3: you earned the aura "<2>" (say !aura).',
     'Bestiário, <1> de 3: você ganhou a aura "<2>" (diga !aura).',
     'Bestiario, <1> de 3: has ganado el aura "<2>" (di !aura).'),
    ('Every Floor 1 trophy and keepsake on your shelf: you earned the title "<1>".',
     'Todos os troféus e lembranças do Andar 1 na sua estante: você ganhou o título "<1>".',
     'Todos los trofeos y recuerdos del Piso 1 en tu estante: has ganado el título "<1>".'),
]

# ---------------------------------------------------------------- !camp
ROWS += [
    ("  Stocked (reached): <1>", "  Abastecido (alcançado): <t1>", "  Abastecido (alcanzado): <t1>"),
    ("  Stocked (<1> points): <2>", "  Abastecido (<1> pontos): <t2>", "  Abastecido (<1> puntos): <t2>"),
    ("  Charted (reached): <1>", "  Mapeado (alcançado): <t1>", "  Cartografiado (alcanzado): <t1>"),
    ("  Charted (<1> points): <2>", "  Mapeado (<1> pontos): <t2>", "  Cartografiado (<1> puntos): <t2>"),
    ("  Forged (reached): <1>", "  Forjado (alcançado): <t1>", "  Forjado (alcanzado): <t1>"),
    ("  Forged (<1> points): <2>", "  Forjado (<1> pontos): <t2>", "  Forjado (<1> puntos): <t2>"),
    ("Opening day! The benefits above that were reached are on for everyone now.",
     "Dia da abertura! Os benefícios acima que foram alcançados agora valem para todos.",
     "¡Día de la apertura! Los beneficios de arriba que se alcanzaron ya valen para todos."),
    ("The camp's work was paid out on opening day.",
     "O trabalho do acampamento foi recompensado no dia da abertura.",
     "El trabajo del campamento se recompensó el día de la apertura."),
    ("Help Quartermaster Reyne in Hearthgate: supplies, shards, or a scouting report of the labyrinth. Pays out when the Axe-Lord falls.",
     "Ajude Quartermaster Reyne em Hearthgate: suprimentos, shards ou um relatório de reconhecimento do labirinto. A recompensa vem quando o Axe-Lord cair.",
     "Ayuda a Quartermaster Reyne en Hearthgate: suministros, shards o un informe de exploración del laberinto. La recompensa llega cuando caiga el Axe-Lord."),
    ("  You: <1> points (today <2> of 120), keepsake <3>",
     "  Você: <1> pontos (hoje <2> de 120), lembrança <3>",
     "  Tú: <1> puntos (hoy <2> de 120), recuerdo <3>"),
    ("  You: <1> points (today <2> of 120)",
     "  Você: <1> pontos (hoje <2> de 120)",
     "  Tú: <1> puntos (hoy <2> de 120)"),
    ("Stair Camp: labyrinth sector <1> scouted. Report it to Quartermaster Reyne.",
     "Stair Camp: setor <1> do labirinto explorado. Relate a Quartermaster Reyne.",
     "Stair Camp: sector <1> del laberinto explorado. Informa a Quartermaster Reyne."),
]
ITEMS += [
    ("every climber may collect one Stair Ration from the quartermaster",
     "cada escalador pode pegar uma Stair Ration com o intendente",
     "cada escalador puede recoger una Stair Ration del intendente"),
    ("+10% experience on Floor 1", "+10% de experiência no Andar 1", "+10% de experiencia en el Piso 1"),
    ("the camp forge lights two Beacon bowls in Hearthgate for 24 hours",
     "a forja do acampamento acende duas tigelas do Beacon em Hearthgate por 24 horas",
     "la forja del campamento enciende dos cuencos del Beacon en Hearthgate durante 24 horas"),
]

# ---------------------------------------------------------------- !chronicle (the lines a finished chapter sends)
ROWS += [
    ('Spire Chronicle: chapter <1>, "<2>", is done! Next: "<3>" (Journal, Chronicle tab).',
     'Spire Chronicle: capítulo <1>, "<2>", concluído! Próximo: "<3>" (Diário, aba Chronicle).',
     'Spire Chronicle: ¡capítulo <1>, "<2>", completado! Siguiente: "<3>" (Diario, pestaña Chronicle).'),
    ('Spire Chronicle: chapter <1>, "<2>", is done!',
     'Spire Chronicle: capítulo <1>, "<2>", concluído!',
     'Spire Chronicle: ¡capítulo <1>, "<2>", completado!'),
    ('You finished the Spire Chronicle of Season <1>! Your seal: "<2>". Your name is carved on the Monument, and a Chronicle Cup waits for your house.',
     'Você concluiu a Spire Chronicle da Temporada <1>! Seu selo: "<2>". Seu nome está gravado no Monumento, e uma Chronicle Cup espera pela sua casa.',
     '¡Has completado la Spire Chronicle de la Temporada <1>! Tu sello: "<2>". Tu nombre está grabado en el Monumento, y una Chronicle Cup espera para tu casa.'),
    ('You finished the Spire Chronicle of Season <1>! Your seal: "<2>". Your name is carved on the Monument.',
     'Você concluiu a Spire Chronicle da Temporada <1>! Seu selo: "<2>". Seu nome está gravado no Monumento.',
     '¡Has completado la Spire Chronicle de la Temporada <1>! Tu sello: "<2>". Tu nombre está grabado en el Monumento.'),
]

# ---------------------------------------------------------------- !company (the Company Board and its windows)
ROWS += [
    ("Gamemasters are never listed on the Company Board.",
     "Gamemasters nunca entram no Company Board.",
     "Los gamemasters nunca aparecen en el Company Board."),
    ("Nobody is listed right now. List yourself and the board does the rest: anyone who joins comes straight into your company.",
     "Ninguém está na lista agora. Coloque-se na lista e o quadro faz o resto: quem entrar vem direto para a sua companhia.",
     "Ahora mismo no hay nadie en la lista. Apúntate y el tablón hace el resto: quien se una entra directamente en tu compañía."),
    ("Nobody is listed right now. List yourself and the board does the rest: anyone who joins comes straight into your company.\n\nYou are listed for the Stonehorn Ram (Stair Key) (<1>).",
     "Ninguém está na lista agora. Coloque-se na lista e o quadro faz o resto: quem entrar vem direto para a sua companhia.\n\nVocê está na lista para o Stonehorn Ram (Stair Key) (<t1>).",
     "Ahora mismo no hay nadie en la lista. Apúntate y el tablón hace el resto: quien se una entra directamente en tu compañía.\n\nEstás en la lista para el Stonehorn Ram (Stair Key) (<t1>)."),
    ("Nobody is listed right now. List yourself and the board does the rest: anyone who joins comes straight into your company.\n\nYou are listed for <1> (<2>).",
     "Ninguém está na lista agora. Coloque-se na lista e o quadro faz o resto: quem entrar vem direto para a sua companhia.\n\nVocê está na lista para <t1> (<t2>).",
     "Ahora mismo no hay nadie en la lista. Apúntate y el tablón hace el resto: quien se una entra directamente en tu compañía.\n\nEstás en la lista para <t1> (<t2>)."),
    ("Pick a company and press Join: you go straight into its party. Levels are shown; the leader can remove anyone.",
     "Escolha uma companhia e aperte Entrar: você entra direto no grupo dela. Os níveis aparecem; o líder pode remover qualquer um.",
     "Elige una compañía y pulsa Unirse: entras directamente en su grupo. Se muestran los niveles; el líder puede expulsar a cualquiera."),
    ("Pick a company and press Join: you go straight into its party. Levels are shown; the leader can remove anyone.\n\nYou are listed for the Stonehorn Ram (Stair Key) (<1>).",
     "Escolha uma companhia e aperte Entrar: você entra direto no grupo dela. Os níveis aparecem; o líder pode remover qualquer um.\n\nVocê está na lista para o Stonehorn Ram (Stair Key) (<t1>).",
     "Elige una compañía y pulsa Unirse: entras directamente en su grupo. Se muestran los niveles; el líder puede expulsar a cualquiera.\n\nEstás en la lista para el Stonehorn Ram (Stair Key) (<t1>)."),
    ("Pick a company and press Join: you go straight into its party. Levels are shown; the leader can remove anyone.\n\nYou are listed for <1> (<2>).",
     "Escolha uma companhia e aperte Entrar: você entra direto no grupo dela. Os níveis aparecem; o líder pode remover qualquer um.\n\nVocê está na lista para <t1> (<t2>).",
     "Elige una compañía y pulsa Unirse: entras directamente en su grupo. Se muestran los niveles; el líder puede expulsar a cualquiera.\n\nEstás en la lista para <t1> (<t2>)."),
    ("List me for...", "Colocar-me na lista para...", "Apuntarme en la lista para..."),
    ("What are you looking for? Levels are where each starts.",
     "O que você procura? Os níveis mostram onde cada um começa.",
     "¿Qué buscas? Los niveles indican dónde empieza cada uno."),
    ("A word for the board", "Uma palavra para o quadro", "Unas palabras para el tablón"),
    ("Pick the note others will read beside your name.",
     "Escolha a nota que os outros vão ler ao lado do seu nome.",
     "Elige la nota que los demás leerán junto a tu nombre."),
    ("<1> (level <2>) joined your company from the Company Board.",
     "<1> (nível <2>) entrou na sua companhia pelo Company Board.",
     "<1> (nivel <2>) se unió a tu compañía desde el Company Board."),
    ("One moment.", "Um momento.", "Un momento."),
    ("That company has left the board.", "Essa companhia já saiu do quadro.", "Esa compañía ya no está en el tablón."),
    ("That is your own listing.", "Esse é o seu próprio anúncio.", "Ese es tu propio anuncio."),
    ("Leave your current party first.", "Saia do seu grupo atual primeiro.", "Sal primero de tu grupo actual."),
    ("You were in this company already. Ask its leader to invite you.",
     "Você já esteve nesta companhia. Peça ao líder dela que convide você.",
     "Ya estuviste en esta compañía. Pide a su líder que te invite."),
    ("That company is full.", "Essa companhia está cheia.", "Esa compañía está llena."),
    ("The invitation did not go through. Try again in a moment.",
     "O convite não deu certo. Tente de novo daqui a pouco.",
     "La invitación no se pudo enviar. Inténtalo de nuevo en un momento."),
    ("You joined <1>'s company for <2>.", "Você entrou na companhia de <1> para <t2>.", "Te uniste a la compañía de <1> para <t2>."),
    ("You are not on the board.", "Você não está no quadro.", "No estás en el tablón."),
    ("Wait 1 second before changing your listing again.",
     "Espere 1 segundo antes de mudar o seu anúncio de novo.",
     "Espera 1 segundo antes de volver a cambiar tu anuncio."),
    ("Wait <1> seconds before changing your listing again.",
     "Espere <1> segundos antes de mudar o seu anúncio de novo.",
     "Espera <1> segundos antes de volver a cambiar tu anuncio."),
    ("You have changed your listing often enough for now. The board will still be here in a few minutes.",
     "Você já mudou o seu anúncio vezes demais por enquanto. O quadro ainda estará aqui daqui a alguns minutos.",
     "Ya has cambiado tu anuncio bastantes veces por ahora. El tablón seguirá aquí dentro de unos minutos."),
    ("You are off the Company Board.", "Você saiu do Company Board.", "Has salido del Company Board."),
    ("Choose what you are looking for from the board.",
     "Escolha no quadro o que você procura.",
     "Elige en el tablón lo que buscas."),
    ("You are already in someone's company. Only its leader can list it.",
     "Você já está na companhia de alguém. Só o líder pode anunciá-la.",
     "Ya estás en la compañía de alguien. Solo su líder puede anunciarla."),
    ("You are on the Company Board for the Stonehorn Ram (Stair Key) (<1>). Anyone can join you from the board; your entry ends when you log out, unlist, or your company is full.",
     "Você está no Company Board para o Stonehorn Ram (Stair Key) (<t1>). Qualquer um pode se juntar a você pelo quadro; seu anúncio acaba quando você sair do jogo, retirá-lo ou a sua companhia ficar cheia.",
     "Estás en el Company Board para el Stonehorn Ram (Stair Key) (<t1>). Cualquiera puede unirse a ti desde el tablón; tu anuncio termina cuando te desconectes, lo retires o tu compañía esté llena."),
    ("You are on the Company Board for <1> (<2>). Anyone can join you from the board; your entry ends when you log out, unlist, or your company is full.",
     "Você está no Company Board para <t1> (<t2>). Qualquer um pode se juntar a você pelo quadro; seu anúncio acaba quando você sair do jogo, retirá-lo ou a sua companhia ficar cheia.",
     "Estás en el Company Board para <t1> (<t2>). Cualquiera puede unirse a ti desde el tablón; tu anuncio termina cuando te desconectes, lo retires o tu compañía esté llena."),
    ("Your company is whole. It has left the Company Board.",
     "Sua companhia está completa. Ela saiu do Company Board.",
     "Tu compañía está completa. Ha salido del Company Board."),
    ("Two hours on the Company Board: your entry has ended. List again if you still need climbers.",
     "Duas horas no Company Board: seu anúncio acabou. Anuncie de novo se ainda precisar de escaladores.",
     "Dos horas en el Company Board: tu anuncio ha terminado. Vuelve a anunciarte si aún necesitas escaladores."),
    ("One stands ready for <1>. The company is whole. (!company)",
     "Um está pronto para <t1>. A companhia está completa. (!company)",
     "Uno está listo para <t1>. La compañía está completa. (!company)"),
    ("<1> stand ready for <2>. The company is whole. (!company)",
     "<t1> estão prontos para <t2>. A companhia está completa. (!company)",
     "<t1> están listos para <t2>. La compañía está completa. (!company)"),
    ("One stands ready for <1>; <2> would not be turned away. (!company)",
     "Um está pronto para <t1>; <t2> não seria recusado. (!company)",
     "Uno está listo para <t1>; <t2> no sería rechazado. (!company)"),
    ("<1> stand ready for <2>; <3> would not be turned away. (!company)",
     "<t1> estão prontos para <t2>; <t3> não seria recusado. (!company)",
     "<t1> están listos para <t2>; <t3> no sería rechazado. (!company)"),
]
ITEMS += [
    # what a company is for (after "for": "para o Gate Hound")
    ("the Gate Hound", "o Gate Hound", "el Gate Hound"),
    ("the Stonehorn Ram (Stair Key)", "o Stonehorn Ram (Stair Key)", "el Stonehorn Ram (Stair Key)"),
    ("the Axe-Lord of the Stair", "o Axe-Lord of the Stair", "el Axe-Lord of the Stair"),
    ("the Lost Patrol", "a Lost Patrol", "la Lost Patrol"),
    ("the Old Watchtower", "a Old Watchtower", "la Old Watchtower"),
    ("a party cave", "uma caverna de grupo", "una cueva de grupo"),
    ("hunting together", "caçar juntos", "cazar juntos"),
    ("the climb", "a escalada", "la escalada"),
    # the notes a leader picks from
    ("any path welcome", "qualquer caminho é bem-vindo", "cualquier camino es bienvenido"),
    ("need a healer", "precisamos de alguém que cure", "necesitamos a alguien que cure"),
    ("need a front line", "precisamos de uma linha de frente", "necesitamos una primera línea"),
    ("need more damage", "precisamos de mais dano", "necesitamos más daño"),
    ("I can heal", "eu posso curar", "puedo curar"),
    ("I can hold the front", "eu posso segurar a frente", "puedo aguantar delante"),
    ("first time, go easy", "primeira vez, peguem leve", "primera vez, con calma"),
    ("we know the fight", "já conhecemos a luta", "ya conocemos el combate"),
    # how many stand ready
    ("Two", "Dois", "Dos"), ("Three", "Três", "Tres"), ("Four", "Quatro", "Cuatro"), ("Five", "Cinco", "Cinco"),
    ("Six", "Seis", "Seis"), ("Seven", "Sete", "Siete"), ("Eight", "Oito", "Ocho"),
    ("a first", "um primeiro", "un primero"), ("a second", "um segundo", "un segundo"), ("a third", "um terceiro", "un tercero"),
    ("a fourth", "um quarto", "un cuarto"), ("a fifth", "um quinto", "un quinto"), ("a sixth", "um sexto", "un sexto"),
    ("a seventh", "um sétimo", "un séptimo"), ("an eighth", "um oitavo", "un octavo"), ("a ninth", "um nono", "un noveno"),
    ("another", "mais um", "uno más"),
]

# ---------------------------------------------------------------- !cooking (the window, the fire and the feast)
_COOK_LEVEL = [
    ("Cooking <1> (the highest).", "Culinária <1> (o máximo).", "Cocina <1> (el máximo)."),
    ("Cooking <1> (<2> of <3> experience to Cooking <4>).",
     "Culinária <1> (<2> de <3> de experiência para Culinária <4>).",
     "Cocina <1> (<2> de <3> de experiencia para Cocina <4>)."),
]
_COOK_FED = [
    ("Well fed: <5>, <6> minutes of play left.\n",
     "Bem alimentado: <5>, faltam <6> minutos de jogo.\n",
     "Bien alimentado: <5>, quedan <6> minutos de juego.\n"),
    ("Well fed: <5>, 1 minute of play left.\n",
     "Bem alimentado: <5>, falta 1 minuto de jogo.\n",
     "Bien alimentado: <5>, queda 1 minuto de juego.\n"),
    ("", "", ""),
]
_COOK_FIRE = [
    ("\nStand at a cooking station (a camp fire, the Hearth, an oven or a fireplace) to cook.",
     "\nFique junto a um lugar de cozinhar (uma fogueira, o Hearth, um forno ou uma lareira) para cozinhar.",
     "\nPonte junto a un lugar para cocinar (una hoguera, el Hearth, un horno o una chimenea) para cocinar."),
    ("", "", ""),
]
_COOK_WINDOW = ("%s\n%sCookbook: <7> of <8> Floor 1 dishes found.%s\n\nPick a dish and press Cook, or try new ingredients together to find a recipe.",
                "%s\n%sLivro de Receitas: <7> de <8> pratos do Andar 1 encontrados.%s\n\nEscolha um prato e aperte Cozinhar, ou experimente ingredientes novos juntos para encontrar uma receita.",
                "%s\n%sRecetario: <7> de <8> platos del Piso 1 encontrados.%s\n\nElige un plato y pulsa Cocinar, o prueba ingredientes nuevos juntos para encontrar una receta.")
ROWS += [   # the main window goes out as one text: its whole lines, with and without the meal and the "no fire here" line
    tuple(_COOK_WINDOW[i] % (level[i], fed[i], fire[i]) for i in range(3))
    for level in _COOK_LEVEL for fed in _COOK_FED for fire in _COOK_FIRE
]
ROWS += [
    ("Cooking", "Culinária", "Cocina"),
    ("Try a new combination", "Experimentar uma nova combinação", "Probar una nueva combinación"),
    ("Together: nothing yet.\n\nAdd one to three ingredients from your backpack, then press Cook these. If they make a dish it goes in your Cookbook for good; if not, nothing is used up.",
     "Juntos: nada ainda.\n\nAdicione de um a três ingredientes da sua mochila e aperte Cozinhar estes. Se derem um prato, ele entra no seu Livro de Receitas para sempre; se não, nada é gasto.",
     "Juntos: nada todavía.\n\nAñade de uno a tres ingredientes de tu mochila y pulsa Cocinar estos. Si sale un plato, entra en tu Recetario para siempre; si no, no se gasta nada."),
    ("Together: <1>.\n\nAdd one to three ingredients from your backpack, then press Cook these. If they make a dish it goes in your Cookbook for good; if not, nothing is used up.",
     "Juntos: <1>.\n\nAdicione de um a três ingredientes da sua mochila e aperte Cozinhar estes. Se derem um prato, ele entra no seu Livro de Receitas para sempre; se não, nada é gasto.",
     "Juntos: <1>.\n\nAñade de uno a tres ingredientes de tu mochila y pulsa Cocinar estos. Si sale un plato, entra en tu Recetario para siempre; si no, no se gasta nada."),
    ("You have not found this recipe yet. Try ingredients together to find it.",
     "Você ainda não encontrou esta receita. Experimente ingredientes juntos para encontrá-la.",
     "Aún no has encontrado esta receta. Prueba ingredientes juntos para encontrarla."),
    ("You advanced to Cooking <1>.", "Você avançou para Culinária <1>.", "Has avanzado a Cocina <1>."),
    ("Your backpack is full: the dish went to your Store Inbox.",
     "Sua mochila está cheia: o prato foi para a sua caixa de entrada da loja.",
     "Tu mochila está llena: el plato ha ido a tu buzón de la tienda."),
    ("Stand at a cooking station: a camp fire, the Hearth, an oven or a fireplace.",
     "Fique junto a um lugar de cozinhar: uma fogueira, o Hearth, um forno ou uma lareira.",
     "Ponte junto a un lugar para cocinar: una hoguera, el Hearth, un horno o una chimenea."),
    ("A discovery: <1> goes in your Cookbook. <2> needs Cooking <3>. You are Cooking <4>.",
     "Uma descoberta: <1> entra no seu Livro de Receitas. <2> exige Culinária <3>. Você tem Culinária <4>.",
     "Un descubrimiento: <1> entra en tu Recetario. <2> requiere Cocina <3>. Tú tienes Cocina <4>."),
    ("<1> needs Cooking <2>. You are Cooking <3>.",
     "<1> exige Culinária <2>. Você tem Culinária <3>.",
     "<1> requiere Cocina <2>. Tú tienes Cocina <3>."),
    ("The <1> burns! The ingredients are lost.",
     "O prato <1> queimou! Os ingredientes se perderam.",
     "¡El plato <1> se quemó! Los ingredientes se perdieron."),
    ("You cook <1>, Masterwork.", "Você cozinha <1>, uma obra-prima.", "Cocinas <1>, una obra maestra."),
    ("You cook <1>, Fine.", "Você cozinha <1>, de boa qualidade.", "Cocinas <1>, de buena calidad."),
    ("You cook <1>.", "Você cozinha <1>.", "Cocinas <1>."),
    ("(You have outgrown this dish: no experience.)",
     "(Este prato já é fácil demais para você: sem experiência.)",
     "(Este plato ya es demasiado fácil para ti: sin experiencia.)"),
    ("A feast needs a dish of two or more ingredients in your backpack.",
     "Um banquete precisa de um prato de dois ou mais ingredientes na sua mochila.",
     "Un banquete necesita un plato de dos o más ingredientes en tu mochila."),
    ("Set out a feast", "Servir um banquete", "Servir un banquete"),
    ("A feast feeds you and your party: <1> servings for <2> minutes, and each meal from it lasts <3> minutes of play. Nobody outside your party can eat it or pick it up.",
     "Um banquete alimenta você e o seu grupo: <1> porções por <2> minutos, e cada refeição dele dura <3> minutos de jogo. Ninguém fora do seu grupo pode comê-lo ou pegá-lo.",
     "Un banquete os alimenta a ti y a tu grupo: <1> raciones durante <2> minutos, y cada comida dura <3> minutos de juego. Nadie de fuera de tu grupo puede comerlo ni recogerlo."),
    ("Three ingredients at most.", "No máximo três ingredientes.", "Tres ingredientes como máximo."),
    ("Add an ingredient first.", "Adicione um ingrediente primeiro.", "Añade primero un ingrediente."),
    ("Nothing comes of that combination. Nothing was used up.",
     "Essa combinação não dá em nada. Nada foi gasto.",
     "De esa combinación no sale nada. No se gastó nada."),
    ("A discovery! You have found a recipe for <1>, but it needs Cooking <2>. It is in your Cookbook.",
     "Uma descoberta! Você encontrou uma receita de <1>, mas ela exige Culinária <2>. Está no seu Livro de Receitas.",
     "¡Un descubrimiento! Has encontrado una receta de <1>, pero requiere Cocina <2>. Está en tu Recetario."),
    ("You know this! You have found a recipe for <1>, but it needs Cooking <2>. It is in your Cookbook.",
     "Esta você já conhece! Você encontrou uma receita de <1>, mas ela exige Culinária <2>. Está no seu Livro de Receitas.",
     "¡Esta ya la conoces! Has encontrado una receta de <1>, pero requiere Cocina <2>. Está en tu Recetario."),
    ("A discovery: <1> goes in your Cookbook.",
     "Uma descoberta: <1> entra no seu Livro de Receitas.",
     "Un descubrimiento: <1> entra en tu Recetario."),
    ("Only a dish of two or more ingredients makes a feast.",
     "Só um prato de dois ou mais ingredientes dá um banquete.",
     "Solo un plato de dos o más ingredientes sirve para un banquete."),
    ("Set a feast out at a cooking station.",
     "Sirva o banquete junto a um lugar de cozinhar.",
     "Sirve el banquete junto a un lugar para cocinar."),
    ("There is no room for a feast here.", "Não há espaço para um banquete aqui.", "Aquí no hay sitio para un banquete."),
    ("You set the <1> out as a feast: you and your party can each eat from it (<2> servings) for <3> minutes, and it lasts <4> minutes of play.",
     "Você serve <1> como banquete: você e o seu grupo podem comer dele (<2> porções) por <3> minutos, e o efeito dura <4> minutos de jogo.",
     "Sirves <1> como banquete: tú y tu grupo pueden comer de él (<2> raciones) durante <3> minutos, y el efecto dura <4> minutos de juego."),
    ("Step up to the fire to cook.", "Chegue perto do fogo para cozinhar.", "Acércate al fuego para cocinar."),
    ("You are on a tour: look, but don't touch.",
     "Você está numa visita: olhe, mas não toque.",
     "Estás de visita: mira, pero no toques."),
    ("A feast stays by the fire until it is eaten.",
     "Um banquete fica junto ao fogo até ser comido.",
     "Un banquete se queda junto al fuego hasta que se come."),
    ("Use the fire to open the cooking window: your food stays in your backpack.",
     "Use o fogo para abrir a janela de culinária: sua comida fica na mochila.",
     "Usa el fuego para abrir la ventana de cocina: tu comida se queda en la mochila."),
    ("You are no longer well fed.", "Você não está mais bem alimentado.", "Ya no estás bien alimentado."),
]
ROWS += [   # what is missing for a dish: one row per dish, so that no other "... needs ..." line can be caught
    ("%s needs <1>." % dish, "Falta um ingrediente para %s: <1>." % dish, "Falta un ingrediente para %s: <1>." % dish)
    for dish in ("Grilled Minnow", "Seared Meat", "Smoked Perch", "Boar Roast", "Roast Truffle", "Baked Turtle Egg", "Carp Steak",
                 "Honey-Glazed Ham", "Hunter's Roast", "Herb-Crusted Perch", "Truffle Omelette", "Bramble Tart", "Whiskers Pie")
]

# ---------------------------------------------------------------- !dice and !fortune
ROWS += [
    ("You need to be inside a licensed Fortune Hall.",
     "Você precisa estar dentro de um Salão da Fortuna licenciado.",
     "Tienes que estar dentro de un Salón de la Fortuna con licencia."),
    ("The Fortune Hall never takes Spire Shop items, sealed tokens included. Bets are gold only.",
     "O Salão da Fortuna nunca aceita itens da Spire Shop, nem tokens lacrados. As apostas são só em ouro.",
     "El Salón de la Fortuna nunca acepta objetos de la Spire Shop, ni siquiera tokens sellados. Las apuestas son solo en oro."),
    ("The Fortune Hall takes gold only: say !dice <amount> high or low.",
     "O Salão da Fortuna só aceita ouro: diga !dice <valor> high ou low.",
     "El Salón de la Fortuna solo acepta oro: di !dice <cantidad> high o low."),
    ("Say: !dice <amount> high   (4-6 wins)   or   !dice <amount> low   (1-3 wins)",
     "Diga: !dice <valor> high   (4-6 ganha)   ou   !dice <valor> low   (1-3 ganha)",
     "Di: !dice <cantidad> high   (gana 4-6)   o   !dice <cantidad> low   (gana 1-3)"),
    ("Bets are <1> to <2> gold.", "As apostas vão de <1> a <2> de ouro.", "Las apuestas van de <1> a <2> de oro."),
    ("The hall's owner must be online to cover bets.",
     "O dono do salão precisa estar online para cobrir as apostas.",
     "El dueño del salón debe estar conectado para cubrir las apuestas."),
    ("You can't bet against yourself.", "Você não pode apostar contra si mesmo.", "No puedes apostar contra ti mismo."),
    ("The house can't cover that bet right now.",
     "A casa não pode cobrir essa aposta agora.",
     "La casa no puede cubrir esa apuesta ahora mismo."),
    ("You don't have that much gold in the bank. (Bets are gold only.)",
     "Você não tem tanto ouro no banco. (As apostas são só em ouro.)",
     "No tienes tanto oro en el banco. (Las apuestas son solo en oro.)"),
    ("This hall has taken all the bets it may this hour (<1> gold left).",
     "Este salão já aceitou todas as apostas que pode nesta hora (restam <1> de ouro).",
     "Este salón ya aceptó todas las apuestas que puede en esta hora (quedan <1> de oro)."),
    ("Stand in your own house to buy a Fortune Hall license.",
     "Fique dentro da sua própria casa para comprar uma licença de Salão da Fortuna.",
     "Ponte dentro de tu propia casa para comprar una licencia de Salón de la Fortuna."),
    ("A Fortune Hall license costs <1> gold here.",
     "Uma licença de Salão da Fortuna custa <1> de ouro aqui.",
     "Una licencia de Salón de la Fortuna cuesta <1> de oro aquí."),
]

# ---------------------------------------------------------------- !dusk (and a writ's end)
ROWS += [
    ("Dusk writs open at level 30 (Quartermaster Reyne at the Stair Camp).",
     "As ordens do crepúsculo abrem no nível 30 (Quartermaster Reyne, no Stair Camp).",
     "Las órdenes del crepúsculo se abren en el nivel 30 (Quartermaster Reyne, en el Stair Camp)."),
    ("No writ. Quartermaster Reyne at the Stair Camp sells one: say 'dusk' to Reyne.",
     "Sem ordem. Quartermaster Reyne, no Stair Camp, vende uma: diga 'dusk' a Reyne.",
     "Sin orden. Quartermaster Reyne, en el Stair Camp, vende una: di 'dusk' a Reyne."),
    ("Dusk Marks: <1> this week, <2> in all.",
     "Marcas do crepúsculo: <1> nesta semana, <2> no total.",
     "Marcas del crepúsculo: <1> esta semana, <2> en total."),
    ("Ambush! Dusk-touched bandits come out right beside you.",
     "Emboscada! Bandidos tocados pelo crepúsculo aparecem bem ao seu lado.",
     "¡Emboscada! Bandidos tocados por el crepúsculo salen justo a tu lado."),
    ("Your Dusk writ for <1> has run out. The light comes back to the wilds.",
     "Sua ordem do crepúsculo para <1> acabou. A luz volta às terras selvagens.",
     "Tu orden del crepúsculo para <1> se ha agotado. La luz vuelve a las tierras salvajes."),
    ("<1> has fallen. The writ is done; the light comes back in a minute.",
     "<1> caiu. A ordem está cumprida; a luz volta em um minuto.",
     "<1> ha caído. La orden está cumplida; la luz vuelve en un minuto."),
]

# ---------------------------------------------------------------- !finds
ROWS += [
    ('Your name is now hidden in find announcements ("Someone found ..."). Say !finds anonymous again to show it.',
     'Seu nome agora fica oculto nos anúncios de achados ("Alguém encontrou ..."). Diga !finds anonymous de novo para mostrá-lo.',
     'Tu nombre ahora queda oculto en los anuncios de hallazgos ("Alguien encontró ..."). Di !finds anonymous otra vez para mostrarlo.'),
    ("Your name shows in find announcements again.",
     "Seu nome volta a aparecer nos anúncios de achados.",
     "Tu nombre vuelve a aparecer en los anuncios de hallazgos."),
    ("Floor <1> Discoveries (the Plains): <2> of <3> found.",
     "Descobertas do Andar <1> (as Planícies): <2> de <3> encontradas.",
     "Descubrimientos del Piso <1> (las Llanuras): <2> de <3> encontrados."),
    ("Floor <1> Discoveries (Floor <2>): <3> of <4> found.",
     "Descobertas do Andar <1> (Andar <2>): <3> de <4> encontradas.",
     "Descubrimientos del Piso <1> (Piso <2>): <3> de <4> encontrados."),
    ("Next milestone at <1>%: the title <2>.", "Próximo marco em <1>%: o título <2>.", "Próximo hito al <1>%: el título <2>."),
    ("Next milestone at <1>%: a keepsake for your house.",
     "Próximo marco em <1>%: uma lembrança para a sua casa.",
     "Próximo hito al <1>%: un recuerdo para tu casa."),
    ("Every discovery on this floor is yours.",
     "Todas as descobertas deste andar são suas.",
     "Todos los descubrimientos de este piso son tuyos."),
    ("Secrets: <1> of <2>", "Segredos: <1> de <2>", "Secretos: <1> de <2>"),
    ("Hidden beasts: <1> of <2>", "Feras ocultas: <1> de <2>", "Bestias ocultas: <1> de <2>"),
    ("Elites: <1> of <2>", "Elites: <1> de <2>", "Élites: <1> de <2>"),
    ("Ground chests: <1> of <2>", "Baús dos terrenos: <1> de <2>", "Cofres de los terrenos: <1> de <2>"),
    ("Fish: <1> of <2>", "Peixes: <1> de <2>", "Peces: <1> de <2>"),
    ("Builders' stones: <1> of <2>", "Pedras dos construtores: <1> de <2>", "Piedras de los constructores: <1> de <2>"),
    ("Rare roamers: <1> of <2>", "Andarilhos raros: <1> de <2>", "Errantes raros: <1> de <2>"),
    ("Treasure keepsakes: <1> of <2>", "Lembranças de tesouro: <1> de <2>", "Recuerdos de tesoro: <1> de <2>"),
    ("Records: <1> of <2>", "Registros: <1> de <2>", "Registros: <1> de <2>"),
    ("Ground lore: <1> of <2>", "Histórias dos terrenos: <1> de <2>", "Historias de los terrenos: <1> de <2>"),
    # (the Journal's line, before the shorter one)
    ("Cookbook: <1> of <2> Floor 1 dishes. Use any camp fire, the Hearth or an oven to cook.",
     "Livro de Receitas: <1> de <2> pratos do Andar 1. Use qualquer fogueira, o Hearth ou um forno para cozinhar.",
     "Recetario: <1> de <2> platos del Piso 1. Usa cualquier hoguera, el Hearth o un horno para cocinar."),
    ("Cookbook: <1> of <2>", "Livro de Receitas: <1> de <2>", "Recetario: <1> de <2>"),
    ("Deeds: <1> of <2>", "Feitos: <1> de <2>", "Hazañas: <1> de <2>"),
    ("  [ ] ??? (rumoured: <1>)", "  [ ] ??? (há rumores: <1>)", "  [ ] ??? (se rumorea: <1>)"),
    ('      a riddle from a bottle: "<1>"', '      um enigma de uma garrafa: "<t1>"', '      un acertijo de una botella: "<t1>"'),
    ("Ascended weapons: none yet.", "Armas ascendidas: nenhuma ainda.", "Armas ascendidas: ninguna todavía."),
    ("Ascended weapons: <1> in the ledger.", "Armas ascendidas: <1> no livro.", "Armas ascendidas: <1> en el libro."),
    ("  <1>: <2>, at the Floor <3> boss (<4>), Season <5> (<6>)",
     "  <1>: <2>, no chefe do Andar <3> (<4>), Temporada <5> (<6>)",
     "  <1>: <2>, en el jefe del Piso <3> (<4>), Temporada <5> (<6>)"),
    ("  <1>: <2>, at the Floor <3> boss, Season <4> (<5>)",
     "  <1>: <2>, no chefe do Andar <3>, Temporada <4> (<5>)",
     "  <1>: <2>, en el jefe del Piso <3>, Temporada <4> (<5>)"),
    ("  ...and <1> more, all on the website's Hall of Fame.",
     "  ...e mais <1>, todas no Hall of Fame do site.",
     "  ...y <1> más, todas en el Hall of Fame de la web."),
    ("(Say !finds anonymous to hide your name when you find something rare.)",
     "(Diga !finds anonymous para ocultar o seu nome quando encontrar algo raro.)",
     "(Di !finds anonymous para ocultar tu nombre cuando encuentres algo raro.)"),
    ("Take one of the four chests in the reward room.",   # the Oathroom's last step, said when its quest is done
     "Pegue um dos quatro baús da sala de recompensas.",
     "Toma uno de los cuatro cofres de la sala de recompensas."),
    # what a look at another player adds: its first line, then one to four of these and the deeds
    ("<1>'s record: <2>", "Registro de <1>: <t2>", "Registro de <1>: <t2>"),
    ("Brother Tam: took his pendant to the archive.",
     "Brother Tam: levou o pingente dele ao arquivo.",
     "Brother Tam: llevó su colgante al archivo."),
    ("Brother Tam: left him his pendant and laid a wreath.",
     "Brother Tam: deixou o pingente com ele e depositou uma coroa de flores.",
     "Brother Tam: le dejó su colgante y puso una corona de flores."),
    ("The Stampede Year: hung the First Climb's bell over the Fallen's Rest.",
     "The Stampede Year: pendurou o sino da First Climb sobre o Fallen's Rest.",
     "The Stampede Year: colgó la campana de la First Climb sobre el Fallen's Rest."),
    ("The Stampede Year: brought the First Climb's bell to the Moot.",
     "The Stampede Year: levou o sino da First Climb ao Moot.",
     "The Stampede Year: llevó la campana de la First Climb al Moot."),
    ("Oathroom: took the Captain's chest.", "Oathroom: ficou com o baú do Capitão.", "Oathroom: se quedó con el cofre del Capitán."),
    ("Oathroom: took the Scout's chest.", "Oathroom: ficou com o baú do Batedor.", "Oathroom: se quedó con el cofre del Explorador."),
    ("Oathroom: took the Keeper's chest.", "Oathroom: ficou com o baú do Guardião.", "Oathroom: se quedó con el cofre del Guardián."),
    ("Oathroom: took the Healer's chest.", "Oathroom: ficou com o baú do Curandeiro.", "Oathroom: se quedó con el cofre del Sanador."),
]
_LOOK = [("Title: <1>.", "Título: <1>.", "Título: <1>."), ("Trophies: <2>.", "Troféus: <2>.", "Trofeos: <2>."),
         ("Secrets found: <3>.", "Segredos encontrados: <3>.", "Secretos encontrados: <3>."),
         ("First finder (<4>).", "Primeiro a encontrar (<4>).", "Primero en encontrarlo (<4>).")]
ROWS += [   # which of the four whole sentences a player has: the longest runs first, so that a name never swallows the next one
    tuple(" ".join(s[i] for s in some) + more[i] for i in range(3))
    for n in (4, 3, 2, 1) for some in itertools.combinations(_LOOK, n) for more in ((" <9>", " <t9>", " <t9>"), ("", "", ""))
]

# ---------------------------------------------------------------- !gravestone and !memorial
ROWS += [
    ("Your Memorial place: plain", "Seu lugar no Memorial: simples", "Tu lugar en el Memorial: sencillo"),
    ("Your account can still put on:", "Sua conta ainda pode colocar:", "Tu cuenta aún puede poner:"),
    ("!gravestone stone <granite|marble|gilt> | epitaph <words> | candles | statue   (add: for <Character>)",
     "!gravestone stone <granite|marble|gilt> | epitaph <palavras> | candles | statue   (acrescente: for <Personagem>)",
     "!gravestone stone <granite|marble|gilt> | epitaph <palabras> | candles | statue   (añade: for <Personaje>)"),
    ('<1>\'s place on the Memorial now has the epitaph "<2>".',
     'O lugar de <1> no Memorial agora tem o epitáfio "<2>".',
     'El lugar de <1> en el Memorial ahora tiene el epitafio "<2>".'),
    ("<1>'s place on the Memorial now has a small statue in <2>'s last outfit.",
     "O lugar de <1> no Memorial agora tem uma pequena estátua com o último traje de <2>.",
     "El lugar de <1> en el Memorial ahora tiene una pequeña estatua con el último atuendo de <2>."),
    ("<1>'s place on the Memorial now has <2>.",
     "O lugar de <1> no Memorial agora tem <t2>.",
     "El lugar de <1> en el Memorial ahora tiene <t2>."),
    ("Say !gravestone stone granite, marble or gilt.",
     "Diga !gravestone stone granite, marble ou gilt.",
     "Di !gravestone stone granite, marble o gilt."),
    ("An epitaph is 2 to 80 letters long.", "Um epitáfio tem de 2 a 80 letras.", "Un epitafio tiene de 2 a 80 letras."),
    ("An epitaph uses letters, numbers and plain punctuation only.",
     "Um epitáfio usa só letras, números e pontuação simples.",
     "Un epitafio usa solo letras, números y puntuación sencilla."),
    ("No web addresses on a gravestone.", "Nada de endereços da web numa lápide.", "Nada de direcciones web en una lápida."),
    ("That epitaph has a rude word in it.", "Esse epitáfio contém um palavrão.", "Ese epitafio contiene una palabrota."),
    ("That epitaph uses a staff title (GM, Admin...).",
     "Esse epitáfio usa um título da equipe (GM, Admin...).",
     "Ese epitafio usa un título del equipo (GM, Admin...)."),
    ("That epitaph names something from another game.",
     "Esse epitáfio cita algo de outro jogo.",
     "Ese epitafio nombra algo de otro juego."),
    ("Say !gravestone stone <granite|marble|gilt>, epitaph <words>, candles or statue (add: for <Character>).",
     "Diga !gravestone stone <granite|marble|gilt>, epitaph <palavras>, candles ou statue (acrescente: for <Personagem>).",
     "Di !gravestone stone <granite|marble|gilt>, epitaph <palabras>, candles o statue (añade: for <Personaje>)."),
    ("Your account has none of that. It is in the Spire Shop: !shop buy <1>.",
     "Sua conta não tem nada disso. Está na Spire Shop: !shop buy <1>.",
     "Tu cuenta no tiene nada de eso. Está en la Spire Shop: !shop buy <1>."),
    ("Death Game climbers who fell this season.",
     "Escaladores do Jogo da Morte que caíram nesta temporada.",
     "Escaladores del Juego de la Muerte que cayeron esta temporada."),
]
# the stone, epitaph, candles and statue that follow a name or "Your Memorial place:"; an epitaph is a player's own words
_GRAVE = [("<8>, \"<7>\", <9>", "<t8>, \"<7>\", <t9>"), ("<8>, \"<7>\"", "<t8>, \"<7>\""), ("\"<7>\", <9>", "\"<7>\", <t9>"),
          ("\"<7>\"", "\"<7>\""), ("<8>", "<t8>")]
ROWS += [(head[0] % en, head[1] % tr, head[2] % tr) for head in (
    ("<1>. <2>, level <3> with no class yet - fell to unknown (<5>) - %s",
     "<1>. <2>, nível <3>, ainda sem classe - caiu por causa desconhecida (<5>) - %s",
     "<1>. <2>, nivel <3>, aún sin clase - cayó por causa desconocida (<5>) - %s"),
    ("<1>. <2>, level <3> with no class yet - fell to <5> (<6>) - %s",
     "<1>. <2>, nível <3>, ainda sem classe - caiu diante de <5> (<6>) - %s",
     "<1>. <2>, nivel <3>, aún sin clase - cayó ante <5> (<6>) - %s"),
    ("<1>. <2>, level <3> <4> - fell to unknown (<5>) - %s",
     "<1>. <2>, nível <3> <4> - caiu por causa desconhecida (<5>) - %s",
     "<1>. <2>, nivel <3> <4> - cayó por causa desconocida (<5>) - %s"),
    ("<1>. <2>, level <3> <4> - fell to <5> (<6>) - %s",
     "<1>. <2>, nível <3> <4> - caiu diante de <5> (<6>) - %s",
     "<1>. <2>, nivel <3> <4> - cayó ante <5> (<6>) - %s"),
    ("Your Memorial place: %s", "Seu lugar no Memorial: %s", "Tu lugar en el Memorial: %s"),
) for en, tr in _GRAVE]
ROWS += [
    ("<1>. <2>, level <3> with no class yet - fell to unknown (<5>)",
     "<1>. <2>, nível <3>, ainda sem classe - caiu por causa desconhecida (<5>)",
     "<1>. <2>, nivel <3>, aún sin clase - cayó por causa desconocida (<5>)"),
    ("<1>. <2>, level <3> with no class yet - fell to <5> (<6>)",
     "<1>. <2>, nível <3>, ainda sem classe - caiu diante de <5> (<6>)",
     "<1>. <2>, nivel <3>, aún sin clase - cayó ante <5> (<6>)"),
    ("<1>. <2>, level <3> <4> - fell to unknown (<5>)",
     "<1>. <2>, nível <3> <4> - caiu por causa desconhecida (<5>)",
     "<1>. <2>, nivel <3> <4> - cayó por causa desconocida (<5>)"),
    ("<1>. <2>, level <3> <4> - fell to <5> (<6>)",
     "<1>. <2>, nível <3> <4> - caiu diante de <5> (<6>)",
     "<1>. <2>, nivel <3> <4> - cayó ante <5> (<6>)"),
]
ITEMS += [
    ("weathered granite stone", "pedra de granito desgastado", "piedra de granito desgastado"),
    ("black marble stone", "pedra de mármore negro", "piedra de mármol negro"),
    ("white stone with gilt letters", "pedra branca com letras douradas", "piedra blanca con letras doradas"),
    ("a ring of candles burns", "um círculo de velas arde", "arde un círculo de velas"),
    ("a ring of candles burns, a small statue stands by it",   # whole: the older "a <1>" would take it for one thing's name
     "um círculo de velas arde, uma pequena estátua fica ao lado", "arde un círculo de velas, hay una pequeña estatua al lado"),
    ("a small statue stands by it", "uma pequena estátua fica ao lado", "hay una pequeña estatua al lado"),
    ("a ring of candles for this season", "um círculo de velas para esta temporada", "un círculo de velas para esta temporada"),
]

# ---------------------------------------------------------------- !top
ROWS += [
    ("Top climbers: Normal", "Melhores escaladores: Normal", "Mejores escaladores: Normal"),
    ("Top climbers: Hardcore", "Melhores escaladores: Hardcore", "Mejores escaladores: Hardcore"),
    ("Top climbers: Death Game", "Melhores escaladores: Jogo da Morte", "Mejores escaladores: Juego de la Muerte"),
    ('("!top normal", "!top hardcore", "!top deathgame")',
     '(diga "!top normal", "!top hardcore" ou "!top deathgame")',
     '(di "!top normal", "!top hardcore" o "!top deathgame")'),
    ("Nobody yet.", "Ninguém ainda.", "Nadie todavía."),
    ("<1>. <2>, level <3> with no class yet (Death Game) [fallen]", "<1>. <2>, nível <3>, ainda sem classe (Jogo da Morte) [caiu]", "<1>. <2>, nivel <3>, aún sin clase (Juego de la Muerte) [caído]"),
    ("<1>. <2>, level <3> <4> (Death Game) [fallen]", "<1>. <2>, nível <3> <4> (Jogo da Morte) [caiu]", "<1>. <2>, nivel <3> <4> (Juego de la Muerte) [caído]"),
    ("<1>. <2>, level <3> with no class yet (Death Game)", "<1>. <2>, nível <3>, ainda sem classe (Jogo da Morte)", "<1>. <2>, nivel <3>, aún sin clase (Juego de la Muerte)"),
    ("<1>. <2>, level <3> <4> (Death Game)", "<1>. <2>, nível <3> <4> (Jogo da Morte)", "<1>. <2>, nivel <3> <4> (Juego de la Muerte)"),
    ("<1>. <2>, level <3> with no class yet (Hardcore) [fallen]", "<1>. <2>, nível <3>, ainda sem classe (Hardcore) [caiu]", "<1>. <2>, nivel <3>, aún sin clase (Hardcore) [caído]"),
    ("<1>. <2>, level <3> <4> (Hardcore) [fallen]", "<1>. <2>, nível <3> <4> (Hardcore) [caiu]", "<1>. <2>, nivel <3> <4> (Hardcore) [caído]"),
    ("<1>. <2>, level <3> with no class yet (Hardcore)", "<1>. <2>, nível <3>, ainda sem classe (Hardcore)", "<1>. <2>, nivel <3>, aún sin clase (Hardcore)"),
    ("<1>. <2>, level <3> <4> (Hardcore)", "<1>. <2>, nível <3> <4> (Hardcore)", "<1>. <2>, nivel <3> <4> (Hardcore)"),
    ("<1>. <2>, level <3> with no class yet [fallen]", "<1>. <2>, nível <3>, ainda sem classe [caiu]", "<1>. <2>, nivel <3>, aún sin clase [caído]"),
    ("<1>. <2>, level <3> <4> [fallen]", "<1>. <2>, nível <3> <4> [caiu]", "<1>. <2>, nivel <3> <4> [caído]"),
    ("<1>. <2>, level <3> with no class yet", "<1>. <2>, nível <3>, ainda sem classe", "<1>. <2>, nivel <3>, aún sin clase"),
    ("<1>. <2>, level <3> <4>", "<1>. <2>, nível <3> <4>", "<1>. <2>, nivel <3> <4>"),
]

# ---------------------------------------------------------------- !guide (and the welcome at the first login)
ROWS += [
    ("Welcome to Hearthgate, climber.", "Bem-vindo a Hearthgate, escalador.", "Bienvenido a Hearthgate, escalador."),
    ("WHY WE CLIMB. At the top of the Spire waits the Summit Wish: one wish, for whoever reaches it. Everyone here came by choice, to win it. Ten floors, each sealed by a guardian; when anyone beats one, the way up opens for all.",
     "POR QUE ESCALAMOS. No topo da Spire espera o Summit Wish: um desejo, para quem chegar até ele. Todos aqui vieram por escolha própria, para conquistá-lo. Dez andares, cada um selado por um guardião; quando alguém vence um deles, o caminho para cima se abre para todos.",
     "POR QUÉ ESCALAMOS. En lo alto de la Spire espera el Summit Wish: un deseo, para quien llegue hasta él. Todos aquí vinieron por voluntad propia, para ganarlo. Diez pisos, cada uno sellado por un guardián; cuando alguien vence a uno, el camino hacia arriba se abre para todos."),
    ("YOUR FIRST STEPS", "SEUS PRIMEIROS PASSOS", "TUS PRIMEROS PASOS"),
    ("1. Hunt rats and wolves in the fields just outside town. Press J at any time for your Journal.",
     "1. Cace ratos e lobos nos campos logo ao lado da cidade. Aperte J a qualquer momento para abrir o seu Diário.",
     "1. Caza ratas y lobos en los campos justo fuera del pueblo. Pulsa J en cualquier momento para abrir tu Diario."),
    ("2. Visit Banker Tolliver (your gold) and Quartermaster Bryn (potions). Taskmaster Rhen hands out hunting tasks.",
     "2. Visite Banker Tolliver (o seu ouro) e Quartermaster Bryn (poções). Taskmaster Rhen distribui tarefas de caça.",
     "2. Visita a Banker Tolliver (tu oro) y a Quartermaster Bryn (pociones). Taskmaster Rhen reparte tareas de caza."),
    ("3. From level 4, Archivist Maren at the Monument tells the story of the First Climb, the company that tried before us. Miller Agna in Millcross and Captain Dorrow have paid jobs.",
     "3. A partir do nível 4, Archivist Maren, no Monumento, conta a história da First Climb, a companhia que tentou antes de nós. Miller Agna, em Millcross, e Captain Dorrow têm trabalhos pagos.",
     "3. Desde el nivel 4, Archivist Maren, en el Monumento, cuenta la historia de la First Climb, la compañía que lo intentó antes que nosotros. Miller Agna, en Millcross, y Captain Dorrow tienen trabajos pagados."),
    ("4. Spells come on their own: one with your path, a heal by level <1>. Type !spells.",
     "4. Os feitiços vêm sozinhos: um com o seu caminho, uma cura até o nível <1>. Digite !spells.",
     "4. Los hechizos llegan solos: uno con tu camino, una curación antes del nivel <1>. Escribe !spells."),
    ("5. From level <1>, bring <2> or more to face the Gate Hound at the Pass. Its fall opens the labyrinth.",
     "5. A partir do nível <1>, reúna <2> ou mais para enfrentar o Gate Hound no Pass. A queda dele abre o labirinto.",
     "5. Desde el nivel <1>, reúne a <2> o más para enfrentar al Gate Hound en el Pass. Su caída abre el laberinto."),
    ("6. Look off the beaten path. Vesper, the Info Broker, pays well for secrets.",
     "6. Procure fora dos caminhos conhecidos. Vesper, o Corretor de Informações, paga bem por segredos.",
     "6. Busca fuera de los caminos conocidos. Vesper, el Corredor de Información, paga bien por los secretos."),
    ("Type !guide to read this again.", "Digite !guide para ler isto de novo.", "Escribe !guide para volver a leer esto."),
    ("Welcome to Spirebound. Follow the stone path east; Guide Pell will help you. Say !guide for a letter of first steps.",
     "Bem-vindo a Spirebound. Siga o caminho de pedra para o leste; Guide Pell vai ajudar você. Diga !guide para receber uma carta com os primeiros passos.",
     "Bienvenido a Spirebound. Sigue el camino de piedra hacia el este; Guide Pell te ayudará. Di !guide para recibir una carta con los primeros pasos."),
]

# ---------------------------------------------------------------- !guildbanner and !warroom
ROWS += [
    ("You are not in a guild.", "Você não está em uma guilda.", "No estás en un gremio."),
    ("Your guild's banner: a <1> field, a <2> border, a <3>.",
     "O estandarte da sua guilda: campo <t1>, borda <t2>, emblema <t3>.",
     "El estandarte de tu gremio: campo <t1>, borde <t2>, emblema <t3>."),
    ("Your guild has no banner yet. A member can buy one in the Spire Shop (guild_banner), then say !guildbanner <field> <border> <emblem>.",
     "Sua guilda ainda não tem estandarte. Um membro pode comprar um na Spire Shop (guild_banner) e depois dizer !guildbanner <campo> <borda> <emblema>.",
     "Tu gremio aún no tiene estandarte. Un miembro puede comprar uno en la Spire Shop (guild_banner) y luego decir !guildbanner <campo> <borde> <emblema>."),
    ("Your guild has no banner yet: a member can buy one in the Spire Shop (guild_banner).",
     "Sua guilda ainda não tem estandarte: um membro pode comprar um na Spire Shop (guild_banner).",
     "Tu gremio aún no tiene estandarte: un miembro puede comprar uno en la Spire Shop (guild_banner)."),
    ("Fields: <1>.", "Campos: <1>.", "Campos: <1>."),
    ("Borders: <1>.", "Bordas: <1>.", "Bordes: <1>."),
    ("Your guild's emblems: <1> (emblem packs in the Spire Shop add more).",
     "Emblemas da sua guilda: <1> (pacotes de emblemas na Spire Shop trazem mais).",
     "Emblemas de tu gremio: <1> (los paquetes de emblemas de la Spire Shop añaden más)."),
    ("Your guild now flies a <1> banner with a <2> border and a <3>.",
     "Sua guilda agora ergue um novo estandarte: campo <t1>, borda <t2>, emblema <t3>.",
     "Tu gremio ahora ondea un nuevo estandarte: campo <t1>, borde <t2>, emblema <t3>."),
    ("The war board hangs in your guild's houses (a house owned by a guildmate).",
     "O quadro de guerra fica nas casas da sua guilda (uma casa cujo dono é um colega de guilda).",
     "El tablón de guerra cuelga en las casas de tu gremio (una casa cuyo dueño es un compañero de gremio)."),
    ("War Room of <1>", "Sala de Guerra de <1>", "Sala de Guerra de <1>"),
    ("<1> vs <2> - at war", "<1> vs <2> - em guerra", "<1> vs <2> - en guerra"),
    ("<1> vs <2> - declared, waiting for an answer",
     "<1> vs <2> - declarada, à espera de resposta",
     "<1> vs <2> - declarada, a la espera de respuesta"),
    ("No wars. Guildwarden Sela in Hearthgate handles declarations.",
     "Nenhuma guerra. Guildwarden Sela, em Hearthgate, cuida das declarações.",
     "Ninguna guerra. Guildwarden Sela, en Hearthgate, se ocupa de las declaraciones."),
]
ITEMS += [
    # a banner's field ("campo carmesim"), border ("borda simples") and emblem ("emblema: a lantern")
    ("crimson", "carmesim", "carmesí"), ("azure", "azul-celeste", "azur"), ("forest", "verde-floresta", "verde bosque"),
    ("gold", "dourado", "dorado"), ("violet", "violeta", "violeta"), ("black", "preto", "negro"), ("white", "branco", "blanco"),
    ("rust", "ferrugem", "óxido"),
    ("plain", "simples", "sencillo"), ("gilt", "dourada", "dorado"), ("silver", "prateada", "plateado"), ("thorned", "com espinhos", "con espinas"),
    ("lantern", "lanterna", "farol"), ("tower", "torre", "torre"), ("sword", "espada", "espada"), ("star", "estrela", "estrella"),
    ("boar", "javali", "jabalí"), ("key", "chave", "llave"), ("wolf", "lobo", "lobo"), ("stag", "cervo", "ciervo"),
    ("raven", "corvo", "cuervo"), ("serpent", "serpente", "serpiente"), ("sun", "sol", "sol"), ("moon", "lua", "luna"),
    ("comet", "cometa", "cometa"), ("cloud", "nuvem", "nube"),
]

# ---------------------------------------------------------------- !house (what a house can do; a paid house)
ROWS += [
    ("Your account owns no paid house.", "Sua conta não tem nenhuma casa paga.", "Tu cuenta no tiene ninguna casa de pago."),
    ("Your account has already used its refund this season.",
     "Sua conta já usou o reembolso desta temporada.",
     "Tu cuenta ya usó su reembolso de esta temporada."),
    ("This house was not bought with coins this season, so there is nothing to refund.",
     "Esta casa não foi comprada com moedas nesta temporada, então não há nada a reembolsar.",
     "Esta casa no se compró con monedas esta temporada, así que no hay nada que reembolsar."),
    ("A paid house can only be handed back within 72 hours of buying it.",
     "Uma casa paga só pode ser devolvida até 72 horas depois da compra.",
     "Una casa de pago solo se puede devolver en las 72 horas siguientes a la compra."),
    ("You handed <1> back. <2> Spire Coins are back on your account.",
     "Você devolveu <1>. <2> Spire Coins voltaram para a sua conta.",
     "Devolviste <1>. <2> Spire Coins han vuelto a tu cuenta."),
    ("- <1> portals (!portal)", "- <1> portais (!portal)", "- <1> portales (!portal)"),
    ("- 1 mannequin (!mannequin)", "- 1 manequim (!mannequin)", "- 1 maniquí (!mannequin)"),
    ("- <1> mannequins (!mannequin)", "- <1> manequins (!mannequin)", "- <1> maniquíes (!mannequin)"),
    ("- a whole trophy gallery (!trophies)", "- uma galeria de troféus inteira (!trophies)", "- toda una galería de trofeos (!trophies)"),
    ("- 1 trophy stand (!trophies)", "- 1 suporte de troféu (!trophies)", "- 1 soporte de trofeo (!trophies)"),
    ("- no mannequin, trophy stands or Open House: rent a house for those",
     "- sem manequim, suportes de troféus ou Casa Aberta: alugue uma casa para ter isso",
     "- sin maniquí, soportes de trofeos ni Casa Abierta: alquila una casa para tenerlos"),
    ("- <1> trophy stands (!trophies)", "- <1> suportes de troféus (!trophies)", "- <1> soportes de trofeos (!trophies)"),
    ("- Open House for <1> hours, every <2> hours (!openhouse)",
     "- Casa Aberta por <1> horas, a cada <2> horas (!openhouse)",
     "- Casa Abierta durante <1> horas, cada <2> horas (!openhouse)"),
    ("- its own boss room: !summon <boss>, no sigil needed",
     "- sua própria sala de chefe: !summon <chefe>, sem precisar de sigilo",
     "- su propia sala de jefe: !summon <jefe>, sin necesidad de sello"),
    ("- a Summoning Circle: !summon <boss> with a Boss Sigil",
     "- um Círculo de Invocação: !summon <chefe> com um Sigilo de Chefe",
     "- un Círculo de Invocación: !summon <jefe> con un Sello de Jefe"),
    ("- a fish pond (!pond)", "- um lago de peixes (!pond)", "- un estanque de peces (!pond)"),
    ("- a Fortune Hall license at no cost (!fortune license)",
     "- uma licença de Salão da Fortuna sem custo (!fortune license)",
     "- una licencia de Salón de la Fortuna sin coste (!fortune license)"),
    ("- a Fortune Hall license for <1> gold (!fortune license)",
     "- uma licença de Salão da Fortuna por <1> de ouro (!fortune license)",
     "- una licencia de Salón de la Fortuna por <1> de oro (!fortune license)"),
    ("- a mailbox", "- uma caixa de correio", "- un buzón de correo"),
    ("- no rent; kept by your account across seasons (shop-bought things only)",
     "- sem aluguel; fica com a sua conta de uma temporada para outra (só o que foi comprado na loja)",
     "- sin alquiler; se queda en tu cuenta de una temporada a otra (solo lo comprado en la tienda)"),
    ("- weekly rent <1> gold", "- aluguel semanal de <1> de ouro", "- alquiler semanal de <1> de oro"),
    ("Every house: a bed and a kitchen oven for cooking at home.",
     "Toda casa: uma cama e um forno de cozinha para cozinhar em casa.",
     "Todas las casas: una cama y un horno de cocina para cocinar en casa."),
    ("Your account's paid house: <1>.", "A casa paga da sua conta: <1>.", "La casa de pago de tu cuenta: <1>."),
    ("You can hand it back for <1> Spire Coins with !house refund for 1 more hour (once a season).",
     "Você pode devolvê-la por <1> Spire Coins com !house refund por mais 1 hora (uma vez por temporada).",
     "Puedes devolverla por <1> Spire Coins con !house refund durante 1 hora más (una vez por temporada)."),
    ("You can hand it back for <1> Spire Coins with !house refund for <2> more hours (once a season).",
     "Você pode devolvê-la por <1> Spire Coins com !house refund por mais <2> horas (uma vez por temporada).",
     "Puedes devolverla por <1> Spire Coins con !house refund durante <2> horas más (una vez por temporada)."),
    ("Trade up to a dearer one in the Spire Shop: you pay only the difference.",
     "Troque por uma mais cara na Spire Shop: você paga só a diferença.",
     "Cámbiala por una más cara en la Spire Shop: solo pagas la diferencia."),
    ("Your account holds a deed for a free <1>: buy one in the Spire Shop for no coins.",
     "Sua conta tem uma escritura para um imóvel grátis (<t1>): pegue um na Spire Shop sem gastar moedas.",
     "Tu cuenta tiene una escritura para una vivienda gratis (<t1>): consigue una en la Spire Shop sin gastar monedas."),
    ("Stand inside a house to see what it can do. Gold houses: !buyhouse at the door. Estates and Spire Manor: the Spire Shop (!shop).",
     "Fique dentro de uma casa para ver o que ela pode fazer. Casas de ouro: !buyhouse na porta. Propriedades e Spire Manor: a Spire Shop (!shop).",
     "Ponte dentro de una casa para ver lo que puede hacer. Casas de oro: !buyhouse en la puerta. Fincas y Spire Manor: la Spire Shop (!shop)."),
    ("A new season: <1> is still yours. What was inside went with the old world; your shop furniture is in your Store Inbox.",
     "Uma nova temporada: <1> ainda é sua. O que estava dentro se foi com o mundo antigo; seus móveis da loja estão na sua caixa de entrada da loja.",
     "Una nueva temporada: <1> sigue siendo tuya. Lo que había dentro se fue con el mundo antiguo; tus muebles de la tienda están en tu buzón de la tienda."),
    ("This house is open to look around. Only its owner can move things here.",
     "Esta casa está aberta para visitas. Só o dono pode mover as coisas aqui.",
     "Esta casa está abierta a las visitas. Solo su dueño puede mover las cosas aquí."),
]
_TIERS = [   # what kind of house it is, after its name (lib/spirebound/house_tiers.lua)
    ("guest house of Spire Manor", "casa de hóspedes de Spire Manor", "casa de huéspedes de Spire Manor"),
    ("inn room", "quarto de estalagem", "habitación de posada"),
    ("house", "casa", "casa"),
    ("gold mansion", "mansão de ouro", "mansión de oro"),
    ("grand gold mansion", "grande mansão de ouro", "gran mansión de oro"),
    ("garden estate", "propriedade com jardim", "finca con jardín"),
    ("town estate", "propriedade na cidade", "finca en el pueblo"),
    ("grand estate", "grande propriedade", "gran finca"),
]
ITEMS += _TIERS
ITEMS += [   # a deed's house, as the script says it
    ("estate garden", "propriedade com jardim", "finca con jardín"), ("estate town", "propriedade na cidade", "finca en el pueblo"),
    ("estate grand", "grande propriedade", "gran finca"), ("manor", "Spire Manor", "Spire Manor"),
]
ROWS += [("<1> (%s)" % en, "<1> (%s)" % pt, "<1> (%s)" % es) for en, pt, es in _TIERS]

# ---------------------------------------------------------------- !openhouse, !tour, !trophies and !mannequin
ROWS += [
    ("Stand in your own house.", "Fique dentro da sua própria casa.", "Ponte dentro de tu propia casa."),
    ("Your house was open recently. You can open it again in 1 hour.",
     "Sua casa esteve aberta há pouco. Você pode abri-la de novo em 1 hora.",
     "Tu casa estuvo abierta hace poco. Puedes volver a abrirla en 1 hora."),
    ("Your house was open recently. You can open it again in <1> hours.",
     "Sua casa esteve aberta há pouco. Você pode abri-la de novo em <1> horas.",
     "Tu casa estuvo abierta hace poco. Puedes volver a abrirla en <1> horas."),
    ("Stand at the door of an estate or Spire Manor that is for sale, then say !tour.",
     "Fique na porta de uma propriedade ou da Spire Manor que esteja à venda e diga !tour.",
     "Ponte en la puerta de una finca o de la Spire Manor que esté en venta y di !tour."),
    ("This house has an owner now: it opens only for its owner and guests (or an Open House).",
     "Esta casa agora tem dono: ela só se abre para o dono e os convidados (ou numa Casa Aberta).",
     "Esta casa ya tiene dueño: solo se abre para su dueño y sus invitados (o en una Casa Abierta)."),
    ("Step up to its door first.", "Chegue perto da porta primeiro.", "Acércate primero a su puerta."),
    ("You are already on a tour.", "Você já está numa visita.", "Ya estás de visita."),
    ("This house can't be toured yet.", "Esta casa ainda não pode ser visitada.", "Esta casa aún no se puede visitar."),
    ("Welcome to <1>. You have 5 minutes to look around: the signs say what each feature does. It costs <2> Spire Coins in the Spire Shop (!shop). Nothing here can be used or taken on a tour.",
     "Boas-vindas a <1>. Você tem 5 minutos para olhar: as placas dizem o que cada coisa faz. Custa <2> Spire Coins na Spire Shop (!shop). Nada aqui pode ser usado ou levado numa visita.",
     "Te damos la bienvenida a <1>. Tienes 5 minutos para mirar: los carteles dicen qué hace cada cosa. Cuesta <2> Spire Coins en la Spire Shop (!shop). Nada de aquí se puede usar ni llevar en una visita."),
    ("The house has just been sold: your tour is over.",
     "A casa acabou de ser vendida: sua visita terminou.",
     "La casa se acaba de vender: tu visita ha terminado."),
    ("Your 5-minute tour is over. Say !tour at the door to look again.",
     "Sua visita de 5 minutos terminou. Diga !tour na porta para olhar de novo.",
     "Tu visita de 5 minutos ha terminado. Di !tour en la puerta para volver a mirar."),
    ("<1> is for sale (<2> Spire Coins). Type !tour to look inside for 5 minutes.",
     "<1> está à venda (<2> Spire Coins). Digite !tour para olhar por dentro por 5 minutos.",
     "<1> está en venta (<2> Spire Coins). Escribe !tour para mirar dentro durante 5 minutos."),
    ("<1> is for sale. Type !tour to look inside for 5 minutes.",
     "<1> está à venda. Digite !tour para olhar por dentro por 5 minutos.",
     "<1> está en venta. Escribe !tour para mirar dentro durante 5 minutos."),
    ("Stand inside a house to see its Trophy Hall.",
     "Fique dentro de uma casa para ver o Trophy Hall dela.",
     "Ponte dentro de una casa para ver su Trophy Hall."),
    ("Trophy Hall of <1>", "Trophy Hall de <1>", "Trophy Hall de <1>"),
    ("<1> - first beaten <2>, 1 time", "<1> - vencido pela primeira vez em <2>, 1 vez", "<1> - vencido por primera vez el <2>, 1 vez"),
    ("<1> - first beaten <2>, <3> times", "<1> - vencido pela primeira vez em <2>, <3> vezes", "<1> - vencido por primera vez el <2>, <3> veces"),
    ("(1 more trophy waits for a bigger house: this one has 1 stand)",
     "(mais 1 troféu espera por uma casa maior: esta tem 1 suporte)",
     "(1 trofeo más espera una casa más grande: esta tiene 1 soporte)"),
    ("(1 more trophy waits for a bigger house: this one has <2> stands)",
     "(mais 1 troféu espera por uma casa maior: esta tem <2> suportes)",
     "(1 trofeo más espera una casa más grande: esta tiene <2> soportes)"),
    ("(<1> more trophies wait for a bigger house: this one has 1 stand)",
     "(mais <1> troféus esperam por uma casa maior: esta tem 1 suporte)",
     "(<1> trofeos más esperan una casa más grande: esta tiene 1 soporte)"),
    ("(<1> more trophies wait for a bigger house: this one has <2> stands)",
     "(mais <1> troféus esperam por uma casa maior: esta tem <2> suportes)",
     "(<1> trofeos más esperan una casa más grande: esta tiene <2> soportes)"),
    ("No bosses beaten yet.", "Nenhum chefe vencido ainda.", "Ningún jefe vencido todavía."),
    ("Mannequins stand in your own house.", "Os manequins ficam na sua própria casa.", "Los maniquíes están en tu propia casa."),
    ("Mannequin 1.", "Manequim 1.", "Maniquí 1."),
    ("This house has no mannequin.", "Esta casa não tem manequim.", "Esta casa no tiene maniquí."),
    ("!mannequin save 1 stores your outfit, !mannequin wear 1 puts it on.",
     "!mannequin save 1 guarda o seu traje, !mannequin wear 1 o veste.",
     "!mannequin save 1 guarda tu atuendo, !mannequin wear 1 te lo pone."),
    ("!mannequin save <1> stores your outfit, !mannequin wear <2> puts it on.",
     "!mannequin save <1> guarda o seu traje, !mannequin wear <2> o veste.",
     "!mannequin save <1> guarda tu atuendo, !mannequin wear <2> te lo pone."),
    ("Mannequins 1 to <1>.", "Manequins de 1 a <1>.", "Maniquíes del 1 al <1>."),
    ("Mannequin <1> is bare.", "O manequim <1> está sem roupa.", "El maniquí <1> está desnudo."),
    ("You no longer have that outfit.", "Você não tem mais esse traje.", "Ya no tienes ese atuendo."),
]

# ---------------------------------------------------------------- !hunt (and the hint at each new level)
ROWS += [
    ("You have outgrown Floor 1's hunting grounds. The Old Watchtower is still rewarding, the Underkeep hides stronger prey, and the Gate Hound and the Axe-Lord stand between you and Floor 2.",
     "Os terrenos de caça do Andar 1 já são fáceis demais para você. The Old Watchtower ainda compensa, a Underkeep esconde presas mais fortes, e o Gate Hound e o Axe-Lord estão entre você e o Andar 2.",
     "Los terrenos de caza del Piso 1 ya se te quedan pequeños. The Old Watchtower aún merece la pena, la Underkeep esconde presas más fuertes, y el Gate Hound y el Axe-Lord están entre tú y el Piso 2."),
]
_HUNT = [("Start with", "Comece com", "Empieza con"), ("For experience:", "Para experiência:", "Para experiencia:"),
         ("For money:", "Para dinheiro:", "Para dinero:"), ("Next step at level <9>:", "Próximo passo no nível <9>:", "Siguiente paso en el nivel <9>:")]
ROWS += [   # one to four monsters in a ground ("Meadow Wolf and Thornsnap and Grey Alpha"), then its name, levels and the way there
    ("%s %s (<5>, levels <6>-<7>): <8>." % (en, " and ".join(m[:n])),
     "%s %s (<5>, níveis <6>-<7>): <t8>." % (pt, ", ".join(m[:n - 1]) + (" e " if n > 1 else "") + m[n - 1]),
     "%s %s (<5>, niveles <6>-<7>): <t8>." % (es, ", ".join(m[:n - 1]) + (" y " if n > 1 else "") + m[n - 1]))
    for m in [("<1>", "<2>", "<3>", "<4>")] for en, pt, es in _HUNT for n in (4, 3, 2, 1)
]
_WAY = [("north", "o norte", "el norte"), ("south", "o sul", "el sur"), ("east", "o leste", "el este"), ("west", "o oeste", "el oeste"),
        ("north-east", "o nordeste", "el noreste"), ("north-west", "o noroeste", "el noroeste"),
        ("south-east", "o sudeste", "el sureste"), ("south-west", "o sudoeste", "el suroeste")]
_SIDE = [("north", "norte", "norte"), ("south", "sul", "sur"), ("east", "leste", "este"), ("west", "oeste", "oeste")]
ITEMS += [("leave Hearthgate by the %s gate" % en, "saia de Hearthgate pelo portão %s" % pt, "sal de Hearthgate por la puerta %s" % es)
          for en, pt, es in _SIDE]
ITEMS += [   # every road of the guide: which way, how far, and the entrance at its end (the grammar is the same for all)
    ("%sfollow the road %s about <1> steps%s" % (then[0], way[0], end[0]),
     "%ssiga a estrada para %s por uns <1> passos%s" % (then[1], way[1], end[1]),
     "%ssigue el camino hacia %s unos <1> pasos%s" % (then[2], way[2], end[2]))
    for then in (("then ", "depois ", "luego "), ("", "", "")) for way in _WAY
    for end in [(" to its %s entrance" % e, " até a entrada %s" % p, " hasta la entrada %s" % s) for e, p, s in _SIDE] + [("", "", "")]
]
ITEMS += [("%swalk %s about <1> steps" % (then[0], way[0]), "%sande para %s por uns <1> passos" % (then[1], way[1]),
           "%scamina hacia %s unos <1> pasos" % (then[2], way[2]))
          for then in (("then ", "depois ", "luego "), ("", "", "")) for way in _WAY[:4]]
ROWS += [
    ("Try the grounds around Hearthgate.", "Tente os terrenos ao redor de Hearthgate.", "Prueba los terrenos alrededor de Hearthgate."),
]
_CROWD = [("quiet", "tranquilo", "tranquilo"), ("busy", "movimentado", "concurrido"), ("packed", "lotado", "abarrotado"), ("rush", "correria", "hora punta")]
_EXTRA = [
    ("no extra monsters", "sem monstros extras", "sin monstruos extra"),
    ("extra monsters are out", "há monstros extras", "hay monstruos extra"),
    ("every extra group is out", "todos os grupos extras estão soltos", "todos los grupos extra han salido"),
    ("every extra group is out, twice over for launch week",
     "todos os grupos extras estão soltos, em dobro na semana de lançamento",
     "todos los grupos extra han salido, por duplicado en la semana de lanzamiento"),
    ("every extra group is out, coming back fast",
     "todos os grupos extras estão soltos e voltam depressa",
     "todos los grupos extra han salido y vuelven deprisa"),
]
ROWS += [   # how crowded a ground is: "Wolf Copse: busy (4 players, extra monsters are out)"
    ("<1>: %s (%s, %s)" % (c[0], n[0], x[0]), "<1>: %s (%s, %s)" % (c[1], n[1], x[1]), "<1>: %s (%s, %s)" % (c[2], n[2], x[2]))
    for c in _CROWD for n in (("1 player", "1 jogador", "1 jugador"), ("<2> players", "<2> jogadores", "<2> jugadores")) for x in _EXTRA
]
ROWS += [
    ("Level <1>!", "Nível <1>!", "¡Nivel <1>!"),
    ("Your health and mana grow with every level. Keep fighting: the first levels come fast.",
     "Sua vida e sua mana crescem a cada nível. Continue lutando: os primeiros níveis vêm rápido.",
     "Tu vida y tu maná crecen con cada nivel. Sigue luchando: los primeros niveles llegan rápido."),
    ("Visit the shops along Hearthgate's north wall: Armorer Hesta, Weaponsmith Garrick, Alchemist Ivo for potions and Fletcher Tamsin for arrows. Say 'hi' and then 'trade' to a merchant.",
     "Visite as lojas ao longo do muro norte de Hearthgate: Armorer Hesta, Weaponsmith Garrick, Alchemist Ivo para poções e Fletcher Tamsin para flechas. Diga 'hi' e depois 'trade' a um comerciante.",
     "Visita las tiendas junto a la muralla norte de Hearthgate: Armorer Hesta, Weaponsmith Garrick, Alchemist Ivo para pociones y Fletcher Tamsin para flechas. Di 'hi' y luego 'trade' a un comerciante."),
    ("New spells unlocked. Say !spells to read them, and say a spell's words to cast it.",
     "Novos feitiços liberados. Diga !spells para lê-los, e diga as palavras de um feitiço para lançá-lo.",
     "Nuevos hechizos desbloqueados. Di !spells para leerlos, y di las palabras de un hechizo para lanzarlo."),
    ("The tower's first stretch is behind you: from here, experience comes slower (each kill gives less than half of what it did). That is normal. Try a harder hunting ground: say !hunt.",
     "O primeiro trecho da torre ficou para trás: daqui em diante, a experiência vem mais devagar (cada abate dá menos da metade do que dava). Isso é normal. Tente um terreno de caça mais difícil: diga !hunt.",
     "El primer tramo de la torre ha quedado atrás: a partir de aquí, la experiencia llega más despacio (cada muerte da menos de la mitad que antes). Es normal. Prueba un terreno de caza más difícil: di !hunt."),
    ("Quest givers are waiting: Captain Dorrow at the north gate, Hunter Brannoch in the Hunters' Hall, Miller Agna in Millcross. Press J to see your quest log.",
     "Há missões à sua espera: Captain Dorrow no portão norte, Hunter Brannoch no Hunters' Hall, Miller Agna em Millcross. Aperte J para ver o seu registro de missões.",
     "Hay misiones esperándote: Captain Dorrow en la puerta norte, Hunter Brannoch en el Hunters' Hall, Miller Agna en Millcross. Pulsa J para ver tu registro de misiones."),
    ("You can be promoted at the Ascendancy in Hearthgate, and you can buy a house.",
     "Você pode ser promovido na Ascendência, em Hearthgate, e pode comprar uma casa.",
     "Puedes ser ascendido en la Ascendencia, en Hearthgate, y puedes comprar una casa."),
]

# ---------------------------------------------------------------- !language
ROWS += [
    ("Say !language en, !language pt (Português) or !language es (Español).",
     "Diga !language en (English), !language pt (Português) ou !language es (Español).",
     "Di !language en (English), !language pt (Português) o !language es (Español)."),
]

# ---------------------------------------------------------------- !ledger (and the Arbiter's moments it lists)
_MOMENTS = [
    ("The ledger notes a climber far from all others. Something has noticed you too.",
     "O livro registra um escalador longe de todos os outros. Algo também notou você.",
     "El libro anota a un escalador lejos de todos los demás. Algo también se ha fijado en ti."),
    ("Far from the crowd, you are not unseen. The Arbiter sends you something rare.",
     "Longe da multidão, você não passa despercebido. O Arbiter lhe envia algo raro.",
     "Lejos de la multitud, no pasas desapercibido. El Arbiter te envía algo raro."),
    ("Recorded: one climber, alone, deep in the wilds. A rare thing stirs nearby.",
     "Registrado: um escalador, sozinho, no fundo das terras selvagens. Algo raro se move por perto.",
     "Registrado: un escalador, solo, en lo profundo de las tierras salvajes. Algo raro se mueve cerca."),
    ("Recorded: three falls in half an hour, the last to the <1> in <2>. The ledger keeps a page on it in the wiki (<3>). Read it, then return.",
     "Registrado: três quedas em meia hora, a última diante de <1> em <2>. O livro guarda uma página sobre isso na wiki (<3>). Leia-a e depois volte.",
     "Registrado: tres caídas en media hora, la última ante <1> en <2>. El libro guarda una página sobre ello en la wiki (<3>). Léela y luego vuelve."),
    ("Recorded: three falls in half an hour, the last to the <1> on <2>. The ledger keeps a page on it in the wiki (<3>). Read it, then return.",
     "Registrado: três quedas em meia hora, a última diante de <1> em <2>. O livro guarda uma página sobre isso na wiki (<3>). Leia-a e depois volte.",
     "Registrado: tres caídas en media hora, la última ante <1> en <2>. El libro guarda una página sobre ello en la wiki (<3>). Léela y luego vuelve."),
    ("Recorded: three falls in half an hour, the last to the <1>. The ledger keeps a page on it in the wiki (<2>). Read it, then return.",
     "Registrado: três quedas em meia hora, a última diante de <1>. O livro guarda uma página sobre isso na wiki (<2>). Leia-a e depois volte.",
     "Registrado: tres caídas en media hora, la última ante <1>. El libro guarda una página sobre ello en la wiki (<2>). Léela y luego vuelve."),
    ("Recorded: your hundredth <1>. The ledger notes it beside your name.",
     "Registrado: seu centésimo abate de <1>. O livro anota isso ao lado do seu nome.",
     "Registrado: tu centésima muerte de <1>. El libro lo anota junto a tu nombre."),
    ("Recorded: your thousandth <1>. The ledger notes it beside your name.",
     "Registrado: seu milésimo abate de <1>. O livro anota isso ao lado do seu nome.",
     "Registrado: tu milésima muerte de <1>. El libro lo anota junto a tu nombre."),
    ("Recorded: your first boss, the <1>. The ledger will remember it.",
     "Registrado: seu primeiro chefe, <1>. O livro vai se lembrar disso.",
     "Registrado: tu primer jefe, <1>. El libro lo recordará."),
    ("Recorded: your first secret of the Spire. There are more.",
     "Registrado: seu primeiro segredo da Spire. Há mais.",
     "Registrado: tu primer secreto de la Spire. Hay más."),
    ("A rare shoal passes beneath you. Patience is recorded: you net a fine fish.",
     "Um cardume raro passa sob você. A paciência fica registrada: você pesca um belo peixe.",
     "Un banco raro pasa bajo tus pies. La paciencia queda registrada: pescas un buen pez."),
    ("A rare shoal passes beneath you. Patience is recorded: you net <1>.",
     "Um cardume raro passa sob você. A paciência fica registrada: você pesca <1>.",
     "Un banco raro pasa bajo tus pies. La paciencia queda registrada: pescas <1>."),
    ("Recorded: you helped <1> reach level <2>. That is written in your favour.",
     "Registrado: você ajudou <1> a chegar ao nível <2>. Isso está escrito a seu favor.",
     "Registrado: ayudaste a <1> a llegar al nivel <2>. Eso queda escrito a tu favor."),
    ("Welcome back, climber. <1> away; the Spire ran <2> meanwhile and Floor <3> is the highest open. At your level, the higher grounds suit you now.",
     "Bem-vindo de volta, escalador. <t1> fora; enquanto isso a Spire teve <t2>, e o Andar <3> é o mais alto aberto. No seu nível, os terrenos mais altos combinam com você agora.",
     "Bienvenido de nuevo, escalador. <t1> fuera; mientras tanto la Spire tuvo <t2>, y el Piso <3> es el más alto abierto. A tu nivel, ahora te convienen los terrenos más altos."),
    ("Welcome back, climber. <1> away; the Spire ran <2> meanwhile and Floor <3> is the highest open. At your level, <4> suits you now.",
     "Bem-vindo de volta, escalador. <t1> fora; enquanto isso a Spire teve <t2>, e o Andar <3> é o mais alto aberto. No seu nível, <4> combina com você agora.",
     "Bienvenido de nuevo, escalador. <t1> fuera; mientras tanto la Spire tuvo <t2>, y el Piso <3> es el más alto abierto. A tu nivel, ahora te conviene <4>."),
    ("Two hours on <1> are recorded. A champion of its <2> comes for you.",
     "Duas horas em <1> estão registradas. Um campeão entre os monstros de lá (<2>) vem atrás de você.",
     "Dos horas en <1> quedan registradas. Un campeón entre los monstruos de allí (<2>) viene por ti."),
    ("Two hours in <1> are recorded. A champion of its <2> comes for you.",
     "Duas horas em <1> estão registradas. Um campeão entre os monstros de lá (<2>) vem atrás de você.",
     "Dos horas en <1> quedan registradas. Un campeón entre los monstruos de allí (<2>) viene por ti."),
    ("Your party is recorded: an hour together on <1>. <2> comes for the group.",
     "Seu grupo está registrado: uma hora juntos em <1>. <2> vem atrás do grupo.",
     "Tu grupo queda registrado: una hora juntos en <1>. <2> viene por el grupo."),
    ("Your party is recorded: an hour together in <1>. <2> comes for the group.",
     "Seu grupo está registrado: uma hora juntos em <1>. <2> vem atrás do grupo.",
     "Tu grupo queda registrado: una hora juntos en <1>. <2> viene por el grupo."),
    ("The ledger points the way: <1> (levels <2>-<3>), where you stand, suits you well: stay and climb.",
     "O livro aponta o caminho: <1> (níveis <2>-<3>), onde você está, combina bem com você: fique e suba.",
     "El libro señala el camino: <1> (niveles <2>-<3>), donde estás, te conviene mucho: quédate y sube."),
    ("The ledger points the way: <1> (levels <2>-<3>), to the <4> suits you.",
     "O livro aponta o caminho: <1> (níveis <2>-<3>), para <t4>, combina com você.",
     "El libro señala el camino: <1> (niveles <2>-<3>), hacia <t4>, te conviene."),
    ("The ledger points the way: <1> (levels <2>-<3>) suits you.",
     "O livro aponta o caminho: <1> (níveis <2>-<3>) combina com você.",
     "El libro señala el camino: <1> (niveles <2>-<3>) te conviene."),
    ("You wander far and find little. Recorded, and answered: something waits to the <1>.",
     "Você vagueia longe e encontra pouco. Registrado, e respondido: algo espera para <t1>.",
     "Vagas lejos y encuentras poco. Registrado, y respondido: algo espera hacia <t1>."),
    ("Recorded: another climber keeps pace with you at level <1>. The ledger will note who pulls ahead.",
     "Registrado: outro escalador acompanha o seu ritmo no nível <1>. O livro anotará quem tomar a dianteira.",
     "Registrado: otro escalador te sigue el ritmo en el nivel <1>. El libro anotará quién toma la delantera."),
]
ROWS += _MOMENTS
ITEMS += _WAY   # "something waits to the north-east"
ITEMS += [("<1> came for you", "<1> veio atrás de você", "<1> vino por ti")]
ROWS += [
    ("  <1>  %s: <2>" % en, "  <1>  %s: <t2>" % pt, "  <1>  %s: <t2>" % es) for en, pt, es in (
        ("Noticed", "Notado", "Advertido"), ("The one-of-a-kind", "Exemplar único", "Ejemplar único"),
        ("The long hunt", "A longa caçada", "La larga cacería"), ("Company", "Companhia", "Compañía"),
        ("First steps", "Primeiros passos", "Primeros pasos"), ("Hard lesson", "Lição dura", "Lección dura"),
        ("Milestone", "Marco", "Hito"), ("Welcome back", "Bem-vindo de volta", "Bienvenido de nuevo"), ("Rival", "Rival", "Rival"),
        ("Good deed", "Boa ação", "Buena acción"), ("Fisher's hour", "Hora do pescador", "Hora del pescador"),
        ("Wanderer's sign", "Sinal do andarilho", "Señal del errante"))
]
ROWS += [
    ("The Arbiter's ledger: <1>", "O livro do Arbiter: <1>", "El libro del Arbiter: <1>"),
    ("Kills recorded: <1> (<2>)", "Abates registrados: <1> (<2>)", "Muertes registradas: <1> (<2>)"),
    ("Kills recorded: <1>", "Abates registrados: <1>", "Muertes registradas: <1>"),
    ("Falls recorded: <1>", "Quedas registradas: <1>", "Caídas registradas: <1>"),
    ("Firsts: none yet", "Primeiras vezes: nenhuma ainda", "Primeras veces: ninguna todavía"),
    ("Firsts: <1>", "Primeiras vezes: <t1>", "Primeras veces: <t1>"),
    ("Your way: hunter", "Seu jeito: caçador", "Tu manera: cazador"),
    ("Your way: explorer", "Seu jeito: explorador", "Tu manera: explorador"),
    ("Your way: fisher", "Seu jeito: pescador", "Tu manera: pescador"),
    ("Your way: fighter", "Seu jeito: lutador", "Tu manera: luchador"),
    ("Your way: helper", "Seu jeito: ajudante", "Tu manera: ayudante"),
    ("Your way: group player", "Seu jeito: jogador de grupo", "Tu manera: jugador de grupo"),
    ("Standing with the Arbiter: <1> (<2>)", "Reputação com o Arbiter: <1> (<2>)", "Reputación con el Arbiter: <1> (<2>)"),
    ("Standing with the Arbiter: <1>", "Reputação com o Arbiter: <1>", "Reputación con el Arbiter: <1>"),
    ("Moments (<1>; at most three a day, longest wait first):",
     "Momentos (<1>; no máximo três por dia, primeiro quem espera há mais tempo):",
     "Momentos (<1>; como máximo tres al día, primero quien lleva más tiempo esperando):"),
    ("  none yet. The Arbiter serves whoever has waited longest.",
     "  nenhum ainda. O Arbiter atende quem espera há mais tempo.",
     "  ninguno todavía. El Arbiter atiende a quien lleva más tiempo esperando."),
]
ITEMS += [("a boss", "um chefe", "un jefe"), ("a secret", "um segredo", "un secreto")]

# ---------------------------------------------------------------- !lfg
ROWS += [
    ("You're now listed as looking for a guild. Guild leaders can see you at Guildwarden Sela. Try the 'Looking for Group' channel too.",
     "Agora você está na lista de quem procura uma guilda. Os líderes de guilda podem ver você com Guildwarden Sela. Experimente também o canal 'Looking for Group'.",
     "Ahora estás en la lista de quienes buscan gremio. Los líderes de gremio pueden verte con Guildwarden Sela. Prueba también el canal 'Looking for Group'."),
    ("You're no longer listed as looking for a guild.",
     "Você não está mais na lista de quem procura uma guilda.",
     "Ya no estás en la lista de quienes buscan gremio."),
]

# ---------------------------------------------------------------- !manor (Spire Manor and Hornwater Manor) and !rent
ROWS += [
    ("Say !manor let <1|2> <weekly gold>, or !manor keep <1|2>.",
     "Diga !manor let <1|2> <ouro por semana>, ou !manor keep <1|2>.",
     "Di !manor let <1|2> <oro por semana>, o !manor keep <1|2>."),
    ("Only Spire Manor's owner can let its guest houses.",
     "Só o dono da Spire Manor pode alugar as casas de hóspedes dela.",
     "Solo el dueño de la Spire Manor puede alquilar sus casas de huéspedes."),
    ("It already has a tenant. Say !manor keep <1|2> to give them 7 days' notice.",
     "Ela já tem um inquilino. Diga !manor keep <1|2> para lhe dar 7 dias de aviso.",
     "Ya tiene un inquilino. Di !manor keep <1|2> para darle 7 días de aviso."),
    ("Say !manor let <1|2> <weekly gold>.", "Diga !manor let <1|2> <ouro por semana>.", "Di !manor let <1|2> <oro por semana>."),
    ("A guest house may be let for at most <1> gold a week (twice a big house's rent).",
     "Uma casa de hóspedes pode ser alugada por no máximo <1> de ouro por semana (o dobro do aluguel de uma casa grande).",
     "Una casa de huéspedes se puede alquilar por un máximo de <1> de oro a la semana (el doble del alquiler de una casa grande)."),
    ("Manor Guest House <1> is to let for <2> gold a week. It is on the town board; a tenant says !rent at its door. (15% of each payment is destroyed, the rest comes to your bank.)",
     "Manor Guest House <1> está para alugar por <2> de ouro por semana. Está no quadro da cidade; um inquilino diz !rent na porta dela. (15% de cada pagamento são destruídos, o resto vai para o seu banco.)",
     "Manor Guest House <1> se alquila por <2> de oro a la semana. Está en el tablón del pueblo; un inquilino dice !rent en su puerta. (El 15% de cada pago se destruye, el resto va a tu banco.)"),
    ("Only Spire Manor's owner can do that.", "Só o dono da Spire Manor pode fazer isso.", "Solo el dueño de la Spire Manor puede hacer eso."),
    ("Your tenant has 7 days' notice. Manor Guest House <1> comes back to you then.",
     "Seu inquilino tem 7 dias de aviso. Depois disso, Manor Guest House <1> volta para você.",
     "Tu inquilino tiene 7 días de aviso. Después, Manor Guest House <1> vuelve a ti."),
    ("Manor Guest House <1> is yours again: part of the manor, open to the manor's guests.",
     "Manor Guest House <1> é sua de novo: parte da mansão, aberta aos convidados da mansão.",
     "Manor Guest House <1> vuelve a ser tuya: parte de la mansión, abierta a los invitados de la mansión."),
    ("Only Spire Manor's owner can be recalled home.",
     "Só o dono da Spire Manor pode ser chamado de volta para casa.",
     "Solo el dueño de la Spire Manor puede volver a casa con la llamada."),
    ("The recall works at a hunting ground's gate.",
     "O retorno funciona no portão de um terreno de caça.",
     "El regreso funciona en la puerta de un terreno de caza."),
    ("You can't be recalled in a fight.", "Você não pode usar o retorno durante uma luta.", "No puedes usar el regreso en mitad de un combate."),
    ("You moved: the recall needs 3 seconds standing still.",
     "Você se moveu: o retorno precisa de 3 segundos parado.",
     "Te moviste: el regreso necesita 3 segundos sin moverte."),
    ("Stand still: <1> calls you home in 3 seconds.",
     "Fique parado: <1> chama você para casa em 3 segundos.",
     "No te muevas: <1> te llama a casa en 3 segundos."),
    ("<1> calls you home.", "<1> chama você para casa.", "<1> te llama a casa."),
    ("HORNWATER MANOR, Floor 2's Spire Manor, on the Hornwater by Highrest. One account at a time. Sold only in the Spire Shop (<1> coins); no rent.",
     "HORNWATER MANOR, a Spire Manor do Andar 2, no Hornwater, junto a Highrest. Uma conta de cada vez. Vendida só na Spire Shop (<1> moedas); sem aluguel.",
     "HORNWATER MANOR, la Spire Manor del Piso 2, en el Hornwater, junto a Highrest. Una cuenta a la vez. Se vende solo en la Spire Shop (<1> monedas); sin alquiler."),
    ("SPIRE MANOR, Hearthgate. One account at a time. Sold only in the Spire Shop (<1> coins); no rent.",
     "SPIRE MANOR, Hearthgate. Uma conta de cada vez. Vendida só na Spire Shop (<1> moedas); sem aluguel.",
     "SPIRE MANOR, Hearthgate. Una cuenta a la vez. Se vende solo en la Spire Shop (<1> monedas); sin alquiler."),
    ("The house: four floors and about 1,300 tiles (an ordinary house has about 40).",
     "A casa: quatro pavimentos e cerca de 1,300 quadrados (uma casa comum tem cerca de 40).",
     "La casa: cuatro plantas y unas 1,300 casillas (una casa normal tiene unas 40)."),
    ("The house: four floors and nearly 900 tiles (an ordinary house has about 40).",
     "A casa: quatro pavimentos e quase 900 quadrados (uma casa comum tem cerca de 40).",
     "La casa: cuatro plantas y casi 900 casillas (una casa normal tiene unas 40)."),
    ("  1  Great hall with a fountain, kitchen and dining hall (a back door to the kitchen garden), steward's office, pantry",
     "  1  Grande salão com uma fonte, cozinha e sala de jantar (uma porta dos fundos para a horta), escritório do mordomo, despensa",
     "  1  Gran salón con una fuente, cocina y comedor (una puerta trasera al huerto), despacho del mayordomo, despensa"),
    ("  1  Great hall with a fountain, dining hall, steward's office",
     "  1  Grande salão com uma fonte, sala de jantar, escritório do mordomo",
     "  1  Gran salón con una fuente, comedor, despacho del mayordomo"),
    ("  2  Trophy and mannequin gallery, library, training hall",
     "  2  Galeria de troféus e manequins, biblioteca, sala de treino",
     "  2  Galería de trofeos y maniquíes, biblioteca, sala de entrenamiento"),
    ("  3  Master suite, sitting room, day room and the guest wing (two guest rooms)",
     "  3  Suíte principal, sala de estar, sala de dia e a ala de hóspedes (dois quartos de hóspedes)",
     "  3  Suite principal, sala de estar, salón de día y el ala de huéspedes (dos habitaciones de huéspedes)"),
    ("  3  Master suite, lounge, two guest rooms",
     "  3  Suíte principal, sala de estar, dois quartos de hóspedes",
     "  3  Suite principal, sala de estar, dos habitaciones de huéspedes"),
    ("  4  Roof garden with a fish pond, a telescope and the portal room (six portals)",
     "  4  Jardim no terraço com um lago de peixes, um telescópio e a sala dos portais (seis portais)",
     "  4  Jardín en la azotea con un estanque de peces, un telescopio y la sala de los portales (seis portales)"),
    ("     Outside: a walled forecourt, the larger kitchen garden, a landing stage on the river; its own boss room",
     "     Fora: um pátio murado, a horta maior, um cais no rio; sua própria sala de chefe",
     "     Fuera: un patio amurallado, el huerto grande, un embarcadero en el río; su propia sala de jefe"),
    ("     Below the house: the manor's own boss room",
     "     Embaixo da casa: a sala de chefe da própria mansão",
     "     Bajo la casa: la sala de jefe propia de la mansión"),
    ("Only at the manor:", "Só na mansão:", "Solo en la mansión:"),
    ("- A private depot (two lockers) and mailbox in the steward's office.",
     "- Um depósito particular (dois armários) e uma caixa de correio no escritório do mordomo.",
     "- Un depósito privado (dos taquillas) y un buzón de correo en el despacho del mayordomo."),
    ("- Steward Bramwell: your bank, at home. Housekeeper Tansy: sells supplies and buys loot at the town's prices.",
     "- Steward Bramwell: seu banco, em casa. Housekeeper Tansy: vende suprimentos e compra saque pelos preços da cidade.",
     "- Steward Bramwell: tu banco, en casa. Housekeeper Tansy: vende suministros y compra botín a los precios del pueblo."),
    ("- Steward Aldous: your bank, at home. Housekeeper Mirelle: sells supplies and buys loot at the town's prices.",
     "- Steward Aldous: seu banco, em casa. Housekeeper Mirelle: vende suprimentos e compra saque pelos preços da cidade.",
     "- Steward Aldous: tu banco, en casa. Housekeeper Mirelle: vende suministros y compra botín a los precios del pueblo."),
    ("- Three exercise dummies in the training hall (the same training as the town's).",
     "- Três bonecos de treino na sala de treino (o mesmo treino da cidade).",
     "- Tres muñecos de entrenamiento en la sala de entrenamiento (el mismo entrenamiento que en el pueblo)."),
    ("- 10 mannequins for your outfits (other houses: 3).",
     "- 10 manequins para os seus trajes (outras casas: 3).",
     "- 10 maniquíes para tus atuendos (otras casas: 3)."),
    ("- A Fortune Hall license at no cost.",
     "- Uma licença de Salão da Fortuna sem custo.",
     "- Una licencia de Salón de la Fortuna sin coste."),
    ("- Open House for <1> hours, twice a day (other houses: 2 hours, once a day).",
     "- Casa Aberta por <1> horas, duas vezes por dia (outras casas: 2 horas, uma vez por dia).",
     "- Casa Abierta durante <1> horas, dos veces al día (otras casas: 2 horas, una vez al día)."),
    ("- Six portals on the roof: point each where you stand with !portal set <1-6> (2 free moves each a season, then a",
     "- Seis portais no terraço: aponte cada um para onde você está com !portal set <1-6> (2 mudanças grátis cada por temporada, depois uma",
     "- Seis portales en la azotea: apunta cada uno a donde estás con !portal set <1-6> (2 cambios gratis cada uno por temporada, luego una"),
    ("  rising fee). Up to 10 guests on your guest list may use them, to floors they have reached.",
     "  taxa crescente). Até 10 convidados da sua lista podem usá-los, para andares que já alcançaram.",
     "  tarifa creciente). Hasta 10 invitados de tu lista pueden usarlos, a pisos que ya han alcanzado."),
    ("- !manor recall at any hunting ground's gate: 3 seconds standing still, out of a fight, and you are home.",
     "- !manor recall no portão de qualquer terreno de caça: 3 segundos parado, fora de luta, e você está em casa.",
     "- !manor recall en la puerta de cualquier terreno de caza: 3 segundos sin moverte, fuera de combate, y estás en casa."),
    ("- Your own boss room: !summon <boss> in the manor, no sigil needed (one fight per boss lock).",
     "- Sua própria sala de chefe: !summon <chefe> na mansão, sem precisar de sigilo (uma luta por bloqueio de chefe).",
     "- Tu propia sala de jefe: !summon <jefe> en la mansión, sin necesidad de sello (un combate por bloqueo de jefe)."),
    ('- The title "Keeper of Spire Manor", yours for good.',
     '- O título "Keeper of Spire Manor", seu para sempre.',
     '- El título "Keeper of Spire Manor", tuyo para siempre.'),
    ("Everything a house can do works here too: !portal, !summon, !trophies, !pond, !mannequin, !openhouse, !house.",
     "Tudo o que uma casa faz funciona aqui também: !portal, !summon, !trophies, !pond, !mannequin, !openhouse, !house.",
     "Todo lo que hace una casa funciona aquí también: !portal, !summon, !trophies, !pond, !mannequin, !openhouse, !house."),
    ("No experience, damage, defence or loot is sold with it.",
     "Nenhuma experiência, dano, defesa ou saque é vendido com ela.",
     "Con ella no se vende experiencia, daño, defensa ni botín."),
    ("Keeper this season: <1>.", "Guardião desta temporada: <1>.", "Guardián de esta temporada: <1>."),
    ("It has no Keeper this season. Say !tour at its door to look inside.",
     "Ela não tem Guardião nesta temporada. Diga !tour na porta para olhar por dentro.",
     "No tiene Guardián esta temporada. Di !tour en su puerta para mirar dentro."),
    ("You hold the deed to <1>: you earned the title Keeper of Spire Manor. Say !manor to see what your house can do.",
     "Você tem a escritura de <1>: ganhou o título Keeper of Spire Manor. Diga !manor para ver o que a sua casa pode fazer.",
     "Tienes la escritura de <1>: has ganado el título Keeper of Spire Manor. Di !manor para ver lo que puede hacer tu casa."),
    ("That is fixed in place.", "Isso está fixo no lugar.", "Eso está fijo en su sitio."),
    ("Stand at the door of one of Spire Manor's guest houses.",
     "Fique na porta de uma das casas de hóspedes da Spire Manor.",
     "Ponte en la puerta de una de las casas de huéspedes de la Spire Manor."),
    ("This guest house is not to let.", "Esta casa de hóspedes não está para alugar.", "Esta casa de huéspedes no se alquila."),
    ("This guest house already has a tenant.", "Esta casa de hóspedes já tem um inquilino.", "Esta casa de huéspedes ya tiene un inquilino."),
    ("It belongs to your account's manor already: say !manor keep to use it yourself.",
     "Ela já pertence à mansão da sua conta: diga !manor keep para usá-la você mesmo.",
     "Ya pertenece a la mansión de tu cuenta: di !manor keep para usarla tú."),
    ("A guest house counts as your one gold house, and you have one already.",
     "Uma casa de hóspedes conta como a sua única casa de ouro, e você já tem uma.",
     "Una casa de huéspedes cuenta como tu única casa de oro, y ya tienes una."),
    ("The first week's rent is <1> gold (bank or backpack).",
     "O aluguel da primeira semana é de <1> de ouro (banco ou mochila).",
     "El alquiler de la primera semana es de <1> de oro (banco o mochila)."),
    ("The first week's rent is <1> gold.",
     "O aluguel da primeira semana é de <1> de ouro.",
     "El alquiler de la primera semana es de <1> de oro."),
    ("You rent Manor Guest House <1> for <2> gold a week, paid from your bank. It counts as your gold house; its portal works like a gold house's (!portal). Spire Manor itself stays its owner's.",
     "Você aluga Manor Guest House <1> por <2> de ouro por semana, pagos do seu banco. Ela conta como a sua casa de ouro; o portal dela funciona como o de uma casa de ouro (!portal). A Spire Manor em si continua sendo do dono dela.",
     "Alquilas Manor Guest House <1> por <2> de oro a la semana, pagados desde tu banco. Cuenta como tu casa de oro; su portal funciona como el de una casa de oro (!portal). La Spire Manor en sí sigue siendo de su dueño."),
    ("Your tenancy of Manor Guest House <1> has ended (the owner's notice ran out).",
     "Seu aluguel de Manor Guest House <1> terminou (o prazo de aviso do dono acabou).",
     "Tu alquiler de Manor Guest House <1> ha terminado (se cumplió el aviso del dueño)."),
    ("Your tenancy of Manor Guest House <1> has ended (rent unpaid after 7 days' grace).",
     "Seu aluguel de Manor Guest House <1> terminou (aluguel não pago depois de 7 dias de tolerância).",
     "Tu alquiler de Manor Guest House <1> ha terminado (alquiler sin pagar tras 7 días de gracia)."),
]

# ---------------------------------------------------------------- !path (the Season Path)
_GOALS = [
    ("Come back today (the daily reward)", "Voltar hoje (a recompensa diária)", "Volver hoy (la recompensa diaria)"),
    ("Defeat 300 monsters", "Derrotar 300 monstros", "Derrotar 300 monstruos"),
    ("Defeat 60 monsters", "Derrotar 60 monstros", "Derrotar 60 monstruos"),
    ("Catch 5 fish", "Pescar 5 peixes", "Pescar 5 peces"),
    ("Defeat 3,000 monsters", "Derrotar 3,000 monstros", "Derrotar 3,000 monstruos"),
    ("Defeat 3 bosses", "Derrotar 3 chefes", "Derrotar 3 jefes"),
    ("Finish 2 hunting tasks", "Concluir 2 tarefas de caça", "Completar 2 tareas de caza"),
    ("Discover a secret", "Descobrir um segredo", "Descubrir un secreto"),
]
ITEMS += _GOALS
ROWS += [
    ("Season Path - Season <1>", "Caminho da Temporada - Temporada <1>", "Camino de la Temporada - Temporada <1>"),
    ("Points: <1>   Tier: <2> of <3>", "Pontos: <1>   Grau: <2> de <3>", "Puntos: <1>   Grado: <2> de <3>"),
    ("[x] <1> (today): <2>/<3>  +<4>", "[x] <t1> (hoje): <2>/<3>  +<4>", "[x] <t1> (hoy): <2>/<3>  +<4>"),
    ("[ ] <1> (today): <2>/<3>  +<4>", "[ ] <t1> (hoje): <2>/<3>  +<4>", "[ ] <t1> (hoy): <2>/<3>  +<4>"),
    ("[x] <1> (this week): <2>/<3>  +<4>", "[x] <t1> (nesta semana): <2>/<3>  +<4>", "[x] <t1> (esta semana): <2>/<3>  +<4>"),
    ("[ ] <1> (this week): <2>/<3>  +<4>", "[ ] <t1> (nesta semana): <2>/<3>  +<4>", "[ ] <t1> (esta semana): <2>/<3>  +<4>"),
    ("Rewards are cosmetic only. Botting doesn't count.",
     "As recompensas são só cosméticas. Jogar com bot não conta.",
     "Las recompensas son solo cosméticas. Jugar con bot no cuenta."),
    ("Next tier at <1> points: <2>", "Próximo grau com <1> pontos: <t2>", "Siguiente grado con <1> puntos: <t2>"),
    ("Season Path goal done: <1> (+<2> points, <3> total).",
     "Meta do Caminho da Temporada concluída: <t1> (+<2> pontos, <3> no total).",
     "Meta del Camino de la Temporada completada: <t1> (+<2> puntos, <3> en total)."),
    ('Season Path tier <1>: you earned the title "<2>".',
     'Caminho da Temporada, grau <1>: você ganhou o título "<2>".',
     'Camino de la Temporada, grado <1>: has ganado el título "<2>".'),
    ("Season Path tier <1>: <2> (in your store inbox).",
     "Caminho da Temporada, grau <1>: <t2> (na sua caixa de entrada da loja).",
     "Camino de la Temporada, grado <1>: <t2> (en tu buzón de la tienda)."),
    ("Season Path tier <1>: <2>.", "Caminho da Temporada, grau <1>: <t2>.", "Camino de la Temporada, grado <1>: <t2>."),
]
ITEMS += [("an indoor plant kit", "o item indoor plant kit", "el objeto indoor plant kit")]

# ---------------------------------------------------------------- !petition and !report
ROWS += [
    ('!petition <one sentence>: a bug, a wish, a complaint, or "breach: ..." for an exploit you found instead of using it. Three a day. The Arbiter reads them every week.',
     '!petition <uma frase>: um bug, um desejo, uma queixa, ou "breach: ..." para uma falha que você encontrou em vez de usá-la. Três por dia. O Arbiter as lê toda semana.',
     '!petition <una frase>: un error, un deseo, una queja, o "breach: ..." para un fallo que encontraste en vez de aprovecharlo. Tres al día. El Arbiter las lee cada semana.'),
    ("Three petitions a day. The ledger has the others.",
     "Três petições por dia. O livro já tem as outras.",
     "Tres peticiones al día. El libro ya tiene las otras."),
    ("Recorded.", "Registrado.", "Registrado."),
    ("Say: !report <name>, <what happened>   (for example: !report Bad Guy, kept blocking the cave)",
     "Diga: !report <nome>, <o que aconteceu>   (por exemplo: !report Bad Guy, ficou bloqueando a caverna)",
     "Di: !report <nombre>, <qué pasó>   (por ejemplo: !report Bad Guy, no dejaba de bloquear la cueva)"),
    ("One report a minute, please. Gamemasters read every one.",
     "Uma denúncia por minuto, por favor. Os gamemasters leem todas.",
     "Una denuncia por minuto, por favor. Los gamemasters las leen todas."),
    ("You have sent <1> reports this hour. Please wait before sending more.",
     "Você já enviou <1> denúncias nesta hora. Espere antes de enviar mais.",
     "Ya has enviado <1> denuncias en esta hora. Espera antes de enviar más."),
    ("Thank you. A gamemaster will read your report.",
     "Obrigado. Um gamemaster vai ler a sua denúncia.",
     "Gracias. Un gamemaster leerá tu denuncia."),
    ("Welcome! Say !rules to read the rules, and !report <name>, <what happened> if someone breaks them.",
     "Boas-vindas! Diga !rules para ler as regras, e !report <nome>, <o que aconteceu> se alguém as quebrar.",
     "¡Te damos la bienvenida! Di !rules para leer las reglas, y !report <nombre>, <qué pasó> si alguien las rompe."),
]

# ---------------------------------------------------------------- !pond
ROWS += [
    ("Stand inside a house to see its pond.", "Fique dentro de uma casa para ver o lago dela.", "Ponte dentro de una casa para ver su estanque."),
    ("This house has no fish pond. (Spire Manor has one on its roof garden.)",
     "Esta casa não tem lago de peixes. (A Spire Manor tem um no jardim do terraço.)",
     "Esta casa no tiene estanque de peces. (La Spire Manor tiene uno en el jardín de la azotea.)"),
    ("Only the owner stocks the pond.", "Só o dono coloca peixes no lago.", "Solo el dueño pone peces en el estanque."),
    ("You released 1 new kind of fish into your pond.",
     "Você soltou 1 novo tipo de peixe no seu lago.",
     "Soltaste 1 nuevo tipo de pez en tu estanque."),
    ("You released <1> new kinds of fish into your pond.",
     "Você soltou <1> novos tipos de peixe no seu lago.",
     "Soltaste <1> nuevos tipos de pez en tu estanque."),
    ("You collect 1 worm from the pond's edge.", "Você coleta 1 minhoca na beira do lago.", "Recoges 1 gusano a la orilla del estanque."),
    ("Your pond already has every kind you've caught.",
     "Seu lago já tem todos os tipos que você pescou.",
     "Tu estanque ya tiene todos los tipos que has pescado."),
    ("Only the owner collects bait.", "Só o dono recolhe a isca.", "Solo el dueño recoge el cebo."),
    ("The pond has no more bait today.", "O lago não tem mais isca hoje.", "El estanque no tiene más cebo hoy."),
    ("The pond of <1>", "O lago de <1>", "El estanque de <1>"),
    ("Owner: '!pond bait' once a day for worms.",
     "Dono: '!pond bait' uma vez por dia para receber minhocas.",
     "Dueño: '!pond bait' una vez al día para recibir lombrices."),
    ("Empty. The owner can '!pond stock' every fish kind they've caught.",
     "Vazio. O dono pode usar '!pond stock' para soltar todos os tipos de peixe que já pescou.",
     "Vacío. El dueño puede usar '!pond stock' para soltar todos los tipos de pez que ha pescado."),
    ("a sunken purse", "uma bolsa afundada", "una bolsa hundida"),
    ("a white pearl", "uma pérola branca", "una perla blanca"),
    ("a message in a bottle", "uma mensagem numa garrafa", "un mensaje en una botella"),
    ("old boots", "botas velhas", "botas viejas"),
]

# ---------------------------------------------------------------- !portal
ROWS += [
    ("You own no house, so there is no portal to set.",
     "Você não tem casa, então não há portal para definir.",
     "No tienes casa, así que no hay ningún portal que fijar."),
    ("Only the owner can set this house's portals.",
     "Só o dono pode definir os portais desta casa.",
     "Solo el dueño puede fijar los portales de esta casa."),
    ("This house has 1 portal: say !portal set 1.", "Esta casa tem 1 portal: diga !portal set 1.", "Esta casa tiene 1 portal: di !portal set 1."),
    ("This house has <1> portals: say !portal set 1 to <2>.",
     "Esta casa tem <1> portais: diga !portal set e um número de 1 a <2>.",
     "Esta casa tiene <1> portales: di !portal set y un número del 1 al <2>."),
    ("You can't set a portal in a fight.", "Você não pode definir um portal durante uma luta.", "No puedes fijar un portal en mitad de un combate."),
    ("A portal can't reach boss rooms, arenas, Contested ground or Deadzones.",
     "Um portal não alcança salas de chefe, arenas, terras Contested nem Deadzones.",
     "Un portal no llega a salas de jefe, arenas, tierras Contested ni Deadzones."),
    ("A portal can't reach the Arrival Yard.", "Um portal não alcança o Arrival Yard.", "Un portal no llega al Arrival Yard."),
    ("A portal can't reach into a party cave.", "Um portal não alcança o interior de uma caverna de grupo.", "Un portal no llega al interior de una cueva de grupo."),
    ("A portal can't reach into a labyrinth.", "Um portal não alcança o interior de um labirinto.", "Un portal no llega al interior de un laberinto."),
    ("Too close to a floor boss: a portal must stay 20 tiles from its door.",
     "Perto demais de um chefe de andar: um portal deve ficar a 20 quadrados da porta dele.",
     "Demasiado cerca de un jefe de piso: un portal debe quedar a 20 casillas de su puerta."),
    ("Secrets can't be portal targets.", "Segredos não podem ser destino de um portal.", "Los secretos no pueden ser destino de un portal."),
    ("Choose a spot outside of houses.", "Escolha um lugar fora de casas.", "Elige un lugar fuera de las casas."),
    ("Moving portal <1> now costs <2> gold (bank or backpack).",
     "Mover o portal <1> agora custa <2> de ouro (banco ou mochila).",
     "Mover el portal <1> ahora cuesta <2> de oro (banco o mochila)."),
]
ROWS += [   # what a move cost, then what the next one will
    (en + " " + n[0], pt + " " + n[1], es + " " + n[2])
    for n in (("Next move: free.", "Próxima mudança: grátis.", "Próximo cambio: gratis."),
              ("Next move: <4> gold.", "Próxima mudança: <4> de ouro.", "Próximo cambio: <4> de oro."))
    for en, pt, es in (
        ("Portal <1> of <2> set here (the first setting is free).",
         "Portal <1> de <2> definido aqui (a primeira vez é grátis).",
         "Portal <1> de <2> fijado aquí (la primera vez es gratis)."),
        ("Portal <1> of <2> moved here (a free move).",
         "Portal <1> de <2> movido para cá (uma mudança grátis).",
         "Portal <1> de <2> movido aquí (un cambio gratis)."),
        ("Portal <1> of <2> moved here (the free move a new floor gives).",
         "Portal <1> de <2> movido para cá (a mudança grátis que um novo andar dá).",
         "Portal <1> de <2> movido aquí (el cambio gratis que da un piso nuevo)."),
        ("Portal <1> of <2> moved here for <3> gold.",
         "Portal <1> de <2> movido para cá por <3> de ouro.",
         "Portal <1> de <2> movido aquí por <3> de oro."),
    )
]
ROWS += [
    ("Use the portals from inside the house. To point one here, its owner says !portal set <number>.",
     "Use os portais de dentro da casa. Para apontar um para cá, o dono diz !portal set <número>.",
     "Usa los portales desde dentro de la casa. Para apuntar uno aquí, su dueño dice !portal set <número>."),
    ("Which portal? Say !portal to see them.", "Qual portal? Diga !portal para vê-los.", "¿Qué portal? Di !portal para verlos."),
    ("Portal <1> is not set yet. The owner stands at the spot and says !portal set <2>.",
     "O portal <1> ainda não foi definido. O dono fica no lugar e diz !portal set <2>.",
     "El portal <1> aún no está fijado. El dueño se pone en el lugar y dice !portal set <2>."),
    ("Visitors on a tour can't use the portals.", "Visitantes numa visita não podem usar os portais.", "Los visitantes de una visita no pueden usar los portales."),
    ("You can't use a portal right after a fight.", "Você não pode usar um portal logo depois de uma luta.", "No puedes usar un portal justo después de un combate."),
    ("Only the owner and invited guests may use this portal.",
     "Só o dono e os convidados podem usar este portal.",
     "Solo el dueño y los invitados pueden usar este portal."),
    ("This house's portals take the first guest on its guest list; you are number <1>.",
     "Os portais desta casa aceitam só o primeiro convidado da lista; você é o número <1>.",
     "Los portales de esta casa aceptan solo al primer invitado de la lista; tú eres el número <1>."),
    ("This house's portals take the first <1> guests on its guest list; you are number <2>.",
     "Os portais desta casa aceitam os primeiros <1> convidados da lista; você é o número <2>.",
     "Los portales de esta casa aceptan a los primeros <1> invitados de la lista; tú eres el número <2>."),
    ("This portal leads to a floor you haven't reached yet.",
     "Este portal leva a um andar que você ainda não alcançou.",
     "Este portal lleva a un piso que aún no has alcanzado."),
    ("This portal leads to a hunting ground above your level.",
     "Este portal leva a um terreno de caça acima do seu nível.",
     "Este portal lleva a un terreno de caza por encima de tu nivel."),
    ("<1> - portals", "<1> - portais", "<1> - portales"),
    ("Portal <1>: not set - setting it is free", "Portal <1>: não definido - definir é grátis", "Portal <1>: sin fijar - fijarlo es gratis"),
    ("Portal <1>: not set - next move free", "Portal <1>: não definido - próxima mudança grátis", "Portal <1>: sin fijar - próximo cambio gratis"),
    ("Portal <1>: not set - next move <2> gold", "Portal <1>: não definido - próxima mudança: <2> de ouro", "Portal <1>: sin fijar - próximo cambio: <2> de oro"),
    ("Portal <1>: (<2>) - setting it is free", "Portal <1>: (<2>) - definir é grátis", "Portal <1>: (<2>) - fijarlo es gratis"),
    ("Portal <1>: (<2>) - next move free", "Portal <1>: (<2>) - próxima mudança grátis", "Portal <1>: (<2>) - próximo cambio gratis"),
    ("Portal <1>: (<2>) - next move <3> gold", "Portal <1>: (<2>) - próxima mudança: <3> de ouro", "Portal <1>: (<2>) - próximo cambio: <3> de oro"),
    ("Travel: !portal <number> (or step on its pad). The owner sets one by standing at the spot: !portal set <number>.",
     "Viajar: !portal <número> (ou pise na plataforma dele). O dono define um ficando no lugar: !portal set <número>.",
     "Viajar: !portal <número> (o pisa su plataforma). El dueño fija uno poniéndose en el lugar: !portal set <número>."),
    ("Guests: the first name on this house's guest list may use them, to floors they have reached.",
     "Convidados: só o primeiro nome da lista de convidados desta casa pode usá-los, para andares que já alcançou.",
     "Invitados: solo el primer nombre de la lista de invitados de esta casa puede usarlos, a pisos que ya ha alcanzado."),
    ("Guests: the first <1> names on this house's guest list may use them, to floors they have reached.",
     "Convidados: os primeiros <1> nomes da lista de convidados desta casa podem usá-los, para andares que já alcançaram.",
     "Invitados: los primeros <1> nombres de la lista de invitados de esta casa pueden usarlos, a pisos que ya han alcanzado."),
]

# ---------------------------------------------------------------- !private (a boss hall for one party) and !summon
ROWS += [
    ("Say !private at the top of a labyrinth, by the way into the boss hall.",
     "Diga !private no topo de um labirinto, junto à entrada do salão do chefe.",
     "Di !private en lo alto de un laberinto, junto a la entrada de la sala del jefe."),
    ("Only the party leader can open the private hall.",
     "Só o líder do grupo pode abrir o salão privado.",
     "Solo el líder del grupo puede abrir la sala privada."),
    ("<1> has no Stair Key: <2>", "<1> não tem a Stair Key: <t2>", "<1> no tiene la Stair Key: <t2>"),
    ("The private hall opens only after this floor has been cleared.",
     "O salão privado só se abre depois que este andar for vencido.",
     "La sala privada solo se abre después de que se haya superado este piso."),
    ("Another party is in the private hall. Try again soon.",
     "Outro grupo está no salão privado. Tente de novo em breve.",
     "Otro grupo está en la sala privada. Inténtalo de nuevo pronto."),
    ("Bring a party of 1 to <1>.", "Traga um grupo de 1 a <1>.", "Trae un grupo de 1 a <1>."),
    ("Your whole party must stand with you.", "Todo o seu grupo precisa estar com você.", "Todo tu grupo tiene que estar contigo."),
    ("<1> fought here less than 20 hours ago (<2> h left).",
     "<1> lutou aqui há menos de 20 horas (faltam <2> h).",
     "<1> luchó aquí hace menos de 20 horas (faltan <2> h)."),
    ("The private hall could not be prepared. Try again.",
     "Não foi possível preparar o salão privado. Tente de novo.",
     "No se pudo preparar la sala privada. Inténtalo de nuevo."),
    ("The private hall seals behind your party.",
     "O salão privado se fecha atrás do seu grupo.",
     "La sala privada se cierra tras tu grupo."),
    ("The hall holds <1> climbers at most.", "O salão comporta no máximo <1> escaladores.", "En la sala caben como máximo <1> escaladores."),
    ("Private victory! You may face this hall alone again in <1> hours.",
     "Vitória privada! Você poderá enfrentar este salão em privado de novo em <1> horas.",
     "¡Victoria privada! Podrás volver a enfrentar esta sala en privado dentro de <1> horas."),
    ("The Summoning Circle only works inside your own house.",
     "O Círculo de Invocação só funciona dentro da sua própria casa.",
     "El Círculo de Invocación solo funciona dentro de tu propia casa."),
    ("Only gold mansions, estates and Spire Manor have a Summoning Circle.",
     "Só mansões de ouro, propriedades e a Spire Manor têm um Círculo de Invocação.",
     "Solo las mansiones de oro, las fincas y la Spire Manor tienen un Círculo de Invocación."),
    ("Say !summon followed by the name of a boss you hold a sigil for.",
     "Diga !summon seguido do nome de um chefe de quem você tenha um sigilo.",
     "Di !summon seguido del nombre de un jefe del que tengas un sello."),
    ("You have no <1> sigil. Sigils come from defeating bosses.",
     "Você não tem um sigilo de <1>. Os sigilos vêm de derrotar chefes.",
     "No tienes un sello de <1>. Los sellos se consiguen derrotando jefes."),
    ("You fought this floor's boss privately less than 20 hours ago (<1> h left). A house never gives more kills than the open world.",
     "Você lutou com o chefe deste andar em privado há menos de 20 horas (faltam <1> h). Uma casa nunca dá mais abates do que o mundo aberto.",
     "Luchaste contra el jefe de este piso en privado hace menos de 20 horas (faltan <1> h). Una casa nunca da más muertes que el mundo abierto."),
    ("The Summoning Circle is not ready.", "O Círculo de Invocação não está pronto.", "El Círculo de Invocación no está listo."),
    ("A summoned boss is still in the arena. Try again soon.",
     "Um chefe invocado ainda está na arena. Tente de novo em breve.",
     "Un jefe invocado sigue en la arena. Inténtalo de nuevo pronto."),
    ("The circle arena is blocked. Try again soon.",
     "A arena do círculo está bloqueada. Tente de novo em breve.",
     "La arena del círculo está bloqueada. Inténtalo de nuevo pronto."),
]
ITEMS += [
    ("help defeat the Gate Hound in the Pass", "ajude a derrotar o Gate Hound no Pass", "ayuda a derrotar al Gate Hound en el Pass"),
    ("help defeat the Stonehorn Ram at the Old Watchtower",
     "ajude a derrotar o Stonehorn Ram na Old Watchtower",
     "ayuda a derrotar al Stonehorn Ram en la Old Watchtower"),
    ("finish Hunter Brannoch's Iron for the Stair",
     "conclua a missão Iron for the Stair, de Hunter Brannoch",
     "completa la misión Iron for the Stair, de Hunter Brannoch"),
]

# ---------------------------------------------------------------- !pvp
ROWS += [
    ("You are level <1>. Protection ends at level <2>, so other players can fight you outside town.",
     "Você está no nível <1>. A proteção acaba no nível <2>, então outros jogadores podem lutar com você fora da cidade.",
     "Eres de nivel <1>. La protección termina en el nivel <2>, así que otros jugadores pueden luchar contra ti fuera del pueblo."),
    ("You chose to fight: other players can attack you and you can attack them, although you are below level <1>. Say !pvp safe to be protected again.",
     "Você escolheu lutar: outros jogadores podem atacar você e você pode atacá-los, mesmo estando abaixo do nível <1>. Diga !pvp safe para voltar a ficar protegido.",
     "Elegiste luchar: otros jugadores pueden atacarte y tú puedes atacarlos, aunque estés por debajo del nivel <1>. Di !pvp safe para volver a estar protegido."),
    ("You are protected: below level <1> nobody can attack you and you can't attack anyone. From level 10 you may say !pvp fight to give that up.",
     "Você está protegido: abaixo do nível <1> ninguém pode atacar você e você não pode atacar ninguém. A partir do nível 10, você pode dizer !pvp fight para abrir mão disso.",
     "Estás protegido: por debajo del nivel <1> nadie puede atacarte y tú no puedes atacar a nadie. Desde el nivel 10 puedes decir !pvp fight para renunciar a eso."),
    ("(You can change this again in 1 hour.)", "(Você pode mudar isso de novo em 1 hora.)", "(Puedes volver a cambiarlo en 1 hora.)"),
    ("(You can change this again in <1> hours.)", "(Você pode mudar isso de novo em <1> horas.)", "(Puedes volver a cambiarlo en <1> horas.)"),
    ("Say !pvp, !pvp fight or !pvp safe.", "Diga !pvp, !pvp fight ou !pvp safe.", "Di !pvp, !pvp fight o !pvp safe."),
    ("You are past the protected levels already.",
     "Você já passou dos níveis protegidos.",
     "Ya has pasado los niveles protegidos."),
    ("You changed this recently. Try again in 1 hour.",
     "Você mudou isso há pouco. Tente de novo em 1 hora.",
     "Cambiaste esto hace poco. Inténtalo de nuevo en 1 hora."),
    ("You changed this recently. Try again in <1> hours.",
     "Você mudou isso há pouco. Tente de novo em <1> horas.",
     "Cambiaste esto hace poco. Inténtalo de nuevo en <1> horas."),
    ("You can choose to fight from level 10.", "Você pode escolher lutar a partir do nível 10.", "Puedes elegir luchar desde el nivel 10."),
    ("You already chose to fight.", "Você já escolheu lutar.", "Ya elegiste luchar."),
    ("You chose to fight. Other players can now attack you outside town, and you them. This holds for at least 24 hours.",
     "Você escolheu lutar. Agora outros jogadores podem atacar você fora da cidade, e você a eles. Isso vale por pelo menos 24 horas.",
     "Elegiste luchar. Ahora otros jugadores pueden atacarte fuera del pueblo, y tú a ellos. Esto vale durante al menos 24 horas."),
    ("You are already protected.", "Você já está protegido.", "Ya estás protegido."),
    ("Not while you carry a skull. Let it fade first.",
     "Não enquanto você carrega uma caveira. Deixe-a sumir primeiro.",
     "No mientras lleves una calavera. Deja que desaparezca primero."),
    ("Not in the middle of a fight. Wait until the fight is over.",
     "Não no meio de uma luta. Espere a luta acabar.",
     "No en mitad de un combate. Espera a que termine."),
    ("You are protected again until level <1>. This holds for at least 24 hours.",
     "Você está protegido de novo até o nível <1>. Isso vale por pelo menos 24 horas.",
     "Vuelves a estar protegido hasta el nivel <1>. Esto vale durante al menos 24 horas."),
]

# ---------------------------------------------------------------- !rules
ROWS += [
    ("Spirebound rules, in short:", "As regras de Spirebound, em resumo:", "Las reglas de Spirebound, en resumen:"),
    ("- Be decent in public chat: no slurs, no threats, no spam. The chat filter blocks the worst words in English, Portuguese and Spanish.",
     "- Seja respeitoso no chat público: sem insultos, sem ameaças, sem spam. O filtro do chat bloqueia as piores palavras em inglês, português e espanhol.",
     "- Sé respetuoso en el chat público: sin insultos, sin amenazas, sin spam. El filtro del chat bloquea las peores palabras en inglés, portugués y español."),
    ("- Player killing is part of the game where the zones allow it; hunting newcomers again and again is not, and the skull and bounty rules punish it.",
     "- Matar jogadores faz parte do jogo onde as zonas permitem; caçar novatos repetidamente não faz, e as regras de caveiras e recompensas punem isso.",
     "- Matar jugadores es parte del juego donde las zonas lo permiten; cazar novatos una y otra vez no lo es, y las reglas de calaveras y recompensas lo castigan."),
    ("- Only the cavebot built into the Spirebound client is allowed. Third-party bots and macros are cheating.",
     "- Só o cavebot embutido no cliente do Spirebound é permitido. Bots e macros de terceiros são trapaça.",
     "- Solo se permite el cavebot integrado en el cliente de Spirebound. Los bots y macros de terceros son trampa."),
    ("- Bugs: report them with !report, never use them for gain.",
     "- Bugs: relate-os com !report, nunca os use em proveito próprio.",
     "- Errores: infórmalos con !report, nunca los uses en tu beneficio."),
    ("- No selling characters, items or gold for real money.",
     "- Nada de vender personagens, itens ou ouro por dinheiro real.",
     "- Nada de vender personajes, objetos ni oro por dinero real."),
    ("- Report a player: say !report <name>, <what happened>. A gamemaster reads every report.",
     "- Denunciar um jogador: diga !report <nome>, <o que aconteceu>. Um gamemaster lê todas as denúncias.",
     "- Denunciar a un jugador: di !report <nombre>, <qué pasó>. Un gamemaster lee todas las denuncias."),
    ("What happens to rule breakers:", "O que acontece com quem quebra as regras:", "Qué les pasa a quienes rompen las reglas:"),
    ("1. A warning from a gamemaster.", "1. Uma advertência de um gamemaster.", "1. Una advertencia de un gamemaster."),
    ("2. A mute: 1 hour, then 24 hours, then 7 days.",
     "2. Silenciamento: 1 hora, depois 24 horas, depois 7 dias.",
     "2. Silencio: 1 hora, luego 24 horas, luego 7 días."),
    ("3. A ban of the character: 1 day, then 7 days.",
     "3. Banimento do personagem: 1 dia, depois 7 dias.",
     "3. Baneo del personaje: 1 día, luego 7 días."),
    ("4. A ban of the account: 30 days.", "4. Banimento da conta: 30 dias.", "4. Baneo de la cuenta: 30 días."),
    ("5. A permanent ban. Cheating with third-party bots, selling accounts or gold for money, or abusing a bug for gain skips straight to step 3 or 5.",
     "5. Banimento permanente. Trapacear com bots de terceiros, vender contas ou ouro por dinheiro ou abusar de um bug em proveito próprio leva direto ao passo 3 ou 5.",
     "5. Baneo permanente. Hacer trampas con bots de terceros, vender cuentas u oro por dinero o abusar de un error en tu beneficio lleva directamente al paso 3 o 5."),
]

# ---------------------------------------------------------------- !service (names, slots, chests, moving house)
ROWS += [
    ("Your account's services (buy more in the Spire Shop):",
     "Serviços da sua conta (compre mais na Spire Shop):",
     "Servicios de tu cuenta (compra más en la Spire Shop):"),
    ("!service name <New Name> | sex | face <n> | slot | chest | guildname <Name> | move <house name>",
     "!service name <Novo Nome> | sex | face <n> | slot | chest | guildname <Nome> | move <nome da casa>",
     "!service name <Nuevo Nombre> | sex | face <n> | slot | chest | guildname <Nombre> | move <nombre de la casa>"),
    ("From now on you are <1>. You will be logged out for a moment while the tower writes your new name; log in again as <2>. Your old name is held for your account for 30 days.",
     "De agora em diante você é <1>. Você será desconectado por um momento enquanto a torre escreve o seu novo nome; entre de novo como <2>. Seu nome antigo fica reservado para a sua conta por 30 dias.",
     "Desde ahora eres <1>. Se te desconectará un momento mientras la torre escribe tu nuevo nombre; vuelve a entrar como <2>. Tu nombre anterior queda reservado para tu cuenta durante 30 días."),
    ("Done: your character is now male.", "Pronto: seu personagem agora é homem.", "Listo: tu personaje ahora es hombre."),
    ("Done: your character is now female.", "Pronto: seu personagem agora é mulher.", "Listo: tu personaje ahora es mujer."),
    ("Done: face <1> of your class.", "Pronto: rosto <1> da sua classe.", "Listo: rostro <1> de tu clase."),
    ("Your account can now hold <1> characters. Make one on the website.",
     "Sua conta agora pode ter <1> personagens. Crie um no site.",
     "Tu cuenta ahora puede tener <1> personajes. Crea uno en la web."),
    ("A new storage chest stands in your depot. It stays there: storage only.",
     "Um novo baú está no seu depósito. Ele fica lá: só para guardar coisas.",
     "Hay un nuevo cofre en tu depósito. Se queda allí: solo sirve para guardar cosas."),
    ("Your guild is now called <1>. Everyone sees the new name once every member has logged out and in again.",
     "Sua guilda agora se chama <1>. Todos verão o novo nome quando todos os membros tiverem saído e entrado de novo.",
     "Tu gremio ahora se llama <1>. Todos verán el nuevo nombre cuando todos los miembros hayan salido y vuelto a entrar."),
    ("You moved to <1>. <2> of your things were carried in; <3> more wait in your depot inbox.",
     "Você se mudou para <1>. <2> das suas coisas foram levadas para dentro; mais <3> esperam na caixa de entrada do seu depósito.",
     "Te mudaste a <1>. <2> de tus cosas se llevaron adentro; <3> más esperan en el buzón de tu depósito."),
    ("You moved to <1>. <2> of your things were carried in.",
     "Você se mudou para <1>. <2> das suas coisas foram levadas para dentro.",
     "Te mudaste a <1>. <2> de tus cosas se llevaron adentro."),
    ("Your staff wait for you to place them again (!staff place).",
     "Seus empregados esperam que você os coloque de novo (!staff place).",
     "Tu personal espera a que lo coloques de nuevo (!staff place)."),
    ("The character name must be 3 to 20 letters, each word starting with a capital (e.g. Mira or Tom Reed).",
     "O nome do personagem deve ter de 3 a 20 letras, cada palavra começando com maiúscula (por exemplo, Mira ou Tom Reed).",
     "El nombre del personaje debe tener de 3 a 20 letras, y cada palabra debe empezar con mayúscula (por ejemplo, Mira o Tom Reed)."),
    ("Each word of the name needs at least two letters.",
     "Cada palavra do nome precisa de pelo menos duas letras.",
     "Cada palabra del nombre necesita al menos dos letras."),
    ("The same letter three times in a row is not allowed in a name.",
     "A mesma letra três vezes seguidas não é permitida num nome.",
     "No se permite la misma letra tres veces seguidas en un nombre."),
    ("That name is not allowed: it looks like a staff title (GM, Admin, Tutor...).",
     "Esse nome não é permitido: parece um título da equipe (GM, Admin, Tutor...).",
     "Ese nombre no está permitido: parece un título del equipo (GM, Admin, Tutor...)."),
    ("That does not look like a name. Each word needs a vowel.",
     "Isso não parece um nome. Cada palavra precisa de uma vogal.",
     "Eso no parece un nombre. Cada palabra necesita una vocal."),
    ("That name is not allowed: it contains a rude word. Please pick another.",
     "Esse nome não é permitido: contém um palavrão. Escolha outro.",
     "Ese nombre no está permitido: contiene una palabrota. Elige otro."),
    ("That name belongs to another game or its world. Please pick a name of your own.",
     "Esse nome pertence a outro jogo ou ao mundo dele. Escolha um nome só seu.",
     "Ese nombre pertenece a otro juego o a su mundo. Elige un nombre propio."),
    ("That name is too close to a name from another game. Please pick a name of your own.",
     "Esse nome é parecido demais com um nome de outro jogo. Escolha um nome só seu.",
     "Ese nombre se parece demasiado a un nombre de otro juego. Elige un nombre propio."),
    ("That is the name of someone (or something) in the tower. Please pick a name of your own.",
     "Esse é o nome de alguém (ou de algo) na torre. Escolha um nome só seu.",
     "Ese es el nombre de alguien (o de algo) en la torre. Elige un nombre propio."),
    ("That name belongs to one of the tower's people. Please pick a name of your own.",
     "Esse nome pertence a alguém do povo da torre. Escolha um nome só seu.",
     "Ese nombre pertenece a alguien de la torre. Elige un nombre propio."),
    ("That is already your name.", "Esse já é o seu nome.", "Ese ya es tu nombre."),
    ("That name was given up less than 30 days ago and is still held for its old owner.",
     "Esse nome foi abandonado há menos de 30 dias e ainda está reservado para o antigo dono.",
     "Ese nombre se abandonó hace menos de 30 días y sigue reservado para su antiguo dueño."),
    ("That name is already taken.", "Esse nome já está em uso.", "Ese nombre ya está en uso."),
    ("Pick your class first: faces belong to a class's outfit.",
     "Escolha a sua classe primeiro: os rostos pertencem ao traje de uma classe.",
     "Elige primero tu clase: los rostros pertenecen al atuendo de una clase."),
    ("Say !service face <1-<1>>. Your class has 1 face to pick from.",
     "Diga !service face <1-<1>>. Sua classe tem 1 rosto para escolher.",
     "Di !service face <1-<1>>. Tu clase tiene 1 rostro para elegir."),
    ("Say !service face <1-<1>>. Your class has <2> faces to pick from.",
     "Diga !service face <1-<1>>. Sua classe tem <2> rostos para escolher.",
     "Di !service face <1-<1>>. Tu clase tiene <2> rostros para elegir."),
    ("Your account has no name change. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhuma troca de nome. Compre uma com !shop buy <1>.",
     "Tu cuenta no tiene ningún cambio de nombre. Compra uno con !shop buy <1>."),
    ("Your account has no change of sex. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhuma troca de sexo. Compre uma com !shop buy <1>.",
     "Tu cuenta no tiene ningún cambio de sexo. Compra uno con !shop buy <1>."),
    ("Your account has no new face. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhum rosto novo. Compre um com !shop buy <1>.",
     "Tu cuenta no tiene ningún rostro nuevo. Compra uno con !shop buy <1>."),
    ("Your account has no extra character slot. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhuma vaga extra de personagem. Compre uma com !shop buy <1>.",
     "Tu cuenta no tiene ningún espacio extra de personaje. Compra uno con !shop buy <1>."),
    ("Your account has no extra depot chest. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhum baú extra de depósito. Compre um com !shop buy <1>.",
     "Tu cuenta no tiene ningún cofre extra de depósito. Compra uno con !shop buy <1>."),
    ("Your account has no guild name change. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhuma troca de nome de guilda. Compre uma com !shop buy <1>.",
     "Tu cuenta no tiene ningún cambio de nombre de gremio. Compra uno con !shop buy <1>."),
    ("Your account has no house move. Buy one with !shop buy <1>.",
     "Sua conta não tem nenhuma mudança de casa. Compre uma com !shop buy <1>.",
     "Tu cuenta no tiene ninguna mudanza de casa. Compra una con !shop buy <1>."),
    ("Your account already has four extra character slots, the most there can be.",
     "Sua conta já tem quatro vagas extras de personagem, o máximo possível.",
     "Tu cuenta ya tiene cuatro espacios extra de personaje, el máximo posible."),
    ("Your account already has five extra depot chests, the most there can be.",
     "Sua conta já tem cinco baús extras de depósito, o máximo possível.",
     "Tu cuenta ya tiene cinco cofres extra de depósito, el máximo posible."),
    ("Your depot could not be opened; try again at a depot.",
     "Não foi possível abrir o seu depósito; tente de novo num depósito.",
     "No se pudo abrir tu depósito; inténtalo de nuevo en un depósito."),
    ("Only the guild's leader can rename it.", "Só o líder da guilda pode mudar o nome dela.", "Solo el líder del gremio puede cambiarle el nombre."),
    ("A guild name is 3 to 29 letters (spaces and ' allowed).",
     "O nome de uma guilda tem de 3 a 29 letras (espaços e ' são permitidos).",
     "El nombre de un gremio tiene de 3 a 29 letras (se permiten espacios y ')."),
    ("Each word of a guild name starts with a capital (of, the and and may stay small).",
     "Cada palavra do nome de uma guilda começa com maiúscula (of, the e and podem ficar em minúscula).",
     "Cada palabra del nombre de un gremio empieza con mayúscula (of, the y and pueden ir en minúscula)."),
    ("That guild name looks like a staff title.", "Esse nome de guilda parece um título da equipe.", "Ese nombre de gremio parece un título del equipo."),
    ("That guild name contains a rude word.", "Esse nome de guilda contém um palavrão.", "Ese nombre de gremio contiene una palabrota."),
    ("That guild name belongs to another game or its world.",
     "Esse nome de guilda pertence a outro jogo ou ao mundo dele.",
     "Ese nombre de gremio pertenece a otro juego o a su mundo."),
    ("A guild already has that name.", "Já existe uma guilda com esse nome.", "Ya hay un gremio con ese nombre."),
    ("You own no gold house to move from.", "Você não tem uma casa de ouro da qual se mudar.", "No tienes una casa de oro desde la que mudarte."),
    ("There is no house called <1>.", "Não há nenhuma casa chamada <1>.", "No hay ninguna casa llamada <1>."),
    ("That is your house already.", "Essa já é a sua casa.", "Esa ya es tu casa."),
    ("House moving is for gold houses (paid houses move their own way).",
     "A mudança de casa é para casas de ouro (as casas pagas mudam de outro jeito).",
     "La mudanza es para casas de oro (las casas de pago se mudan a su manera)."),
    ("You can only move to another gold house.", "Você só pode se mudar para outra casa de ouro.", "Solo puedes mudarte a otra casa de oro."),
    ("That house already has an owner.", "Essa casa já tem dono.", "Esa casa ya tiene dueño."),
    ("You can only move to the same kind of house on the same floor.",
     "Você só pode se mudar para uma casa do mesmo tipo no mesmo andar.",
     "Solo puedes mudarte a una casa del mismo tipo en el mismo piso."),
    ("That house is dearer than yours: house moving swaps for an equal house (at most 10% dearer).",
     "Essa casa é mais cara que a sua: a mudança troca por uma casa equivalente (no máximo 10% mais cara).",
     "Esa casa es más cara que la tuya: la mudanza cambia por una casa equivalente (como máximo un 10% más cara)."),
    ("A Spire depot chest is storage only: it stays in your depot.",
     "Um baú de depósito da Spire serve só para guardar coisas: ele fica no seu depósito.",
     "Un cofre de depósito de la Spire solo sirve para guardar cosas: se queda en tu depósito."),
]

# ---------------------------------------------------------------- !shop (the Spire Shop, its tokens and gifts)
_WARES = [   # shop entries that are plain descriptions, not names (the looks and the furniture keep their English names)
    ("a mannequin that wears one of your outfits", "um manequim que veste um dos seus trajes", "un maniquí que lleva uno de tus atuendos"),
    ("a trophy stand for a boss trophy you earned", "um suporte para um troféu de chefe que você ganhou", "un soporte para un trofeo de jefe que ganaste"),
    ("a wall and floor style for one room", "um estilo de parede e piso para um cômodo", "un estilo de pared y suelo para una habitación"),
    ("an aquarium that shows fish you have caught", "um aquário que mostra peixes que você pescou", "un acuario que muestra peces que has pescado"),
    ("a mounted fish plaque", "uma placa com um peixe montado", "una placa con un pez disecado"),
    ("a Cook for your kitchen", "um cozinheiro para a sua cozinha", "un cocinero para tu cocina"),
    ("a Doorkeeper", "um porteiro", "un portero"),
    ("a Bard", "um bardo", "un bardo"),
    ("a Gardener", "um jardineiro", "un jardinero"),
    ("staff livery", "uniforme para os empregados", "uniforme para el personal"),
    ("a name change", "uma troca de nome", "un cambio de nombre"),
    ("a change of sex", "uma troca de sexo", "un cambio de sexo"),
    ("a new face", "um rosto novo", "un rostro nuevo"),
    ("an extra character slot", "uma vaga extra de personagem", "un espacio extra de personaje"),
    ("an extra depot chest", "um baú extra de depósito", "un cofre extra de depósito"),
    ("a guild name change", "uma troca de nome de guilda", "un cambio de nombre de gremio"),
    ("house moving", "uma mudança de casa", "una mudanza de casa"),
    ("the Climber's starter set (weapon and armour for your class, levels 1-15)",
     "o conjunto inicial do Escalador (arma e armadura para a sua classe, níveis 1-15)",
     "el conjunto inicial del Escalador (arma y armadura para tu clase, niveles 1-15)"),
    ("a Mastery Respec Scroll (choose your style again)",
     "um Mastery Respec Scroll (escolha o seu estilo de novo)",
     "un Mastery Respec Scroll (elige tu estilo de nuevo)"),
    ("a weathered granite gravestone", "uma lápide de granito desgastado", "una lápida de granito desgastado"),
    ("a black marble gravestone", "uma lápide de mármore negro", "una lápida de mármol negro"),
    ("a white stone gravestone with gilt letters", "uma lápide de pedra branca com letras douradas", "una lápida de piedra blanca con letras doradas"),
    ("an epitaph in your own words", "um epitáfio com as suas próprias palavras", "un epitafio con tus propias palabras"),
    ("a candle ring that burns for one season", "um círculo de velas que arde por uma temporada", "un círculo de velas que arde durante una temporada"),
    ("a small statue of the character in its last outfit",
     "uma pequena estátua do personagem com o seu último traje",
     "una pequeña estatua del personaje con su último atuendo"),
    ("a guild banner (a field, a border and an emblem)",
     "um estandarte de guilda (um campo, uma borda e um emblema)",
     "un estandarte de gremio (un campo, un borde y un emblema)"),
    ("a banner emblem pack", "um pacote de emblemas para estandarte", "un paquete de emblemas para estandarte"),
    ("an outfit for your cook", "um traje para o seu cozinheiro", "un atuendo para tu cocinero"),
    ("an outfit for your doorkeeper", "um traje para o seu porteiro", "un atuendo para tu portero"),
    ("an outfit for your bard", "um traje para o seu bardo", "un atuendo para tu bardo"),
    ("an outfit for your gardener", "um traje para o seu jardineiro", "un atuendo para tu jardinero"),
    ("a house cat that wanders your house", "um gato que passeia pela sua casa", "un gato que se pasea por tu casa"),
    ("a house hound that wanders your house", "um cão que passeia pela sua casa", "un perro que se pasea por tu casa"),
    ("a house owl that wanders your house", "uma coruja que passeia pela sua casa", "un búho que se pasea por tu casa"),
    ("the whole First Ascent set (all four, 20% off)", "o conjunto First Ascent completo (os quatro, com 20% de desconto)",
     "el conjunto First Ascent completo (los cuatro, con un 20% de descuento)"),
    ("a First Ascent summit flag for the house", "uma bandeira de cume First Ascent para a casa", "una bandera de cumbre First Ascent para la casa"),
    ("the title Patron and a Patron chat emblem", "o título Patron e um emblema de chat Patron", "el título Patron y un emblema de chat Patron"),
    ("a statue plinth with your name in Hearthgate's square for one season",
     "um pedestal de estátua com o seu nome na praça de Hearthgate por uma temporada",
     "un pedestal de estatua con tu nombre en la plaza de Hearthgate durante una temporada"),
    ("the deed to Spire Manor (Hearthgate)", "a escritura de Spire Manor (Hearthgate)", "la escritura de Spire Manor (Hearthgate)"),
    ("the deed to Hornwater Manor (Floor 2's Spire Manor, Highrest)", "a escritura de Hornwater Manor (o Spire Manor do Andar 2, Highrest)",
     "la escritura de Hornwater Manor (el Spire Manor del Piso 2, Highrest)"),
    ("a Spire Siege castle skin in your colours", "um visual do castelo do Cerco nas suas cores", "un aspecto del castillo del Asedio con tus colores"),
]
ITEMS += _WARES
ITEMS += [("<1> (for a mount you tamed)", "<1> (para uma montaria que você domou)", "<1> (para una montura que domaste)")]
ITEMS += [
    ("the deed to <1> (<2>, garden estate)", "a escritura de <1> (<2>, propriedade com jardim)", "la escritura de <1> (<2>, finca con jardín)"),
    ("the deed to <1> (<2>, town estate)", "a escritura de <1> (<2>, propriedade na cidade)", "la escritura de <1> (<2>, finca en el pueblo)"),
    ("the deed to <1> (<2>, grand estate)", "a escritura de <1> (<2>, grande propriedade)", "la escritura de <1> (<2>, gran finca)"),
    ("the Music Room set", "o conjunto de cômodo Music Room", "el conjunto de habitación Music Room"),
    ("the <1> room set", "o conjunto de cômodo <1>", "el conjunto de habitación <1>"),
    ("an antler rack", "o item antler rack", "el objeto antler rack"),   # furniture keeps its name, like the older "a <1>"
    ("the <1> outfit", "traje <1>", "atuendo <1>"), ("the <1> mount", "montaria <1>", "montura <1>"),
    ("First Ascent climbing leathers (rope and pitons) outfit", "traje de escalada First Ascent (corda e pitões)",
     "atuendo de escalada First Ascent (cuerda y pitones)"),
    ("First Ascent mountain goat mount", "montaria de cabra-montesa First Ascent", "montura de cabra montés First Ascent"),
]
ITEMS += [("%s: %s" % (a[0], b[0]), "%s: %s" % (a[1], b[1]), "%s: %s" % (a[2], b[2])) for a, group in (   # "Name colour: amber"
    (("Name colour", "Cor do nome", "Color del nombre"),
     (("amber", "âmbar", "ámbar"), ("rose", "rosa", "rosa"), ("sage", "sálvia", "salvia"), ("sky", "azul-celeste", "azul cielo"),
      ("lilac", "lilás", "lila"), ("pearl", "pérola", "perla"), ("copper", "cobre", "cobre"), ("mint", "menta", "menta"))),
    (("Title frame", "Moldura do título", "Marco del título"),
     (("gilt", "dourada", "dorado"), ("silver", "prateada", "plateado"), ("ivy", "de hera", "de hiedra"))),
    (("Chat emblem", "Emblema de chat", "Emblema de chat"),
     (("lantern", "lanterna", "farol"), ("sword", "espada", "espada"), ("tower", "torre", "torre"), ("star", "estrela", "estrella"))),
    (("Website profile theme", "Tema do perfil no site", "Tema del perfil en la web"),
     (("dawn", "amanhecer", "amanecer"), ("dusk", "crepúsculo", "crepúsculo"), ("parchment", "pergaminho", "pergamino"))),
    (("Rod look", "Visual da vara de pesca", "Aspecto de la caña"), (("glowing", "brilhante", "brillante"), ("carved", "entalhado", "tallado"))),
    (("Bobber effect", "Efeito da boia", "Efecto del flotador"),
     (("a tiny lantern", "uma lanterninha", "un farolillo"), ("a falling star", "uma estrela cadente", "una estrella fugaz"))),
    (("Finisher", "Golpe final", "Golpe final"),
     (("shattering glass", "vidro estilhaçado", "cristal hecho añicos"), ("a lightning fork", "um raio bifurcado", "un rayo bifurcado"),
      ("a bloom of petals", "uma explosão de pétalas", "una explosión de pétalos"))),
    (("Level-up", "Subida de nível", "Subida de nivel"),
     (("a pillar of light", "uma coluna de luz", "una columna de luz"), ("a ring of banners", "um círculo de estandartes", "un círculo de estandartes"),
      ("a shower of coins", "uma chuva de moedas", "una lluvia de monedas"))),
) for b in group]
ITEMS += [("<1> outfit", "traje <1>", "atuendo <1>"), ("<1> mount", "montaria <1>", "montura <1>")]
# how many of each service or gravestone piece an account still holds ("a name change: 1")
ROWS += [("%s: <1>" % en, "%s: <1>" % pt, "%s: <1>" % es) for en, pt, es in _WARES]
ROWS += [("  %s: <1>" % en, "  %s: <1>" % pt, "  %s: <1>" % es) for en, pt, es in _WARES if "gravestone" in en or "epitaph" in en or "candle" in en or "statue" in en]
ROWS += [("-- %s --" % en, "-- %s --" % pt, "-- %s --" % es) for en, pt, es in (
    ("Outfits", "Trajes", "Atuendos"), ("Mounts", "Montarias", "Monturas"), ("Tack", "Arreios", "Arreos"), ("Wings", "Asas", "Alas"),
    ("Auras", "Auras", "Auras"), ("Trails", "Rastros", "Estelas"), ("Effects", "Efeitos", "Efectos"),
    ("Name and identity", "Nome e identidade", "Nombre e identidad"), ("Fishing", "Pesca", "Pesca"),
    ("House pieces", "Peças para a casa", "Piezas para la casa"), ("Room sets", "Conjuntos de cômodo", "Conjuntos de habitación"),
    ("House staff", "Empregados da casa", "Personal de la casa"), ("Houses", "Casas", "Casas"), ("Services", "Serviços", "Servicios"),
    ("Death Game memorials", "Memoriais do Jogo da Morte", "Memoriales del Juego de la Muerte"), ("Guilds", "Guildas", "Gremios"),
    ("This season only", "Só nesta temporada", "Solo esta temporada"),
    ("Supporter rewards (given, never sold)", "Recompensas de apoiador (dadas, nunca vendidas)", "Recompensas de colaborador (se dan, nunca se venden)"))]
_YOURS = ("It belongs to your account: every character on it can live there. Say !house inside to see what it can do.",
          "Ela pertence à sua conta: todos os personagens dela podem morar lá. Diga !house lá dentro para ver o que ela pode fazer.",
          "Pertenece a tu cuenta: todos sus personajes pueden vivir allí. Di !house dentro para ver lo que puede hacer.")
ROWS += [   # a bought house: a whole sentence for each way of getting it (with its price first), then the same two for all
    (en + " " + _YOURS[0], pt + " " + _YOURS[1], es + " " + _YOURS[2]) for en, pt, es in (
        ("You bought <1> for <2> Spire Coins.", "Você comprou <1> por <2> Spire Coins.", "Compraste <1> por <2> Spire Coins."),
        ("You bought <1>.", "Você comprou <1>.", "Compraste <1>."),
        ("You traded up to <1> for <2> Spire Coins.", "Você trocou de casa: agora tem <1>, por <2> Spire Coins.",
         "Cambiaste de casa: ahora tienes <1>, por <2> Spire Coins."),
        ("You traded up to <1>.", "Você trocou de casa: agora tem <1>.", "Cambiaste de casa: ahora tienes <1>."),
        ("Your deed buys you <1> for <2> Spire Coins.", "Sua escritura lhe dá <1> por <2> Spire Coins.", "Tu escritura te da <1> por <2> Spire Coins."),
        ("Your deed buys you <1>.", "Sua escritura lhe dá <1>.", "Tu escritura te da <1>."),
        ("Your estate moves, free this once, to <1> for <2> Spire Coins.",
         "Sua propriedade se muda, grátis só desta vez, para <1> por <2> Spire Coins.",
         "Tu finca se muda, gratis solo por esta vez, a <1> por <2> Spire Coins."),
        ("Your estate moves, free this once, to <1>.", "Sua propriedade se muda, grátis só desta vez, para <1>.",
         "Tu finca se muda, gratis solo por esta vez, a <1>."),
    )
]
_WARE_ROWS = [   # lines that name something bought: a plain description is translated (<t>), a name stays as it is
    ("Your backpack is full: <1> was put in your Store Inbox (the box in your equipment).",
     "Sua mochila está cheia; na sua caixa de entrada da loja (a caixa no seu equipamento): <1>.",
     "Tu mochila está llena; en tu buzón de la tienda (la caja de tu equipo): <1>."),
    ("You bought <1> as a gift for <2>. They wait for them at their next login.",
     "Você comprou um presente para <2>: <1>. Ele espera pelo próximo login do personagem.",
     "Compraste un regalo para <2>: <1>. Espera a la próxima conexión del personaje."),
    ("You bought <1> as a gift for <2>. It waits for them at their next login.",
     "Você comprou um presente para <2>: <1>. Ele espera pelo próximo login do personagem.",
     "Compraste un regalo para <2>: <1>. Espera a la próxima conexión del personaje."),
    ("You bought <1> as a gift for <2>.", "Você comprou um presente para <2>: <1>.", "Compraste un regalo para <2>: <1>."),
    ("You bought <1>. It is in your Store Inbox (the box in your equipment).",
     "Você comprou: <1>. Está na sua caixa de entrada da loja (a caixa no seu equipamento).",
     "Compraste: <1>. Está en tu buzón de la tienda (la caja de tu equipo)."),
    ("You bought <1>. It is kept on your account until you use it.",
     "Você comprou: <1>. Fica guardado na sua conta até você usar.",
     "Compraste: <1>. Se guarda en tu cuenta hasta que lo uses."),
    ("You bought <1>. They are in your Store Inbox (the box in your equipment).",
     "Você comprou: <1>. Está na sua caixa de entrada da loja (a caixa no seu equipamento).",
     "Compraste: <1>. Está en tu buzón de la tienda (la caja de tu equipo)."),
    ("Your account already has <1>: they are kept for good.",
     "Sua conta já tem isto para sempre: <1>.",
     "Tu cuenta ya tiene esto para siempre: <1>."),
    ("<1> are now your account's for good: every character on it, every season. (Its art is still being made: it appears the day it is ready.)",
     "Agora é da sua conta para sempre, em todos os personagens e todas as temporadas: <1>. (A arte ainda está sendo feita: aparece no dia em que ficar pronta.)",
     "Ahora es de tu cuenta para siempre, en todos los personajes y todas las temporadas: <1>. (El arte aún se está haciendo: aparece el día en que esté listo.)"),
    ("<1> are now your account's for good: every character on it, every season.",
     "Agora é da sua conta para sempre, em todos os personagens e todas as temporadas: <1>.",
     "Ahora es de tu cuenta para siempre, en todos los personajes y todas las temporadas: <1>."),
    ("Your account already has <1>: it is kept for good.",
     "Sua conta já tem isto para sempre: <1>.",
     "Tu cuenta ya tiene esto para siempre: <1>."),
    ('A gift from <2>: <1>, in your Store Inbox. "<3>"',
     'Um presente de <2>: <1>, na sua caixa de entrada da loja. "<3>"',
     'Un regalo de <2>: <1>, en tu buzón de la tienda. "<3>"'),
    ("A gift from <2>: <1>, in your Store Inbox.",
     "Um presente de <2>: <1>, na sua caixa de entrada da loja.",
     "Un regalo de <2>: <1>, en tu buzón de la tienda."),
    ("<1> is now your account's for good: every character on it, every season. (Its art is still being made: it appears the day it is ready.)",
     "Agora é da sua conta para sempre, em todos os personagens e todas as temporadas: <1>. (A arte ainda está sendo feita: aparece no dia em que ficar pronta.)",
     "Ahora es de tu cuenta para siempre, en todos los personajes y todas las temporadas: <1>. (El arte aún se está haciendo: aparece el día en que esté listo.)"),
    ("<1> is now your account's for good: every character on it, every season.",
     "Agora é da sua conta para sempre, em todos os personagens e todas as temporadas: <1>.",
     "Ahora es de tu cuenta para siempre, en todos los personajes y todas las temporadas: <1>."),
    ("<2> - <1> (returnable for 1 more hour)", "<2> - <1> (pode ser devolvido por mais 1 hora)", "<2> - <1> (se puede devolver durante 1 hora más)"),
    ("<2> - <1> (returnable for <3> more hours)", "<2> - <1> (pode ser devolvido por mais <3> horas)", "<2> - <1> (se puede devolver durante <3> horas más)"),
    ("<2> - <1> (given at <3> coins bought, never sold)",
     "<2> - <1> (dado ao comprar <3> moedas, nunca vendido)",
     "<2> - <1> (se da al comprar <3> monedas, nunca se vende)"),
    ("<2> - <1> (<3> Spire Coins) [art coming]", "<2> - <1> (<3> Spire Coins) [arte a caminho]", "<2> - <1> (<3> Spire Coins) [arte en camino]"),
]
for _en, _pt, _es in _WARE_ROWS:
    ROWS += [(_en, _pt.replace("<1>", "<t1>"), _es.replace("<1>", "<t1>")), ]
ROWS += [   # the same lines for a name the shop keeps in English
    # (gen_i18n takes the first row that fits: the one above when the ware is a plain description, else this one)
    (_en.replace("<1>", "<5>").replace("<2>", "<6>"), _pt.replace("<1>", "<5>").replace("<2>", "<6>"),
     _es.replace("<1>", "<5>").replace("<2>", "<6>")) for _en, _pt, _es in _WARE_ROWS
]
ROWS += [
    ("That house is not on this map.", "Essa casa não está neste mapa.", "Esa casa no está en este mapa."),
    ("That house stands on a floor the tower has not opened yet.",
     "Essa casa fica num andar que a torre ainda não abriu.",
     "Esa casa está en un piso que la torre aún no ha abierto."),
    ("That house goes on sale <1> (in <2>): 24 hours after its floor opened.",
     "Essa casa fica à venda em <1> (daqui a <t2>): 24 horas depois da abertura do andar dela.",
     "Esa casa sale a la venta el <1> (dentro de <t2>): 24 horas después de que se abriera su piso."),
    ("Your account already owns <1>. You can only trade up to a dearer house (you pay the difference).",
     "Sua conta já tem <1>. Você só pode trocar por uma casa mais cara (você paga a diferença).",
     "Tu cuenta ya tiene <1>. Solo puedes cambiarla por una casa más cara (pagas la diferencia)."),
    ("Trading up costs the difference: <1> Spire Coins. You have <2>.",
     "A troca custa a diferença: <1> Spire Coins. Você tem <2>.",
     "El cambio cuesta la diferencia: <1> Spire Coins. Tienes <2>."),
    ("You need <1> Spire Coins; you have <2>.", "Você precisa de <1> Spire Coins; você tem <2>.", "Necesitas <1> Spire Coins; tienes <2>."),
    ("That is given to supporters, never sold.", "Isso é dado a apoiadores, nunca vendido.", "Eso se da a los colaboradores, nunca se vende."),
    ("That piece was sold only in season <1>.", "Essa peça só foi vendida na temporada <1>.", "Esa pieza solo se vendió en la temporada <1>."),
    ("An account can have at most <1> of those.", "Uma conta pode ter no máximo <1> desses.", "Una cuenta puede tener como máximo <1> de esos."),
    ("Guild things are bought by a member for the guild: join a guild first.",
     "As coisas de guilda são compradas por um membro para a guilda: entre numa guilda primeiro.",
     "Las cosas de gremio las compra un miembro para el gremio: únete primero a un gremio."),
    ("Only looks and house pieces can be bought as gifts.",
     "Só visuais e peças para a casa podem ser comprados como presente.",
     "Solo se pueden regalar apariencias y piezas para la casa."),
    ("There is no character called <1>.", "Não há nenhum personagem chamado <1>.", "No hay ningún personaje llamado <1>."),
    ("That character is on your own account: buy it with !shop buy.",
     "Esse personagem é da sua própria conta: compre com !shop buy.",
     "Ese personaje es de tu propia cuenta: cómpralo con !shop buy."),
    ("Say: !shop gift <name> <character>, <a short note>",
     "Diga: !shop gift <nome> <personagem>, <um bilhete curto>",
     "Di: !shop gift <nombre> <personaje>, <una nota corta>"),
    ("Returned: <1> Spire Coins are back on your account.",
     "Devolvido: <1> Spire Coins voltaram para a sua conta.",
     "Devuelto: <1> Spire Coins han vuelto a tu cuenta."),
    ("You carry no unopened token of that.", "Você não carrega nenhum token fechado disso.", "No llevas ningún token sin abrir de eso."),
    ("That token is not one the shop knows.", "Esse token não é um que a loja conheça.", "Ese token no es uno que la tienda conozca."),
    ("Only an unopened token can be returned.", "Só um token fechado pode ser devolvido.", "Solo se puede devolver un token sin abrir."),
    ("Only the account that paid for a token can return it.",
     "Só a conta que pagou por um token pode devolvê-lo.",
     "Solo la cuenta que pagó un token puede devolverlo."),
    ("That token cost no coins, so there is nothing to return.",
     "Esse token não custou moedas, então não há nada a devolver.",
     "Ese token no costó monedas, así que no hay nada que devolver."),
    ("A token can only be returned within <1> hours of buying it.",
     "Um token só pode ser devolvido até <1> horas depois da compra.",
     "Un token solo se puede devolver en las <1> horas siguientes a la compra."),
    ("Your unopened Spire tokens:", "Seus tokens Spire fechados:", "Tus tokens Spire sin abrir:"),
    ("Say !shop buy <name> to buy, !shop gift <name> <character>, <note> to give.",
     "Diga !shop buy <nome> para comprar, !shop gift <nome> <personagem>, <bilhete> para presentear.",
     "Di !shop buy <nombre> para comprar, !shop gift <nombre> <personaje>, <nota> para regalar."),
    ("Looks arrive as unopened tokens: use one to keep the look for good, or hand it over.",
     "Os visuais chegam como tokens fechados: use um para ficar com o visual para sempre, ou passe-o a outra pessoa.",
     "Las apariencias llegan como tokens sin abrir: usa uno para quedarte la apariencia para siempre, o entrégaselo a otra persona."),
    ("<1> - <2> (<3> Spire Coins)", "<1> - <t2> (<3> Spire Coins)", "<1> - <t2> (<3> Spire Coins)"),
    ("This token is not one the shop knows.", "Este token não é um que a loja conheça.", "Este token no es uno que la tienda conozca."),
    ("This token has already been opened.", "Este token já foi aberto.", "Este token ya se ha abierto."),
    ("This token was returned to the shop.", "Este token foi devolvido à loja.", "Este token se devolvió a la tienda."),
    ("This token was replaced by a new one at the start of a season.",
     "Este token foi trocado por um novo no começo de uma temporada.",
     "Este token se cambió por uno nuevo al empezar una temporada."),
    ("This token's look is no longer sold; ask a gamemaster.",
     "O visual deste token não é mais vendido; fale com um gamemaster.",
     "La apariencia de este token ya no se vende; pregunta a un gamemaster."),
    ("A new season: the shop items your account owns are back in your Store Inbox (<1>).",
     "Uma nova temporada: os itens da loja que são da sua conta voltaram para a sua caixa de entrada da loja (<1>).",
     "Una nueva temporada: los objetos de la tienda que son de tu cuenta han vuelto a tu buzón de la tienda (<1>)."),
    ("You have not chosen a style yet: there is nothing to undo.",
     "Você ainda não escolheu um estilo: não há nada a desfazer.",
     "Aún no has elegido un estilo: no hay nada que deshacer."),
    ("Your style settled too recently. You can respec again in 1 day.",
     "Seu estilo foi definido há pouco tempo. Você poderá refazê-lo em 1 dia.",
     "Tu estilo se fijó hace poco. Podrás rehacerlo en 1 día."),
    ("Your style settled too recently. You can respec again in <1> days.",
     "Seu estilo foi definido há pouco tempo. Você poderá refazê-lo em <1> dias.",
     "Tu estilo se fijó hace poco. Podrás rehacerlo en <1> días."),
    ("Your style is undone. Your Mastery points stay: say !style to choose again.",
     "Seu estilo foi desfeito. Seus pontos de Maestria ficam: diga !style para escolher de novo.",
     "Tu estilo se ha deshecho. Tus puntos de Maestría se quedan: di !style para elegir de nuevo."),
]

# ---------------------------------------------------------------- !spells (and the tutorial gate)
ROWS += [
    ("Well done! The next gate on the path is open.",
     "Muito bem! O próximo portão do caminho está aberto.",
     "¡Bien hecho! La siguiente puerta del camino está abierta."),
    ("What each path learns first. Choose your path with Registrar Maelis at the end of the stone path;",
     "O que cada caminho aprende primeiro. Escolha o seu caminho com Registrar Maelis, no fim do caminho de pedra;",
     "Lo que cada camino aprende primero. Elige tu camino con Registrar Maelis, al final del camino de piedra;"),
    ("after that, !spells lists everything your path will learn.",
     "depois disso, !spells mostra tudo o que o seu caminho vai aprender.",
     "después de eso, !spells muestra todo lo que tu camino aprenderá."),
    ("  <1> (level <2>)", "  <1> (nível <2>)", "  <1> (nivel <2>)"),
    ('<1> say "<2>"   (learned)', '<1> diga "<2>"   (aprendido)', '<1> di "<2>"   (aprendido)'),
    ('<1> say "<2>"   (level <3>)', '<1> diga "<2>"   (nível <3>)', '<1> di "<2>"   (nivel <3>)'),
    ('<1> say "<2>"   (yours)', '<1> diga "<2>"   (seu)', '<1> di "<2>"   (tuyo)'),
    ('<1> say "<2>"   (with the <3> style)', '<1> diga "<2>"   (com o estilo <3>)', '<1> di "<2>"   (con el estilo <3>)'),
    ('<1> say "<2>"   (with the <3> path)', '<1> diga "<2>"   (com o caminho <3>)', '<1> di "<2>"   (con el camino <3>)'),
    ('<1> say "<2>"   (at style Mastery 10)', '<1> diga "<2>"   (na Maestria de estilo 10)', '<1> di "<2>"   (con Maestría de estilo 10)'),
    ("Style abilities: these come from your fighting style, not your level (say !style).",
     "Habilidades de estilo: elas vêm do seu estilo de luta, não do seu nível (diga !style).",
     "Habilidades de estilo: vienen de tu estilo de combate, no de tu nivel (di !style)."),
    ("Spells unlock by level. No one sells them: when you reach a level you learn its spells automatically.",
     "Os feitiços são liberados por nível. Ninguém os vende: ao chegar a um nível, você aprende os feitiços dele automaticamente.",
     "Los hechizos se desbloquean por nivel. Nadie los vende: al llegar a un nivel aprendes sus hechizos automáticamente."),
]

# ---------------------------------------------------------------- !staff
_STAFF = [("cook", "cozinheiro", "cocinero"), ("doorkeeper", "porteiro", "portero"), ("bard", "bardo", "bardo"), ("gardener", "jardineiro", "jardinero")]
ITEMS += _STAFF
ROWS += [
    ("Your <1> takes up a place in <2>.", "Seu <t1> assume um lugar em <2>.", "Tu <t1> ocupa un puesto en <2>."),
    ("Your <1> leaves; you can place them again with !staff place <2>.",
     "Seu <t1> vai embora; você pode colocá-lo de novo com !staff place <2>.",
     "Tu <t1> se va; puedes volver a colocarlo con !staff place <2>."),
    ("Your <1> changes outfit.", "Seu <t1> troca de traje.", "Tu <t1> se cambia de atuendo."),
    ("1 staff member now wears your colours.", "1 empregado agora veste as suas cores.", "1 empleado lleva ahora tus colores."),
    ("<1> staff members now wear your colours.", "<1> empregados agora vestem as suas cores.", "<1> empleados llevan ahora tus colores."),
    ("House staff (company and comfort only: no bank, depot or trade).",
     "Empregados da casa (só companhia e conforto: sem banco, depósito ou comércio).",
     "Personal de la casa (solo compañía y comodidad: ni banco, ni depósito, ni comercio)."),
    ("Working in <1>:", "Trabalhando em <1>:", "Trabajando en <1>:"),
    ("Your account can still place:", "Sua conta ainda pode colocar:", "Tu cuenta aún puede colocar:"),
    ("!staff place <kind> | dismiss <kind> | outfit <kind> | livery",
     "!staff place <tipo> | dismiss <tipo> | outfit <tipo> | livery",
     "!staff place <tipo> | dismiss <tipo> | outfit <tipo> | livery"),
    ("Say !staff place cook, doorkeeper, bard or gardener.",
     "Diga !staff place cook, doorkeeper, bard ou gardener.",
     "Di !staff place cook, doorkeeper, bard o gardener."),
    ("Stand inside a house you own to place your staff.",
     "Fique dentro de uma casa sua para colocar os seus empregados.",
     "Ponte dentro de una casa tuya para colocar a tu personal."),
    ("There is no free spot beside you in the house.",
     "Não há lugar livre ao seu lado na casa.",
     "No hay ningún sitio libre a tu lado en la casa."),
    ("Your account has no <1> to place. Buy one with !shop buy <2>.",
     "Sua conta não tem nenhum <t1> para colocar. Compre um com !shop buy <2>.",
     "Tu cuenta no tiene ningún <t1> que colocar. Compra uno con !shop buy <2>."),
    ("No <1> works in this house.", "Nenhum <t1> trabalha nesta casa.", "Ningún <t1> trabaja en esta casa."),
    ('No <2> works in this house.', 'Ninguém com esse ofício (<2>) trabalha nesta casa.', 'Nadie con ese oficio (<2>) trabaja en esta casa.'),
    ("Your account has no outfit for the <1>. Buy one with !shop buy <2>.",
     "Sua conta não tem nenhum traje para o <t1>. Compre um com !shop buy <2>.",
     "Tu cuenta no tiene ningún atuendo para el <t1>. Compra uno con !shop buy <2>."),
    ("Stand inside a house you own.", "Fique dentro de uma casa sua.", "Ponte dentro de una casa tuya."),
    ("Your account has no staff livery. Buy it with !shop buy <1>.",
     "Sua conta não tem o uniforme dos empregados. Compre com !shop buy <1>.",
     "Tu cuenta no tiene el uniforme del personal. Cómpralo con !shop buy <1>."),
]
ROWS += [("  %s: <1>" % en, "  %s: <1>" % pt, "  %s: <1>" % es) for en, pt, es in _STAFF]
ROWS += [("  %s" % en, "  %s" % pt, "  %s" % es) for en, pt, es in _STAFF if en != "bard"] + [("  bard", "  bardo", "  bardo")]

# ---------------------------------------------------------------- !style
ROWS += [
    ("Choose your path with Registrar Maelis first: your style tree comes with it.",
     "Escolha primeiro o seu caminho com Registrar Maelis: a sua árvore de estilos vem com ele.",
     "Elige primero tu camino con Registrar Maelis: tu árbol de estilos viene con él."),
    ("Your style: <1> <2>/10.", "Seu estilo: <1> <2>/10.", "Tu estilo: <1> <2>/10."),
    ("Your choice is ready: <1> (<2>) or <3> (<4>). Your class trainer runs the Path Trial for each; then you choose there (say calling).",
     "Sua escolha está pronta: <1> (<t2>) ou <3> (<t4>). O treinador da sua classe conduz a Prova do Caminho de cada um; depois você escolhe lá (diga calling).",
     "Tu elección está lista: <1> (<t2>) o <3> (<t4>). El entrenador de tu clase dirige la Prueba del Camino de cada uno; luego eliges allí (di calling)."),
    ("Your choice is ready: <1> (<2>) or <3> (<4>). <5> runs the Path Trial for each; then you choose there (say calling).",
     "Sua escolha está pronta: <1> (<t2>) ou <3> (<t4>). <5> conduz a Prova do Caminho de cada um; depois você escolhe lá (diga calling).",
     "Tu elección está lista: <1> (<t2>) o <3> (<t4>). <5> dirige la Prueba del Camino de cada uno; luego eliges allí (di calling)."),
    ("Your style is complete.", "Seu estilo está completo.", "Tu estilo está completo."),
    ("Your final style comes when <1> reaches Mastery 10: your class trainer will send for you.",
     "Seu estilo final vem quando <1> chegar à Maestria 10: o treinador da sua classe vai chamar você.",
     "Tu estilo final llega cuando <1> alcance la Maestría 10: el entrenador de tu clase te mandará llamar."),
    ("Your final style comes when <1> reaches Mastery 10: <2> will send for you.",
     "Seu estilo final vem quando <1> chegar à Maestria 10: <2> vai chamar você.",
     "Tu estilo final llega cuando <1> alcance la Maestría 10: <2> te mandará llamar."),
    ("Your path is chosen when you reach the tower's second floor: your class trainer will send for you.",
     "O seu caminho é escolhido quando você chega ao segundo andar da torre: o treinador da sua classe vai chamar você.",
     "Tu camino se elige cuando llegas al segundo piso de la torre: el entrenador de tu clase te mandará llamar."),
    ("Your path is chosen when you reach the tower's second floor: <1> will send for you.",
     "O seu caminho é escolhido quando você chega ao segundo andar da torre: <1> vai chamar você.",
     "Tu camino se elige cuando llegas al segundo piso de la torre: <1> te mandará llamar."),
    ("Nothing to confirm. Say !style and a style name first.",
     "Nada a confirmar. Diga primeiro !style e o nome de um estilo.",
     "Nada que confirmar. Di primero !style y el nombre de un estilo."),
    ("Your style is complete: there is nothing left to choose.",
     "Seu estilo está completo: não há mais nada a escolher.",
     "Tu estilo está completo: no queda nada que elegir."),
    ("Your path is chosen when you reach Floor 2: your class trainer will send for you.",
     "O seu caminho é escolhido quando você chega ao Andar 2: o treinador da sua classe vai chamar você.",
     "Tu camino se elige cuando llegas al Piso 2: el entrenador de tu clase te mandará llamar."),
    ("Your next choice comes when this stage reaches level 10.",
     "Sua próxima escolha vem quando esta etapa chegar ao nível 10.",
     "Tu próxima elección llega cuando esta etapa alcance el nivel 10."),
    ("That is not one of your choices. Say !style to see them.",
     "Essa não é uma das suas escolhas. Diga !style para vê-las.",
     "Esa no es una de tus opciones. Di !style para verlas."),
    ("Take the Path Trial for <1> first: your class trainer runs it. Both trials come before the choice.",
     "Faça primeiro a Prova do Caminho de <1>: o treinador da sua classe a conduz. As duas provas vêm antes da escolha.",
     "Haz primero la Prueba del Camino de <1>: la dirige el entrenador de tu clase. Las dos pruebas van antes de la elección."),
    ("You chose <1>. This is your style for good.",
     "Você escolheu <1>. Este é o seu estilo para sempre.",
     "Elegiste <1>. Este es tu estilo para siempre."),
    ("Choose <1> for good? There is no going back. Say !style confirm.",
     "Escolher <1> para sempre? Não há volta. Diga !style confirm.",
     "¿Elegir <1> para siempre? No hay vuelta atrás. Di !style confirm."),
    ("The free stance is gone: your class trainer's Path Trial lets you try each path before you choose.",
     "A postura livre acabou: a Prova do Caminho do treinador da sua classe deixa você experimentar cada caminho antes de escolher.",
     "La postura libre ya no existe: la Prueba del Camino del entrenador de tu clase te deja probar cada camino antes de elegir."),
]
ITEMS += [   # what each style is for
    ("the shield tank", "o tanque de escudo", "el tanque de escudo"),
    ("the off-hand fighter", "o lutador de duas armas", "el luchador de dos armas"),
    ("the sharpshooter", "o atirador de precisão", "el tirador de precisión"),
    ("control and support", "controle e apoio", "control y apoyo"),
    ("raw destruction", "destruição pura", "destrucción pura"),
    ("control and tempo", "controle e ritmo", "control y ritmo"),
    ("damage with crowd control", "dano com controle de grupos", "daño con control de grupos"),
    ("support and healing", "apoio e cura", "apoyo y curación"),
    ("the fortress", "a fortaleza", "la fortaleza"),
    ("the knight", "o cavaleiro", "el caballero"),
    ("the berserker", "o berserker", "el berserker"),
    ("the cleaver", "o retalhador", "el tajador"),
    ("the boss sniper", "o franco-atirador de chefes", "el francotirador de jefes"),
    ("the hunter", "o caçador", "el cazador"),
    ("the trapper", "o armadilheiro", "el trampero"),
    ("the scout", "o batedor", "el explorador"),
    ("the boss-breaker", "o destruidor de chefes", "el rompejefes"),
    ("the wildfire", "o incêndio", "el incendio"),
    ("the skirmisher", "o escaramuçador", "el escaramuzador"),
    ("the hexer", "o amaldiçoador", "el maldecidor"),
    ("the damage dealer", "o causador de dano", "el que hace el daño"),
    ("the controller", "o controlador", "el controlador"),
    ("the lifeline", "a salvação do grupo", "el salvavidas"),
    ("the battle healer", "o curandeiro de batalha", "el sanador de batalla"),
]

# ---------------------------------------------------------------- !taskshop and !title
_TASK = [("a temple teleport scroll", "um pergaminho de teleporte ao templo", "un pergamino de teletransporte al templo"),
         ("10 strong health potions", "10 strong health potions", "10 strong health potions"),
         ("one hour of Hunting Focus (+20% experience)", "uma hora de Hunting Focus (+20% de experiência)", "una hora de Hunting Focus (+20% de experiencia)"),
         ("the title Seasoned Hunter", "o título Seasoned Hunter", "el título Seasoned Hunter")]
ROWS += [
    ("Task point shop (you have <1> points). Say !taskshop <number>:",
     "Loja de pontos de tarefa (você tem <1> pontos). Diga !taskshop <número>:",
     "Tienda de puntos de tarea (tienes <1> puntos). Di !taskshop <número>:"),
]
ROWS += [("<1>. %s: <2> points" % en, "<1>. %s: <2> pontos" % pt, "<1>. %s: <2> puntos" % es) for en, pt, es in _TASK]
ROWS += [("You traded <1> task points for %s. <2> left." % en, "Você trocou <1> pontos de tarefa por %s. Restam <2>." % pt,
          "Cambiaste <1> puntos de tarea por %s. Quedan <2>." % es) for en, pt, es in _TASK]
ROWS += [
    ("There is no item <1>. Say !taskshop for the list.",
     "Não há item <1>. Diga !taskshop para ver a lista.",
     "No hay ningún objeto <1>. Di !taskshop para ver la lista."),
    ("That costs <1> task points; you have <2>.", "Isso custa <1> pontos de tarefa; você tem <2>.", "Eso cuesta <1> puntos de tarea; tienes <2>."),
    ("You have no room for that. Free some space and try again.",
     "Você não tem espaço para isso. Libere espaço e tente de novo.",
     "No tienes sitio para eso. Libera espacio e inténtalo de nuevo."),
    ("Others no longer see a title on you. Say !title and a name to show one.",
     "Os outros não veem mais um título em você. Diga !title e um nome para mostrar um.",
     "Los demás ya no ven un título en ti. Di !title y un nombre para mostrar uno."),
    ("You have no titles yet.", "Você ainda não tem títulos.", "Aún no tienes títulos."),
    ("Your titles: <1>. Shown: none. Say !title <name> or !title off.",
     "Seus títulos: <1>. Mostrado: nenhum. Diga !title <nome> ou !title off.",
     "Tus títulos: <1>. Mostrado: ninguno. Di !title <nombre> o !title off."),
    ("Your titles: <1>. Shown: <2>. Say !title <name> or !title off.",
     "Seus títulos: <1>. Mostrado: <2>. Diga !title <nome> ou !title off.",
     "Tus títulos: <1>. Mostrado: <2>. Di !title <nombre> o !title off."),
    ("Others now see your title: <1>.", "Agora os outros veem o seu título: <1>.", "Ahora los demás ven tu título: <1>."),
    ("You don't have that title.", "Você não tem esse título.", "No tienes ese título."),
]

# ---------------------------------------------------------------- !bless (Jay, 2026-12-28)
ROWS += [
    ("You already carry every blessing.", "Você já tem todas as bênçãos.", "Ya llevas todas las bendiciones."),
    ("No blessing is sold to a murderer.", "Nenhuma bênção é vendida a um assassino.", "No se vende ninguna bendición a un asesino."),
    ("You can't be blessed in a fight. Get away first, then say !bless.",
     "Você não pode ser abençoado durante uma luta. Afaste-se primeiro e depois diga !bless.",
     "No puedes recibir bendiciones durante una pelea. Aléjate primero y luego di !bless."),
    ("Your blessings cost <1> gold. You don't have that much, in your backpack and the bank together.",
     "Suas bênçãos custam <1> de ouro. Você não tem tudo isso, somando a mochila e o banco.",
     "Tus bendiciones cuestan <1> de oro. No tienes tanto, sumando la mochila y el banco."),
    ("You are blessed, for <1> gold: your next death costs you less.",
     "Você foi abençoado, por <1> de ouro: a sua próxima morte custa menos.",
     "Has sido bendecido, por <1> de oro: tu próxima muerte te cuesta menos."),
]

# ---------------------------------------------------------------- deaths (difficulty_events.lua, read since !bless is there)
_PT_SPARED = ("Sua morte não custou experiência<x> nem nenhum dos seus itens: escaladores abaixo do nível 30 nas regras "
              "Normal são poupados. Do nível 30 em diante, a morte custa experiência e pode custar itens; diga !bless para "
              "comprar bênçãos que a suavizam.")
_ES_SPARED = ("Tu muerte no te costó experiencia<x> ni ninguno de tus objetos: los escaladores por debajo del nivel 30 en las "
              "reglas Normal se salvan. Desde el nivel 30, la muerte cuesta experiencia y puede costar objetos; di !bless para "
              "comprar bendiciones que la suavizan.")
_EN_SPARED = ("Your death cost you no experience<x> and none of your items: climbers below level 30 on the Normal rules are "
              "spared. From level 30 on, a death costs experience and can cost items; say !bless to buy blessings that soften it.")
ROWS += [
    (_EN_SPARED.replace("<x>", ""), _PT_SPARED.replace("<x>", ""), _ES_SPARED.replace("<x>", "")),
    (_EN_SPARED.replace("<x>", " (you would have lost <1>)"), _PT_SPARED.replace("<x>", " (você teria perdido <1>)"),
     _ES_SPARED.replace("<x>", " (habrías perdido <1>)")),
    ("This character fell in the Death Game and rests on the Memorial.",
     "Este personagem caiu no Death Game e descansa no Memorial.",
     "Este personaje cayó en el Death Game y descansa en el Memorial."),
    ("Level 50 on the Death Game: you have earned the title Deathbound.",
     "Nível 50 no Death Game: você ganhou o título Deathbound.",
     "Nivel 50 en el Death Game: has ganado el título Deathbound."),
]
ROWS += [(f"This was not the tower's doing ({en}). It spares your life this time.",
          f"Isto não foi obra da torre ({pt}). Desta vez ela poupa a sua vida.",
          f"Esto no fue obra de la torre ({es}). Esta vez te perdona la vida.") for en, pt, es in [
    ("killed by another player", "morto por outro jogador", "muerto a manos de otro jugador"),
    ("killed by a friend who really fought you", "morto por um amigo que lutou de verdade com você",
     "muerto a manos de un amigo que de verdad peleó contigo"),
    ("another player did real damage in the last minute", "outro jogador causou dano de verdade no último minuto",
     "otro jugador hizo daño de verdad en el último minuto"),
    ("the monster was dragged in by another player", "o monstro foi trazido por outro jogador",
     "el monstruo fue traído por otro jugador"),
    ("a PvE death", "uma morte para um monstro", "una muerte ante un monstruo"),
]]

# ---------------------------------------------------------------- !upgrade (and the reminder at login)
_SHARDS = [("rough Hearth Shards", "Hearth Shards brutos", "Hearth Shards en bruto"),
           ("cut Hearth Shards", "Hearth Shards lapidados", "Hearth Shards tallados"),
           ("flawless Hearth Shards", "Hearth Shards perfeitos", "Hearth Shards perfectos"),
           ("rough Highland Shards", "Highland Shards brutos", "Highland Shards en bruto"),
           ("cut Highland Shards", "Highland Shards lapidados", "Highland Shards tallados"),
           ("flawless Highland Shards", "Highland Shards perfeitos", "Highland Shards perfectos")]
_SHARD = {"Hearth Shards": "Hearth Shard", "Highland Shards": "Highland Shard", "brutos": "bruto", "lapidados": "lapidado",
          "perfeitos": "perfeito", "tallados": "tallado", "perfectos": "perfecto"}


def _one(words: str) -> str:
    """The same shards in the singular, for "collect 1 more"."""
    for many, one in _SHARD.items():
        words = words.replace(many, one)
    return words


ROWS += [("Next: tier <1> is ready at Weaponsmith Garrick (<2> %s, <3> gold); then <4>." % en,
          "Próximo: o grau <1> está pronto com Weaponsmith Garrick (<2> %s, <3> de ouro); depois: <t4>." % pt,
          "Siguiente: el grado <1> está listo con Weaponsmith Garrick (<2> %s, <3> de oro); después: <t4>." % es) for en, pt, es in _SHARDS]
ROWS += [("Next: take <1> %s and <2> gold to Weaponsmith Garrick: tier <3>." % en,
          "Próximo: leve <1> %s e <2> de ouro a Weaponsmith Garrick: grau <3>." % pt,
          "Siguiente: lleva <1> %s y <2> de oro a Weaponsmith Garrick: grado <3>." % es) for en, pt, es in _SHARDS]
ROWS += [("Next: collect 1 more %s for tier <1> (<2>)." % en, "Próximo: junte mais 1 %s para o grau <1> (<t2>)." % _one(pt),
          "Siguiente: reúne 1 %s más para el grado <1> (<t2>)." % _one(es)) for en, pt, es in _SHARDS]
ROWS += [("Next: collect <1> more %s for tier <2> (<3>)." % en, "Próximo: junte mais <1> %s para o grau <2> (<t3>)." % pt,
          "Siguiente: reúne <1> %s más para el grado <2> (<t3>)." % es) for en, pt, es in _SHARDS]
ROWS += [
    ("Reach level <1>, then <2>.", "Chegue ao nível <1>, depois: <t2>.", "Llega al nivel <1>, después: <t2>."),
    ("Next: from level <1>, <2>.", "Próximo: a partir do nível <1>, <t2>.", "Siguiente: desde el nivel <1>, <t2>."),
    ("Next: choose <1> or <2>. Your class trainer runs the Path Trial for each, then you choose (say calling to them).",
     "Próximo: escolha <1> ou <2>. O treinador da sua classe conduz a Prova do Caminho de cada um, depois você escolhe (diga calling a ele).",
     "Siguiente: elige <1> o <2>. El entrenador de tu clase dirige la Prueba del Camino de cada uno, luego eliges (dile calling)."),
    ("Next: choose <1>. Your class trainer runs the Path Trial for each, then you choose (say calling to them).",
     "Próximo: escolha <1>. O treinador da sua classe conduz a Prova do Caminho de cada um, depois você escolhe (diga calling a ele).",
     "Siguiente: elige <1>. El entrenador de tu clase dirige la Prueba del Camino de cada uno, luego eliges (dile calling)."),
    ("The tower: all <1> floors are open.", "A torre: todos os <1> andares estão abertos.", "La torre: los <1> pisos están abiertos."),
    ("The tower: Floor <1> is sealed. No one has broken through the Pass on Floor <2> yet: the first party to defeat its guardian opens the way to the floor boss.",
     "A torre: o Andar <1> está selado. Ninguém atravessou o Pass do Andar <2> ainda: o primeiro grupo a derrotar o guardião dele abre o caminho até o chefe do andar.",
     "La torre: el Piso <1> está sellado. Nadie ha atravesado aún el Pass del Piso <2>: el primer grupo que derrote a su guardián abre el camino hasta el jefe del piso."),
    ("The tower: Floor <1> is sealed. The Pass on Floor <2> was first broken by <3>. The first party to defeat the floor boss opens Floor <4> for everyone.",
     "A torre: o Andar <1> está selado. O primeiro a atravessar o Pass do Andar <2> foi <3>. O primeiro grupo a derrotar o chefe do andar abre o Andar <4> para todos.",
     "La torre: el Piso <1> está sellado. El primero en atravesar el Pass del Piso <2> fue <3>. El primer grupo que derrote al jefe del piso abre el Piso <4> para todos."),
    ("The tower: Floor <1> is sealed. The Pass on Floor <2> was first broken. The first party to defeat the floor boss opens Floor <3> for everyone.",
     "A torre: o Andar <1> está selado. O Pass do Andar <2> já foi atravessado. O primeiro grupo a derrotar o chefe do andar abre o Andar <3> para todos.",
     "La torre: el Piso <1> está sellado. El Pass del Piso <2> ya ha sido atravesado. El primer grupo que derrote al jefe del piso abre el Piso <3> para todos."),
    ("Floor 1 is done. Next: Floor 2's new weapons, or keep raising this one's familiarity.",
     "O Andar 1 está concluído. Próximo: as novas armas do Andar 2, ou continue aumentando a familiaridade desta.",
     "El Piso 1 está completo. Siguiente: las nuevas armas del Piso 2, o sigue subiendo la familiaridad de esta."),
    ("Next: <1>.", "Próximo: <t1>.", "Siguiente: <t1>."),
    ("(Journal: Upgrade tab, or !upgrade)", "(Diário: aba Upgrade, ou !upgrade)", "(Diario: pestaña Upgrade, o !upgrade)"),
]
ITEMS += [
    ("any Floor 1 hunting ground", "qualquer terreno de caça do Andar 1", "cualquier terreno de caza del Piso 1"),
    ("Wolf Copse and harder grounds", "Wolf Copse e terrenos mais difíceis", "Wolf Copse y terrenos más difíciles"),
    ("Grey Alpha, Bandit Captain, Old Watchtower", "Grey Alpha, Bandit Captain ou Old Watchtower", "Grey Alpha, Bandit Captain u Old Watchtower"),
    ("see Captain Dorrow at Hearthgate's north gate and ask for a weapon",
     "fale com Captain Dorrow, no portão norte de Hearthgate, e peça uma arma",
     "habla con Captain Dorrow, en la puerta norte de Hearthgate, y pide un arma"),
    ("hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow",
     "cace Meadow Wolves em Wolf Copse (a oeste) e apresente-se a Captain Dorrow",
     "caza Meadow Wolves en Wolf Copse (al oeste) y preséntate ante Captain Dorrow"),
    ("see Hunter Brannoch in the Hunters' Hall, then hunt moles in Burrow Hills",
     "fale com Hunter Brannoch, no Hunters' Hall, e cace toupeiras em Burrow Hills",
     "habla con Hunter Brannoch, en el Hunters' Hall, y caza topos en Burrow Hills"),
    ("hunt Road Bandits on the Bandit Road (north-east), then report to Hunter Brannoch",
     "cace Road Bandits na Bandit Road (a nordeste) e apresente-se a Hunter Brannoch",
     "caza Road Bandits en la Bandit Road (al noreste) y preséntate ante Hunter Brannoch"),
    ("gather a party of 3 or more and fight the Gate Hound at the Pass, the way into the Floor 1 labyrinth",
     "reúna um grupo de 3 ou mais e lute contra o Gate Hound no Pass, a entrada do labirinto do Andar 1",
     "reúne un grupo de 3 o más y lucha contra el Gate Hound en el Pass, la entrada al laberinto del Piso 1"),
    ("bring a party of 4 or more up the Floor 1 labyrinth behind the Pass to the Axe-Lord's hall",
     "leve um grupo de 4 ou mais pelo labirinto do Andar 1, atrás do Pass, até o salão do Axe-Lord",
     "lleva un grupo de 4 o más por el laberinto del Piso 1, detrás del Pass, hasta la sala del Axe-Lord"),
]
#TABLES>


# ================================================================ a small Lua reader
TOKEN = re.compile(r"""
    (?P<ws>\s+|--\[(?P<c>=*)\[.*?\](?P=c)\]|--[^\n]*)
  | (?P<long>\[(?P<l>=*)\[.*?\](?P=l)\])
  | (?P<str>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')
  | (?P<num>0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)
  | (?P<name>[A-Za-z_]\w*)
  | (?P<op>\.\.\.|\.\.|==|~=|<=|>=|::|//|<<|>>|[-+*/%^\#<>=(){}\[\];:,.&|~])
""", re.X | re.S)
KEYWORDS = set("and break do else elseif end false for function goto if in local nil not or repeat return then true until while".split())
ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "f": "\f", "v": "\v", "\n": "\n"}
PRIORITY = {"or": 1, "and": 2, "<": 3, ">": 3, "<=": 3, ">=": 3, "~=": 3, "==": 3, "|": 4, "~": 5, "&": 6, "<<": 7, ">>": 7,
            "..": 9, "+": 10, "-": 10, "*": 11, "/": 11, "//": 11, "%": 11, "^": 14}


def lua_string(raw: str) -> str:
    """The text of a quoted literal. Decimal escapes are bytes; the files are UTF-8."""
    out, i, body = bytearray(), 0, raw[1:-1]
    while i < len(body):
        c = body[i]
        if c != "\\":
            out += c.encode("utf-8")
            i += 1
            continue
        m = re.match(r"\\(\d{1,3})", body[i:])
        if m:
            out.append(int(m.group(1)) & 255)
            i += m.end()
        else:
            out += ESCAPES.get(body[i + 1], body[i + 1]).encode("utf-8")
            i += 2
    return out.decode("utf-8", "replace")


def tokens(src: str):
    out, i, line = [], 0, 1
    while i < len(src):
        m = TOKEN.match(src, i)
        if not m:
            raise SyntaxError(f"line {line}: cannot read {src[i:i + 20]!r}")
        kind, text = m.lastgroup, m.group(0)
        if m.group("ws") is None:
            if m.group("long") is not None:
                n = len(m.group("l")) + 2
                body = text[n:-n]
                out.append(("str", body[1:] if body.startswith("\n") else body, line))
            elif m.group("str") is not None:
                out.append(("str", lua_string(text), line))
            elif m.group("num") is not None:
                out.append(("num", text, line))
            elif m.group("name") is not None:
                out.append(("kw" if text in KEYWORDS else "name", text, line))
            else:
                out.append(("op", text, line))
        line += text.count("\n")
        i = m.end()
    return out + [("eof", "", line)]


class Parser:
    """Lua source -> nested tuples. Statements and expressions only as far as the walker below needs them."""

    def __init__(self, src: str):
        self.t, self.i = tokens(src), 0

    def peek(self, *texts):
        kind, text, _ = self.t[self.i]
        return kind in ("op", "kw") and text in texts

    def take(self, *texts):
        if self.peek(*texts):
            self.i += 1
            return True
        return False

    def need(self, text):
        if not self.take(text):
            raise SyntaxError(f"line {self.t[self.i][2]}: expected {text!r}, found {self.t[self.i][1]!r}")

    def name(self):
        kind, text, line = self.t[self.i]
        if kind != "name":
            raise SyntaxError(f"line {line}: expected a name, found {text!r}")
        self.i += 1
        return text

    def block(self, *ends):
        out = []
        while self.t[self.i][0] != "eof" and not self.peek(*ends):
            s = self.statement()
            if s:
                out.append(s)
        return out

    def body(self):
        self.need("(")
        params = []
        while not self.take(")"):
            params.append("..." if self.take("...") else self.name())
            self.take(",")
        block = self.block("end")
        self.need("end")
        return ("func", params, block)

    def exprs(self):
        out = [self.expr()]
        while self.take(","):
            out.append(self.expr())
        return out

    def statement(self):
        if self.take(";", "break"):
            return None
        if self.take("goto"):
            self.name()
            return None
        if self.take("::"):
            self.name()
            self.need("::")
            return None
        if self.take("if"):
            arms, cond = [], self.expr()
            self.need("then")
            arms.append((cond, self.block("elseif", "else", "end")))
            while self.take("elseif"):
                cond = self.expr()
                self.need("then")
                arms.append((cond, self.block("elseif", "else", "end")))
            if self.take("else"):
                arms.append((None, self.block("end")))
            self.need("end")
            return ("if", arms)
        if self.take("while"):
            cond = self.expr()
            self.need("do")
            b = self.block("end")
            self.need("end")
            return ("loop", cond, b)
        if self.take("repeat"):
            b = self.block("until")
            self.need("until")
            return ("loop", self.expr(), b)
        if self.take("do"):
            b = self.block("end")
            self.need("end")
            return ("do", b)
        if self.take("for"):
            names = [self.name()]
            while self.take(","):
                names.append(self.name())
            numeric = self.take("=")
            if not numeric:
                self.need("in")
            e = self.exprs()
            self.need("do")
            b = self.block("end")
            self.need("end")
            return ("for", names, e, b, numeric)
        if self.take("function"):
            target = ("name", self.name())
            while self.peek(".", ":"):
                method = self.take(":") or (self.take(".") and False)
                target = ("index", target, ("str", self.name()))
                if method:
                    f = self.body()
                    return ("assign", [target], [("func", ["self"] + f[1], f[2])])
            return ("assign", [target], [self.body()])
        if self.take("local"):
            if self.take("function"):
                n = self.name()
                return ("local", [n], [self.body()])
            names = [self.name()]
            if self.take("<"):
                self.name()
                self.need(">")
            while self.take(","):
                names.append(self.name())
            return ("local", names, self.exprs() if self.take("=") else [])
        if self.take("return"):
            if self.peek("end", "else", "elseif", "until", ";") or self.t[self.i][0] == "eof":
                return ("return", [])
            return ("return", self.exprs())
        first = self.suffixed()
        if self.peek("=", ","):
            targets = [first]
            while self.take(","):
                targets.append(self.suffixed())
            self.need("=")
            return ("assign", targets, self.exprs())
        return ("expr", first)

    def suffixed(self):
        line = self.t[self.i][2]
        if self.take("("):
            e = ("paren", self.expr())
            self.need(")")
        elif self.t[self.i][0] == "str":
            e = ("str", self.t[self.i][1])   # ("..."):format is written with brackets; harmless here
            self.i += 1
            return e
        else:
            e = ("name", self.name())
        while True:
            line = self.t[self.i][2]
            if self.take("."):
                e = ("index", e, ("str", self.name()))
            elif self.take("["):
                e = ("index", e, self.expr())
                self.need("]")
            elif self.take(":"):
                n = self.name()
                e = ("method", e, n, self.args(), line)
            elif self.peek("(", "{") or self.t[self.i][0] == "str":
                e = ("call", e, self.args(), line)
            else:
                return e

    def args(self):
        if self.t[self.i][0] == "str":
            self.i += 1
            return [("str", self.t[self.i - 1][1])]
        if self.peek("{"):
            return [self.table()]
        self.need("(")
        if self.take(")"):
            return []
        out = self.exprs()
        self.need(")")
        return out

    def table(self):
        self.need("{")
        rows = []
        while not self.take("}"):
            if self.take("["):
                k = self.expr()
                self.need("]")
                self.need("=")
                rows.append((k, self.expr()))
            elif self.t[self.i][0] == "name" and self.t[self.i + 1][:2] == ("op", "="):
                k = ("str", self.name())
                self.need("=")
                rows.append((k, self.expr()))
            else:
                rows.append((None, self.expr()))
            self.take(",") or self.take(";")
        return ("table", rows)

    def expr(self, limit=0):
        kind, text, _ = self.t[self.i]
        if self.take("not", "-", "#", "~"):
            left = ("un", text, self.expr(12))
        elif kind == "num":
            self.i += 1
            left = ("num", text)
        elif kind == "str":
            self.i += 1
            left = ("str", text)
        elif self.take("nil", "true", "false", "..."):
            left = ("const", text)
        elif self.peek("{"):
            left = self.table()
        elif self.take("function"):
            left = self.body()
        else:
            left = self.suffixed()
        while True:
            kind, op, _ = self.t[self.i]
            p = PRIORITY.get(op) if kind in ("op", "kw") else None
            if not p or p <= limit:
                return left
            self.i += 1
            left = ("bin", op, left, self.expr(p - 1 if op in ("..", "^") else p))


# ================================================================ the walker
# A value is a list of what it can be: a text (a tuple of plain strings and Marks), a Table, a Func or None (nil/false).
class Mark:
    """A part only the running game knows. number: it can only be a number. words: what it can be, where that is known."""
    __slots__ = ("number", "words", "hint")

    def __init__(self, number=False, words=(), hint=""):
        self.number, self.words, self.hint = number, tuple(words), hint

    def __eq__(self, o):
        return isinstance(o, Mark) and (self.number, self.words) == (o.number, o.words)

    def __hash__(self):
        return hash((self.number, self.words))


class Lines:
    """table.concat(t, "\\n") (or whole sentences joined with a space): each part is a line of its own."""
    __slots__ = ("parts",)

    def __init__(self, parts):
        self.parts = tuple(parts)

    def __eq__(self, o):
        return isinstance(o, Lines) and self.parts == o.parts

    def __hash__(self):
        return hash(self.parts)


class Table:
    def __init__(self):
        self.fields, self.items = {}, []

    def every(self):
        return self.items + [v for f in self.fields.values() for v in f]


class Func:
    def __init__(self, params, block, scope, path):
        self.params, self.block, self.scope, self.path = params, block, scope, path


class Scope:
    def __init__(self, parent=None):
        self.parent, self.vars = parent, {}

    def find(self, name):
        s = self
        while s and name not in s.vars:
            s = s.parent
        return s


SENDERS = {"sendTextMessage": 1, "sendCancelMessage": 0, "showTextDialog": 1, "popupFYI": 0}
EVENTS = {"CreatureEvent", "GlobalEvent", "MoveEvent", "Action", "EventCallback"}   # a script's other hooks
FEW, MANY, DEPTH = 8, 600, 9


def unknown(hint="", number=False):
    return [(Mark(number, hint=hint),)]


def uniq(vals, cap=MANY):
    out, seen = [], set()
    for v in vals:
        k = v if v is None or isinstance(v, tuple) else id(v)
        if k not in seen:
            seen.add(k)
            out.append(v)
        if len(out) >= cap:
            break
    return out


def plain(text) -> str:
    """A text as it is printed and as a row is written: "You are level <1>."."""
    n, out = 0, ""
    for p in text:
        if isinstance(p, str):
            out += p
        elif isinstance(p, Mark):
            n += 1
            out += f"<{n}>"
        else:
            out += "\n".join(plain(q) for q in p.parts)
    return out


def squeeze(texts):
    """Many texts as one: what they all start and end with, and a mark for the part that differs."""
    strs = uniq([plain(t) for t in texts], 200)
    if len(strs) == 1:
        return texts[0]
    head = 0
    while all(len(s) > head and s[head] == strs[0][head] for s in strs):
        head += 1
    while head and strs[0][head - 1] not in " (":
        head -= 1
    tail = 0
    while all(len(s) - head > tail and s[-1 - tail] == strs[0][-1 - tail] for s in strs):
        tail += 1
    while tail and strs[0][-tail] not in " .,:;!?)":
        tail -= 1
    mid = [s[head:len(s) - tail] for s in strs]
    ends = (strs[0][:head], strs[0][len(strs[0]) - tail:])
    if any("<" in e for e in ends):   # a mark inside the common part: keep it simple
        return (Mark(words=strs),)
    return tuple(x for x in (ends[0], Mark(words=mid, number=all(re.fullmatch(r"[\d.,]+", m) for m in mid)), ends[1]) if x)


class Walker:
    def __init__(self):
        self.globals = Scope()
        self.path = ""
        self.sends = []      # (text value, sender, file)
        self.stack, self.memo = [], {}
        self.reached = set()
        self.recording = False
        self.talks = {}      # TalkAction Table -> its words

    # ---- running code
    def load(self, path: Path, src: str | None = None):
        self.path = ("lib/" if path.parent == LIB else "") + path.name
        src = path.read_text(encoding="utf-8") if src is None else src
        scope = Scope(self.globals)
        self.run(Parser(src).block(), scope, [])
        return scope

    def run(self, block, scope, returns):
        for s in block:
            kind = s[0]
            if kind == "local":
                vals = self.values(s[2], scope, len(s[1]))
                for n, v in zip(s[1], vals):
                    scope.vars[n] = v
                    for f in v:
                        if isinstance(f, Func) and f.scope is scope and s[2][0][0] == "func":
                            pass   # (a local function sees itself: its scope is this one)
            elif kind == "assign":
                vals = self.values(s[2], scope, len(s[1]))
                for target, v in zip(s[1], vals):
                    self.assign(target, v, scope)
            elif kind == "expr":
                self.eval(s[1], scope)
            elif kind == "if":
                for cond, b in s[1]:
                    if cond:
                        self.eval(cond, scope)
                    self.run(b, Scope(scope), returns)
            elif kind == "loop":
                self.eval(s[1], scope)
                self.run(s[2], Scope(scope), returns)
            elif kind == "do":
                self.run(s[1], Scope(scope), returns)
            elif kind == "for":
                inner = Scope(scope)
                if s[4]:
                    for e in s[2]:
                        self.eval(e, scope)
                    inner.vars[s[1][0]] = unknown(s[1][0], True)
                else:
                    self.iterate(s[1], s[2][0], scope, inner)
                self.run(s[3], inner, returns)
            elif kind == "return":
                n = max(len(s[1]), 1)
                last = s[1][-1] if s[1] else None
                returns.append(self.values(s[1], scope, n + (4 if last and last[0] in ("call", "method") else 0)))

    def iterate(self, names, source, scope, inner):
        keys, vals = unknown(names[0]), unknown(names[-1])
        if source[0] == "call" and source[1][0] == "name" and source[1][1] in ("ipairs", "pairs") and source[2]:
            ordered = source[1][1] == "ipairs"
            tables = [t for t in self.eval(source[2][0], scope) if isinstance(t, Table)]
            found = uniq([v for t in tables for v in (t.items if ordered else t.every())])
            if found:
                vals = found
            if ordered:
                keys = unknown(names[0], True)
            else:
                k = uniq([(k,) for t in tables for k in t.fields if isinstance(k, str)])
                keys = k or keys
        else:
            self.eval(source, scope)
        inner.vars[names[0]] = keys
        for n in names[1:]:
            inner.vars[n] = vals

    def assign(self, target, value, scope):
        if target[0] == "name":
            s = scope.find(target[1])
            if s is None:
                self.globals.vars[target[1]] = value
            elif s is scope:
                s.vars[target[1]] = value
            else:   # set in a branch: it may still be what it was
                s.vars[target[1]] = uniq(s.vars[target[1]] + value)
        elif target[0] == "index":
            keys = self.eval(target[2], scope)
            for t in self.eval(target[1], scope):
                if isinstance(t, Table):
                    for k in keys[:FEW]:
                        if isinstance(k, tuple) and len(k) == 1 and isinstance(k[0], str):
                            old = t.fields.get(k[0], []) if self.stack else []
                            t.fields[k[0]] = uniq(old + value)
                        else:   # t[#t + 1] = x, t[id] = x
                            t.items = uniq(t.items + value)

    # ---- expressions
    def values(self, exprs, scope, want):
        out = []
        for i, e in enumerate(exprs):
            if i == len(exprs) - 1 and e[0] in ("call", "method"):
                out += self.call(e, scope, max(want - i, 1))
            else:
                out.append(self.eval(e, scope))
        return out + [[None]] * (want - len(out))

    def eval(self, e, scope):
        kind = e[0]
        if kind == "str":
            return [(e[1],)]
        if kind == "num":
            return [(e[1],)]
        if kind == "const":
            return unknown("...") if e[1] == "..." else [None] if e[1] != "true" else unknown("true")
        if kind == "paren":
            return self.eval(e[1], scope)
        if kind == "func":
            return [Func(e[1], e[2], scope, self.path)]
        if kind == "name":
            s = scope.find(e[1])
            return s.vars[e[1]] if s else unknown(e[1])
        if kind == "index":
            return self.index(self.eval(e[1], scope), self.eval(e[2], scope), e[2][1] if e[2][0] == "str" else "")
        if kind in ("call", "method"):
            return self.call(e, scope, 1)[0]
        if kind == "table":
            t = Table()
            for k, v in e[1]:
                v = self.eval(v, scope)
                if k is None:
                    t.items += v
                else:
                    for kk in self.eval(k, scope):
                        if isinstance(kk, tuple) and len(kk) == 1 and isinstance(kk[0], str):
                            t.fields[kk[0]] = v
                        else:
                            t.items = uniq(t.items + v)
            return [t]
        if kind == "un":
            self.eval(e[2], scope)
            return unknown(e[1], e[1] != "not")
        if kind == "bin":
            a = self.eval(e[2], scope)
            b = self.eval(e[3], scope)
            if e[1] == "..":
                return self.concat(a, b)
            if e[1] == "and":
                return b if None in b else b + [None]
            if e[1] == "or":
                return uniq([v for v in a if v is not None] + b)
            return unknown(e[1], e[1] in "+-*/%^//")
        return unknown(kind)

    def index(self, objs, keys, hint):
        out, known = [], [k[0] for k in keys if isinstance(k, tuple) and len(k) == 1 and isinstance(k[0], str)]
        for t in objs:
            if not isinstance(t, Table):
                continue
            if known and len(known) == len(keys):
                for k in known:
                    if k in t.fields:
                        out += t.fields[k]
                    elif k.isdigit() and 1 <= int(k) <= len(t.items):
                        out.append(t.items[int(k) - 1])
            else:
                out += t.every()
        return uniq(out) or unknown(hint)

    @staticmethod
    def texts(vals):
        """The texts of a value for use inside a line: too many to write out -> one mark that remembers them."""
        t = [v for v in vals if isinstance(v, tuple)]
        if len(t) > FEW:
            return [squeeze(t)]
        return t or unknown("?")

    def concat(self, a, b):
        a, b = [v for v in a if isinstance(v, tuple)], self.texts(b)
        if len(a) > FEW and all(len(plain(x)) < 100 and ". " not in plain(x) for x in a):
            a = self.texts(a)   # (a list of names at the start of a line; whole sentences stay as they are)
        if len(a) > MANY // max(len(b), 1):
            a = self.texts(a)
        out = []
        for x, y in itertools.product(a or unknown("?"), b):
            if x and y and isinstance(x[-1], str) and isinstance(y[0], str):
                out.append(x[:-1] + (x[-1] + y[0],) + y[1:])
            else:
                out.append(x + y)
        return uniq(out)

    def fill(self, fmt, args):
        """string.format"""
        out = [()]
        n = 0
        for piece in re.split(r"(%[-+ #0]*\d*(?:\.\d+)?[a-zA-Z%])", fmt):
            if re.fullmatch(r"%[-+ #0]*\d*(?:\.\d+)?[a-zA-Z]", piece):
                arg = args[n] if n < len(args) else unknown(piece)
                n += 1
                if piece[-1] in "dfiugx":
                    lit = [v for v in arg if isinstance(v, tuple) and len(v) == 1 and isinstance(v[0], str)]
                    arg = lit if piece == "%d" and len(lit) == 1 and lit == [v for v in arg if v] else unknown(piece, True)
                out = self.concat(out, arg)
            elif piece:
                out = self.concat(out, [("%" if piece == "%%" else piece,)])
        return out

    def join(self, t, sep):
        parts = uniq([v for v in t.items if isinstance(v, tuple)])
        if not parts:
            return unknown("table.concat")
        if "\n" in sep:
            return [(Lines(parts),)]
        if sep == " " and all(re.search(r"[.!?]$", plain(p)) for p in parts):
            return [(Lines(parts),)]
        return [(Mark(words=[plain(p) for p in parts]),)]

    def send(self, value, how):
        if self.recording:
            self.sends.append((value, how, self.path))

    def call(self, e, scope, want):
        """What a call gives back, one value per return position; the functions we have the source of are walked."""
        rest = [unknown("")] * (want - 1)
        if e[0] == "method":
            obj, args, name = self.eval(e[1], scope), [self.eval(a, scope) for a in e[3]], e[2]
            if name in SENDERS:
                i = SENDERS[name]
                if len(args) > i:
                    self.send(args[i], name)
                return [unknown(name)] + rest
            if name == "format":
                return [uniq([r for o in obj if isinstance(o, tuple) for r in
                              (self.fill(o[0], args) if len(o) == 1 and isinstance(o[0], str) else unknown("format"))])
                        or unknown("format")] + rest
            if name in ("lower", "upper") and all(isinstance(o, tuple) and all(isinstance(p, str) for p in o) for o in obj):
                return [[tuple(getattr(p, name)() for p in o) for o in obj]] + rest
            if name in ("sub", "gsub", "rep") and any(isinstance(o, tuple) and any(isinstance(p, (str, Lines)) for p in o) for o in obj):
                return [[o for o in obj if isinstance(o, tuple)]] + rest   # (trimmed, cut to a dialog's length, a number filled in)
            if name in ("setTitle", "setMessage") and args:
                self.send(args[0], "ModalWindow")
            args = [obj] + args
            fns = [f for f in self.index(obj, [(name,)], name) if isinstance(f, Func)]
        else:
            fn, name = e[1], ""
            more = 3 if e[2] and e[2][-1][0] in ("call", "method") else 0   # say(player, f()): f may give several values
            full = self.values(e[2], scope, len(e[2]) + more)
            args = full[:len(e[2])]
            if fn[0] == "index" and fn[1][0] == "name" and fn[2][0] == "str":
                name = f"{fn[1][1]}.{fn[2][1]}"
            elif fn[0] == "name":
                name = fn[1]
            if name == "string.format" and args:
                return [uniq([r for o in args[0] if isinstance(o, tuple) for r in
                              (self.fill(o[0], args[1:]) if len(o) == 1 and isinstance(o[0], str) else unknown("format"))])
                        or unknown("format")] + rest
            if name == "tostring" and args:
                return [args[0]] + rest
            if name == "table.insert" and len(args) >= 2:
                for t in args[0]:
                    if isinstance(t, Table):
                        t.items = uniq(t.items + args[-1])
                return [unknown(name)] + rest
            if name == "table.concat" and args:
                sep = args[1][0][0] if len(args) > 1 and isinstance(args[1][0], tuple) and isinstance(args[1][0][0], str) else ""
                tables = [t for t in args[0] if isinstance(t, Table)]
                return [uniq([r for t in ([t for t in tables if t.items] or tables) for r in self.join(t, sep)])
                        or unknown(name)] + rest
            if name in ("pcall", "xpcall") and args:
                fns = [f for f in args[0] if isinstance(f, Func)]
                got = self.enter(fns, args[1:], want) if fns else []
                return ([unknown(name)] + got + rest)[:max(want, 1)]
            if name == "TalkAction" and args:
                t = Table()
                self.talks[id(t)] = (t, [plain(w) for a in args for w in a if isinstance(w, tuple)])
                return [[t]] + rest
            if name in ("setmetatable",) and args:
                return [args[0]] + rest
            if name == "ModalWindow" and len(args) >= 3:
                self.send(args[1], "ModalWindow")
                self.send(args[2], "ModalWindow")
            if name in EVENTS:
                return [[Table()]] + rest
            if name == "select" and len(full) > 1 and e[2][0][0] == "num" and int(e[2][0][1]) < len(full):
                return [full[int(e[2][0][1])]] + rest
            fns = [f for f in self.eval(fn, scope) if isinstance(f, Func)]
            args = full
        if fns:
            return self.enter(fns, args, want)
        for a in args:   # a function handed to the engine (addEvent, a dialog's answer) is run too
            for f in a:
                if isinstance(f, Func) and self.stack:
                    self.enter([f], [], 1)
        number = bool(re.search(r"(?i)^(#|math\.|os\.time|tonumber|get(Level|Count|Money|Bank\w*|Magic\w*|Health|\w*Points))", name.split(":")[-1]))
        return [unknown(name, number)] + rest

    def enter(self, fns, args, want):
        out = [[] for _ in range(want)]
        for f in fns[:FEW]:
            if any(f is g for g in self.stack) or len(self.stack) >= DEPTH:
                got = [[unknown("deep")] * want]
            else:
                key = (id(f.block), id(f.scope), tuple(
                    tuple(v if v is None or isinstance(v, tuple) else id(v) for v in a[:40]) for a in args))
                if key in self.memo:
                    got = self.memo[key]
                else:
                    self.reached.add(id(f.block))
                    s = Scope(f.scope)
                    for i, p in enumerate(f.params):
                        s.vars[p] = args[i] if i < len(args) else unknown(p)
                    got, path = [], self.path
                    self.stack.append(f)
                    self.path = f.path
                    self.run(f.block, s, got)
                    self.path = path
                    self.stack.pop()
                    self.memo[key] = got
            for r in got:
                for i in range(want):
                    out[i] += r[i] if i < len(r) else [None]
        return [uniq(v) or unknown("nothing") for v in out]


# ================================================================ the tables, as lib/spirebound/i18n.lua reads them
def lua_to_regex(pattern: str) -> re.Pattern:
    """A Lua pattern as the tables use them: %d %s %a %w, %<sign>, [sets], + * - ?, captures, ^ and $."""
    classes = {"d": r"\d", "s": r"\s", "a": "[A-Za-z]", "w": r"[A-Za-z0-9]", "u": "[A-Z]", "l": "[a-z]", "S": r"\S", "D": r"\D"}
    out, i, atom = "", 0, False
    while i < len(pattern):
        c = pattern[i]
        if c == "%":
            i += 1
            out += classes.get(pattern[i], re.escape(pattern[i]))
            atom = True
        elif c == "[":
            j = i + 1
            body = ""
            while pattern[j] != "]" or j == i + 1:
                if pattern[j] == "%":
                    j += 1
                    body += classes.get(pattern[j], re.escape(pattern[j])).strip("[]") if pattern[j] in "dsw" else re.escape(pattern[j])
                else:
                    body += pattern[j]
                j += 1
            out += "[" + body + "]"
            i, atom = j, True
        elif c == "^" and i == 0:
            out += r"\A"
        elif c == "$" and i == len(pattern) - 1:
            out += r"\Z"
        elif c in "()":
            out += c
            atom = c == ")"
        elif c in "+*?" and atom:
            out += c
            atom = False
        elif c == "-" and atom:
            out += "*?"
            atom = False
        elif c == ".":
            out += "."
            atom = True
        else:
            out += re.escape(c)
            atom = True
        i += 1
    return re.compile(out, re.S)


class Dict:
    """One language's table with the library's own lookup: exact, rules, then a run of known sentences."""

    def __init__(self, lang: str):
        import gen_i18n as G
        col = {"pt": 1, "es": 2}[lang]
        self.exact = {r[0]: r[col] for r in G.EXACT}
        self.rules = [(lua_to_regex(r[0]), r[col], set(r[3]) if len(r) > 3 else set()) for r in G.RULES]
        self.items = {r[0]: r[col] for r in G.ITEM_EXACT}
        self.item_rules = [(lua_to_regex(r[0]), r[col], set(r[3]) if len(r) > 3 else set()) for r in G.ITEM_RULES]
        self.used: set[int] = set()

    def lookup(self, text, depth, items=False):
        exact, rules = (self.items, self.item_rules) if items else (self.exact, self.rules)
        if text in exact:
            return exact[text]
        for rx, repl, inner in rules:
            m = rx.search(text)
            if not m:
                continue
            caps, bad = list(m.groups()), False
            if depth < 3:
                for i in inner:
                    t = self.translate(caps[i - 1], depth + 1)
                    if t == caps[i - 1] and re.search("[A-Za-z]", t):
                        bad = True
                    caps[i - 1] = t
            if bad:
                continue
            self.raw = [c for i, c in enumerate(m.groups(), 1) if i not in inner]
            return re.sub(r"%(.)", lambda k: caps[int(k.group(1)) - 1] if k.group(1).isdigit() else k.group(1), repl)
        return None

    def translate(self, text, depth=0):
        hit = self.lookup(text, depth)
        if hit is not None:
            return hit
        parts, start = [], 0
        for m in re.finditer(r"[.!?] ", text):
            parts.append(text[start:m.start() + 1])
            start = m.end()
        parts.append(text[start:])
        if depth > 0 and len(parts) == 1:
            whole = self.lookup(text, depth, True)
            if whole is not None:
                return whole
            out = [self.lookup(p, depth, True) for p in text.split(", ")]
            return text if None in out else ", ".join(out)
        if not 2 <= len(parts) <= 16:
            return text
        best = [""] + [None] * len(parts)
        for i in range(1, len(parts) + 1):
            for j in range(i - 1, -1, -1):
                if best[j] is not None:
                    t = self.lookup(" ".join(parts[j:i]), depth)
                    if t is not None:
                        best[i] = (best[j] + " " + t) if j else t
                        break
        return best[-1] if best[-1] is not None else text


NUMBER, WORD = "12", "Zorvak"


def samples(text):
    """The line with its marks filled in: a number, then a name, then each mix (up to four marks)."""
    marks = [p for p in text if isinstance(p, Mark)]
    if marks:   # "1 minute left" may have a row of its own
        yield "".join(p if isinstance(p, str) else "1" for p in text)
    ways = itertools.product(*[(NUMBER,) if m.number else (NUMBER, WORD) for m in marks]) if len(marks) <= 6 \
        else [tuple(NUMBER for _ in marks), tuple(NUMBER if m.number else WORD for m in marks)]
    for way in ways:
        it = iter(way)
        yield "".join(p if isinstance(p, str) else next(it) for p in text)


def words_in(s: str) -> bool:
    return bool(re.search(r"[A-Za-z]{2}", re.sub(r"<\d+>|![a-z]+", "", s)))


def half_english(text, out) -> bool:
    """Three plain English words in a row that came through untouched: an older, wider rule caught only the start."""
    for p in text:
        if isinstance(p, str):
            for name in KEPT:
                p = p.replace(name, "|")
            words = re.sub(r"![a-z]+(?: [a-z]+)*|<[^>]*>|\([^)]*\bshop\b[^)]*\)", " | ", p).split()
            for i in range(len(words) - 2):
                run = words[i:i + 3]
                if all(re.fullmatch(r"[A-Za-z']+[,.:]?", w) for w in run) and sum(w[0].islower() for w in run) >= 2 \
                        and " ".join(run) in out:
                    return True
    return False


def fill_word(word: str) -> str:
    return re.sub(r"<\d+>", NUMBER, word)


def untranslated(text, dicts):
    """None when every language has the line; else what is missing: "" for the line itself, or the parts (a mark's
    known words) with which it is still English."""
    def works(s):
        return all(d.translate(s) != s and not half_english(text, d.translate(s)) for d in dicts)
    worded = [i for i, p in enumerate(text) if isinstance(p, Mark) and p.words]
    if any(works(s) for s in samples(text)) and not worded:
        return None
    if not worded:
        return ""
    # each part with each thing it can be, the other parts at their first known word
    base = [p if isinstance(p, str) else fill_word(p.words[0]) if p.words else NUMBER if p.number else WORD for p in text]
    others = [[p if isinstance(p, str) else NUMBER if p.number or not k else WORD for p in text] for k in (0, 1)]
    bad = []
    for i in worded:
        for word in text[i].words:
            tries = []
            for b in [base] + others:
                b = list(b)
                b[i] = fill_word(word)
                tries.append("".join(b))
            if not any(works(t) for t in tries):
                bad.append(word)
    if not bad:
        return None
    return "" if len(bad) == sum(len(text[i].words) for i in worded) else " | ".join(dict.fromkeys(bad))


def translated(text, dicts) -> bool:
    return untranslated(text, dicts) is None


def filled(text):
    """#first_heal#: SpireFacts.fill puts the number in before the line is sent (lib/spirebound/facts.lua)."""
    for p in text:
        if isinstance(p, str):
            for bit in re.split(r"(#[a-z_]+#)", p):
                if bit:
                    yield Mark(True, hint=bit) if re.fullmatch(r"#[a-z_]+#", bit) else bit
        else:
            yield p


def lines_of(text, how):
    """The lines the library looks up one by one: a dialog goes line by line, everything else as one text."""
    out, cur = [], []

    if how == "ModalWindow" and any(isinstance(p, Lines) for p in text):
        return [(Mark(hint="a window's text of several lines, looked up as one text"),)]

    def flush():
        nonlocal cur
        if cur:
            out.append(tuple(cur))
        cur = []
    for p in filled(text):
        if isinstance(p, Lines):
            flush()
            for q in p.parts:
                out += lines_of(q, how)
        elif isinstance(p, str) and how in ("showTextDialog",):
            bits = p.split("\n")
            for i, b in enumerate(bits):
                if i:
                    flush()
                if b:
                    cur.append(b)
        else:
            cur.append(p)
    flush()
    return out


# ================================================================ the sweep
def collect(extra: dict[str, str] | None = None):
    """{command (or "file.lua: the rest"): (lines, unread)}; extra: a planted script, name -> source (the selftest)."""
    sys.setrecursionlimit(10000)
    w = Walker()
    order = re.findall(r'spirebound/([a-z_0-9]+\.lua)', (LIB.parent / "lib.lua").read_text(encoding="utf-8"))
    libs = [LIB / n for n in order if (LIB / n).exists()] + [p for p in sorted(LIB.glob("*.lua")) if p.name not in order]
    for p in libs:
        if not p.name.startswith("i18n"):
            w.load(p)
    found, files = {}, [(p, None) for p in sorted(SCRIPTS.glob("*.lua")) if not p.name.startswith("dev_")]
    files += [(SCRIPTS / n, s) for n, s in (extra or {}).items()]
    loaded = []
    for p, src in files:
        before = set(w.talks)
        scope = w.load(p, src)
        loaded.append((p, scope, [w.talks[k] for k in w.talks if k not in before]))

    def note(key, own=None):
        lines, unread = found.setdefault(key, ({}, set()))
        for value, how, path in w.sends:
            for v in value:
                if not isinstance(v, tuple):
                    continue
                for line in lines_of(v, how):
                    text = plain(line)
                    if own and path.removeprefix("lib/") != own:
                        continue   # (an event's text from another system: not this command's)
                    if words_in(text):
                        lines.setdefault(text, (line, path))
                    elif any(isinstance(m, Mark) and not m.number for m in line):
                        hint = " / ".join(m.hint for m in line if isinstance(m, Mark))
                        unread.add(f"{path}: {how}({text})  [{hint}]")
        w.sends = []

    for p, scope, talks in loaded:
        if not any(n.startswith("!") for _t, names in talks for n in names):
            continue
        w.recording, w.reached = True, set()
        gm = set()
        for t, names in talks:
            fns = [f for f in t.fields.get("onSay", []) if isinstance(f, Func)]
            if not any(n.startswith("!") for n in names):
                gm |= {id(f.block) for f in fns}
                continue
            w.memo, w.sends = {}, []
            w.enter(fns, [], 1)
            note(" ".join(n for n in names if n.startswith("!")))
        # the file's other texts to players (its events and doors): every function of the file not reached yet
        w.memo, w.sends = {}, []
        rest = []
        for v in list(scope.vars.values()):
            for x in v:
                if isinstance(x, Func) and x.path == p.name:
                    rest.append(x)
                elif isinstance(x, Table) and x.fields:
                    rest += [f for fv in x.fields.values() for f in fv if isinstance(f, Func) and f.path == p.name]
        for f in rest:
            if id(f.block) not in w.reached and id(f.block) not in gm:
                w.enter([f], [], 1)
        if w.sends:
            note(f"{p.name}: the rest", p.name)
        w.recording = False
    return found


def row_problems():
    """Every row here must match its own English line and be found by the lookup; so must the lines read by hand."""
    import gen_i18n as G
    out = []
    for kind, rows in (("row", ROWS), ("item", ITEMS)):
        for en, pt, es in rows:
            _k, *r = G.marked_row(en, pt, es)
            if _k == "rule":
                sample = re.sub(r"<\d+>", NUMBER, en)
                if not lua_to_regex(r[0]).search(sample):
                    out.append(f"{kind}: its own pattern does not match: {en}")
                    continue
            else:
                sample = en
            for lang in ("pt", "es"):
                d = DICTS[lang]
                if (d.lookup(sample, 1, True) if kind == "item" else d.lookup(sample, 0)) is None:
                    out.append(f"{lang} {kind}: not found by the lookup: {en}")
    for lang, d in DICTS.items():
        for line in BY_HAND:
            got = d.translate(line)
            if got == line or half_english((line,), got):
                out.append(f"{lang} by hand: {line[:120]!r}" + ("" if got == line else f" -> {got[:160]!r}"))
        for name in ("secrets.lua", "floor2_secrets.lua"):   # the riddles !finds shows from a bottle
            for hint in re.findall(r'hint = ("(?:[^"\\]|\\.)*")', (LIB / name).read_text(encoding="utf-8")):
                if d.translate(lua_string(hint), 1) == lua_string(hint):
                    out.append(f"{lang}: a riddle of {name} is not translated: {hint[:80]}")
    return out


DICTS: dict[str, Dict] = {}


def sweep(only=(), verbose=False, extra=None, quiet=False):
    DICTS.update({lang: Dict(lang) for lang in ("pt", "es")})
    dicts = list(DICTS.values())
    missing, total, unread_all, skipped, commands = [], 0, 0, 0, 0
    say = (lambda *_: None) if quiet else print
    for key, (lines, unread) in sorted(collect(extra).items()):
        if only and not any(o in key.split() for o in only):
            continue
        commands += key.startswith("!")
        bad = []
        for text, (line, path) in lines.items():
            if text in SKIP:
                skipped += 1
                continue
            part = untranslated(line, dicts)
            if part is not None and not (part and all(w in SKIP for w in part.split(" | "))):
                bad.append((text, line, path, part))
        total += len(lines)
        unread_all += len(unread)
        say(f"{key}: {len(lines)} lines, {len(bad)} untranslated" + (f", {len(unread)} could not read" if unread else ""))
        for text, line, path, part in bad:
            say(f"    [{path}] {text!r}" + (f"   only with: {part[:None if verbose else 300]}" if part else ""))
            for i, m in enumerate((m for m in line if isinstance(m, Mark)), 1):
                if m.words:
                    say(f"        <{i}>: " + " | ".join(m.words)[:None if verbose else 160])
                elif verbose:
                    say(f"        <{i}>: {m.hint}{' (number)' if m.number else ''}")
        for u in sorted(unread):
            say(f"    could not read: {u}")
        missing += [b[0] for b in bad]
    probs = row_problems()
    for p in probs:
        say("PROBLEM:", p)
    say(f"i18n_commands: {commands} commands, {total} lines, {len(missing)} untranslated, {skipped} skipped, "
        f"{unread_all} could not read, {len(probs)} row problems")
    return missing, probs


PLANT = """
local planted = TalkAction("!i18nplant")
local function why(player)
	if player:getLevel() < 5 then
		return false, "This planted line has no translation, climber."
	end
	return true, string.format("You are level %d. Protection ends at level %d, so other players can fight you outside town.", player:getLevel(), 20)
end
function planted.onSay(player, words, param)
	local ok, text = why(player)
	if not ok then
		player:sendCancelMessage(text)
		return false
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Another planted line for " .. player:getName() .. ", also unknown.")
	return false
end
planted:register()
"""


def selftest():
    missing, probs = sweep(["!i18nplant"], extra={"i18n_plant.lua": PLANT}, quiet=True)
    checks = [
        ("the planted lines are reported, and only those", sorted(missing) == [
            "Another planted line for <1>, also unknown.", "This planted line has no translation, climber."]),
        ("without the plant the command is not there", sweep(["!i18nplant"], quiet=True)[0] == []),
        ("a wider rule that catches only the start counts as English",
         half_english(("You bought ", Mark(), ". It belongs to your account."), "Você comprou a house. It belongs to your account.")),
        ("every row matches its own English line", not probs),
    ]
    for what, ok in checks:
        print("ok  " if ok else "FAIL", what)
    return all(ok for _w, ok in checks)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "-v"]
    if args[:1] == ["sweep"]:
        missing, probs = sweep(args[1:], "-v" in sys.argv)
        sys.exit(1 if missing or probs else 0)
    if args[:1] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    sys.exit(__doc__)



# ---------------------------------------------------------------- the Store Inbox, gold, Captain Dorrow's weapon (Dorrow play,
# 2026-12-23): one sentence per row, because Dorrow's reply is put together from sentences
ITEMS += [
    ("{sword} or {axe} or {club}", "{sword} ou {axe} ou {club}", "{sword} o {axe} o {club}"),
    ("{bow} or {crossbow} or {spear}", "{bow} ou {crossbow} ou {spear}", "{bow} o {crossbow} o {spear}"),
]
ROWS += [
    ("To open your Store Inbox, click the purse button in your equipment panel, then drag the item into your backpack or hand.",
     "Para abrir sua caixa de entrada da loja, clique no botão da bolsa no painel de equipamento e arraste o item para a mochila ou a mão.",
     "Para abrir tu buzón de la tienda, pulsa el botón de la bolsa en el panel de equipo y arrastra el objeto a tu mochila o tu mano."),
    ("Your gold coins take up room: right-click a stack of 100 gold coins to change it into 1 platinum coin, or bank your gold with Banker Tolliver in Hearthgate.",
     "Suas moedas de ouro ocupam espaço: clique com o botão direito numa pilha de 100 moedas de ouro para trocá-la por 1 moeda de platina, ou guarde seu ouro com Banker Tolliver em Hearthgate.",
     "Tus monedas de oro ocupan sitio: haz clic derecho en una pila de 100 monedas de oro para cambiarla por 1 moneda de platino, o guarda tu oro con Banker Tolliver en Hearthgate."),
    ("Level 7! Gold piles up fast: right-click a stack of 100 gold coins to change it into 1 platinum coin, or bank it with Banker Tolliver in Hearthgate.",
     "Nível 7! O ouro se acumula rápido: clique com o botão direito numa pilha de 100 moedas de ouro para trocá-la por 1 moeda de platina, ou guarde-o com Banker Tolliver em Hearthgate.",
     "¡Nivel 7! El oro se acumula rápido: haz clic derecho en una pila de 100 monedas de oro para cambiarla por 1 moneda de platino, o guárdalo con Banker Tolliver en Hearthgate."),
    ("Your new weapon is in your hand; what you held before is in your backpack.",
     "Sua arma nova está na sua mão; o que você segurava antes está na mochila.",
     "Tu arma nueva está en tu mano; lo que tenías antes está en tu mochila."),
    ("Keep the weapon in your hand: your familiarity and Mastery with it only grow while you hold it.",
     "Mantenha a arma na mão: sua familiaridade e sua Mastery com ela só crescem enquanto você a segura.",
     "Mantén el arma en tu mano: tu familiaridad y tu Mastery con ella solo crecen mientras la sostienes."),
    ("Here: the <1>, yours to keep.", "Aqui: a <1>, é sua.", "Aquí: la <1>, es tuya."),
    ("It's in your hand now.", "Agora está na sua mão.", "Ahora está en tu mano."),
    ("Your backpack was full: it's in your Store Inbox.", "Sua mochila estava cheia: está na sua caixa de entrada da loja.",
     "Tu mochila estaba llena: está en tu buzón de la tienda."),
    ("It's in your backpack: drag it into your weapon hand.", "Está na sua mochila: arraste-a para a mão da arma.",
     "Está en tu mochila: arrástrala a la mano del arma."),
    ("Ask me for a {quest} to temper it.", "Peça-me uma {quest} para temperá-la.", "Pídeme una {quest} para templarla."),
    ("Level <1>! The barracks owes you a weapon: the <2>.", "Nível <1>! O quartel lhe deve uma arma: a <2>.",
     "¡Nivel <1>! El cuartel te debe un arma: la <2>."),
    ("Level <1>! The barracks owes you a weapon.", "Nível <1>! O quartel lhe deve uma arma.", "¡Nivel <1>! El cuartel te debe un arma."),
    ("Which kind: <1>?", "De que tipo: <t1>?", "¿De qué tipo: <t1>?"),
    ("Pick your weapon first: <1>.", "Escolha sua arma primeiro: <t1>.", "Elige tu arma primero: <t1>."),
    ("Then ask me for a {quest}.", "Depois me peça uma {quest}.", "Después pídeme una {quest}."),
    ("Here: a new <1>, tier 0.", "Aqui: uma nova <1>, tier 0.", "Aquí: una nueva <1>, tier 0."),
    ("Look after this one.", "Cuide bem desta.", "Cuida bien de esta."),
]


if __name__ == "__main__":
    main()
