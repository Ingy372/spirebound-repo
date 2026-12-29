# Portuguese and Spanish for the lines added in the days before the friends' beta (roadmap 6.3, beta job 7, 2026-12-22):
# this week's pony herd and meadow, the other Floor 2 beasts (HL15), Wyn's board, the riding quest log, the spell
# unlock, rank and "how it is earned" lines (SP2), the rent notices, the chests, the companions, the inn rooms and the
# Spire Shop. Merged into tools/gen_i18n.py's tables like tools/i18n_npc_floor1.py's rows, with the same marks:
#   * <1>, <2>... a part the script adds (a number, a name); <t1> in a translation: that part is translated too,
#     from ITEMS below (a meadow, a direction, what a spell learned).
#   * {braces} are keywords the player types and stay English; names of people, places, items, monsters, mounts,
#     spells, quests and titles stay English (Q159).
# Lines that are the same apart from a word that changes the grammar around it (the yearling / the steer / the hart,
# 1 day / 2 days, the near or far meadow) are written out one by one, never glued from parts.

ROWS = []
ITEMS = []

# ---------------------------------------------------------------- The First Saddle: this week's herd and meadow
ITEMS += [
    # M.meadowWords: "the dun Fell Ponies, grazing north of Highrest (the near meadow, marked on your map)"
    ("the <1> Fell Ponies, grazing <2> (<3>, marked on your map)",
     "os Fell Ponies <t1>, pastando <t2> (<t3>, marcado no seu mapa)",
     "los Fell Ponies <t1>, pastando <t2> (<t3>, marcado en tu mapa)"),
    ("dun", "baios", "bayos"),
    ("grulla", "lobunos", "grullos"),
    ("red dun", "baios-avermelhados", "bayos rojizos"),
    ("the near meadow", "o prado próximo", "el prado cercano"),
    ("the far meadow", "o prado distante", "el prado lejano"),
    ("on the Downs", "nos Downs", "en los Downs"),
    ("close to Highrest", "perto de Highrest", "cerca de Highrest"),
    ("north of Highrest", "ao norte de Highrest", "al norte de Highrest"),
    ("south of Highrest", "ao sul de Highrest", "al sur de Highrest"),
    ("east of Highrest", "a leste de Highrest", "al este de Highrest"),
    ("west of Highrest", "a oeste de Highrest", "al oeste de Highrest"),
    ("north-east of Highrest", "a nordeste de Highrest", "al noreste de Highrest"),
    ("north-west of Highrest", "a noroeste de Highrest", "al noroeste de Highrest"),
    ("south-east of Highrest", "a sudeste de Highrest", "al sureste de Highrest"),
    ("south-west of Highrest", "a sudoeste de Highrest", "al suroeste de Highrest"),
]

ROWS += [
    ("<1>: gentle one of <2>.",
     "<1>: amanse um entre <t2>.",
     "<1>: amansa uno de <t2>."),
    ("This week it's <1>. Oat cake, a calm hand, three times about a minute apart: <2> of <3> so far.",
     "Esta semana são <t1>. Bolo de aveia, mão calma, três vezes com cerca de um minuto de intervalo: <2> de <3> até agora.",
     "Esta semana son <t1>. Torta de avena, mano tranquila, tres veces con un minuto más o menos entre una y otra: <2> de <3> por ahora."),
    ("<1>: gentle one of <2>. Offer it oat cake, standing by it, three times about a minute apart: <3> of <4>. No fighting near the herd, no monster near you.",
     "<1>: amanse um entre <t2>. Ofereça bolo de aveia, ao lado dele, três vezes com cerca de um minuto de intervalo: <3> de <4>. Nada de lutar perto do rebanho, nenhum monstro perto de você.",
     "<1>: amansa uno de <t2>. Ofrécele torta de avena, a su lado, tres veces con un minuto más o menos entre una y otra: <3> de <4>. Nada de pelear cerca del rebaño, ningún monstruo cerca de ti."),
    ("These aren't the ponies Wyn named this week: look for <1>.",
     "Estes não são os pôneis que Wyn indicou esta semana: procure <t1>.",
     "Estos no son los ponis que Wyn nombró esta semana: busca <t1>."),
    ("Your <1> offerings still count: they will settle at the far meadow.",
     "As suas <1> oferendas continuam valendo: eles vão se acalmar no prado distante.",
     "Tus <1> ofrendas siguen contando: se calmarán en el prado lejano."),
    ("Your <1> offerings still count: they will settle at the near meadow.",
     "As suas <1> oferendas continuam valendo: eles vão se acalmar no prado próximo.",
     "Tus <1> ofrendas siguen contando: se calmarán en el prado cercano."),
    ("Your 1 offering still counts: they will settle at the far meadow.",
     "A sua oferenda continua valendo: eles vão se acalmar no prado distante.",
     "Tu ofrenda sigue contando: se calmarán en el prado lejano."),
    ("Your 1 offering still counts: they will settle at the near meadow.",
     "A sua oferenda continua valendo: eles vão se acalmar no prado próximo.",
     "Tu ofrenda sigue contando: se calmarán en el prado cercano."),
    ("The herd bolts!", "O rebanho dispara!", "¡El rebaño sale en estampida!"),
    ("These ponies are still skittish since they bolted. They will settle at the far meadow.",
     "Estes pôneis ainda estão assustados desde que dispararam. Eles vão se acalmar no prado distante.",
     "Estos ponis siguen asustadizos desde que salieron en estampida. Se calmarán en el prado lejano."),
    ("These ponies are still skittish since they bolted. They will settle at the near meadow.",
     "Estes pôneis ainda estão assustados desde que dispararam. Eles vão se acalmar no prado próximo.",
     "Estos ponis siguen asustadizos desde que salieron en estampida. Se calmarán en el prado cercano."),
    # the quest log (Journal, Riding)
    ("<1>: ask Ropemaker Iwan on the Ropewalk for a halter (a coil of rope and <2> gold).",
     "<1>: peça um cabresto a Ropemaker Iwan, no Ropewalk (um rolo de corda e <2> de ouro).",
     "<1>: pide un ronzal a Ropemaker Iwan, en el Ropewalk (un rollo de cuerda y <2> de oro)."),
    ("<1>: lead your haltered pony home to Stablehand Wyn in Highrest, by the roads. Deal with any monster that spooks it.",
     "<1>: leve o seu pônei de cabresto para casa, até Stablehand Wyn, em Highrest, pelas estradas. Cuide de qualquer monstro que o assuste.",
     "<1>: lleva a tu poni con ronzal a casa, con Stablehand Wyn, en Highrest, por los caminos. Ocúpate de cualquier monstruo que lo asuste."),
    ("<1>: completed. You are a <2>.",
     "<1>: concluída. Você agora tem o título <2>.",
     "<1>: completada. Ahora llevas el título <2>."),
    ("<1>: Stablehand Wyn, in Highrest's stable yard, will teach you to gentle a Highland pony.",
     "<1>: Stablehand Wyn, no pátio do estábulo de Highrest, vai ensinar você a amansar um pônei das Highlands.",
     "<1>: Stablehand Wyn, en el patio del establo de Highrest, te enseñará a amansar un poni de las Highlands."),
    ("Your stable (every character of your account): <1> of <2> Floor 2 mounts. Press your mount key out of doors to ride.",
     "Seu estábulo (todos os personagens da sua conta): <1> de <2> montarias do Andar 2. Ao ar livre, aperte a tecla de montaria para cavalgar.",
     "Tu establo (todos los personajes de tu cuenta): <1> de <2> monturas del Piso 2. Al aire libre, pulsa la tecla de montura para cabalgar."),
    ("<1>: you have a <2>, in the stable of every character on your account. Pick it in your outfit window, then out of doors your mount key rides it.",
     "<1>: você tem um <2>, no estábulo de todos os personagens da sua conta. Escolha-o na janela de visual, e ao ar livre a tecla de montaria o cavalga.",
     "<1>: tienes un <2>, en el establo de todos los personajes de tu cuenta. Elígelo en la ventana de atuendo, y al aire libre la tecla de montura lo monta."),
    ("Your pony has slipped its halter and trotted back to its meadow.",
     "O seu pônei escapou do cabresto e voltou trotando para o prado dele.",
     "Tu poni se ha soltado del ronzal y ha vuelto trotando a su prado."),
    ("You went too far ahead: your pony has slipped its halter and trotted back to its meadow.",
     "Você foi longe demais na frente: o seu pônei escapou do cabresto e voltou trotando para o prado dele.",
     "Te adelantaste demasiado: tu poni se ha soltado del ronzal y ha vuelto trotando a su prado."),
]

