#!/usr/bin/env python3
"""Portuguese and Spanish for the pop-up windows (ModalWindow: title, text, buttons, choices) and the Journal's pages, and
the sweep that finds the ones still in English (roadmap 6.3, 2026-12-23).

ROWS and ITEMS are merged into tools/gen_i18n.py's tables like tools/i18n_commands.py's, with the same marks: <1>, <2>...
a part the script adds; <t1> in a translation: that part is translated too, from ITEMS. Names stay English (Q159).

    python tools/i18n_windows.py sweep [-v]    every pop-up and every Journal page; exit 1 if a line is left in English
    python tools/i18n_windows.py selftest      plants an untranslated window and Journal line and proves both are reported

How the game looks a text up (lib/spirebound/i18n.lua, SpireI18n.translateLine and translateText, copied in `look_up` here):
the whole text, else line by line; a line that is not known is tried once more without its indent or its "[x] " in front.
The Journal's fixed words on the client (tab names, the Commands tab) are in client/modules/game_spirebound/journal.lua:
the sweep checks that every one of them has its Portuguese and Spanish there. The task window, the Spire Shop window and the
floor line (tasks, shop, spirebound .lua and .otui) keep theirs in labels.lua, one line a word and language: the sweep reads
every label('key', 'English') there, and also reports a shown text that does not go through label() at all.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROWS: list[tuple[str, str, str]] = []
ROWS += [   # the Spire Shop window's own words (the server sends them; lib/spirebound/i18n.lua translates the message)
    ("Everything here is looks, homes and comforts: nothing gives strength. Coins are bought on the website.",
     "Tudo aqui é aparência, casa e conforto: nada dá força. As moedas são compradas no site.",
     "Todo aquí es apariencia, hogar y comodidad: nada da fuerza. Las monedas se compran en la web."),
    ("Look only: the shop is shut until launch. You can browse and try things on; nothing can be bought.",
     "Só para ver: a loja fica fechada até o lançamento. Você pode olhar e experimentar; nada pode ser comprado.",
     "Solo para mirar: la tienda está cerrada hasta el lanzamiento. Puedes mirar y probarte cosas; no se puede comprar nada."),
    ("Given to accounts that have bought <1> coins in all: never sold.",
     "Dado às contas que já compraram <1> moedas no total: nunca é vendido.",
     "Se da a las cuentas que han comprado <1> monedas en total: nunca se vende."),
    ("Outfits", "Trajes", "Atuendos"),
    ("Mounts and tack", "Montarias e arreios", "Monturas y arreos"),
    ("Wings, auras, trails", "Asas, auras, rastros", "Alas, auras, estelas"),
    ("Effects", "Efeitos", "Efectos"),
    ("Name and identity", "Nome e identidade", "Nombre e identidad"),
    ("This season only", "Só nesta temporada", "Solo esta temporada"),
    ("House pieces", "Peças para a casa", "Piezas para la casa"),
    ("Room sets", "Conjuntos de sala", "Conjuntos de sala"),
]
ITEMS: list[tuple[str, str, str]] = []


def _command_items():
    import i18n_commands
    return i18n_commands.ITEMS


# ---------------------------------------------------------------- pop-up windows: buttons
ROWS += [
    ("Choose", "Escolher", "Elegir"), ("Not yet", "Ainda não", "Todavía no"), ("Yes, <1>", "Sim, <1>", "Sí, <1>"),
    ("Go back", "Voltar", "Volver"), ("Hire", "Contratar", "Contratar"), ("Close", "Fechar", "Cerrar"),
    ("Join", "Entrar", "Unirse"), ("Unlist", "Sair da lista", "Salir de la lista"), ("List me", "Anunciar-me", "Anunciarme"),
    ("Next", "Próximo", "Siguiente"), ("Back", "Voltar", "Volver"), ("Cook", "Cozinhar", "Cocinar"),
    ("Try new", "Experimentar", "Probar algo nuevo"), ("Feast", "Banquete", "Banquete"), ("Add", "Adicionar", "Añadir"),
    ("Cook these", "Cozinhar estes", "Cocinar estos"), ("Clear", "Limpar", "Vaciar"), ("Set out", "Servir", "Servir"),
    ("Go", "Ir", "Ir"), ("Cancel", "Cancelar", "Cancelar"),
]

# ---------------------------------------------------------------- the choice of a path or a style (calling.lua)
ROWS += [
    ("Choose your path", "Escolha o seu caminho", "Elige tu camino"),
    ("Choose your style", "Escolha o seu estilo", "Elige tu estilo"),
    ("This is permanent", "Isto é permanente", "Esto es permanente"),
    ("Choose <1> for good? Only a Mastery Respec Scroll from the shop can undo it.",
     "Escolher <1> para sempre? Só um Mastery Respec Scroll da loja pode desfazer isso.",
     "¿Elegir <1> para siempre? Solo un Mastery Respec Scroll de la tienda puede deshacerlo."),
]
_GAIN = [
    ("a little more damage and healing", "um pouco mais de dano e de cura", "un poco más de daño y de curación"),
    ("less damage taken and a little more damage; Riposte Guard strikes back when you block",
     "menos dano recebido e um pouco mais de dano; Riposte Guard revida quando você bloqueia",
     "menos daño recibido y un poco más de daño; Riposte Guard devuelve el golpe cuando bloqueas"),
    ("less damage taken while a shield is in hand; Shieldwall Vow guards the party",
     "menos dano recebido com um escudo na mão; Shieldwall Vow protege o grupo",
     "menos daño recibido con un escudo en la mano; Shieldwall Vow protege al grupo"),
    ("more damage", "mais dano", "más daño"),
    ("more damage and speed", "mais dano e velocidade", "más daño y velocidad"),
    ("more damage from 4 tiles or further", "mais dano a 4 quadrados ou mais de distância", "más daño a 4 casillas o más de distancia"),
    ("more damage with everything", "mais dano com tudo", "más daño con todo"),
    ("more damage with no shield; an off-hand blade strikes after every hit",
     "mais dano sem escudo; uma lâmina na outra mão golpeia depois de cada acerto",
     "más daño sin escudo; una hoja en la otra mano golpea después de cada acierto"),
    ("more damage, and each hit also strikes the monsters beside your target",
     "mais dano, e cada golpe também acerta os monstros ao lado do seu alvo",
     "más daño, y cada golpe alcanza también a los monstruos junto a tu objetivo"),
    ("more damage, burning ground", "mais dano, chão em chamas", "más daño, suelo en llamas"),
    ("more damage, traps, Snare Net from the bow and slowing shots; holds last up to 25% longer",
     "mais dano, armadilhas, Snare Net pelo arco e tiros que deixam lento; o que prende dura até 25% mais",
     "más daño, trampas, Snare Net con el arco y disparos que ralentizan; lo que inmoviliza dura hasta un 25% más"),
    ("more damage; Verdant Lash heals while it hurts", "mais dano; Verdant Lash cura enquanto fere", "más daño; Verdant Lash cura mientras hiere"),
    ("more damage; roots and slows last up to 20% longer",
     "mais dano; raízes e lentidões duram até 20% mais",
     "más daño; las raíces y ralentizaciones duran hasta un 20% más"),
    ("more damage; slows and knock-backs last up to 20% longer",
     "mais dano; lentidões e empurrões duram até 20% mais",
     "más daño; las ralentizaciones y los empujones duran hasta un 20% más"),
    ("more healing and stronger party buffs; Second Dawn",
     "mais cura e bônus de grupo mais fortes; Second Dawn",
     "más curación y mejoras de grupo más fuertes; Second Dawn"),
    ("more healing; Sanctuary Bloom", "mais cura; Sanctuary Bloom", "más curación; Sanctuary Bloom"),
    ("much less damage taken and more health; Iron Bastion taunts every monster near you and nobody can push you",
     "muito menos dano recebido e mais vida; Iron Bastion provoca todos os monstros perto de você e ninguém pode empurrar você",
     "mucho menos daño recibido y más vida; Iron Bastion provoca a todos los monstruos cercanos y nadie puede empujarte"),
    ("much more damage against a single target", "muito mais dano contra um único alvo", "mucho más daño contra un solo objetivo"),
    ("much more damage at range and critical hits", "muito mais dano à distância e acertos críticos", "mucho más daño a distancia y golpes críticos"),
    ("much more damage; thorns that poison the ground", "muito mais dano; espinhos que envenenam o chão", "mucho más daño; espinas que envenenan el suelo"),
    ("roots and slows up to 25% longer, the briar wall, a freezing field",
     "raízes e lentidões até 25% mais longas, o muro de espinheiros, um campo congelante",
     "raíces y ralentizaciones hasta un 25% más largas, el muro de zarzas, un campo helado"),
    ("the hardest-hitting Vanguard; off-hand strikes heal you; harder hits below half health",
     "o Vanguard que bate mais forte; golpes da outra mão curam você; golpes mais fortes abaixo de metade da vida",
     "el Vanguard que golpea más fuerte; los golpes de la otra mano te curan; golpes más fuertes por debajo de la mitad de la vida"),
    ("your marks make a monster take 20% more damage from everyone and jump on when it dies; Hex Spread marks three at 10%",
     "suas marcas fazem um monstro receber 20% mais dano de todos e saltam para outro quando ele morre; Hex Spread marca três a 10%",
     "tus marcas hacen que un monstruo reciba un 20% más de daño de todos y saltan a otro cuando muere; Hex Spread marca a tres al 10%"),
    ("your party dodges more and moves faster, gets 0.3 s more warning of a boss's big hit, and sees invisible monsters near you",
     "seu grupo esquiva mais e anda mais rápido, tem 0,3 s a mais de aviso do golpe forte de um chefe e vê monstros invisíveis perto de você",
     "tu grupo esquiva más y se mueve más rápido, tiene 0,3 s más de aviso del golpe fuerte de un jefe y ve a los monstruos invisibles cerca de ti"),
]
_COST = [
    ("10% less damage against unmarked targets", "10% menos dano contra alvos sem marca", "10% menos de daño contra objetivos sin marca"),
    ("10% less damage with area attacks", "10% menos dano com ataques em área", "10% menos de daño con ataques de área"),
    ("10% less damage with area spells", "10% menos dano com magias em área", "10% menos de daño con hechizos de área"),
    ("10% less damage, and your heals are gone", "10% menos dano, e você perde as suas curas", "10% menos de daño, y pierdes tus curaciones"),
    ("a little less damage than Blightcaller", "um pouco menos de dano que Blightcaller", "un poco menos de daño que Blightcaller"),
    ("a little less healing than a Lifebinder", "um pouco menos de cura que um Lifebinder", "un poco menos de curación que un Lifebinder"),
    ("little crowd control", "pouco controle de grupos", "poco control de grupos"),
    ("no shield, so no shield defence", "sem escudo, então sem a defesa do escudo", "sin escudo, y por tanto sin su defensa"),
    ("nothing", "nada", "nada"),
    ("nothing while you hold a shield", "nada enquanto você segura um escudo", "nada mientras lleves un escudo"),
    ("you deal 15% less damage", "você causa 15% menos dano", "haces un 15% menos de daño"),
    ("you deal 20% less damage", "você causa 20% menos dano", "haces un 20% menos de daño"),
    ("you take 10% more damage", "você recebe 10% mais dano", "recibes un 10% más de daño"),
]
_ROLES = [r for r in _command_items() if r[0] in (
    "the shield tank", "the off-hand fighter", "the sharpshooter", "control and support", "raw destruction", "control and tempo",
    "damage with crowd control", "support and healing", "the fortress", "the knight", "the berserker", "the cleaver", "the boss sniper",
    "the hunter", "the trapper", "the scout", "the boss-breaker", "the wildfire", "the skirmisher", "the hexer", "the damage dealer",
    "the controller", "the lifeline", "the battle healer")]
ROWS += [("<1>. <2>, %s." % en, "<1>. <2>, %s." % pt, "<1>. <2>, %s." % es) for en, pt, es in _ROLES]
ROWS += [("<1> (%s)" % en, "<1> (%s)" % pt, "<1> (%s)" % es) for en, pt, es in _ROLES]   # the two choices
# (whole lines, one for each: a gain holds commas, so it is never looked up as a list)
ROWS += [("Gain: %s." % en, "Você ganha: %s." % pt, "Ganas: %s." % es) for en, pt, es in _GAIN]
ROWS += [("Give up: %s." % en, "Você perde: %s." % pt, "Pierdes: %s." % es) for en, pt, es in _COST]

# ---------------------------------------------------------------- hired companions, the Company Board
ROWS += [("Hired %s: %s" % (who, en), "Hired %s: %s" % (who, pt), "Hired %s: %s" % (who, es)) for who, en, pt, es in (
    ("Shieldbearer", "holds monsters' attention with a taunt and a heavy guard",
     "prende a atenção dos monstros com uma provocação e uma guarda pesada",
     "mantiene la atención de los monstruos con una provocación y una guardia pesada"),
    ("Mender", "heals the one who hired it and its fellow companion",
     "cura quem o contratou e o outro companheiro", "cura a quien lo contrató y al otro compañero"),
    ("Striker", "melee damage", "dano corpo a corpo", "daño cuerpo a cuerpo"))]
_NOTES = [
    ("need a healer", "preciso de alguém que cure", "necesito a alguien que cure"),
    ("need a front line", "preciso de uma linha de frente", "necesito una primera línea"),
    ("need more damage", "preciso de mais dano", "necesito más daño"),
    ("I can heal", "eu posso curar", "puedo curar"),
    ("I can hold the front", "eu posso segurar a linha de frente", "puedo aguantar la primera línea"),
    ("first time, go easy", "primeira vez, vá com calma", "primera vez, con calma"),
    ("we know the fight", "conhecemos a luta", "conocemos la pelea"),
]
ROWS += [("any path welcome", "qualquer caminho é bem-vindo", "cualquier camino es bienvenido")] + _NOTES
ROWS += [
    ("the Stonehorn Ram (Stair Key) (<1> to <2> climbers, level <3>)", "o Stonehorn Ram (Stair Key) (<1> a <2> escaladores, nível <3>)",
     "el Stonehorn Ram (Stair Key) (<1> a <2> escaladores, nivel <3>)"),
    ("<1> (<2> to <3> climbers, level <4>)", "<t1> (<2> a <3> escaladores, nível <4>)", "<t1> (<2> a <3> escaladores, nivel <4>)"),
    ("<1>: <2>, level <3> <4>, <5> of <6> (<7>)", "<t1>: <2>, nível <3> <4>, <5> de <6> (<t7>)", "<t1>: <2>, nivel <3> <4>, <5> de <6> (<t7>)"),
]

# ---------------------------------------------------------------- the cooking windows
ROWS += [
    ("Cooking <1> (the highest).", "Culinária <1> (o máximo).", "Cocina <1> (el máximo)."),
    ("Cooking <1> (<2> of <3> experience to Cooking <4>).", "Culinária <1> (<2> de <3> de experiência para Culinária <4>).",
     "Cocina <1> (<2> de <3> de experiencia para Cocina <4>)."),
    ("Cooking <1>: <2> of <3> experience to Cooking <4>.", "Culinária <1>: <2> de <3> de experiência para Culinária <4>.",
     "Cocina <1>: <2> de <3> de experiencia para Cocina <4>."),
    ("Well fed: <1>, 1 minute of play left.", "Bem alimentado: <1>, falta 1 minuto de jogo.", "Bien alimentado: <1>, queda 1 minuto de juego."),
    ("Well fed: <1>, <2> minutes of play left.", "Bem alimentado: <1>, faltam <2> minutos de jogo.", "Bien alimentado: <1>, quedan <2> minutos de juego."),
    ("Stand at a cooking station (a camp fire, the Hearth, an oven or a fireplace) to cook.",
     "Fique junto de um lugar de cozinhar (uma fogueira, o Hearth, um forno ou uma lareira) para cozinhar.",
     "Ponte junto a un sitio para cocinar (una hoguera, el Hearth, un horno o una chimenea) para cocinar."),
    ("Pick a dish and press Cook, or try new ingredients together to find a recipe.",
     "Escolha um prato e aperte Cozinhar, ou experimente ingredientes novos juntos para encontrar uma receita.",
     "Elige un plato y pulsa Cocinar, o prueba ingredientes nuevos juntos para encontrar una receta."),
    ("??? (Cooking <1>)", "??? (Culinária <1>)", "??? (Cocina <1>)"),
    ("<1>: needs Cooking <2>", "<1>: precisa de Culinária <2>", "<1>: necesita Cocina <2>"),
    ("<1>: +<2> speed (missing ingredients)", "<1>: +<2> de velocidade (faltam ingredientes)", "<1>: +<2> de velocidad (faltan ingredientes)"),
    ("<1>: <2>% <3> (missing ingredients)", "<1>: <2>% <t3> (faltam ingredientes)", "<1>: <2>% <t3> (faltan ingredientes)"),
    ("<1>: +<2> speed, ready", "<1>: +<2> de velocidade, pronto", "<1>: +<2> de velocidad, listo"),
    ("<1>: +<2> speed, <3>% burn, ready", "<1>: +<2> de velocidade, <3>% de queimar, pronto", "<1>: +<2> de velocidad, <3>% de quemarse, listo"),
    ("<1>: +<2> speed, <3>, <4>% burn, ready", "<1>: +<2> de velocidade, <3>, <4>% de queimar, pronto", "<1>: +<2> de velocidad, <3>, <4>% de quemarse, listo"),
    ("<1>: +<2> speed, <3>, ready", "<1>: +<2> de velocidade, <3>, pronto", "<1>: +<2> de velocidad, <3>, listo"),
    ("<1>: <2>% <3>, <4>, <5>% burn, ready", "<1>: <2>% <t3>, <4>, <5>% de queimar, pronto", "<1>: <2>% <t3>, <4>, <5>% de quemarse, listo"),
    ("<1>: <2>% <3>, <4>% burn, ready", "<1>: <2>% <t3>, <4>% de queimar, pronto", "<1>: <2>% <t3>, <4>% de quemarse, listo"),
    ("<1>: <2>% <3>, <4>, ready", "<1>: <2>% <t3>, <4>, pronto", "<1>: <2>% <t3>, <4>, listo"),
    ("<1>: <2>% <3>, ready", "<1>: <2>% <t3>, pronto", "<1>: <2>% <t3>, listo"),
]
ITEMS += [   # what a meal does
    ("more maximum health", "mais vida máxima", "más vida máxima"),
    ("more melee and distance damage", "mais dano corpo a corpo e à distância", "más daño cuerpo a cuerpo y a distancia"),
    ("more magic damage and faster mana", "mais dano mágico e mana mais rápida", "más daño mágico y maná más rápido"),
    ("less damage taken", "menos dano recebido", "menos daño recibido"),
    ("stronger healing", "cura mais forte", "curación más fuerte"),
    ("a higher critical hit chance", "mais chance de acerto crítico", "más probabilidad de golpe crítico"),
    ("less fire damage taken", "menos dano de fogo recebido", "menos daño de fuego recibido"),
    ("less ice damage taken", "menos dano de gelo recebido", "menos daño de hielo recibido"),
    ("less earth damage taken", "menos dano de terra recebido", "menos daño de tierra recibido"),
    ("less energy damage taken", "menos dano de energia recebido", "menos daño de energía recibido"),
]
ITEMS += [   # the kinds of meal
    ("Hearty", "Farta", "Abundante"), ("Spiced", "Temperada", "Especiada"), ("Broth", "Caldo", "Caldo"),
    ("Ironskin", "Pele de ferro", "Piel de hierro"), ("Mender's", "Do curandeiro", "Del sanador"), ("Keen", "Aguçada", "Aguda"),
    ("Swift", "Veloz", "Veloz"),
    ("Warding (fire)", "Proteção (fogo)", "Protección (fuego)"), ("Warding (ice)", "Proteção (gelo)", "Protección (hielo)"),
    ("Warding (earth)", "Proteção (terra)", "Protección (tierra)"), ("Warding (energy)", "Proteção (energia)", "Protección (energía)"),
]

# ---------------------------------------------------------------- the waycrystal's window
ROWS += [
    ("<1> Waycrystal (Floor <2>)", "<1> Waycrystal (Andar <2>)", "<1> Waycrystal (Piso <2>)"),
    ("Where to? Hold still for <1> seconds after you choose. The crystal is used up when you arrive.",
     "Para onde? Fique parado por <1> segundos depois de escolher. O cristal se gasta quando você chega.",
     "¿Adónde? Quédate quieto <1> segundos después de elegir. El cristal se gasta cuando llegas."),
    ("Hearthgate (the Hearth)", "Hearthgate (o Hearth)", "Hearthgate (el Hearth)"),
    ("Floor <1>'s town", "A cidade do Andar <1>", "La ciudad del Piso <1>"),
    ("<1> (levels <2>-<3>)", "<1> (níveis <2>-<3>)", "<1> (niveles <2>-<3>)"),
]

# ---------------------------------------------------------------- the Journal: Next upgrade
_LADDERS = [
    ("SWORDS", "ESPADAS", "ESPADAS"), ("AXES", "MACHADOS", "HACHAS"), ("CLUBS", "CLAVAS", "MAZAS"), ("BOWS", "ARCOS", "ARCOS"),
    ("CROSSBOWS", "BESTAS", "BALLESTAS"), ("THROWN", "ARREMESSO", "ARROJADIZAS"), ("ARROWS", "FLECHAS", "FLECHAS"),
    ("BOLTS", "VIROTES", "VIROTES"), ("WANDS", "VARINHAS", "VARITAS"), ("RODS", "BASTÕES", "BASTONES"), ("HEAD", "CABEÇA", "CABEZA"),
    ("BODY", "CORPO", "CUERPO"), ("LEGS", "PERNAS", "PIERNAS"), ("FEET", "PÉS", "PIES"), ("SHIELD", "ESCUDO", "ESCUDO"),
    ("SPELLBOOK", "LIVRO DE MAGIAS", "LIBRO DE HECHIZOS"), ("SWORD", "ESPADA", "ESPADA"), ("AXE", "MACHADO", "HACHA"),
    ("CLUB", "CLAVA", "MAZA"), ("BOW", "ARCO", "ARCO"), ("CROSSBOW", "BESTA", "BALLESTA"), ("ARROW", "FLECHA", "FLECHA"),
    ("BOLT", "VIROTE", "VIROTE"), ("WAND", "VARINHA", "VARITA"), ("ROD", "BASTÃO", "BASTÓN"), ("HELMET", "ELMO", "YELMO"),
    ("BOOTS", "BOTAS", "BOTAS"),
]
ITEMS += _LADDERS + [("TWO-HANDED %s" % en, "%s DE DUAS MÃOS" % pt, "%s A DOS MANOS" % es) for en, pt, es in _LADDERS]
# where a piece comes from: "<everything before>, X and others" (a name with "the" in English takes its article here)
_FROM = [
    ("the Axe-Lord of the Stair and the Gate Hound", "o Axe-Lord of the Stair e o Gate Hound", "el Axe-Lord of the Stair y el Gate Hound"),
    ("the Crowned Aurochs and the Horn Brute", "o Crowned Aurochs e o Horn Brute", "el Crowned Aurochs y el Horn Brute"),
    ("the Crowned Aurochs, <1> and others", "o Crowned Aurochs, <1> e outros", "el Crowned Aurochs, <1> y otros"),
    ("the Crowned Aurochs, <1> and <2>", "o Crowned Aurochs, <1> e <2>", "el Crowned Aurochs, <1> y <2>"),
    ("the Horn Brute, <1> and <2>", "o Horn Brute, <1> e <2>", "el Horn Brute, <1> y <2>"),
    ("<1>, the Axe-Lord of the Stair, <2> and others", "<1>, o Axe-Lord of the Stair, <2> e outros", "<1>, el Axe-Lord of the Stair, <2> y otros"),
    ("<1>, the Axe-Lord of the Stair and others", "<1>, o Axe-Lord of the Stair e outros", "<1>, el Axe-Lord of the Stair y otros"),
    ("<1> and a hidden beast", "<1> e uma fera oculta", "<1> y una bestia oculta"),
    ("<1> and others", "<1> e outros", "<1> y otros"),
    ("<1> and <2>", "<1> e <2>", "<1> y <2>"),
    ("<1>", "<1>", "<1>"),
]
ROWS += [
    ("Next upgrade", "Próxima melhoria", "Próxima mejora"),
    ("WEAPON  <1>  (shop starter gear: cannot be upgraded)", "ARMA  <1>  (equipamento inicial de loja: não pode ser melhorado)",
     "ARMA  <1>  (equipo inicial de tienda: no se puede mejorar)"),
    ("WEAPON  <1>  tier <2>/<3>  familiarity <4>/10  <5>% damage  awakened", "ARMA  <1>  grau <2>/<3>  familiaridade <4>/10  <5>% de dano  desperta",
     "ARMA  <1>  grado <2>/<3>  familiaridad <4>/10  <5>% de daño  despierta"),
    ("WEAPON  <1>  tier <2>/<3>  familiarity <4>/10  <5>% damage", "ARMA  <1>  grau <2>/<3>  familiaridade <4>/10  <5>% de dano",
     "ARMA  <1>  grado <2>/<3>  familiaridad <4>/10  <5>% de daño"),
    ("FAMILIARITY [##########] 10/10, mastered", "FAMILIARIDADE [##########] 10/10, dominada", "FAMILIARIDAD [##########] 10/10, dominada"),
    ("FAMILIARITY [<1>] <2>% to level <3> (kills with this weapon raise it)", "FAMILIARIDADE [<1>] <2>% para o nível <3> (abates com esta arma a aumentam)",
     "FAMILIARIDAD [<1>] <2>% para el nivel <3> (las muertes con esta arma la suben)"),
    ("QUALITY  a finer copy drops on Wolf Copse and harder grounds (Garrick can {refine} too)",
     "QUALIDADE  uma cópia melhor cai em Wolf Copse e em terrenos mais difíceis (Garrick também pode refinar: {refine})",
     "CALIDAD  una copia mejor cae en Wolf Copse y en terrenos más difíciles (Garrick también puede refinar: {refine})"),
    ("QUALITY  Masterwork: only the Spire's most dangerous creatures carry one",
     "QUALIDADE  Masterwork: só as criaturas mais perigosas da Spire carregam uma",
     "CALIDAD  Masterwork: solo las criaturas más peligrosas de la Spire llevan una"),
    ("QUALITY  Masterwork: the best steel there is", "QUALIDADE  Masterwork: o melhor aço que existe", "CALIDAD  Masterwork: el mejor acero que hay"),
    ("not in your hand: hold it, or familiarity and Mastery stop growing",
     "não está na sua mão: segure-a, ou a familiaridade e a Mastery param de crescer",
     "no está en tu mano: empúñala, o la familiaridad y la Mastery dejan de crecer"),
    ("WEAPON  lost: Weaponsmith Garrick can {replace} it (say replace)", "ARMA  perdida: Weaponsmith Garrick pode repor ({replace}; diga replace)",
     "ARMA  perdida: Weaponsmith Garrick puede reponerla ({replace}; di replace)"),
    ("WEAPON  none yet: Captain Dorrow gives one at level 10", "ARMA  nenhuma ainda: Captain Dorrow entrega uma no nível 10",
     "ARMA  ninguna todavía: Captain Dorrow entrega una en el nivel 10"),
    ("ARMOUR  none yet: Iron for the Stair (Hunter Brannoch) makes yours", "ARMADURA  nenhuma ainda: Iron for the Stair (Hunter Brannoch) faz a sua",
     "ARMADURA  ninguna todavía: Iron for the Stair (Hunter Brannoch) hace la tuya"),
    ("ARMOUR  <1>  tier <2>/<3>", "ARMADURA  <1>  grau <2>/<3>", "ARMADURA  <1>  grado <2>/<3>"),
    ("SHARDS  rough <1>, cut <2>, flawless <3>", "FRAGMENTOS  brutos <1>, lapidados <2>, perfeitos <3>", "FRAGMENTOS  brutos <1>, tallados <2>, perfectos <3>"),
    ("YOUR LADDERS  (the best you can wield now, and the next rung)", "SUAS ESCADAS  (o melhor que você pode usar agora, e o próximo degrau)",
     "TUS ESCALERAS  (lo mejor que puedes usar ahora, y el siguiente peldaño)"),
    # a ladder's line is a run of sentences: the best now; then the next rung and where it comes from, or the top
    ("<1>  best for your level: <2> (level <3>). NEXT: <4> at level <5>. <6>", "<t1>  o melhor para o seu nível: <2> (nível <3>). PRÓXIMO: <4> no nível <5>. <t6>",
     "<t1>  lo mejor para tu nivel: <2> (nivel <3>). SIGUIENTE: <4> en el nivel <5>. <t6>"),
    ("<1>  best for your level: nothing yet. NEXT: <2> at level <3>. <4>", "<t1>  o melhor para o seu nível: nada ainda. PRÓXIMO: <2> no nível <3>. <t4>",
     "<t1>  lo mejor para tu nivel: nada todavía. SIGUIENTE: <2> en el nivel <3>. <t4>"),
    ("<1>  best for your level: <2> (level <3>). Top of the open floors' ladder.", "<t1>  o melhor para o seu nível: <2> (nível <3>). Topo da escada dos andares abertos.",
     "<t1>  lo mejor para tu nivel: <2> (nivel <3>). Lo más alto de la escalera de los pisos abiertos."),
    ("<1>  best for your level: <2> (level <3>). Top of Floor 1's ladder: Floor 2 goes on.",
     "<t1>  o melhor para o seu nível: <2> (nível <3>). Topo da escada do Andar 1: o Andar 2 continua.",
     "<t1>  lo mejor para tu nivel: <2> (nivel <3>). Lo más alto de la escalera del Piso 1: el Piso 2 continúa."),
    ("<1>  best for your level: nothing yet. Top of the open floors' ladder.", "<t1>  o melhor para o seu nível: nada ainda. Topo da escada dos andares abertos.",
     "<t1>  lo mejor para tu nivel: nada todavía. Lo más alto de la escalera de los pisos abiertos."),
    ("<1>  best for your level: nothing yet. Top of Floor 1's ladder: Floor 2 goes on.",
     "<t1>  o melhor para o seu nível: nada ainda. Topo da escada do Andar 1: o Andar 2 continua.",
     "<t1>  lo mejor para tu nivel: nada todavía. Lo más alto de la escalera del Piso 1: el Piso 2 continúa."),
    ("A rare named weapon: Floor <1>'s elites carry it, each class's own most often",
     "Uma arma rara com nome: as elites do Andar <1> a carregam, a da sua própria classe com mais frequência",
     "Un arma rara con nombre: las élites del Piso <1> la llevan, la de tu propia clase más a menudo"),
    ("Captain Dorrow gives it at level 10 (free; tier it at Weaponsmith Garrick)",
     "Captain Dorrow a entrega no nível 10 (grátis; suba o grau dela com Weaponsmith Garrick)",
     "Captain Dorrow la entrega en el nivel 10 (gratis; súbela de grado con Weaponsmith Garrick)"),
    ("Highrest's quest weapon, from level 35 (tier it at the Highrest smith)",
     "A arma de missão de Highrest, a partir do nível 35 (suba o grau dela com o ferreiro de Highrest)",
     "El arma de misión de Highrest, desde el nivel 35 (súbela de grado con el herrero de Highrest)"),
    ("Iron for the Stair, part 2 (Hunter Brannoch, from level 19)", "Iron for the Stair, parte 2 (Hunter Brannoch, a partir do nível 19)",
     "Iron for the Stair, parte 2 (Hunter Brannoch, desde el nivel 19)"),
    ("The Hornbreaker's Due, part 2 (Scout Lowen in Highrest: five Stonehide Bulls, about level 52)",
     "The Hornbreaker's Due, parte 2 (Scout Lowen em Highrest: cinco Stonehide Bulls, por volta do nível 52)",
     "The Hornbreaker's Due, parte 2 (Scout Lowen en Highrest: cinco Stonehide Bulls, alrededor del nivel 52)"),
    ("Sold in Highrest", "À venda em Highrest", "A la venta en Highrest"),
]
_WHERE = [(en, pt, es) for en, pt, es in ROWS[-6:]]
del ROWS[-6:]
_WHERE += [("Sold by <1>, <2> and <3>", "À venda com <1>, <2> e <3>", "A la venta con <1>, <2> y <3>"),
           ("Sold by <1> and <2>", "À venda com <1> e <2>", "A la venta con <1> y <2>"), ("Sold by <1>", "À venda com <1>", "A la venta con <1>")]
_WHERE += [("Dropped by %s" % en, "Quem deixa cair: %s" % pt, "Quién lo suelta: %s" % es) for en, pt, es in _FROM]
ROWS += [("%s." % en, "%s." % pt, "%s." % es) for en, pt, es in _WHERE]
_STEPS = [
    ("Reach level 10 and get your weapon from Captain Dorrow", "Chegue ao nível 10 e receba a sua arma de Captain Dorrow",
     "Llega al nivel 10 y recibe tu arma de Captain Dorrow"),
    ("Iron for the Stair, part 1 (Hunter Brannoch)", "Iron for the Stair, parte 1 (Hunter Brannoch)", "Iron for the Stair, parte 1 (Hunter Brannoch)"),
    ("Iron for the Stair, part 2: your Floor 1 armour (Hunter Brannoch)", "Iron for the Stair, parte 2: a sua armadura do Andar 1 (Hunter Brannoch)",
     "Iron for the Stair, parte 2: tu armadura del Piso 1 (Hunter Brannoch)"),
    ("Defeat the Gate Hound", "Derrote o Gate Hound", "Derrota al Gate Hound"),
    ("Defeat the Axe-Lord of the Stair: your weapon awakens", "Derrote o Axe-Lord of the Stair: a sua arma desperta",
     "Derrota al Axe-Lord of the Stair: tu arma despierta"),
    ("see Captain Dorrow at Hearthgate's north gate and ask for a weapon", "fale com Captain Dorrow no portão norte de Hearthgate e peça uma arma",
     "habla con Captain Dorrow en la puerta norte de Hearthgate y pide un arma"),
    ("hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow", "cace Meadow Wolves em Wolf Copse (oeste), depois fale com Captain Dorrow",
     "caza Meadow Wolves en Wolf Copse (oeste), luego informa a Captain Dorrow"),
    ("see Hunter Brannoch in the Hunters' Hall, then hunt moles in Burrow Hills", "fale com Hunter Brannoch no Hunters' Hall, depois cace toupeiras em Burrow Hills",
     "habla con Hunter Brannoch en el Hunters' Hall, luego caza topos en Burrow Hills"),
    ("hunt Road Bandits on the Bandit Road (north-east), then report to Hunter Brannoch", "cace Road Bandits na Bandit Road (nordeste), depois fale com Hunter Brannoch",
     "caza Road Bandits en la Bandit Road (noreste), luego informa a Hunter Brannoch"),
    ("gather a party of 3 or more and fight the Gate Hound at the Pass, the way into the Floor 1 labyrinth",
     "reúna um grupo de 3 ou mais e lute contra o Gate Hound no Pass, a entrada do labirinto do Andar 1",
     "reúne un grupo de 3 o más y lucha contra el Gate Hound en el Pass, la entrada al laberinto del Piso 1"),
    ("bring a party of 4 or more up the Floor 1 labyrinth behind the Pass to the Axe-Lord's hall",
     "leve um grupo de 4 ou mais pelo labirinto do Andar 1, atrás do Pass, até o salão do Axe-Lord",
     "lleva un grupo de 4 o más por el laberinto del Piso 1, detrás del Pass, hasta la sala del Axe-Lord"),
]
ROWS += _STEPS + [
    ("FLOOR 1 PATH", "CAMINHO DO ANDAR 1", "CAMINO DEL PISO 1"),
    ("STYLE  <1> <2>/10", "ESTILO  <1> <2>/10", "ESTILO  <1> <2>/10"),
    ("Mastery only grows while you hold your class's barracks weapon", "A Mastery só cresce enquanto você segura a arma do quartel da sua classe",
     "La Mastery solo crece mientras empuñas el arma del cuartel de tu clase"),
    ("choice ready: <1> or <2> (your class trainer: say calling)", "escolha pronta: <1> ou <2> (o treinador da sua classe: diga calling)",
     "elección lista: <1> o <2> (el entrenador de tu clase: di calling)"),
    ("stance: none (try a path free until Mastery 10: say !style)", "postura: nenhuma (experimente um caminho de graça até a Mastery 10: diga !style)",
     "postura: ninguna (prueba un camino gratis hasta la Mastery 10: di !style)"),
    ("stance: <1> (try a path free until Mastery 10: say !style)", "postura: <1> (experimente um caminho de graça até a Mastery 10: diga !style)",
     "postura: <1> (prueba un camino gratis hasta la Mastery 10: di !style)"),
    ("TROPHIES  none found yet", "TROFÉUS  nenhum encontrado ainda", "TROFEOS  ninguno encontrado todavía"),
    ("TROPHIES  <1>", "TROFÉUS  <t1>", "TROFEOS  <t1>"),
]
ITEMS += [
    ("<1> (+<2>% maximum health)", "<1> (+<2>% de vida máxima)", "<1> (+<2>% de vida máxima)"),
    ("<1> (+<2> movement speed)", "<1> (+<2> de velocidade)", "<1> (+<2> de velocidad)"),
    ("<1> (+<2>% damage)", "<1> (+<2>% de dano)", "<1> (+<2>% de daño)"),
    ("<1> (one level of style at once)", "<1> (um nível de estilo de uma vez)", "<1> (un nivel de estilo de una vez)"),
    ("<1> (+<2>% gold from kills)", "<1> (+<2>% de ouro por abate)", "<1> (+<2>% de oro por muerte)"),
    ("<1> (+<2> armour)", "<1> (+<2> de armadura)", "<1> (+<2> de armadura)"),
]

# ---------------------------------------------------------------- the Journal: Tonight
ROWS += [
    ("Tonight", "Esta noite", "Esta noche"),
    ("Tonight: 1 thing open for you right now.", "Esta noite: 1 coisa aberta para você agora.", "Esta noche: 1 cosa abierta para ti ahora mismo."),
    ("Tonight: <1> things open for you right now.", "Esta noite: <1> coisas abertas para você agora.", "Esta noche: <1> cosas abiertas para ti ahora mismo."),
    ("Dusk writ", "Ordem do crepúsculo", "Orden del crepúsculo"),
    ("Dusk Marks this week: <1> (3 and 6 pay out).", "Marcas do crepúsculo nesta semana: <1> (3 e 6 dão prêmio).", "Marcas del crepúsculo esta semana: <1> (3 y 6 dan premio)."),
    ("Dusk Marks this week: <1>, in all: <2>.", "Marcas do crepúsculo nesta semana: <1>, no total: <2>.", "Marcas del crepúsculo esta semana: <1>, en total: <2>."),
    ("Ready: Quartermaster Reyne at the Stair Camp sells one (say 'dusk').", "Pronto: Quartermaster Reyne, no Stair Camp, vende uma (diga 'dusk').",
     "Listo: Quartermaster Reyne, en el Stair Camp, vende una (di 'dusk')."),
    ("<1>: <2> of <3> defeated, report to Taskmaster Rhen.", "<1>: <2> de <3> derrotados, fale com Taskmaster Rhen.", "<1>: <2> de <3> derrotados, informa a Taskmaster Rhen."),
    ("<1>: <2> of <3> defeated.", "<1>: <2> de <3> derrotados.", "<1>: <2> de <3> derrotados."),
    ("No task running. Taskmaster Rhen has <1> open for you.", "Nenhuma tarefa em andamento. Taskmaster Rhen tem <1> para você.",
     "Ninguna tarea en marcha. Taskmaster Rhen tiene <1> para ti."),
    ("Ground chests", "Baús dos terrenos", "Cofres de los terrenos"),
    ("<1> ready to open: <2>.", "<1> para abrir: <2>.", "<1> por abrir: <2>."),
    ("All opened; they fill again every 20 hours.", "Todos abertos; eles se enchem de novo a cada 20 horas.", "Todos abiertos; se vuelven a llenar cada 20 horas."),
    ("Story", "História", "Historia"),
    ("<1>: Archivist Maren has it for you.", "<1>: Archivist Maren tem essa missão para você.", "<1>: Archivist Maren la tiene para ti."),
    ("Out in the world", "Pelo mundo", "Por el mundo"),
    ("<1> is out on <2>.", "<1> está à solta em <2>.", "<1> anda suelto en <2>."),
    ("<1> is out in <2>.", "<1> está à solta em <2>.", "<1> anda suelto en <2>."),
    ("<1> on Floor <2> for 1 more minute.", "<1> no Andar <2> por mais 1 minuto.", "<1> en el Piso <2> durante 1 minuto más."),
    ("<1> on Floor <2> for <3> more minutes.", "<1> no Andar <2> por mais <3> minutos.", "<1> en el Piso <2> durante <3> minutos más."),
    ("Weekend bonus: Double Experience.", "Bônus de fim de semana: experiência em dobro.", "Bonificación de fin de semana: experiencia doble."),
    ("Weekend bonus: Double Loot.", "Bônus de fim de semana: saque em dobro.", "Bonificación de fin de semana: botín doble."),
    ("Weekend bonus: Double Skill Training.", "Bônus de fim de semana: treino de habilidades em dobro.", "Bonificación de fin de semana: entrenamiento de habilidades doble."),
    ("Weekend bonus: Double Fishing Luck.", "Bônus de fim de semana: sorte na pesca em dobro.", "Bonificación de fin de semana: suerte de pesca doble."),
    ("Weekend bonus: Rapid Respawn.", "Bônus de fim de semana: monstros voltam mais rápido.", "Bonificación de fin de semana: los monstruos vuelven más rápido."),
    ("Boosted creature today: <1> (half again the experience, an extra loot roll).", "Criatura reforçada de hoje: <1> (metade a mais de experiência, uma chance extra de saque).",
     "Criatura potenciada de hoy: <1> (la mitad más de experiencia, una tirada extra de botín)."),
    ("Weekend extras today: a lucky climber gets gold every hour, and the Tower Quiz asks every few hours (say !answer).",
     "Extras de fim de semana hoje: um escalador de sorte ganha ouro a cada hora, e o Tower Quiz pergunta de tantas em tantas horas (diga !answer).",
     "Extras de fin de semana hoy: un escalador con suerte gana oro cada hora, y el Tower Quiz pregunta cada pocas horas (di !answer)."),
    ("On weekends: a lucky climber gets gold every hour, and the Tower Quiz asks every few hours.",
     "Nos fins de semana: um escalador de sorte ganha ouro a cada hora, e o Tower Quiz pergunta de tantas em tantas horas.",
     "Los fines de semana: un escalador con suerte gana oro cada hora, y el Tower Quiz pregunta cada pocas horas."),
    ("Ground timers: the Bandit Road's wanted poster and the Smugglers' stash about hourly, the Reedmarsh tide every 30 minutes, the Shard Fields' chimes every few minutes.",
     "Horários dos terrenos: o cartaz de procurado da Bandit Road e o esconderijo dos Smugglers mais ou menos a cada hora, a maré de Reedmarsh a cada 30 minutos, os sinos dos Shard Fields a cada poucos minutos.",
     "Horarios de los terrenos: el cartel de se busca de la Bandit Road y el alijo de los Smugglers más o menos cada hora, la marea de Reedmarsh cada 30 minutos, las campanillas de los Shard Fields cada pocos minutos."),
    ("Season Path", "Season Path (temporada)", "Season Path (temporada)"),
    ("<1> points, tier <2> of <3> (!path for the rewards).", "<1> pontos, grau <2> de <3> (!path para ver as recompensas).", "<1> puntos, grado <2> de <3> (!path para ver las recompensas)."),
    ("Daily reward: log in each day; day 7 pays 1,000 gold and five health potions.", "Recompensa diária: entre todo dia; o dia 7 paga 1,000 de ouro e cinco poções de vida.",
     "Recompensa diaria: entra cada día; el día 7 paga 1,000 de oro y cinco pociones de vida."),
    ("Daily reward: collected today (day <1> of 7). Tomorrow pays day <2>.", "Recompensa diária: já recebida hoje (dia <1> de 7). Amanhã paga o dia <2>.",
     "Recompensa diaria: ya recibida hoy (día <1> de 7). Mañana paga el día <2>."),
    ("Daily reward: day <1> of 7 waits for your next login.", "Recompensa diária: o dia <1> de 7 espera pela sua próxima entrada.",
     "Recompensa diaria: el día <1> de 7 espera tu próxima conexión."),
    ("Floor Beacon", "Floor Beacon (farol do andar)", "Floor Beacon (faro del piso)"),
    ("This season's Chronicle is finished. Your name is on the Monument.", "A Chronicle desta temporada está concluída. Seu nome está no Monumento.",
     "La Chronicle de esta temporada está completada. Tu nombre está en el Monumento."),
    ("Collections", "Coleções", "Colecciones"),
    ("Bestiary: <1> of <2> entries (Journal, Bestiary tab).", "Bestiário: <1> de <2> registros (Diário, aba Bestiário).", "Bestiario: <1> de <2> entradas (Diario, pestaña Bestiario)."),
    ("Trophy shelf: Hidden beasts' trophies <1>, Rare roamers' keepsakes <2>, Treasure-dig keepsakes <3>.",
     "Estante de troféus: troféus das feras ocultas <1>, lembranças dos errantes raros <2>, lembranças das escavações <3>.",
     "Estante de trofeos: trofeos de las bestias ocultas <1>, recuerdos de los errantes raros <2>, recuerdos de las excavaciones <3>."),
]

# ---------------------------------------------------------------- the Journal: Bestiary, Chronicle, Cooking, Discoveries, Fishing
ROWS += [
    ("Floor 1 bestiary", "Bestiário do Andar 1", "Bestiario del Piso 1"),
    ("Floor 1 bestiary: <1> of <2> entries complete. At each third of the page: a keepsake to keep.",
     "Bestiário do Andar 1: <1> de <2> registros completos. A cada terço da página: uma lembrança para guardar.",
     "Bestiario del Piso 1: <1> de <2> entradas completas. Con cada tercio de la página: un recuerdo para guardar."),
    ('<1> of 3 thirds: the title "<2>"', '<1> de 3 terços: o título "<2>"', '<1> de 3 tercios: el título "<2>"'),
    ('<1> of 3 thirds: the aura "<2>" (!aura)', '<1> de 3 terços: a aura "<2>" (!aura)', '<1> de 3 tercios: el aura "<2>" (!aura)'),
]
ROWS += [("<1> (%s): <2>/<3>" % en, "<1> (%s): <2>/<3>" % pt, "<1> (%s): <2>/<3>" % es) for en, pt, es in (
    ("small game", "caça miúda", "caza menor"), ("elite", "elite", "élite"), ("rare roamer", "errante raro", "errante raro"),
    ("Dusk elite", "elite do crepúsculo", "élite del crepúsculo"), ("boss", "chefe", "jefe"))]
_GOALS = [   # the Chronicle's goals
    ("Reach level <1>", "Chegue ao nível <1>", "Llega al nivel <1>"),
    ("Choose a path at the Registrar", "Escolha um caminho com a Registrar", "Elige un camino con la Registrar"),
    ("Defeat 100 monsters", "Derrote 100 monstros", "Derrota 100 monstruos"),
    ("Finish a quest", "Conclua uma missão", "Completa una misión"),
    ("Finish a hunting task", "Conclua uma tarefa de caça", "Completa una tarea de caza"),
    ("Finish <1> hunting tasks", "Conclua <1> tarefas de caça", "Completa <1> tareas de caza"),
    ("Catch <1> fish", "Pesque <1> peixes", "Pesca <1> peces"),
    ("Discover a secret", "Descubra um segredo", "Descubre un secreto"),
    ("Discover <1> secrets", "Descubra <1> segredos", "Descubre <1> secretos"),
    ("Finish The First Climb (Archivist Maren)", "Conclua The First Climb (Archivist Maren)", "Completa The First Climb (Archivist Maren)"),
    ("Finish After the Last Page (Archivist Maren)", "Conclua After the Last Page (Archivist Maren)", "Completa After the Last Page (Archivist Maren)"),
    ("Complete <1> Floor 1 bestiary entries", "Complete <1> registros do bestiário do Andar 1", "Completa <1> entradas del bestiario del Piso 1"),
    ("Earn 3 Dusk Marks (Dusk writs, Quartermaster Reyne)", "Ganhe 3 Marcas do crepúsculo (ordens do crepúsculo, Quartermaster Reyne)",
     "Gana 3 Marcas del crepúsculo (órdenes del crepúsculo, Quartermaster Reyne)"),
    ("Defeat a field boss", "Derrote um chefe de campo", "Derrota a un jefe de campo"),
    ("Defeat a floor boss", "Derrote um chefe de andar", "Derrota a un jefe de piso"),
    ("Defeat <1> floor bosses", "Derrote <1> chefes de andar", "Derrota a <1> jefes de piso"),
    ("Stand on Floor <1>", "Chegue ao Andar <1>", "Llega al Piso <1>"),
    ("Light a fire on a town's Beacon", "Acenda um fogo no Beacon de uma cidade", "Enciende un fuego en el Beacon de una ciudad"),
    ("Find the way into the Underkeep", "Encontre a entrada da Underkeep", "Encuentra la entrada a la Underkeep"),
    ("Defeat a hidden beast", "Derrote uma fera oculta", "Derrota a una bestia oculta"),
]
ROWS += [("%s (<8>/<9>)" % en, "%s (<8>/<9>)" % pt, "%s (<8>/<9>)" % es) for en, pt, es in _GOALS]
ROWS += [
    ("Spire Chronicle", "Spire Chronicle (crônica)", "Spire Chronicle (crónica)"),
    ("Season <1>. Shared by every character on your account. Cosmetic rewards only.",
     "Temporada <1>. Compartilhada por todos os personagens da sua conta. Só recompensas visuais.",
     "Temporada <1>. Compartida por todos los personajes de tu cuenta. Solo recompensas visuales."),
    ("[done] Chapter <1>: <2>. <3>", "[concluído] Capítulo <1>: <2>. <t3>", "[hecho] Capítulo <1>: <2>. <t3>"),
    ("[now] Chapter <1>: <2>. <3>", "[agora] Capítulo <1>: <2>. <t3>", "[ahora] Capítulo <1>: <2>. <t3>"),
    ("[later] Chapter <1>: <2>. <3>", "[depois] Capítulo <1>: <2>. <t3>", "[después] Capítulo <1>: <2>. <t3>"),
    ("Chapter <1> of <2>: <3>.", "Capítulo <1> de <2>: <3>.", "Capítulo <1> de <2>: <3>."),
    ("Learn the ways of the tower.", "Aprenda como a torre funciona.", "Aprende cómo funciona la torre."),
    ("Make a living below the Spire.", "Ganhe a vida aos pés da Spire.", "Gánate la vida al pie de la Spire."),
    ("Finish what the First Climb began.", "Termine o que a First Climb começou.", "Termina lo que empezó la First Climb."),
    ("Hunt the wilds when the light goes.", "Cace nas terras selvagens quando a luz se vai.", "Caza en las tierras salvajes cuando se va la luz."),
    ("Break the guardians and climb.", "Derrube os guardiões e suba.", "Derriba a los guardianes y sube."),
    ("Find what the tower hides.", "Encontre o que a torre esconde.", "Encuentra lo que la torre oculta."),
    ("Leave your name on this season.", "Deixe o seu nome nesta temporada.", "Deja tu nombre en esta temporada."),
    ("Your seal: <1> (1 season finished).", "Seu selo: <1> (1 temporada concluída).", "Tu sello: <1> (1 temporada completada)."),
    ("Your seal: <1> (<2> seasons finished).", "Seu selo: <1> (<2> temporadas concluídas).", "Tu sello: <1> (<2> temporadas completadas)."),
    ("You finished this season's Chronicle. Your name is on the Monument.", "Você concluiu a Chronicle desta temporada. Seu nome está no Monumento.",
     "Has completado la Chronicle de esta temporada. Tu nombre está en el Monumento."),
    ("Finish all <1> for the Chronicle seal, a title, a line on the Monument and a Chronicle Cup for your house.",
     "Conclua todos os <1> para ganhar o selo da Chronicle, um título, uma linha no Monumento e uma Chronicle Cup para a sua casa.",
     "Completa los <1> para ganar el sello de la Chronicle, un título, una línea en el Monumento y una Chronicle Cup para tu casa."),
    ("Not well fed. Eat a cooked dish for its boost (30 minutes of play, ends on death).",
     "Sem refeição. Coma um prato cozido para ganhar o bônus dele (30 minutos de jogo, acaba na morte).",
     "Sin comida. Come un plato cocinado para tener su mejora (30 minutos de juego, termina al morir)."),
    ("<1> (Cooking <2>): <3> meal, +<4> speed.", "<1> (Culinária <2>): refeição <t3>, +<4> de velocidade.", "<1> (Cocina <2>): comida <t3>, +<4> de velocidad."),
    ("<1> (Cooking <2>): <3> meal, <4>% <5>.", "<1> (Culinária <2>): refeição <t3>, <4>% <t5>.", "<1> (Cocina <2>): comida <t3>, <4>% <t5>."),
    ("Floor 1 Discoveries", "Descobertas do Andar 1", "Descubrimientos del Piso 1"),
    ("The Oathroom: broke the Oathkeeper", "The Oathroom: derrotou o Oathkeeper", "The Oathroom: derrotó al Oathkeeper"),
    ("??? (only caught at night)", "??? (só se pesca à noite)", "??? (solo se pesca de noche)"),
]

# ---------------------------------------------------------------- the Journal: Quests
_DIRS = [("north", "ao norte", "al norte"), ("south", "ao sul", "al sur"), ("east", "a leste", "al este"), ("west", "a oeste", "al oeste"),
         ("north-east", "a nordeste", "al noreste"), ("north-west", "a noroeste", "al noroeste"),
         ("south-east", "a sudeste", "al sureste"), ("south-west", "a sudoeste", "al suroeste")]
ITEMS += [   # where a quest giver stands (SpireQuests.whereText)
    ("right by the temple", "bem ao lado do templo", "justo al lado del templo"),
    ("upstairs", "no andar de cima", "en el piso de arriba"), ("downstairs", "no andar de baixo", "en el piso de abajo"),
    ("the Arrival Yard, at the start of the stone path", "o Arrival Yard, no começo do caminho de pedra", "el Arrival Yard, al comienzo del camino de piedra"),
    ("Hearthgate's north gate, outside the guardhouse", "o portão norte de Hearthgate, do lado de fora da casa da guarda", "la puerta norte de Hearthgate, fuera de la casa de guardia"),
    ("the Hunters' Hall in Hearthgate's Crown Quarter, north-east of the plaza", "o Hunters' Hall, no Crown Quarter de Hearthgate, a nordeste da praça",
     "el Hunters' Hall, en el Crown Quarter de Hearthgate, al noreste de la plaza"),
    ("the Hearth, upstairs at the east counter beside the depot lockers", "o Hearth, no andar de cima, no balcão leste ao lado dos armários do depósito",
     "el Hearth, en el piso de arriba, en el mostrador este junto a las taquillas del depósito"),
    ("the river bank north-west of Hearthgate", "a margem do rio a noroeste de Hearthgate", "la orilla del río al noroeste de Hearthgate"),
    ("the mill on the north edge of Millcross, far to the west", "o moinho no lado norte de Millcross, bem a oeste", "el molino en el borde norte de Millcross, muy al oeste"),
    ("the road just south of the Bandit Road, east of Hearthgate", "a estrada logo ao sul da Bandit Road, a leste de Hearthgate",
     "el camino justo al sur de la Bandit Road, al este de Hearthgate"),
    ("the Monument in Hearthgate's plaza", "o Monumento na praça de Hearthgate", "el Monumento en la plaza de Hearthgate"),
]
ITEMS += [("about <1> steps %s of the temple" % en, "a uns <1> passos %s do templo" % pt, "a unos <1> pasos %s del templo" % es) for en, pt, es in _DIRS]
ITEMS += [("<1> (<2>: <3>)", "<1> (<t2>: <t3>)", "<1> (<t2>: <t3>)"), ("<1> (<2>)", "<1> (<t2>)", "<1> (<t2>)")]
ITEMS += [("any path welcome", "qualquer caminho é bem-vindo", "cualquier camino es bienvenido")] + _NOTES
ROWS += [
    ("Floor <1> - <2> (from <3>): talk to <4>. <5>", "Andar <1> - <2> (de <3>): fale com <t4>. <t5>", "Piso <1> - <2> (de <3>): habla con <t4>. <t5>"),
    ("Floor <1> - <2> (from <3>): talk to <4>.", "Andar <1> - <2> (de <3>): fale com <t4>.", "Piso <1> - <2> (de <3>): habla con <t4>."),
    # (a giver with no place written down: only the name, which stays as it is)
    ("Floor <1> - <2> (from <3>): talk to <6>. <5>", "Andar <1> - <2> (de <3>): fale com <6>. <t5>", "Piso <1> - <2> (de <3>): habla con <6>. <t5>"),
    ("Floor <1> - <2> (from <3>): talk to <6>.", "Andar <1> - <2> (de <3>): fale com <6>.", "Piso <1> - <2> (de <3>): habla con <6>."),
    ("Floor <1> - <2> (from <3>): completed", "Andar <1> - <2> (de <3>): concluída", "Piso <1> - <2> (de <3>): completada"),
    # (a step and its reward: each looked up on its own)
    ("Floor <1> - <2> (from <3>): <4> Reward: <5>.", "Andar <1> - <2> (de <3>): <t4> Recompensa: <t5>.", "Piso <1> - <2> (de <3>): <t4> Recompensa: <t5>."),
    ("Floor <1> - <2> (from <3>): <4>", "Andar <1> - <2> (de <3>): <t4>", "Piso <1> - <2> (de <3>): <t4>"),
    ("Hunt <1> on Floor <2>: <3> of <4>.", "Cace <1> no Andar <2>: <3> de <4>.", "Caza <1> en el Piso <2>: <3> de <4>."),
    ("Defeat <1> on Floor <2>: <3> of <4>.", "Derrote <1> no Andar <2>: <3> de <4>.", "Derrota a <1> en el Piso <2>: <3> de <4>."),
    ("A group quest for four climbers of level 30. The way in: the four oath stones just outside the Old Quarry's gate (the First Climb's standing order, chapter 6, tells of it). Four stand on the stones, one pulls the lever.",
     "Uma missão de grupo para quatro escaladores de nível 30. A entrada: as quatro pedras do juramento logo na frente do portão da Old Quarry (a ordem permanente da First Climb, capítulo 6, fala dela). Quatro ficam sobre as pedras, um puxa a alavanca.",
     "Una misión de grupo para cuatro escaladores de nivel 30. La entrada: las cuatro piedras del juramento justo delante de la puerta de la Old Quarry (la orden permanente de la First Climb, capítulo 6, habla de ella). Cuatro se ponen sobre las piedras, uno tira de la palanca."),
    ("Riding", "Montaria", "Montar"),
    ("The First Saddle: gentle one of the <1> Fell Ponies, grazing <2> (<3>, marked on your map). Offer it oat cake, standing by it, three times about a minute apart: <4> of <5>. No fighting near the herd, no monster near you.",
     "The First Saddle: amanse um dos Fell Ponies <t1>, pastando <t2> (<t3>, marcado no seu mapa). Ofereça bolo de aveia, ao lado dele, três vezes com cerca de um minuto de intervalo: <4> de <5>. Nada de lutar perto do rebanho, nenhum monstro perto de você.",
     "The First Saddle: amansa uno de los Fell Ponies <t1>, pastando <t2> (<t3>, marcado en tu mapa). Ofrécele torta de avena, a su lado, tres veces con un minuto más o menos entre una y otra: <4> de <5>. Nada de pelear cerca del rebaño, ningún monstruo cerca de ti."),
    ("The First Saddle: completed. You are a Rider of the Downs.", "The First Saddle: concluída. Você é um Rider of the Downs.", "The First Saddle: completada. Eres un Rider of the Downs."),
    ("Bring a group", "Leve um grupo", "Lleva un grupo"),
    ("The Stair Key needs two fights you cannot win alone: the Gate Hound in the Pass (3 or more players) and the Stonehorn Ram at the Old Watchtower (a party of 4).",
     "The Stair Key exige duas lutas que você não vence sozinho: o Gate Hound no Pass (3 ou mais jogadores) e o Stonehorn Ram na Old Watchtower (um grupo de 4).",
     "The Stair Key exige dos peleas que no puedes ganar solo: el Gate Hound en el Pass (3 o más jugadores) y el Stonehorn Ram en la Old Watchtower (un grupo de 4)."),
    ("Party grounds: the Smugglers' Cellar under the Bandit Road, the Old Watchtower, and the party caves under the grounds (2 to 4 players). The Bandit Road itself can be hunted alone.",
     "Terrenos de grupo: o Smugglers' Cellar debaixo da Bandit Road, a Old Watchtower e as cavernas de grupo debaixo dos terrenos (2 a 4 jogadores). Na própria Bandit Road dá para caçar sozinho.",
     "Terrenos de grupo: el Smugglers' Cellar bajo la Bandit Road, la Old Watchtower y las cuevas de grupo bajo los terrenos (2 a 4 jugadores). En la propia Bandit Road se puede cazar solo."),
    ("The Lost Patrol (Captain Dorrow) is for a party of four, and the Axe-Lord of the Stair for 4 to 6.",
     "The Lost Patrol (Captain Dorrow) é para um grupo de quatro, e o Axe-Lord of the Stair para 4 a 6.",
     "The Lost Patrol (Captain Dorrow) es para un grupo de cuatro, y el Axe-Lord of the Stair para 4 a 6."),
    ("Company Board: nobody is listed right now. Say !company to list yourself; the Arbiter tells others when enough of you wait.",
     "Company Board: ninguém na lista agora. Diga !company para se anunciar; o Arbiter avisa os outros quando houver gente suficiente esperando.",
     "Company Board: nadie en la lista ahora mismo. Di !company para anunciarte; el Arbiter avisa a los demás cuando haya suficientes esperando."),
    ("Company Board: <1> looking for a group. Say !company to join one.", "Company Board: <1> procurando grupo. Diga !company para entrar em um.",
     "Company Board: <1> buscando grupo. Di !company para unirte a uno."),
    ("<1>, <2> of <3> (<4>)", "<1>, <2> de <3> (<t4>)", "<1>, <2> de <3> (<t4>)"),
]

# ---------------------------------------------------------------- the Journal: How do I...
ROWS += [
    ("How do I...", "Como faço...", "Cómo hago..."),
    ("How do I attack? Click a monster in the Battle List (Ctrl+B), or right-click it and choose Attack.",
     "Como ataco? Clique num monstro na Lista de Batalha (Ctrl+B), ou clique nele com o botão direito e escolha Atacar.",
     "¿Cómo ataco? Haz clic en un monstruo de la Lista de Batalla (Ctrl+B), o haz clic derecho sobre él y elige Atacar."),
    ("How do I loot? Autoloot is on: what you kill drops straight into your backpack. Say !autoloot off to loot by hand.",
     "Como saqueio? O autoloot está ligado: o que você mata cai direto na sua mochila. Diga !autoloot off para saquear à mão.",
     "¿Cómo saqueo? El autoloot está activado: lo que matas cae directo en tu mochila. Di !autoloot off para saquear a mano."),
    ("How do I heal? Drink a health potion, or use your path's healing spell (say !spells). Rest in town to regain health.",
     "Como me curo? Beba uma poção de vida, ou use a magia de cura do seu caminho (diga !spells). Descanse na cidade para recuperar vida.",
     "¿Cómo me curo? Bebe una poción de vida, o usa el hechizo de curación de tu camino (di !spells). Descansa en la ciudad para recuperar vida."),
    ("Where do I hunt? Say !hunt: it names the best ground for your level, and the signposts on the roads point the way.",
     "Onde eu caço? Diga !hunt: ele diz o melhor terreno para o seu nível, e as placas nas estradas mostram o caminho.",
     "¿Dónde cazo? Di !hunt: te dice el mejor terreno para tu nivel, y los letreros de los caminos te guían."),
    ("How do Rangers use arrows? Put them in a quiver and wear the quiver in your shield hand: the bow fires from it. Fletcher Tamsin sells both.",
     "Como os Rangers usam flechas? Coloque-as numa aljava e use a aljava na mão do escudo: o arco atira dela. Fletcher Tamsin vende as duas coisas.",
     "¿Cómo usan flechas los Rangers? Mételas en un carcaj y lleva el carcaj en la mano del escudo: el arco dispara desde él. Fletcher Tamsin vende ambas cosas."),
    ("Where do I learn spells? Nobody sells them: you learn them on your own as you level. Say !spells for the list.",
     "Onde aprendo magias? Ninguém as vende: você as aprende sozinho ao subir de nível. Diga !spells para ver a lista.",
     "¿Dónde aprendo hechizos? Nadie los vende: los aprendes por tu cuenta al subir de nivel. Di !spells para ver la lista."),
    ("Where is my gold? Looted coins stay in your backpack until you deposit them with Banker Tolliver in the Hearth (say deposit all). Shops take what you pay from your backpack or your bank.",
     "Onde está o meu ouro? As moedas saqueadas ficam na sua mochila até você depositá-las com Banker Tolliver no Hearth (diga deposit all). As lojas tiram o que você paga da sua mochila ou do seu banco.",
     "¿Dónde está mi oro? Las monedas saqueadas se quedan en tu mochila hasta que las depositas con Banker Tolliver en el Hearth (di deposit all). Las tiendas cobran de tu mochila o de tu banco."),
    ("How do we share gold in a party? At any banker say transfer, then the amount and the name (e.g. transfer 200 to Fern).",
     "Como dividimos o ouro num grupo? Em qualquer banqueiro diga transfer, depois a quantia e o nome (ex.: transfer 200 to Fern).",
     "¿Cómo repartimos el oro en un grupo? Con cualquier banquero di transfer, luego la cantidad y el nombre (p. ej. transfer 200 to Fern)."),
    ("My backpack is too heavy! Sell meat and ham to Innkeeper Roan, loot to Trader Osric, and deposit coins at the bank.",
     "Minha mochila está pesada demais! Venda carne e presunto a Innkeeper Roan, o saque a Trader Osric, e deposite as moedas no banco.",
     "¡Mi mochila pesa demasiado! Vende carne y jamón a Innkeeper Roan, el botín a Trader Osric, y deposita las monedas en el banco."),
    ("How do I sell loot? Trader Osric in the Hearth buys what monsters drop. Players pay more on the market (any depot locker).",
     "Como vendo o saque? Trader Osric, no Hearth, compra o que os monstros deixam cair. Os jogadores pagam mais no mercado (qualquer armário do depósito).",
     "¿Cómo vendo el botín? Trader Osric, en el Hearth, compra lo que sueltan los monstruos. Los jugadores pagan más en el mercado (cualquier taquilla del depósito)."),
    ("What are hunting tasks? Every town has a taskmaster (Floor 1: Taskmaster Rhen) with a task menu of that floor's monsters. Each task pays gold, experience and task points once a day. Spend points with !taskshop.",
     "O que são tarefas de caça? Toda cidade tem um mestre de tarefas (Andar 1: Taskmaster Rhen) com um menu de tarefas dos monstros daquele andar. Cada tarefa paga ouro, experiência e pontos de tarefa uma vez por dia. Gaste os pontos com !taskshop.",
     "¿Qué son las tareas de caza? Cada ciudad tiene un maestro de tareas (Piso 1: Taskmaster Rhen) con un menú de tareas de los monstruos de ese piso. Cada tarea paga oro, experiencia y puntos de tarea una vez al día. Gasta los puntos con !taskshop."),
    ("How do I get home fast? An Amber Waycrystal (Runewright Mael) takes you to Hearthgate, or to the gate of a hunting ground you have the level for. Hold still 3 seconds; not in a fight.",
     "Como volto para casa rápido? Um Amber Waycrystal (Runewright Mael) leva você a Hearthgate, ou ao portão de um terreno de caça para o qual você tem nível. Fique parado 3 segundos; não durante uma luta.",
     "¿Cómo vuelvo rápido a casa? Un Amber Waycrystal (Runewright Mael) te lleva a Hearthgate, o a la puerta de un terreno de caza para el que tienes nivel. Quédate quieto 3 segundos; no durante una pelea."),
    ("What is a secret? Hidden places on every floor. Find one and sell word of it to Vesper, the Info Broker, or keep it.",
     "O que é um segredo? Lugares escondidos em todos os andares. Encontre um e venda a notícia a Vesper, the Info Broker, ou guarde para si.",
     "¿Qué es un secreto? Lugares ocultos en cada piso. Encuentra uno y véndele la noticia a Vesper, the Info Broker, o guárdatelo."),
    ("What does dying cost? On Normal, nothing below level <1>. From level <2> a death costs experience and can cost items; say !bless to buy blessings that soften it. Hardcore costs more, Death Game ends the character.",
     "Quanto custa morrer? No Normal, nada abaixo do nível <1>. A partir do nível <2> uma morte custa experiência e pode custar itens; diga !bless para comprar bênçãos que a amenizam. No Hardcore custa mais, no Death Game o personagem acaba.",
     "¿Qué cuesta morir? En Normal, nada por debajo del nivel <1>. Desde el nivel <2> una muerte cuesta experiencia y puede costar objetos; di !bless para comprar bendiciones que la suavizan. En Hardcore cuesta más, en Death Game el personaje se acaba."),
    ("Why can't I attack that player? Players below level <1> are protected (from level <2> they may choose to fight with !pvp fight), and so are players far below your level.",
     "Por que não posso atacar aquele jogador? Jogadores abaixo do nível <1> estão protegidos (a partir do nível <2> podem escolher lutar com !pvp fight), e também os jogadores muito abaixo do seu nível.",
     "¿Por qué no puedo atacar a ese jugador? Los jugadores por debajo del nivel <1> están protegidos (desde el nivel <2> pueden elegir pelear con !pvp fight), y también los que están muy por debajo de tu nivel."),
    ("How do I cook? Use any fire (the Hearth, a camp fire, an oven) with ingredients in your backpack and try them together. A meal boosts you for 30 minutes of play. Say !cooking, or ask Innkeeper Roan.",
     "Como eu cozinho? Use qualquer fogo (o Hearth, uma fogueira, um forno) com ingredientes na mochila e experimente-os juntos. Uma refeição fortalece você por 30 minutos de jogo. Diga !cooking, ou pergunte a Innkeeper Roan.",
     "¿Cómo cocino? Usa cualquier fuego (el Hearth, una hoguera, un horno) con ingredientes en la mochila y pruébalos juntos. Una comida te fortalece durante 30 minutos de juego. Di !cooking, o pregunta a Innkeeper Roan."),
    ("What is the Season Path? A free reward track: hunts, catches and tasks this season move you along it. Say !path.",
     "O que é o Season Path? Uma trilha de recompensas grátis: caçadas, pescas e tarefas desta temporada fazem você avançar nela. Diga !path.",
     "¿Qué es el Season Path? Una senda de recompensas gratis: las cacerías, pescas y tareas de esta temporada te hacen avanzar. Di !path."),
    ("I found a treasure map! Use it to read the clue, use it again inside that ground to hear how close you are, then dig with a shovel (Merchant Wenna).",
     "Encontrei um mapa do tesouro! Use-o para ler a pista, use-o de novo dentro daquele terreno para saber se está perto, depois cave com uma pá (Merchant Wenna).",
     "¡Encontré un mapa del tesoro! Úsalo para leer la pista, úsalo otra vez dentro de ese terreno para saber si estás cerca, y luego cava con una pala (Merchant Wenna)."),
    ("What is familiarity? Your Spirebound weapon learns your hand with every kill, up to 10. Say !upgrade to see it.",
     "O que é familiaridade? A sua arma de Spirebound aprende a sua mão a cada abate, até 10. Diga !upgrade para vê-la.",
     "¿Qué es la familiaridad? Tu arma de Spirebound aprende tu mano con cada muerte, hasta 10. Di !upgrade para verla."),
    ("How do I wear a title or an aura? Say !title or !aura. Both are earned in play, never bought.",
     "Como uso um título ou uma aura? Diga !title ou !aura. Os dois se ganham jogando, nunca se compram.",
     "¿Cómo uso un título o un aura? Di !title o !aura. Ambos se ganan jugando, nunca se compran."),
    ("Something is broken, or I have a wish for the tower? Say !petition and one sentence; the Arbiter reads them. !ledger shows your page in its ledger.",
     "Algo está quebrado, ou tenho um desejo para a torre? Diga !petition e uma frase; o Arbiter lê todas. !ledger mostra a sua página no livro dele.",
     "¿Algo está roto, o tengo un deseo para la torre? Di !petition y una frase; el Arbiter las lee. !ledger muestra tu página en su libro."),
    ("How do floors open? When anyone beats a floor's boss, the way up opens for the whole server.",
     "Como os andares se abrem? Quando alguém vence o chefe de um andar, o caminho para cima se abre para o servidor inteiro.",
     "¿Cómo se abren los pisos? Cuando alguien vence al jefe de un piso, el camino hacia arriba se abre para todo el servidor."),
]

# Lines the sweep may leave in English, with the reason (the key is the line as the sweep prints it, or one of the things a
# part of it can be).
SKIP: dict[str, str] = {
    "Tempered in the Field (Captain Dorrow)": "a quest's name and a person's",
    "<1> (today): <2>/<3>  +<4>": "the goals have their rows in tools/i18n_commands.py; BY_HAND has them",
    "<1> (this week): <2>/<3>  +<4>": "the goals have their rows in tools/i18n_commands.py; BY_HAND has them",
    "Trophy shelf: <1>.": "the reader joins only one of the three counts; the whole line is in BY_HAND",
    "choice ready: <1> (your class trainer: say calling)": "two names with \"or\" between them; the whole line is in BY_HAND",
    "?: <1>, level <2> <3>, <4> of <5> (<6>)": "only if a listing's purpose were unknown",
}
# (the reader pairs every companion with every description: only the three real pairs are said, and they have their rows)
SKIP |= {"Hired %s: %s" % (who, what): "not a real pair" for who, right in (("Shieldbearer", 0), ("Mender", 1), ("Striker", 2))
         for k, what in enumerate(("holds monsters' attention with a taunt and a heavy guard", "heals the one who hired it and its fellow companion", "melee damage"))
         if k != right}
# what a part can be that only the reader's filling-in makes unknown: a compass word it writes as a number (all eight have
# their row in tools/i18n_recent.py), and a step with its reward behind it (BY_HAND has both)
PARTS_READ_BY_HAND = re.compile(r"Fell Ponies, grazing <1> of Highrest$|\. <[12]>$")

# What the reader cannot follow (put together over several steps), read by hand: a real text of each.
BY_HAND: list[str] = [
    "  Trophy shelf: Hidden beasts' trophies 2/6, Rare roamers' keepsakes 0/4, Treasure-dig keepsakes 1/5.",
    "      choice ready: Bulwark or Reaver (your class trainer: say calling)",
    "[ ] Reach level 10 and get your weapon from Captain Dorrow",
    "  The First Saddle: gentle one of the red dun Fell Ponies, grazing north-west of Highrest (the far meadow, marked on your map). Offer it oat cake, standing by it, three times about a minute apart: 1 of 3. No fighting near the herd, no monster near you.",
    "  Floor 1 - Millstone (from Miller Agna): Clear Thornsnaps in the thornsnap hollow (north-west of Hearthgate): 3 of 5. Reward: 600 gold, 4,950 experience.",
    "  Floor 1 - Bread for the Road (from Miller Agna): talk to Miller Agna (the mill on the north edge of Millcross, far to the west: about 90 steps west of the temple). Reward: 600 gold.",
    "  Floor 1 - The Stair Key (from Vesper): talk to Vesper (the Hearth, upstairs at the east counter beside the depot lockers: upstairs, right by the temple).",
    "  Floor 3 - Rootwell: The Elite (from Scout of Rootwell): talk to Scout of Rootwell. Reward: 600 gold.",
    "Tonight: 1 thing open for you right now.", "Tonight: 4 things open for you right now.",
    "  1 ready to open: Wolf Copse.", "  3 ready to open: Boar Meadow, Burrow Hills, Wolf Copse.",
    "[x] Old Tusk (small game): 10/10", "[ ] Moonhowl (rare roamer): 0/1", "[ ] Duskfang (Dusk elite): 0/1", "[ ] Gate Hound (boss): 1/3", 
    "  [ ] Defeat 60 monsters (today): 12/60  +10", "  [x] Discover a secret (this week): 1/1  +40",
    "  Boar Roast (Cooking 3): Warding (fire) meal, 4% less fire damage taken.",
    "Boar Roast: 5% more maximum health, Masterwork, 12% burn, ready",
    "  SWORDS  best for your level: sabre (level 1). NEXT: katana at level 8. Dropped by Bristle Boars (Boar Meadow, Burrow Hills) and Meadow Wolves (Wolf Copse, The Bramble Run).",
    "TROPHIES  Old Tusk's Tusk (+3% maximum health), Hollowfang's Pelt (+5 movement speed)",
    "Hired Mender: heals the one who hired it and its fellow companion",
    "1. Bulwark, the shield tank.\n   Gain: less damage taken while a shield is in hand; Shieldwall Vow guards the party.\n   Give up: nothing while you hold a shield.",
]


def goals():
    """Every goal of the Chronicle (the reader follows only the first chapter's), as the Journal says it."""
    import i18n_commands as C
    src = (C.LIB / "chronicle.lua").read_text(encoding="utf-8")
    found = re.findall(r'track = "\w+", need = (\d+), text = "([^"]+)"', src)
    assert len(found) > 20, "the Chronicle's goals were not found in chronicle.lua"
    return ["  [%s] %s (%d/%s)" % (m, text, n, need) for need, text in found for m, n in (("x", 1), (" ", 0))]


SERIES = re.compile(r"^[A-Z][\w ]+ \(<1> of \d\): ")   # "The First Climb (<1> of 8): The Pay Chest"


def names():
    """The names of quests, writings, places and dishes in the game's data: a Journal line that is only a name stays English."""
    import i18n_commands as C
    out = set()
    for p in C.LIB.glob("*.lua"):
        if not p.name.startswith("i18n"):
            out |= set(re.findall(r'\b(?:name|title) = "([^"]+)"', p.read_text(encoding="utf-8")))
    return {re.sub(r"\d+(?= of \d+\))", "<1>", n) for n in out} | out


# ================================================================ the sweep (the Lua reader is tools/i18n_commands.py's)
def walker():
    import i18n_commands as C

    class Windows(C.Walker):
        """Also hears a window's buttons and choices."""
        def call(self, e, scope, want):
            if e[0] == "method" and e[2] in ("addButton", "addChoice") and len(e[3]) > 1:
                self.send(self.eval(e[3][1], scope), "button" if e[2] == "addButton" else "choice")
            return super().call(e, scope, want)
    return Windows()


def pages(path: Path):
    """The Journal's pages: every `title, lines = ...` of a build function, with the tab it is for."""
    src = path.read_text(encoding="utf-8")
    out, tab = [], "?"
    for line in src.splitlines():
        m = re.search(r'\btab == "(\w+)" then', line)
        if m:
            tab = m.group(1)
        elif re.match(r"\s*else\s*$", line) and tab == "tonight":
            tab = "bestiary"
        m = re.match(r"\s*title, lines = (.+)$", line)
        if m:
            out.append((tab, m.group(1)))
    return out


def expand(line):
    """"  <1>" where <1> can be one of many whole lines: each of those lines."""
    import i18n_commands as C
    worded = [p for p in line if isinstance(p, C.Mark) and p.words]
    rest = [p for p in line if not (isinstance(p, C.Mark) and p.words)]
    if len(worded) != 1 or any(not isinstance(p, str) or C.words_in(p) for p in rest):
        return [line]
    i = line.index(worded[0])
    out = []
    for word in worded[0].words:
        bits = tuple(C.Mark(number=True) if re.fullmatch(r"<\d+>", b) else b for b in re.split(r"(<\d+>)", word) if b)
        whole = []
        for p in line[:i] + bits + line[i + 1:]:   # ("  " and "[x] Reach..." become one piece again)
            if isinstance(p, str) and whole and isinstance(whole[-1], str):
                whole[-1] += p
            else:
                whole.append(p)
        out.append(tuple(whole))
    return out


def split_lines(value):
    """A text as the lines a reader sees."""
    import i18n_commands as C
    out, cur = [], []
    for p in C.filled(value):
        if isinstance(p, C.Lines):
            if cur:
                out.append(tuple(cur))
                cur = []
            for q in p.parts:
                out += split_lines(q)
        elif isinstance(p, str):
            for i, bit in enumerate(p.split("\n")):
                if i and cur:
                    out.append(tuple(cur))
                    cur = []
                if bit:
                    cur.append(bit)
        else:
            cur.append(p)
    return out + ([tuple(cur)] if cur else [])


def bare(line):
    """The line without one step of its indent (two spaces), or its "[x] " or "[ ] "; None when it has neither."""
    if line and isinstance(line[0], str):
        head = re.sub(r"^(?:  |\s+|\[[x ]\] )", "", line[0])
        if head != line[0]:
            return ((head,) if head else ()) + line[1:]
    return None


def missing_part(line, dicts):
    """None when the line is translated, as SpireI18n.translateLine does it; else what untranslated() says of it."""
    import i18n_commands as C
    part = C.untranslated(line, dicts)
    while part is not None and bare(line):
        line = bare(line)
        part = C.untranslated(line, dicts)
    return part


def collect(extra: dict[str, str] | None = None, tabs_only=()):
    """{where: {text: line}} and the unread ones. extra: a planted script, name -> source (the selftest)."""
    import i18n_commands as C
    sys.setrecursionlimit(10000)
    w = walker()
    order = re.findall(r'spirebound/([a-z_0-9]+\.lua)', (C.LIB.parent / "lib.lua").read_text(encoding="utf-8"))
    libs = [C.LIB / n for n in order if (C.LIB / n).exists()] + [p for p in sorted(C.LIB.glob("*.lua")) if p.name not in order]
    scopes = {}
    for p in libs:
        if not p.name.startswith("i18n"):
            scopes[p] = w.load(p)
    for p in sorted(C.SCRIPTS.glob("*.lua")):
        if not p.name.startswith("dev_"):
            scopes[p] = w.load(p)
    for n, s in (extra or {}).items():
        scopes[C.SCRIPTS / n] = w.load(C.SCRIPTS / n, s)
    found, unread = {}, set()

    def note(where, value, whole):
        for v in value:
            if not isinstance(v, tuple):
                continue
            texts = [v] if whole and not any(isinstance(p, C.Lines) for p in v) else split_lines(v)
            for line in [y for x in texts for y in expand(tuple(C.filled(x)))]:
                text = C.plain(line)
                if C.words_in(text) or any(re.search(r"(?:^|[ (])[a-z]{4,}", x) for m in line if isinstance(m, C.Mark) for x in m.words):
                    found.setdefault(where, {}).setdefault(text, line)
                elif any(isinstance(m, C.Mark) and not m.number and not m.words for m in line):
                    unread.add(f"{where}: {text}  [{' / '.join(m.hint for m in line if isinstance(m, C.Mark))}]")

    # pop-ups: every function of a script that makes one is run
    for p, scope in scopes.items():
        src = (extra or {}).get(p.name) or p.read_text(encoding="utf-8")
        if "ModalWindow(" not in src:
            continue
        w.recording, w.sends, w.memo, w.path = True, [], {}, p.name
        funcs = [x for v in scope.vars.values() for x in v if isinstance(x, C.Func)]
        holders = list(scope.vars.values()) + list(w.globals.vars.values())
        funcs += [f for v in holders for x in v if isinstance(x, C.Table) for fv in x.fields.values() for f in fv
                  if isinstance(f, C.Func) and f.path == p.name]
        for f in {id(f): f for f in funcs}.values():
            w.enter([f], [], 1)
        w.recording = False
        for value, how, path in w.sends:
            if how in ("ModalWindow", "button", "choice") and path == p.name:
                note(f"pop-up {p.name}", value, True)
    # the Journal: each page's title and lines
    for p in [C.LIB / "journal.lua", C.SCRIPTS / "evening.lua"] + [C.SCRIPTS / n for n in (extra or {})]:
        src = (extra or {}).get(p.name)
        listed = pages(p) if src is None else re.findall(r'--page (\w+) (.+)', src)
        for tab, expr in listed:
            w.memo, w.path = {}, p.name
            block = C.Parser(f"local title, lines = {expr}").block()
            scope = C.Scope(scopes[p])
            w.stack.append(None)   # (inside a call: a table's fields gather what each branch gives)
            w.run(block, scope, [])
            w.stack.pop()
            note(f"Journal {tab}", scope.vars["title"], True)
            for t in scope.vars["lines"]:
                if isinstance(t, C.Table):
                    if len(t.items) >= C.MANY:
                        unread.add(f"Journal {tab}: more lines than the reader holds ({C.MANY})")
                    note(f"Journal {tab}", t.items, False)
    return found, unread


def look_up(d, text):
    """As lib/spirebound/i18n.lua does it: the whole text, else each line."""
    def one(line):
        t = d.translate(line)
        if t != line:
            return t
        m = re.match(r"^(  |\s+|\[[x ]\] )(.+)$", line)
        return m.group(1) + one(m.group(2)) if m else line
    whole = d.translate(text)
    return whole if whole != text else "\n".join(one(x) for x in text.split("\n"))


def client_missing(src: str | None = None):
    """The Journal's own words on the client (client/modules/game_spirebound/journal.lua) with no Portuguese or Spanish."""
    import i18n_commands as C
    src = src or (C.ROOT / "client/modules/game_spirebound/journal.lua").read_text(encoding="utf-8")
    tabs = re.findall(r"\{ '(\w+)', '[^']+' \}", src[src.index("local TABS"):src.index("local COMMANDS")])
    commands = re.findall(r"\{ '(![^']+)', '", src[src.index("local COMMANDS"):src.index("local current")])
    out = []
    for lang in ("pt", "es"):
        labels = re.search(r"\n  %s = \{(.*?)\n?  ?\}," % lang, src[src.index("local LABELS"):], re.S).group(1)
        out += [f"{lang}: tab {t}" for t in tabs + ["close", "journal", "loading"] if not re.search(r"\b%s = '" % t, labels)]
        block = re.search(r"\n  %s = \{(.*?)\n  \}," % lang, src[src.index("local COMMAND_TEXT"):], re.S) if "local COMMAND_TEXT" in src else None
        out += [f"{lang}: command {c}" for c in commands if not block or f"['{c}'] = '" not in block.group(1)]
    return out, len(tabs) + len(commands)


CLIENT = "client/modules/game_spirebound"
LUA_TEXT = r"""'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*\""""
# a line of client code that shows a text, or makes one ready to be shown
SHOWS = re.compile(r"setText\(|setTooltip\(|TopMenu|ToggleButton\(|format\(|\breturn\b|\b(?:\w*[tT]ext|note|info|tip)\s*=|^\s*(?:\.\.|or\b|and\b)")
CLIENT_NAMES = {"Spire Coins"}   # names stay as they are


def client_labels(files: dict[str, str] | None = None):
    """The fixed words of the client's other windows. Gives ({key: English}, problems). files: other text for a file, by name."""
    import i18n_commands as C
    names_ = ("labels.lua", "tasks.lua", "tasks.otui", "shop.lua", "shop.otui", "spirebound.lua")
    src = {n: (files or {}).get(n) or (C.ROOT / CLIENT / n).read_text(encoding="utf-8") for n in names_}
    plain = lambda s: re.sub(r"\\(.)", r"\1", s[1:-1])
    tables = {}
    for lang in ("pt", "es"):
        block = re.search(r"\n  %s = \{\n(.*?)\n  \}," % lang, src["labels.lua"], re.S).group(1)
        tables[lang] = {k: plain(v) for k, v in re.findall(r"^    (\w+) = (%s),$" % LUA_TEXT, block, re.M)}
    used, probs = {}, []
    for name in ("tasks.lua", "shop.lua", "spirebound.lua"):
        here = set()

        def take(m):
            key, english = m.group(1), plain(m.group(2))
            if used.setdefault(key, english) != english:
                probs.append(f"{name}: {key} stands for two English texts")
            here.add(english)
            return "LABEL"
        code = re.sub(r"(?m)(^|\s)--.*$", "", src[name])
        code = re.sub(r"\blabel\('(\w+)',\s*(%s)\)" % LUA_TEXT, take, code)
        code = re.sub(r"\{ '(zone\w+)', (%s) \}" % LUA_TEXT, take, code)   # (spirebound.lua's ZONES)
        for line in code.split("\n"):
            for s in map(plain, re.findall(LUA_TEXT, line) if SHOWS.search(line) else []):
                shown = re.sub(r"%[\d.]*[a-z]|\\n", " ", s)
                if s not in CLIENT_NAMES and re.search(r"[A-Za-z]{2}", shown) and re.search(r"^\W*[A-Z]|[a-z]{2} |  [a-z]", shown):
                    probs.append(f"{name}: {s!r} is shown without label()")
        layout = name.replace(".lua", ".otui")
        for s in re.findall(r"^\s*!?(?:text|tooltip):\s*(?:tr\()?(.+?)\)?\s*$", src.get(layout, ""), re.M):
            s = plain(s) if s[0] in "'\"" else s
            if s not in here:
                probs.append(f"{layout}: {s!r} is not set again from {name} with label()")
    marks = lambda s: re.findall(r"%[\d.]*[a-z%]", s)
    for lang, words in tables.items():
        probs += [f"labels.lua, {lang}: {k} ({e!r}): no translation" for k, e in used.items() if not words.get(k)]
        probs += [f"labels.lua, {lang}: {k}: its %d and %s differ from the English" for k, e in used.items()
                  if words.get(k) and marks(words[k]) != marks(e)]
        probs += [f"labels.lua, {lang}: {k} is used nowhere" for k in words if k not in used]
    return used, probs


def sweep(verbose=False, extra=None, quiet=False):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import i18n_commands as C
    dicts = [C.Dict("pt"), C.Dict("es")]
    say = (lambda *_: None) if quiet else print
    found, unread = collect(extra)
    known = names()

    def skip(where, text):
        short = re.sub(r"^\s*(?:\[[x ]\] )?", "", text)
        if text in SKIP or text in C.SKIP or short in SKIP or short in C.SKIP:
            return True
        return where.startswith("Journal") and short != text and (short.startswith("Outfit: ") or SERIES.sub("", short) in known)
    missing, total, skipped = [], 0, 0
    for where, lines in sorted(found.items()):
        bad = []
        for text, line in lines.items():
            if skip(where, text):
                skipped += 1
                continue
            part = C.untranslated(line, dicts)
            if part is not None:   # not known as a whole: line by line
                parts = [missing_part(x, dicts) for x in split_lines(line) if C.words_in(C.plain(x)) and not skip(where, C.plain(x))]
                bads = [x for x in parts if x is not None]
                part = None if not bads else " | ".join(x for x in bads if x) if all(bads) else ""
            if part is not None and not (part and all(x in SKIP or x in C.SKIP or PARTS_READ_BY_HAND.search(x) for x in part.split(" | "))):
                bad.append((text, line, part))
        total += len(lines)
        say(f"{where}: {len(lines)} texts, {len(bad)} untranslated")
        for text, line, part in bad:
            say(f"    {text!r}" + (f"   only with: {part[:None if verbose else 300]}" if part else ""))
            if verbose:
                for i, m in enumerate((m for m in line if isinstance(m, C.Mark)), 1):
                    say(f"        <{i}>: " + (" | ".join(m.words) or m.hint)[:2000])
        missing += [b[0] for b in bad]
    if verbose:
        for u in sorted(unread):
            say("    could not read:", u)
    probs = []
    for lang, d in zip(("pt", "es"), dicts):
        for text in BY_HAND + goals():
            got = look_up(d, text)
            for a, b in zip(text.split("\n"), got.split("\n")):
                if a.strip() and (a == b or C.half_english((a,), b)):
                    probs.append(f"{lang} by hand: {a!r}")
    lost, fixed = client_missing()
    probs += [f"client journal.lua, {x}: no translation" for x in lost]
    labels, bad_labels = client_labels()
    say(f"client labels (tasks, shop, spirebound): {len(labels)} words, {len(bad_labels)} problems")
    if verbose:
        for k, e in labels.items():
            say(f"    {k}: {e!r}")
    probs += [f"client {x}" for x in bad_labels]
    fixed += len(labels)
    for x in probs:
        say("PROBLEM:", x)
    say(f"i18n_windows: {len(found)} windows and pages, {total} texts, {len(missing)} untranslated, {skipped} skipped, "
        f"{len(unread)} could not read, {fixed} fixed client labels, {len(probs)} problems")
    return missing, probs


PLANT = """
--page planted "A planted page", plantedLines(player)
local function plantedLines(player)
	local lines = { "[x] A planted line nobody has translated." }
	table.insert(lines, "  Nobody yet.")
	return lines
end
local function plantedWindow(player)
	local w = ModalWindow(9999, "A planted title", "Pick a dish and press Cook, or try new ingredients together to find a recipe.")
	w:addChoice(1, "A planted choice")
	w:addButton(1, "A planted button")
	w:addButton(2, "Close")
	w:sendToPlayer(player)
end
"""


def selftest():
    clean, probs = sweep(quiet=True)
    planted, _p = sweep(extra={"i18n_plant.lua": PLANT}, quiet=True)
    new = sorted(set(planted) - set(clean))
    import i18n_commands as C
    src = (C.ROOT / "client/modules/game_spirebound/journal.lua").read_text(encoding="utf-8")
    read = lambda n: (C.ROOT / CLIENT / n).read_text(encoding="utf-8")

    def label_probs(name, old, new):
        text = read(name)
        assert old in text, (name, old)
        return client_labels({name: text.replace(old, new, 1)})[1]
    checks = [
        ("without the plant nothing is left in English", clean == [] and probs == []),
        ("the planted title, choice, button, page and line are reported, and only those", new == [
            "A planted button", "A planted choice", "A planted page", "A planted title", "[x] A planted line nobody has translated."]),
        ("a Journal tab with no translation on the client is reported",
         client_missing(src.replace("local TABS = {", "local TABS = {\n  { 'planted', 'Planted' },", 1))[0] == ["pt: tab planted", "es: tab planted"]),
    ]
    for name, start in (("tasks.lua", "function SpireTasksUi.hide()\n"), ("shop.lua", "function SpireShopUi.hide()\n"),
                        ("spirebound.lua", "local function buttonTips()\n")):
        checks += [
            (f"{name}: a label with no translation is reported in both languages",
             label_probs(name, start, start + "  x:setText(label('planted', 'Planted words'))\n")
             == [f"labels.lua, {lang}: planted ('Planted words'): no translation" for lang in ("pt", "es")]),
            (f"{name}: a text shown without label() is reported",
             label_probs(name, start, start + "  x:setTooltip('Planted words')\n") == [f"{name}: 'Planted words' is shown without label()"]),
        ]
    checks += [
        ("a word missing in one language only is reported",
         label_probs("labels.lua", "    taskReport = 'Entregar',\n", "") == ["labels.lua, pt: taskReport ('Report'): no translation"]),
        ("a zone word with no translation is reported",
         label_probs("spirebound.lua", "open = {", "planted = { 'zonePlanted', 'Planted zone' }, open = {")
         == [f"labels.lua, {lang}: zonePlanted ('Planted zone'): no translation" for lang in ("pt", "es")]),
        ("a translation that lost a number is reported",
         label_probs("labels.lua", "'%d moedas'", "'moedas'") == ["labels.lua, pt: shopPrice: its %d and %s differ from the English"]),
        ("a fixed text added to a layout is reported",
         label_probs("tasks.otui", "!text: 'Close'", "!text: 'Planted'") == ["tasks.otui: 'Planted' is not set again from tasks.lua with label()"]),
    ]
    for what, ok in checks:
        print("ok  " if ok else "FAIL", what)
    if not checks[1][1]:
        print("    reported:", new)
    return all(ok for _w, ok in checks)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if sys.argv[1:2] == ["sweep"]:
        missing, probs = sweep("-v" in sys.argv)
        sys.exit(1 if missing or probs else 0)
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