# ---------------------------------------------------------------- Wyn's board of mounts
ROWS += [
    ("<1>: in your stable.", "<1>: no seu estábulo.", "<1>: en tu establo."),
    ("<1>: The dun ponies graze the Downs. Gentle one with patience and oat cake: ask me about the first saddle.",
     "<1>: Os pôneis baios pastam nos Downs. Amanse um com paciência e bolo de aveia: pergunte-me sobre a primeira sela (first saddle).",
     "<1>: Los ponis bayos pastan en los Downs. Amansa uno con paciencia y torta de avena: pregúntame por la primera silla (first saddle)."),
    ("<1>: The grulla ponies, mouse-grey with black points, keep their own meadows on the Downs. The herd you gentle decides the coat.",
     "<1>: Os pôneis lobunos, cinza-rato com as pontas pretas, têm os seus próprios prados nos Downs. O rebanho que você amansa decide a pelagem.",
     "<1>: Los ponis grullos, gris ratón con los cabos negros, tienen sus propios prados en los Downs. El rebaño que amanses decide el pelaje."),
    ("<1>: The red duns are the shyest herd on the Downs. Come the week they're named, take your oat cake to them.",
     "<1>: Os baios-avermelhados são o rebanho mais arisco dos Downs. Na semana em que forem indicados, leve o seu bolo de aveia até eles.",
     "<1>: Los bayos rojizos son el rebaño más esquivo de los Downs. La semana en que los nombren, llévales tu torta de avena."),
    ("<1>: A grazer yearling will take salt from a steady hand at the edge of its herd, once the grown ones have been dealt with. The old bones up on the mesas are white with salt.",
     "<1>: Um filhote de grazer aceita sal de uma mão firme na beira do rebanho, depois que os adultos forem resolvidos. Os ossos velhos lá em cima nas mesas estão brancos de sal.",
     "<1>: Una cría de grazer acepta sal de una mano firme al borde de su rebaño, una vez que te ocupes de los adultos. Los huesos viejos allá arriba en las mesetas están blancos de sal."),
    ("<1>: Something big comes down to drink at the lake when the herders light their fire. It likes reeds, I'm told.",
     "<1>: Algo grande desce para beber no lago quando os pastores acendem a fogueira. Dizem que gosta de junco.",
     "<1>: Algo grande baja a beber al lago cuando los pastores encienden su fuego. Dicen que le gustan los juncos."),
    ("<1>: There is a beast, they say, that only comes to someone the mountain has already heard. I have never seen it.",
     "<1>: Dizem que há uma fera que só aparece para quem a montanha já ouviu. Eu nunca a vi.",
     "<1>: Dicen que hay una bestia que solo se acerca a quien la montaña ya ha oído. Yo nunca la he visto."),
    ("<1>: The Crowned Aurochs has calves. Beat it, and beat it again, and one day a calf may follow you out of its hall.",
     "<1>: O Crowned Aurochs tem bezerros. Vença-o, e vença de novo, e um dia um bezerro pode seguir você para fora do salão dele.",
     "<1>: El Crowned Aurochs tiene terneros. Derrótalo, y derrótalo otra vez, y un día un ternero puede seguirte fuera de su sala."),
]

# ---------------------------------------------------------------- HL15: the yearling, the steer and the hart
BEAST = {   # (English "the x", Portuguese subject, Portuguese "by it", Spanish subject, Spanish "by it")
    "yearling": ("the yearling", "o filhote", "ao lado do filhote", "la cría", "junto a la cría"),
    "steer": ("the steer", "o novilho", "ao lado do novilho", "el novillo", "junto al novillo"),
    "hart": ("the hart", "o cervo", "ao lado do cervo", "el ciervo", "junto al ciervo"),
}
WANTS = {"yearling": ("salt", "sal", "sal"), "steer": ("reed", "junco", "juncos"), "hart": ("salt", "sal", "sal")}


def _cap(s):
    return s[0].upper() + s[1:]


for k, (en, pt, pt_by, es, es_by) in BEAST.items():
    w_en, w_pt, w_es = WANTS[k]
    ROWS += [
        (f"{_cap(en)} sniffs at it and turns away. It wants {w_en}.",
         f"{_cap(pt)} cheira e vira a cara. Quer {w_pt}.",
         f"{_cap(es)} lo olfatea y se aparta. Quiere {w_es}."),
        (f"Get closer and hold it out, right by {en}.",
         f"Chegue mais perto e ofereça, bem {pt_by}.",
         f"Acércate más y ofrécelo, justo {es_by}."),
        (f"{_cap(en)} is still wide-eyed from the fighting. Wait for things to quieten.",
         f"{_cap(pt)} ainda está de olhos arregalados por causa da luta. Espere as coisas se acalmarem.",
         f"{_cap(es)} aún tiene los ojos como platos por la pelea. Espera a que todo se calme."),
        (f"Something is prowling close by: {en} won't come near you. Deal with it, then try again.",
         f"Algo está rondando por perto: {pt} não vai chegar perto de você. Resolva isso, e tente de novo.",
         f"Algo merodea cerca: {es} no se te acercará. Ocúpate de ello y vuelve a intentarlo."),
        (f"Too soon: {en} steps back from your hand. Slower. Stand by it a while first.",
         f"Cedo demais: {pt} recua da sua mão. Mais devagar. Fique {pt_by} um pouco antes.",
         f"Demasiado pronto: {es} se aparta de tu mano. Más despacio. Quédate {es_by} un rato antes."),
        (f"{_cap(en)} comes with you a little way, then turns back to the wild. You've one in the stable already, on every one of your names.",
         f"{_cap(pt)} acompanha você um pouco, e depois volta para a natureza. Você já tem um no estábulo, em todos os seus personagens.",
         f"{_cap(es)} te acompaña un trecho y luego vuelve a lo salvaje. Ya tienes una en el establo, en todos tus personajes."
         if k == "yearling" else
         f"{_cap(es)} te acompaña un trecho y luego vuelve a lo salvaje. Ya tienes uno en el establo, en todos tus personajes."),
    ]

ROWS += [
    ("The yearling licks the salt from your palm (<1> of <2>). Stand by it; offer the next in a little while.",
     "O filhote lambe o sal da palma da sua mão (<1> de <2>). Fique ao lado dele; ofereça o próximo daqui a pouco.",
     "La cría te lame la sal de la palma (<1> de <2>). Quédate a su lado; ofrécele la siguiente dentro de un rato."),
    ("The steer pulls the reeds out of your hand and chews, watching you (<1> of <2>). Stand by it; offer the next in a little while.",
     "O novilho puxa o junco da sua mão e mastiga, olhando para você (<1> de <2>). Fique ao lado dele; ofereça o próximo daqui a pouco.",
     "El novillo te quita los juncos de la mano y mastica mirándote (<1> de <2>). Quédate a su lado; ofrécele el siguiente dentro de un rato."),
    ("The hart lowers its head and takes the salt. Its antlers hum, very faintly (<1> of <2>). Stand by it; offer the next in a little while.",
     "O cervo abaixa a cabeça e aceita o sal. Os chifres dele zumbem, bem de leve (<1> de <2>). Fique ao lado dele; ofereça o próximo daqui a pouco.",
     "El ciervo baja la cabeza y toma la sal. Sus astas zumban, muy débilmente (<1> de <2>). Quédate a su lado; ofrécele la siguiente dentro de un rato."),
    ("The hart looks straight through you, as if you had never made a sound.",
     "O cervo olha através de você, como se você nunca tivesse feito um som.",
     "El ciervo mira a través de ti, como si nunca hubieras hecho un ruido."),
    ("The hart is not waiting for you.", "O cervo não está esperando por você.", "El ciervo no te está esperando a ti."),
    ("The yearling butts its stubby horns gently against your hand and follows you. Wyn's herders take it down to the stable: a <1>, in the stable of every character on your account.",
     "O filhote encosta os chifrinhos de leve na sua mão e segue você. Os pastores de Wyn o levam para o estábulo: um <1>, no estábulo de todos os personagens da sua conta.",
     "La cría empuja con suavidad sus cuernecitos contra tu mano y te sigue. Los pastores de Wyn la bajan al establo: un <1>, en el establo de todos los personajes de tu cuenta."),
    ("The steer shakes the lake water off its horns and walks after you as if it had always meant to. The herders lead it up to the stable: a <1>, in the stable of every character on your account.",
     "O novilho sacode a água do lago dos chifres e segue você como se sempre tivesse querido. Os pastores o levam até o estábulo: um <1>, no estábulo de todos os personagens da sua conta.",
     "El novillo se sacude el agua del lago de los cuernos y te sigue como si siempre lo hubiera querido. Los pastores lo suben al establo: un <1>, en el establo de todos los personajes de tu cuenta."),
    ("The hart steps close, and the chime's long note sounds once more, from nowhere. It is yours: a <1>, in the stable of every character on your account.",
     "O cervo se aproxima, e a nota longa do carrilhão soa mais uma vez, vinda do nada. Ele é seu: um <1>, no estábulo de todos os personagens da sua conta.",
     "El ciervo se acerca, y la larga nota del carillón suena una vez más, de la nada. Es tuyo: un <1>, en el establo de todos los personajes de tu cuenta."),
    ("Pick it in your outfit window, then out of doors your mount key rides it.",
     "Escolha-o na janela de visual, e ao ar livre a tecla de montaria o cavalga.",
     "Elígelo en la ventana de atuendo, y al aire libre la tecla de montura lo monta."),
    ("You've just chipped some off. Give it a moment.",
     "Você acabou de tirar um pedaço. Espere um momento.",
     "Acabas de arrancar un trozo. Espera un momento."),
    ("You've just cut a bunch. Give it a moment.",
     "Você acabou de cortar um feixe. Espere um momento.",
     "Acabas de cortar un manojo. Espera un momento."),
    ("The crust is chipped bare where you can reach. It will be white again tomorrow.",
     "A crosta já foi raspada onde você alcança. Amanhã estará branca de novo.",
     "La costra está raspada hasta donde alcanzas. Mañana volverá a estar blanca."),
    ("You've cut the good reed along here. It will stand thick again tomorrow.",
     "Você já cortou o junco bom por aqui. Amanhã ele estará cheio de novo.",
     "Ya has cortado los buenos juncos de por aquí. Mañana volverán a crecer espesos."),
    ("You chip a lump of salt from the white crust on the stone.",
     "Você tira um torrão de sal da crosta branca da pedra.",
     "Arrancas un terrón de sal de la costra blanca de la piedra."),
    ("You cut a bunch of reed at the water's edge.",
     "Você corta um feixe de junco na beira da água.",
     "Cortas un manojo de juncos a la orilla del agua."),
    ("Somewhere far off the chime's long note sounds again, and a pale hart steps out from between the firs. It stands, and waits, and watches you.",
     "Em algum lugar distante a nota longa do carrilhão soa de novo, e um cervo pálido sai do meio dos pinheiros. Ele fica parado, espera e observa você.",
     "En algún lugar lejano la larga nota del carillón vuelve a sonar, y un ciervo pálido sale de entre los abetos. Se queda quieto, espera y te observa."),
    ("<1>: <2> of <3> offerings of salt taken. Stand by it, no monster near you.",
     "<1>: <2> de <3> oferendas de sal aceitas. Fique ao lado dele, sem nenhum monstro perto de você.",
     "<1>: <2> de <3> ofrendas de sal aceptadas. Quédate a su lado, sin ningún monstruo cerca de ti."),
    ("<1>: <2> of <3> offerings of reed taken. Stand by it, no monster near you.",
     "<1>: <2> de <3> oferendas de junco aceitas. Fique ao lado dele, sem nenhum monstro perto de você.",
     "<1>: <2> de <3> ofrendas de juncos aceptadas. Quédate a su lado, sin ningún monstruo cerca de ti."),
    ("Dusk: a big steer with long, swept horns comes down to the Hornwater to drink.",
     "Anoitece: um novilho grande, de chifres longos e curvados para trás, desce ao Hornwater para beber.",
     "Anochece: un novillo grande, de cuernos largos y echados hacia atrás, baja al Hornwater a beber."),
]

# ---------------------------------------------------------------- spells (SP2): unlocks, gains, ranks, the spell list
ITEMS += [
    ("it hits a third harder on a monster below a third of its health",
     "ele acerta um terço mais forte num monstro com menos de um terço da vida",
     "golpea un tercio más fuerte a un monstruo por debajo de un tercio de su vida"),
    ("it hits half again as hard on a monster nothing has touched yet",
     "ele acerta 50% mais forte num monstro em que ninguém tocou ainda",
     "golpea un 50% más fuerte a un monstruo que nadie ha tocado todavía"),
    ("it also slows the monster for 4 seconds",
     "ele também deixa o monstro mais lento por 4 segundos",
     "también ralentiza al monstruo durante 4 segundos"),
    ("it leaves the monster burning", "ele deixa o monstro em chamas", "deja al monstruo ardiendo"),
    ("its last bolt is a comet", "o último disparo dele é um cometa", "su último proyectil es un cometa"),
    ("its last shard is a great spike of ice", "o último estilhaço dele é uma grande lança de gelo",
     "su último fragmento es una gran púa de hielo"),
    ("it is <1>% stronger", "ele está <1>% mais forte", "es un <1>% más fuerte"),
    ("each point of damage it takes now costs <1> mana", "cada ponto de dano que ele recebe agora custa <1> de mana",
     "cada punto de daño que recibe ahora cuesta <1> de maná"),
]

ROWS += [
    ('New spell: <1>. Say "<2>" to cast it.',
     'Feitiço novo: <1>. Diga "<2>" para lançá-lo.',
     'Hechizo nuevo: <1>. Di "<2>" para lanzarlo.'),
    ("<1> has learned <2>: <3>.", "<1> aprendeu <2>: <t3>.", "<1> ha aprendido <2>: <t3>."),
    ("<1> has reached rank <2>: <3>.", "<1> chegou ao grau <2>: <t3>.", "<1> ha alcanzado el rango <2>: <t3>."),
    ("<1> has become <2>.", "<1> se tornou <2>.", "<1> se ha convertido en <2>."),
    ('<1> has become <2>. Say "<3>".', '<1> se tornou <2>. Diga "<3>".', '<1> se ha convertido en <2>. Di "<3>".'),
    ("Next spell at level <1>: <2>.", "Próximo feitiço no nível <1>: <2>.", "Siguiente hechizo en el nivel <1>: <2>."),
    ("You learn <1> at level <2>.", "Você aprende <1> no nível <2>.", "Aprendes <1> en el nivel <2>."),
    ("Your mana shield is failing: a quarter of your mana is left.",
     "O seu escudo de mana está falhando: resta um quarto da sua mana.",
     "Tu escudo de maná está fallando: te queda una cuarta parte del maná."),
    ("Rank <1>: <2> of <3> casts to rank <4>", "Grau <1>: <2> de <3> lançamentos para o grau <4>",
     "Rango <1>: <2> de <3> lanzamientos para el rango <4>"),
    ("Rank <1>, the highest (<2> casts)", "Grau <1>, o mais alto (<2> lançamentos)", "Rango <1>, el más alto (<2> lanzamientos)"),
    ("A Lost Art: finish every story quest on Floor <1> to learn it.",
     "Uma Lost Art: termine todas as missões da história do Andar <1> para aprendê-la.",
     "Un Lost Art: termina todas las misiones de historia del Piso <1> para aprenderlo."),
    ("A style ability of the <1> style: it comes when that style's Mastery reaches 10, not by level. Say !style.",
     "Uma habilidade do estilo <1>: ela vem quando a Maestria desse estilo chega a 10, não por nível. Diga !style.",
     "Una habilidad del estilo <1>: llega cuando la Maestría de ese estilo alcanza 10, no por nivel. Di !style."),
    ("A style ability of the <1> path: it comes when that path's Mastery reaches 10, not by level. Say !style.",
     "Uma habilidade do caminho <1>: ela vem quando a Maestria desse caminho chega a 10, não por nível. Diga !style.",
     "Una habilidad del camino <1>: llega cuando la Maestría de ese camino alcanza 10, no por nivel. Di !style."),
    ("A style ability: it comes when your Mastery reaches 10, not by level. Say !style.",
     "Uma habilidade de estilo: ela vem quando a sua Maestria chega a 10, não por nível. Diga !style.",
     "Una habilidad de estilo: llega cuando tu Maestría alcanza 10, no por nivel. Di !style."),
    ("Style ability", "Habilidade de estilo", "Habilidad de estilo"),
    ("Level 4! Your class has its first healing spell by now. Say !spells to read your list.",
     "Nível 4! A sua classe já tem o primeiro feitiço de cura. Diga !spells para ler a sua lista.",
     "¡Nivel 4! Tu clase ya tiene su primer hechizo de curación. Di !spells para leer tu lista."),
]

# ---------------------------------------------------------------- house rent (QA26) and inn rooms (QA24)
ROWS += [
    ("A week's rent for <1> (<2> gold) was paid as it changed hands.",
     "Uma semana de aluguel de <1> (<2> de ouro) foi paga na troca de dono.",
     "Se pagó una semana de alquiler de <1> (<2> de oro) al cambiar de dueño."),
    ("The trade did not go through: the <1> gold rent for <2> is back in your bank.",
     "A troca não foi feita: o aluguel de <1> de ouro de <2> voltou para o seu banco.",
     "El intercambio no se hizo: el alquiler de <1> de oro de <2> ha vuelto a tu banco."),
    ("<1> comes with its rent: the new owner pays a week's rent (<2> gold) when it changes hands, and <3> does not have it.",
     "<1> vem com o seu aluguel: quem fica com ela paga uma semana de aluguel (<2> de ouro) na troca de dono, e <3> não tem esse valor.",
     "<1> viene con su alquiler: quien se la queda paga una semana de alquiler (<2> de oro) al cambiar de dueño, y <3> no lo tiene."),
    ("The week's rent for <1> (<2> gold) is due in about <3> days.",
     "O aluguel da semana de <1> (<2> de ouro) vence em cerca de <3> dias.",
     "El alquiler de la semana de <1> (<2> de oro) vence en unos <3> días."),
    ("The week's rent for <1> (<2> gold) is due in about 1 day.",
     "O aluguel da semana de <1> (<2> de ouro) vence em cerca de 1 dia.",
     "El alquiler de la semana de <1> (<2> de oro) vence en más o menos 1 día."),
    ("Rent is taken from your bank account: put gold in it with any banker.",
     "O aluguel sai da sua conta no banco: deposite ouro nela com qualquer banqueiro.",
     "El alquiler se cobra de tu cuenta del banco: ingresa oro en ella con cualquier banquero."),
    ("The week's rent for <1> (<2> gold) was paid from your bank account. The next is due in 7 days.",
     "O aluguel da semana de <1> (<2> de ouro) foi pago com a sua conta no banco. O próximo vence em 7 dias.",
     "El alquiler de la semana de <1> (<2> de oro) se ha pagado de tu cuenta del banco. El siguiente vence en 7 días."),
    ("The rent for <1> (<2> gold) is due and your bank account can't pay it: warning <3> of <4>. Rent is taken from your bank account: put the gold in it with any banker, or the house is lost and what is inside goes to your depot.",
     "O aluguel de <1> (<2> de ouro) venceu e a sua conta no banco não consegue pagar: aviso <3> de <4>. O aluguel sai da sua conta no banco: deposite o ouro nela com qualquer banqueiro, ou a casa será perdida e o que estiver dentro irá para o seu depósito.",
     "El alquiler de <1> (<2> de oro) ha vencido y tu cuenta del banco no puede pagarlo: aviso <3> de <4>. El alquiler se cobra de tu cuenta del banco: ingresa el oro en ella con cualquier banquero, o perderás la casa y lo que haya dentro irá a tu depósito."),
    ("You lost <1>: its rent went unpaid for a week after the last warning. What was inside is in your depot.",
     "Você perdeu <1>: o aluguel ficou sem pagar por uma semana depois do último aviso. O que estava dentro está no seu depósito.",
     "Has perdido <1>: el alquiler quedó sin pagar una semana después del último aviso. Lo que había dentro está en tu depósito."),
    ("An inn room has no trophy stands. Rent a house for a Trophy Hall.",
     "Um quarto de estalagem não tem suportes de troféus. Alugue uma casa para ter um Trophy Hall.",
     "Una habitación de posada no tiene soportes de trofeos. Alquila una casa para tener un Trophy Hall."),
    ("An inn room has no mannequin. Rent a house for one.",
     "Um quarto de estalagem não tem manequim. Alugue uma casa para ter um.",
     "Una habitación de posada no tiene maniquí. Alquila una casa para tener uno."),
    ("An inn room cannot be opened to the public. Rent a house for that.",
     "Um quarto de estalagem não pode ser aberto ao público. Alugue uma casa para isso.",
     "Una habitación de posada no se puede abrir al público. Alquila una casa para eso."),
]

# ---------------------------------------------------------------- the climbers' chests
ROWS += [
    ("The chest's lock is beyond you yet: it opens for climbers of level <1> and up.",
     "A fechadura do baú ainda está além de você: ela abre para escaladores de nível <1> para cima.",
     "La cerradura del cofre aún está fuera de tu alcance: se abre para escaladores de nivel <1> en adelante."),
    ("The chest is empty. It fills again in about <1> hours.",
     "O baú está vazio. Ele se enche de novo em cerca de <1> horas.",
     "El cofre está vacío. Se vuelve a llenar en unas <1> horas."),
    ("The chest has filled again: <1> gold, in your backpack. Come back in 20 hours.",
     "O baú se encheu de novo: <1> de ouro, na sua mochila. Volte daqui a 20 horas.",
     "El cofre se ha vuelto a llenar: <1> de oro, en tu mochila. Vuelve dentro de 20 horas."),
    ("The chest has filled again: <1> gold, in your bank (your backpack was full). Come back in 20 hours.",
     "O baú se encheu de novo: <1> de ouro, no seu banco (a sua mochila estava cheia). Volte daqui a 20 horas.",
     "El cofre se ha vuelto a llenar: <1> de oro, en tu banco (tu mochila estaba llena). Vuelve dentro de 20 horas."),
    ("The chest has filled again: <1> gold, in your backpack, <2> of it in your bank (your backpack was full). Come back in 20 hours.",
     "O baú se encheu de novo: <1> de ouro, na sua mochila, <2> dele no seu banco (a sua mochila estava cheia). Volte daqui a 20 horas.",
     "El cofre se ha vuelto a llenar: <1> de oro, en tu mochila, <2> de él en tu banco (tu mochila estaba llena). Vuelve dentro de 20 horas."),
]

# ---------------------------------------------------------------- the priests (level 30)
ROWS += [
    ("Level 30: from now on a death costs experience and can cost items, as anywhere in the tower. Say !bless to buy blessings that soften it.",
     "Nível 30: de agora em diante a morte custa experiência e pode custar itens, como em qualquer lugar da torre. Diga !bless para comprar bênçãos que a suavizam.",
     "Nivel 30: a partir de ahora la muerte cuesta experiencia y puede costar objetos, como en cualquier parte de la torre. Di !bless para comprar bendiciones que la suavizan."),
]

# ---------------------------------------------------------------- no PvP in boss rooms (Jay, 2026-12-22)
ROWS += [
    ("Players can't fight each other in a boss room.",
     "Jogadores não podem lutar entre si numa sala de chefe.",
     "Los jugadores no pueden luchar entre sí en una sala de jefe."),
]

# ---------------------------------------------------------------- hired companions (AI4)
ROWS += [
    ("Companions are for climbers of level <1> and up.",
     "Companheiros são para escaladores de nível <1> para cima.",
     "Los compañeros son para escaladores de nivel <1> en adelante."),
    ("Your party already has three climbers or more. Companions are for those who would otherwise climb alone.",
     "O seu grupo já tem três escaladores ou mais. Companheiros são para quem, de outro jeito, escalaria sozinho.",
     "Tu grupo ya tiene tres escaladores o más. Los compañeros son para quien, si no, escalaría solo."),
    ("Your party already has <1> companions, the most it may have.",
     "O seu grupo já tem <1> companheiros, o máximo permitido.",
     "Tu grupo ya tiene <1> compañeros, el máximo que puede tener."),
    ("Your account's characters already have <1> companions between them.",
     "Os personagens da sua conta já têm <1> companheiros entre eles.",
     "Los personajes de tu cuenta ya tienen <1> compañeros entre todos."),
    ("An hour of a companion costs <1> gold at your level.",
     "Uma hora de companheiro custa <1> de ouro no seu nível.",
     "Una hora de compañero cuesta <1> de oro a tu nivel."),
    ("There is no such companion.", "Esse companheiro não existe.", "Ese compañero no existe."),
    ("<1> hired for an hour of your time with it, to use within a day (<2> gold). Say !dismiss to send your companions away.",
     "<1> contratado por uma hora do seu tempo com ele, para usar em até um dia (<2> de ouro). Diga !dismiss para dispensar os seus companheiros.",
     "<1> contratado por una hora de tu tiempo con él, para usar en un día (<2> de oro). Di !dismiss para despedir a tus compañeros."),
    ("<1> hired for an hour of your time with it, to use within a day (<2> gold). It waits for you outside town and boss halls. Say !dismiss to send your companions away.",
     "<1> contratado por uma hora do seu tempo com ele, para usar em até um dia (<2> de ouro). Ele espera você fora da cidade e dos salões de chefes. Diga !dismiss para dispensar os seus companheiros.",
     "<1> contratado por una hora de tu tiempo con él, para usar en un día (<2> de oro). Te espera fuera del pueblo y de las salas de jefe. Di !dismiss para despedir a tus compañeros."),
    ("Your hired companion's hour is up. The Company Board can hire another.",
     "A hora do seu companheiro contratado acabou. O Company Board pode contratar outro.",
     "La hora de tu compañero contratado ha terminado. El Company Board puede contratar otro."),
    # exploit review 2026-12-23: the Snowball Fight and the manor's Summoning Circle
    ("No point for hitting your own other character.",
     "Nenhum ponto por acertar outro personagem seu.",
     "Ningún punto por darle a otro personaje tuyo."),
    ("The manor's circle can only call a boss you have beaten.",
     "O círculo da mansão só pode chamar um chefe que você já derrotou.",
     "El círculo de la mansión solo puede llamar a un jefe que ya has derrotado."),
    ("Your companion's hire has run its day and ended. The Company Board can hire another.",
     "A contratação do seu companheiro completou um dia e terminou. O Company Board pode contratar outro.",
     "La contratación de tu compañero cumplió su día y terminó. El Company Board puede contratar otro."),
    ("Your hired companion has fallen. It will be back beside you in 1 minute, with the rest of its hour.",
     "O seu companheiro contratado caiu. Ele volta para o seu lado em 1 minuto, com o resto da hora dele.",
     "Tu compañero contratado ha caído. Volverá a tu lado en 1 minuto, con el resto de su hora."),
    ("Your hired companion has fallen. It will be back beside you in <1> minutes, with the rest of its hour.",
     "O seu companheiro contratado caiu. Ele volta para o seu lado em <1> minutos, com o resto da hora dele.",
     "Tu compañero contratado ha caído. Volverá a tu lado en <1> minutos, con el resto de su hora."),
    ("Your hired companions are still yours: they join you outside town.",
     "Os seus companheiros contratados continuam com você: eles se juntam a você fora da cidade.",
     "Tus compañeros contratados siguen siendo tuyos: se te unen fuera del pueblo."),
    ("You have no hired companions.", "Você não tem companheiros contratados.", "No tienes compañeros contratados."),
    ("Your companions have gone. Their hire is over.",
     "Os seus companheiros foram embora. O contrato deles acabou.",
     "Tus compañeros se han ido. Su contrato ha terminado."),
    ("A companion fights beside you for an hour of your time with it: <1> gold at your level. Up to <2> for a party of one or two. Each takes a share of the experience, so a real party earns more. Never in town, boss halls or player fights; idle while your cavebot runs. Your party has <3>.",
     "Um companheiro luta ao seu lado por uma hora do seu tempo com ele: <1> de ouro no seu nível. Até <2> para um grupo de uma ou duas pessoas. Cada um fica com uma parte da experiência, então um grupo de verdade ganha mais. Nunca na cidade, em salões de chefes ou em lutas entre jogadores; parado enquanto o seu cavebot roda. O seu grupo tem <3>.",
     "Un compañero lucha a tu lado durante una hora de tu tiempo con él: <1> de oro a tu nivel. Hasta <2> para un grupo de una o dos personas. Cada uno se lleva una parte de la experiencia, así que un grupo de verdad gana más. Nunca en el pueblo, en salas de jefe ni en peleas entre jugadores; quieto mientras funcione tu cavebot. Tu grupo tiene <3>."),
    ("Hire a companion", "Contratar um companheiro", "Contratar un compañero"),
]

# ---------------------------------------------------------------- the Spire Shop window (SH2) and the beta's shop switch
ROWS += [
    ("The shop opens when Spirebound launches. It sells cosmetics and house decorations only: never power.",
     "A loja abre quando Spirebound for lançado. Ela vende só visuais e decoração de casa: nunca poder.",
     "La tienda abre cuando se lance Spirebound. Solo vende aspectos y decoración para la casa: nunca poder."),
    ("You left town: the try-on ends.", "Você saiu da cidade: a prova termina.", "Has salido del pueblo: la prueba termina."),
    ("The try-on is over.", "A prova acabou.", "La prueba ha terminado."),
    ("There is no such item.", "Esse item não existe.", "Ese objeto no existe."),
    ("Only outfits and mounts can be tried on.", "Só trajes e montarias podem ser provados.", "Solo se pueden probar atuendos y monturas."),
    ("You can try looks on in a town only.", "Você só pode provar visuais numa cidade.", "Solo puedes probarte aspectos en un pueblo."),
    ("You try on <1> for five minutes. It ends when you leave town. (A look only: your own outfit is unchanged.)",
     "Você prova <1> por cinco minutos. Termina quando você sai da cidade. (Só a aparência: o seu traje continua o mesmo.)",
     "Te pruebas <1> durante cinco minutos. Termina al salir del pueblo. (Solo el aspecto: tu atuendo sigue igual.)"),
    ("You bought <1>.", "Você comprou <1>.", "Has comprado <1>."),
]

# ---------------------------------------------------------------- Blood Marks (FB9, 2026-12-23): Bounty Warden Cass's trade
# and the messages of a kill on Contested ground (scripts/spirebound/blood_marks.lua)
ROWS += [
    ("Looking for work, |PLAYERNAME|? See the {board}, or post one: say {bounty} <amount> <name>. Gold comes from your bank. Friends, guildmates and partners can't collect on each other. Blood {marks} from Contested ground buy my {wares}.",
     "Procurando trabalho, |PLAYERNAME|? Veja o quadro ({board}) ou publique uma recompensa: diga {bounty} <valor> <nome>. O ouro sai do seu banco. Amigos, colegas de guilda e parceiros não podem cobrar uns dos outros. Marcas de sangue ({marks}) do terreno Disputado compram as minhas mercadorias ({wares}).",
     "¿Buscas trabajo, |PLAYERNAME|? Mira el tablón ({board}) o publica una recompensa: di {bounty} <cantidad> <nombre>. El oro sale de tu banco. Amigos, compañeros de gremio y socios no pueden cobrarse entre sí. Las marcas de sangre ({marks}) del terreno Disputado compran mis mercancías ({wares})."),
    ("As you like.", "Como quiser.", "Como quieras."),
    ("I don't trade that. My {wares}, then.", "Isso eu não negocio. Veja as minhas mercadorias ({wares}).", "Eso no lo cambio. Mira mis mercancías ({wares})."),
    ("You carry <1> Blood Marks. Earn them on Contested ground, each floor's apex hunt, where a kill paints no skull. Spend them on my {wares}.",
     "Você carrega <1> marcas de sangue. Ganhe-as no terreno Disputado, a caçada mais alta de cada andar, onde uma morte não pinta caveira. Gaste-as nas minhas mercadorias ({wares}).",
     "Llevas <1> marcas de sangre. Se ganan en el terreno Disputado, la caza más alta de cada piso, donde una muerte no pinta calavera. Gástalas en mis mercancías ({wares})."),
    ("For Blood Marks: <1>. Say {buy} and the ware.",
     "Por marcas de sangue: <1>. Diga {buy} e a mercadoria.",
     "Por marcas de sangre: <1>. Di {buy} y la mercancía."),
    ("<1> for <2> Blood Marks? You have <3>. Say {yes}.",
     "<1> por <2> marcas de sangue? Você tem <3>. Diga {yes}.",
     "¿<1> por <2> marcas de sangre? Tienes <3>. Di {yes}."),
    ("That costs <1> Blood Marks and you have <2>.", "Isso custa <1> marcas de sangue e você tem <2>.", "Eso cuesta <1> marcas de sangre y tienes <2>."),
    ("You already carry that title.", "Você já tem esse título.", "Ya llevas ese título."),
    ("Make room in your backpack first.", "Abra espaço na sua mochila primeiro.", "Haz sitio en tu mochila primero."),
    ("Done: <1>. You have <2> Blood Marks left.", "Feito: <1>. Restam <2> marcas de sangue.", "Hecho: <1>. Te quedan <2> marcas de sangre."),
    ("Blood Mark earned for <1> (<2> in all). Bounty Warden Cass in Hearthgate trades them.",
     "Marca de sangue ganha por <1> (<2> no total). Bounty Warden Cass, em Hearthgate, troca por elas.",
     "Marca de sangre ganada por <1> (<2> en total). Bounty Warden Cass, en Hearthgate, las cambia."),
    ("No Blood Mark for <1> (<2>).", "Nenhuma marca de sangue por <1> (<2>).", "Ninguna marca de sangre por <1> (<2>)."),
    ("You fell on Contested ground: <1> of the things you carried fell with you.",
     "Você caiu em terreno Disputado: <1> das coisas que carregava caíram com você.",
     "Caíste en terreno Disputado: <1> de las cosas que llevabas cayeron contigo."),
]

# ---------------------------------------------------------------- Mentor mode (FB10, 2026-12-23): !mentor (scripts/spirebound/mentor.lua)
ROWS += [
    ("Mentor mode is for parties: form one first, then its leader can say !mentor on.",
     "O modo mentor é para grupos: forme um primeiro, e o líder pode dizer !mentor on.",
     "El modo mentor es para grupos: forma uno primero y su líder puede decir !mentor on."),
    ("Only the party leader can switch Mentor mode.", "Só o líder do grupo pode ligar ou desligar o modo mentor.", "Solo el líder del grupo puede activar o desactivar el modo mentor."),
    ("Mentor mode is on. Anyone above 1.5 times the lowest level in the party earns no experience; half of what they would have earned goes to the newer players within 30 tiles.",
     "O modo mentor está ligado. Quem estiver acima de 1,5 vez o nível mais baixo do grupo não ganha experiência; metade do que ganharia vai para os jogadores mais novos a até 30 quadrados.",
     "El modo mentor está activado. Quien esté por encima de 1,5 veces el nivel más bajo del grupo no gana experiencia; la mitad de lo que ganaría va a los jugadores más nuevos a 30 casillas o menos."),
    ("Mentor mode is off. Experience is shared as usual.", "O modo mentor está desligado. A experiência é dividida como sempre.", "El modo mentor está desactivado. La experiencia se reparte como siempre."),
    ("Mentor mode is on. Mentors (no experience for them): <1>.", "O modo mentor está ligado. Mentores (sem experiência para eles): <1>.", "El modo mentor está activado. Mentores (sin experiencia para ellos): <1>."),
    ("Mentor mode is off. The party leader can say !mentor on.", "O modo mentor está desligado. O líder do grupo pode dizer !mentor on.", "El modo mentor está desactivado. El líder del grupo puede decir !mentor on."),
]

# ---------------------------------------------------------------- Ten-minute mini events (J9, 2026-12-23): !snowball and the Quick Last Man Standing
ROWS += [
    ("There is no Snowball Fight right now. One comes to the towns every few hours.",
     "Não há Guerra de Bolas de Neve agora. Uma chega às cidades a cada poucas horas.",
     "No hay Guerra de Bolas de Nieve ahora. Llega una a las ciudades cada pocas horas."),
    ("The Snowball Fight is in the towns: go to one and say !snowball there.",
     "A Guerra de Bolas de Neve é nas cidades: vá a uma e diga !snowball lá.",
     "La Guerra de Bolas de Nieve es en las ciudades: ve a una y di !snowball allí."),
    ("You joined the Snowball Fight! Say !snowball to throw at the nearest other thrower.",
     "Você entrou na Guerra de Bolas de Neve! Diga !snowball para atirar no jogador mais próximo que também joga.",
     "¡Te uniste a la Guerra de Bolas de Nieve! Di !snowball para lanzar al jugador más cercano que también juega."),
    ("Snowballs only fly in the towns.", "Bolas de neve só voam nas cidades.", "Las bolas de nieve solo vuelan en las ciudades."),
    ("No other thrower within 6 tiles. Get closer to someone who has joined!",
     "Nenhum outro jogador a até 6 quadrados. Chegue mais perto de alguém que entrou!",
     "Ningún otro jugador a 6 casillas o menos. ¡Acércate a alguien que se haya unido!"),
    ("<1> dodged your snowball.", "<1> desviou da sua bola de neve.", "<1> esquivó tu bola de nieve."),
    ("<1> got you with a snowball!", "<1> acertou você com uma bola de neve!", "¡<1> te dio con una bola de nieve!"),
    ("Hit <1>! Points: <2>.", "Acertou <1>! Pontos: <2>.", "¡Le diste a <1>! Puntos: <2>."),
    ("Hit <1> again, but no point: pick on someone else for a moment.",
     "Acertou <1> de novo, mas sem ponto: mire em outra pessoa por um momento.",
     "Le diste a <1> otra vez, pero sin punto: apunta a otra persona un momento."),
    ("You won the Quick <1>: <2> gold.", "Você venceu o Quick <1>: <2> de ouro.", "Ganaste el Quick <1>: <2> de oro."),
    ("You need level 10 to fight in the Arena.", "Você precisa do nível 10 para lutar na Arena.", "Necesitas el nivel 10 para luchar en la Arena."),
] + [("Quick %s: <1>, <2> signed up." % k, "Quick %s: <t1>; inscritos: <2>." % k, "Quick %s: <t1>; inscritos: <2>." % k)
     for k in ("Last Man Standing", "Team Rush", "Capture the Banner", "Wild PvP")]

# ---------------------------------------------------------------- The arrival in Hearthgate (first-hour play, 2026-12-23)
ROWS += [
    ("Welcome to Hearthgate. Where to hunt is in your Server Log; say !hunt to hear it again.",
     "Bem-vindo a Hearthgate. Onde caçar está no seu Server Log; diga !hunt para ouvir de novo.",
     "Bienvenido a Hearthgate. Dónde cazar está en tu Server Log; di !hunt para oírlo de nuevo."),
    ("Nights are dark outside town: use your torch to light it.",
     "As noites são escuras fora da cidade: use sua tocha para acendê-la.",
     "Las noches son oscuras fuera del pueblo: usa tu antorcha para encenderla."),
]

# ---------------------------------------------------------------- The Proving: Bramblejaw warns with the bosses' red fangs (2026-12-23)
ROWS += [
    ("Bramblejaw! Click it to target it, then use your attack spell (on your action bar, or say its words). When red fangs close in on the ground around it, step away. Heal yourself when your health drops below half.",
     "Bramblejaw! Clique nele para mirá-lo e use seu feitiço de ataque (na barra de ações, ou diga as palavras dele). Quando presas vermelhas se fecharem no chão em volta dele, afaste-se. Cure-se quando sua vida cair abaixo da metade.",
     "¡Bramblejaw! Haz clic en él para fijarlo como objetivo y usa tu hechizo de ataque (en tu barra de acciones, o di sus palabras). Cuando unos colmillos rojos se cierren en el suelo a su alrededor, apártate. Cúrate cuando tu vida baje de la mitad."),
    ("Bramblejaw is about to stomp: step two tiles away from it, off the red fangs, then come back and hit it.",
     "Bramblejaw vai pisotear: afaste-se dois passos dele, saia das presas vermelhas, depois volte e bata nele.",
     "Bramblejaw va a pisotear: apártate dos casillas de él, fuera de los colmillos rojos, y luego vuelve a golpearlo."),
    ("Warden Ketta pulls you out just in time. Heal sooner (your heal spell is on the action bar), step off the red fangs, and walk into the big pink portal to try again.",
     "Warden Ketta tira você bem a tempo. Cure-se mais cedo (seu feitiço de cura está na barra de ações), saia das presas vermelhas e entre no grande portal rosa para tentar de novo.",
     "Warden Ketta te saca justo a tiempo. Cúrate antes (tu hechizo de curación está en la barra de acciones), sal de los colmillos rojos y entra en el gran portal rosa para intentarlo de nuevo."),
    ("This blue portal skips Bramblejaw and goes straight to Hearthgate. The fight is the big pink portal, 4 steps south. Walk into this one again to leave anyway.",
     "Este portal azul pula Bramblejaw e vai direto para Hearthgate. A luta é o grande portal rosa, 4 passos ao sul. Entre neste de novo para sair mesmo assim.",
     "Este portal azul se salta a Bramblejaw y va directo a Hearthgate. La pelea es el gran portal rosa, 4 pasos al sur. Entra en este otra vez para salir de todos modos."),
    ("Time is up. Rest a moment and walk into the big pink portal to try again.",
     "O tempo acabou. Descanse um momento e entre no grande portal rosa para tentar de novo.",
     "Se acabó el tiempo. Descansa un momento y entra en el gran portal rosa para intentarlo de nuevo."),
    ("All three pits are in use. Wait a moment and walk into the portal again.",
     "As três arenas estão em uso. Espere um momento e entre no portal de novo.",
     "Los tres fosos están en uso. Espera un momento y entra en el portal otra vez."),
    ("Bramblejaw rears up! Step back!", "Bramblejaw empina! Para trás!", "¡Bramblejaw se encabrita! ¡Atrás!"),
]

# ---------------------------------------------------------------- Looted gold changes itself up (coin_change.lua, 2026-12-24)
ROWS += [
    ("Every 100 gold coins you carry turn into 1 platinum coin by themselves (and 100 platinum into 1 crystal coin), so your bag never fills with gold.",
     "Cada 100 moedas de ouro que você carrega viram 1 moeda de platina sozinhas (e 100 de platina viram 1 moeda de cristal), então sua bolsa nunca enche de ouro.",
     "Cada 100 monedas de oro que llevas se convierten solas en 1 moneda de platino (y 100 de platino en 1 moneda de cristal), así que tu bolsa nunca se llena de oro."),
]

# ---------------------------------------------------------------- The town tour (its own file: tools/i18n_tour.py)
import i18n_tour  # noqa: E402

ROWS += i18n_tour.ROWS
