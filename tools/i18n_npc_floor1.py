# NPC dialogue translations for Floor 1's people (roadmap 6.3 / 6.3b), merged into tools/gen_i18n.py's tables.
# Each row: (English, Portuguese-Brazil, Spanish). The English is the line exactly as the NPC file says it.
#   * |PLAYERNAME| stands for the player's name (the NPC library fills it in before the line is sent).
#   * <1>, <2>, ... stand for a part the script adds (a number, a name, a list). The translations use the same marks,
#     in any order. A row with marks becomes a pattern; a row without becomes an exact sentence.
#   * Words in {braces} are keywords the player types, so they stay English, and every one of them must be in the
#     translation (tools/check_i18n.py checks that). Where the English says "Ask me for a {trade}", the translations
#     say "say {trade} to trade", so a player who reads Portuguese or Spanish knows which word to type.
#   * Where English uses "the weaponsmith" for "I am the weaponsmith", the translations name the trade ("Weapons.")
#     so nobody's gender is guessed.
# DONE lists the NPC files whose every fixed line is here (tools/check_i18n.py fails if one of their lines changes and
# loses its translation). Voices (the lines NPCs call out to everyone) stay English: the engine sends them to all.

DONE = [
    "hearthgate_alchemist", "hearthgate_armorer", "hearthgate_banker", "hearthgate_banker_branch",
    "hearthgate_bounty_warden", "hearthgate_broker", "hearthgate_coachman", "hearthgate_fletcher",
    "hearthgate_guild_registrar", "hearthgate_housewright", "hearthgate_innkeeper", "hearthgate_junk_trader",
    "hearthgate_merchant", "hearthgate_postmaster", "hearthgate_priest", "hearthgate_promoter",
    "hearthgate_quartermaster", "hearthgate_runewright", "hearthgate_tailor", "hearthgate_vesper",
    "hearthgate_weaponsmith",
]

ROWS = [
    # ---- shared by many shops
    ("I don't deal with murderers. Get out.", "Não negocio com assassinos. Fora daqui.", "No trato con asesinos. Fuera de aquí."),
    ("Good climbing, |PLAYERNAME|.", "Boa escalada, |PLAYERNAME|.", "Buena escalada, |PLAYERNAME|."),
    ("Good climbing.", "Boa escalada.", "Buena escalada."),
    ("Climb well.", "Suba bem.", "Que subas bien."),
    ("You don't have enough gold, in your backpack or the bank.", "Você não tem ouro suficiente, nem na mochila nem no banco.",
     "No tienes oro suficiente, ni en la mochila ni en el banco."),

    # ---- Hearthgate's shops: the job line and the greeting
    ("The alchemist. Ask me for a {trade}.", "Alquimia e poções. Diga {trade} para negociar.", "Alquimia y pociones. Di {trade} para comerciar."),
    ("Potions, |PLAYERNAME|. Bring back your empty flasks and I'll pay for them, or bring materials and I'll {craft} strong potions cheaply. Ask for a {trade}.",
     "Poções, |PLAYERNAME|. Traga de volta seus frascos vazios e eu pago por eles, ou traga materiais e eu faço poções fortes por pouco ({craft}). Diga {trade} para negociar.",
     "Pociones, |PLAYERNAME|. Tráeme tus frascos vacíos y te los pago, o trae materiales y te preparo pociones fuertes por poco ({craft}). Di {trade} para comerciar."),
    ("The armorer. Ask me for a {trade}.", "Armaduras. Diga {trade} para negociar.", "Armaduras. Di {trade} para comerciar."),
    ("Armor keeps climbers breathing, |PLAYERNAME|. Ask for a {trade}.",
     "A armadura mantém os escaladores respirando, |PLAYERNAME|. Diga {trade} para negociar.",
     "La armadura mantiene con vida a los escaladores, |PLAYERNAME|. Di {trade} para comerciar."),
    ("The fletcher. Ask me for a {trade}.", "Flechas, virotes e lanças. Diga {trade} para negociar.", "Flechas, virotes y lanzas. Di {trade} para comerciar."),
    ("Arrows, bolts and spears, |PLAYERNAME|. Bring materials and I'll {craft} better ones. Nobody conjures them in this tower, so I never run out of customers. Ask for a {trade}.",
     "Flechas, virotes e lanças, |PLAYERNAME|. Traga materiais e eu faço melhores ({craft}). Ninguém as conjura nesta torre, então nunca me faltam clientes. Diga {trade} para negociar.",
     "Flechas, virotes y lanzas, |PLAYERNAME|. Trae materiales y te hago mejores ({craft}). Nadie las conjura en esta torre, así que nunca me faltan clientes. Di {trade} para comerciar."),
    ("The housewright. Ask me for a {trade}.", "Móveis para a sua casa. Diga {trade} para negociar.", "Muebles para tu casa. Di {trade} para comerciar."),
    ("A house should feel like yours, |PLAYERNAME|. Chairs, tables, chests, clocks, plants, paintings, statues, trophy stands, bed covers and more: ask for a {trade}. Kits are built by using them on your house floor.",
     "Uma casa deve ter a sua cara, |PLAYERNAME|. Cadeiras, mesas, baús, relógios, plantas, quadros, estátuas, suportes de troféus, colchas e mais: diga {trade} para negociar. Os kits são montados usando-os no chão da sua casa.",
     "Una casa debe sentirse tuya, |PLAYERNAME|. Sillas, mesas, cofres, relojes, plantas, cuadros, estatuas, soportes de trofeos, colchas y más: di {trade} para comerciar. Los kits se montan usándolos en el suelo de tu casa."),
    ("The innkeeper of hearthgate. Ask me for a {trade}.", "A estalagem de Hearthgate. Diga {trade} para negociar.", "La posada de Hearthgate. Di {trade} para comerciar."),
    ("Welcome to the Lantern & Lark, |PLAYERNAME|. Food and drink, a word on {cooking}, or ask me where to {hunt}. Ask for a {trade}: I'll buy the meat and ham you bring back from the hunt, too.",
     "Bem-vindo ao Lantern & Lark, |PLAYERNAME|. Comida e bebida, uma palavra sobre culinária ({cooking}), ou pergunte onde caçar ({hunt}). Diga {trade} para negociar: também compro a carne e o presunto que você trouxer da caça.",
     "Bienvenido al Lantern & Lark, |PLAYERNAME|. Comida y bebida, unas palabras sobre cocina ({cooking}), o pregúntame dónde cazar ({hunt}). Di {trade} para comerciar: también compro la carne y el jamón que traigas de la caza."),
    ("Cook it yourself, climber, and it'll do more for you than anything I sell. Any fire works: the Hearth, a camp fire, the oven in a house. Keep the meat, ham and fish in your backpack, use the fire and try them together. What works goes in your Cookbook, and a good meal hits harder for half an hour. Say !cooking to see yours.",
     "Cozinhe você mesmo, escalador, e vai render mais do que qualquer coisa que eu vendo. Qualquer fogo serve: o Hearth, uma fogueira, o forno de uma casa. Guarde a carne, o presunto e o peixe na mochila, use o fogo e experimente-os juntos. O que der certo vai para o seu Livro de Receitas, e uma boa refeição faz você bater mais forte por meia hora. Diga !cooking para ver o seu.",
     "Cocínalo tú mismo, escalador, y te servirá más que cualquier cosa que yo venda. Cualquier fuego sirve: el Hearth, una hoguera, el horno de una casa. Guarda la carne, el jamón y el pescado en la mochila, usa el fuego y pruébalos juntos. Lo que funcione irá a tu Recetario, y una buena comida te hace golpear más fuerte durante media hora. Di !cooking para ver el tuyo."),
    ("The trader of the hearth. Ask me for a {trade}.", "Compro saque, aqui no Hearth. Diga {trade} para negociar.", "Compro botín, aquí en el Hearth. Di {trade} para comerciar."),
    ("Back from the field, |PLAYERNAME|? I buy nearly everything monsters drop: gear, hides, gems, odds and ends. Ask for a {trade} and sell me your loot.",
     "De volta do campo, |PLAYERNAME|? Compro quase tudo o que os monstros deixam cair: equipamento, couros, gemas e quinquilharias. Diga {trade} e me venda o seu saque.",
     "¿De vuelta del campo, |PLAYERNAME|? Compro casi todo lo que sueltan los monstruos: equipo, pieles, gemas y cachivaches. Di {trade} y véndeme tu botín."),
    ("The general merchant. Ask me for a {trade}.", "Mercadorias em geral. Diga {trade} para negociar.", "Mercancías en general. Di {trade} para comerciar."),
    ("Hello, |PLAYERNAME|! Rope, shovels, food, fishing gear: ask for a {trade}. Lost? Ask me where to {hunt}.",
     "Olá, |PLAYERNAME|! Cordas, pás, comida, equipamento de pesca: diga {trade} para negociar. Perdido? Pergunte onde caçar ({hunt}).",
     "¡Hola, |PLAYERNAME|! Cuerdas, palas, comida, equipo de pesca: di {trade} para comerciar. ¿Perdido? Pregúntame dónde cazar ({hunt})."),
    ("The postmaster. Ask me for a {trade}.", "Correio. Diga {trade} para negociar.", "Correo. Di {trade} para comerciar."),
    ("Letters and parcels, |PLAYERNAME|. Write the name on a label, put it in the parcel and drop it in a mailbox. Ask for a {trade}.",
     "Cartas e encomendas, |PLAYERNAME|. Escreva o nome numa etiqueta, coloque-a na encomenda e jogue-a numa caixa de correio. Diga {trade} para negociar.",
     "Cartas y paquetes, |PLAYERNAME|. Escribe el nombre en una etiqueta, mételo en el paquete y échalo en un buzón. Di {trade} para comerciar."),
    ("The quartermaster. Ask me for a {trade}.", "Suprimentos. Diga {trade} para negociar.", "Suministros. Di {trade} para comerciar."),
    ("Supplies, |PLAYERNAME|? Potions and ammunition. Nobody conjures arrows in this tower. Ask for a {trade}.",
     "Suprimentos, |PLAYERNAME|? Poções e munição. Ninguém conjura flechas nesta torre. Diga {trade} para negociar.",
     "¿Suministros, |PLAYERNAME|? Pociones y munición. Nadie conjura flechas en esta torre. Di {trade} para comerciar."),
    ("The runewright. Ask me for a {trade}.", "Runas. Diga {trade} para negociar.", "Runas. Di {trade} para comerciar."),
    ("Blank runes for your conjuring, |PLAYERNAME|, made cheaper if you bring gems to {craft} with, wands, rods and spellbooks for those who need one, and charmed rings and amulets that wear out with use. Ask for a {trade}.",
     "Runas em branco para suas conjurações, |PLAYERNAME|, mais baratas se você trouxer gemas para fabricar ({craft}); varinhas, cajados e livros de feitiços para quem precisa; e anéis e amuletos encantados que se desgastam com o uso. Diga {trade} para negociar.",
     "Runas en blanco para tus conjuros, |PLAYERNAME|, más baratas si traes gemas para fabricar ({craft}); varitas, bastones y libros de hechizos para quien los necesite; y anillos y amuletos encantados que se gastan con el uso. Di {trade} para comerciar."),
    ("The tailor. Ask me for a {trade}.", "Roupas e bolsas. Diga {trade} para negociar.", "Ropa y bolsas. Di {trade} para comerciar."),
    ("Good cloth for the climb, |PLAYERNAME|, and strong bags to carry your loot home. Bring furs and cloth and I'll {craft} you a hunter's outfit. Ask for a {trade}.",
     "Bom tecido para a escalada, |PLAYERNAME|, e bolsas fortes para levar seu saque para casa. Traga peles e tecido e eu faço para você uma roupa de caçador ({craft}). Diga {trade} para negociar.",
     "Buena tela para la escalada, |PLAYERNAME|, y bolsas fuertes para llevar tu botín a casa. Trae pieles y tela y te hago un atuendo de cazador ({craft}). Di {trade} para comerciar."),
    ("The weaponsmith. Ask me for a {trade}.", "Armas. Diga {trade} para negociar.", "Armas. Di {trade} para comerciar."),
    ("Steel for the climb, |PLAYERNAME|. Ask for a {trade}. Bring Hearth Shards and I'll {upgrade} any weapon or armour, {reforge} it into another kind, {retune} its tiers into another of your weapons, {refine} its quality, {salvage} one for shards, or {replace} one you lost. Reavers ask me for a {dirk}.",
     "Aço para a escalada, |PLAYERNAME|. Diga {trade} para negociar. Traga Hearth Shards e eu melhoro qualquer arma ou armadura ({upgrade}), a reforjo em outro tipo ({reforge}), passo seus níveis para outra de suas armas ({retune}), aprimoro sua qualidade ({refine}), desmancho uma em fragmentos ({salvage}) ou substituo uma que você perdeu ({replace}). Reavers me pedem uma adaga ({dirk}).",
     "Acero para la escalada, |PLAYERNAME|. Di {trade} para comerciar. Trae Hearth Shards y mejoro cualquier arma o armadura ({upgrade}), la reforjo en otro tipo ({reforge}), paso sus niveles a otra de tus armas ({retune}), refino su calidad ({refine}), desguazo una por fragmentos ({salvage}) o repongo una que perdiste ({replace}). Los Reavers me piden una daga ({dirk})."),

    # ---- the bank
    ("Welcome to the bank, |PLAYERNAME|. Ask about your {balance}, or {deposit} and {withdraw} gold. Your account {vault} is shared by all your characters. Guild members can use the {guild balance} too.",
     "Bem-vindo ao banco, |PLAYERNAME|. Pergunte pelo seu saldo ({balance}), ou deposite ({deposit}) e saque ({withdraw}) ouro. O cofre da sua conta ({vault}) é compartilhado por todos os seus personagens. Membros de guilda também podem usar o saldo da guilda ({guild balance}).",
     "Bienvenido al banco, |PLAYERNAME|. Pregunta por tu saldo ({balance}), o ingresa ({deposit}) y retira ({withdraw}) oro. La cámara de tu cuenta ({vault}) la comparten todos tus personajes. Los miembros de un gremio también pueden usar el saldo del gremio ({guild balance})."),
    ("Banking, near the shops.", "O banco, perto das lojas.", "El banco, cerca de las tiendas."),
    ("The north-wall branch of the bank, |PLAYERNAME|. Your {balance}, {deposit}, {withdraw} and your account {vault}, all here too.",
     "A agência da muralha norte do banco, |PLAYERNAME|. Saldo ({balance}), depósito ({deposit}), saque ({withdraw}) e o cofre da sua conta ({vault}): tudo aqui também.",
     "La sucursal del banco junto a la muralla norte, |PLAYERNAME|. Tu saldo ({balance}), ingresos ({deposit}), retiradas ({withdraw}) y la cámara de tu cuenta ({vault}): todo aquí también."),

    # ---- the Bounty Warden
    ("No bounties right now. The tower is quiet.", "Nenhuma recompensa no momento. A torre está calma.", "Ninguna recompensa ahora mismo. La torre está tranquila."),
    ("Wanted: <1>.", "Procurados: <1>.", "Se buscan: <1>."),
    ("I only post bounties on murderers who are in the tower right now.", "Só publico recompensas por assassinos que estão na torre agora.",
     "Solo publico recompensas por asesinos que estén en la torre ahora mismo."),
    ("The smallest bounty I post is <1> gold.", "A menor recompensa que publico é de <1> de ouro.", "La recompensa más pequeña que publico es de <1> de oro."),
    ("You don't have that much in the bank.", "Você não tem tanto no banco.", "No tienes tanto en el banco."),
    ("Posted. <1>'s head is now worth <2> gold.", "Publicado. A cabeça de <1> agora vale <2> de ouro.", "Publicado. La cabeza de <1> vale ahora <2> de oro."),
    ("Looking for work, |PLAYERNAME|? See the {board}, or post one: say {bounty} <amount> <name>. Gold comes from your bank. Friends, guildmates and partners can't collect on each other.",
     "Procurando trabalho, |PLAYERNAME|? Veja o quadro ({board}) ou publique uma recompensa: diga {bounty} <valor> <nome>. O ouro sai do seu banco. Amigos, colegas de guilda e parceiros não podem cobrar uns dos outros.",
     "¿Buscas trabajo, |PLAYERNAME|? Mira el tablón ({board}) o publica una recompensa: di {bounty} <cantidad> <nombre>. El oro sale de tu banco. Amigos, compañeros de gremio y socios no pueden cobrarse entre sí."),
    ("Keep your blade clean.", "Mantenha sua lâmina limpa.", "Mantén limpia tu hoja."),

    # ---- the market broker
    ("Buy low, sell to a climber in a hurry.", "Compre barato, venda para um escalador com pressa.", "Compra barato, vende a un escalador con prisa."),
    ("The market, |PLAYERNAME|: open it from any depot locker. Post what you want to sell or buy, and other climbers will deal with you even when you're away.",
     "O mercado, |PLAYERNAME|: abra-o em qualquer armário do depósito. Anuncie o que quer vender ou comprar, e outros escaladores negociarão com você mesmo quando estiver fora.",
     "El mercado, |PLAYERNAME|: ábrelo desde cualquier taquilla del depósito. Anuncia lo que quieras vender o comprar, y otros escaladores tratarán contigo incluso cuando no estés."),

    # ---- the coachman
    ("To <1> for <2> gold? Climb in and say {yes}.", "Para <1> por <2> de ouro? Suba e diga {yes}.", "¿A <1> por <2> de oro? Sube y di {yes}."),
    ("Not with blood still on your hands. Calm down first.", "Não com sangue ainda nas mãos. Acalme-se primeiro.", "No con sangre aún en las manos. Cálmate primero."),
    ("You can't pay the fare.", "Você não pode pagar a passagem.", "No puedes pagar el pasaje."),
    ("Hold on to your hat!", "Segure o chapéu!", "¡Sujétate el sombrero!"),
    ("I drive between {Millcross} and {Hearthgate}. The fare is 20 gold.", "Levo passageiros entre {Millcross} e {Hearthgate}. A passagem custa 20 de ouro.",
     "Llevo pasajeros entre {Millcross} y {Hearthgate}. El pasaje cuesta 20 de oro."),
    ("Need a ride, |PLAYERNAME|? I drive to {Millcross} and back to {Hearthgate}.", "Precisa de uma carona, |PLAYERNAME|? Vou até {Millcross} e volto para {Hearthgate}.",
     "¿Necesitas transporte, |PLAYERNAME|? Voy a {Millcross} y vuelvo a {Hearthgate}."),

    # ---- the guild registrar
    ("Greetings, |PLAYERNAME|. I keep the guild rolls. Say {found} <name> to start a guild (level <1>, <2> gold). Leaders can offer a {war}: say war <days> <kill limit, 0 for none> <guild>. Wars only happen if both leaders agree. See who is {recruiting}, or who's {looking} for a guild. Leaders: {recruit on} / {recruit off}.",
     "Saudações, |PLAYERNAME|. Guardo os registros das guildas. Diga {found} <nome> para fundar uma guilda (nível <1>, <2> de ouro). Líderes podem propor uma guerra ({war}): diga war <dias> <limite de mortes, 0 para nenhum> <guilda>. Guerras só acontecem se os dois líderes concordarem. Veja quem está recrutando ({recruiting}) ou quem procura uma guilda ({looking}). Líderes: {recruit on} / {recruit off}.",
     "Saludos, |PLAYERNAME|. Llevo los registros de los gremios. Di {found} <nombre> para fundar un gremio (nivel <1>, <2> de oro). Los líderes pueden proponer una guerra ({war}): di war <días> <límite de muertes, 0 para ninguno> <gremio>. Las guerras solo ocurren si ambos líderes están de acuerdo. Mira quién está reclutando ({recruiting}) o quién busca gremio ({looking}). Líderes: {recruit on} / {recruit off}."),
    ("May your banner fly high.", "Que seu estandarte tremule alto.", "Que tu estandarte ondee en lo alto."),

    # ---- the priest
    ("Be whole again.", "Esteja curado.", "Queda sanado."),
    ("You are not hurt badly enough to need my help.", "Você não está ferido o bastante para precisar da minha ajuda.", "No estás tan herido como para necesitar mi ayuda."),
    ("For <1> gold I will pray all five protections over you. They soften the experience you lose when you die. Do you want them?",
     "Por <1> de ouro eu rezo as cinco proteções sobre você. Elas suavizam a experiência que você perde ao morrer. Você as quer?",
     "Por <1> de oro rezaré las cinco protecciones sobre ti. Suavizan la experiencia que pierdes al morir. ¿Las quieres?"),
    ("You already carry every prayer I know.", "Você já carrega todas as orações que conheço.", "Ya llevas todas las oraciones que conozco."),
    ("It is done. Walk carefully all the same.", "Está feito. Ande com cuidado mesmo assim.", "Hecho está. Aun así, camina con cuidado."),
    ("Peace, |PLAYERNAME|. I can {heal} you, and my prayers, the {blessings}, soften the tower's price for death.",
     "Paz, |PLAYERNAME|. Posso curar você ({heal}), e minhas orações, as bênçãos ({blessings}), suavizam o preço que a torre cobra pela morte.",
     "Paz, |PLAYERNAME|. Puedo curarte ({heal}), y mis oraciones, las bendiciones ({blessings}), suavizan el precio que la torre cobra por la muerte."),

    # ---- the promoter (vocation names stay English: they are the game's own)
    ("You have already ascended, <1>. There is no higher step.", "Você já ascendeu, <1>. Não há degrau mais alto.", "Ya has ascendido, <1>. No hay escalón más alto."),
    ("You have no path yet. Speak to Registrar Maelis first.", "Você ainda não tem um caminho. Fale primeiro com Registrar Maelis.",
     "Aún no tienes un camino. Habla primero con Registrar Maelis."),
    ("Come back at level <1>. You are level <2>.", "Volte no nível <1>. Você está no nível <2>.", "Vuelve en el nivel <1>. Estás en el nivel <2>."),
    ("For <1> gold I can promote you to a <2>. Your body and mind recover faster. Do you accept? {yes} or {no}.",
     "Por <1> de ouro posso promover você a <2>. Seu corpo e sua mente se recuperam mais rápido. Aceita? {yes} ou {no}.",
     "Por <1> de oro puedo ascenderte a <2>. Tu cuerpo y tu mente se recuperan más rápido. ¿Aceptas? {yes} o {no}."),
    ("Something has changed. Ask me again.", "Algo mudou. Pergunte de novo.", "Algo ha cambiado. Pregúntame otra vez."),
    ("You do not have enough gold with you.", "Você não tem ouro suficiente consigo.", "No llevas oro suficiente."),
    ("It is done. You are now a <1>.", "Está feito. Agora você é <1>.", "Hecho está. Ahora eres <1>."),
    ("It is done. You are now an <1>.", "Está feito. Agora você é <1>.", "Hecho está. Ahora eres <1>."),
    ("As you wish.", "Como quiser.", "Como desees."),
    ("Welcome to the Ascendancy, |PLAYERNAME|. Climbers of level <1> may be {promoted} here, for a fee.",
     "Bem-vindo à Ascendência, |PLAYERNAME|. Escaladores de nível <1> podem ser promovidos aqui ({promoted}), mediante uma taxa.",
     "Bienvenido a la Ascendencia, |PLAYERNAME|. Los escaladores de nivel <1> pueden ser ascendidos aquí ({promoted}), por un precio."),

    # ---- Vesper, who buys secrets
    ("Everything has a price. Especially what nobody else knows.", "Tudo tem um preço. Principalmente o que ninguém mais sabe.",
     "Todo tiene un precio. Sobre todo lo que nadie más sabe."),
    ("A pleasure. <1> gold, straight to your bank.", "Um prazer. <1> de ouro, direto para o seu banco.", "Un placer. <1> de oro, directo a tu banco."),
    ("I don't know a secret by that name.", "Não conheço nenhum segredo com esse nome.", "No conozco ningún secreto con ese nombre."),
    ("Keep your eyes open.", "Fique de olhos abertos.", "Mantén los ojos abiertos."),
    ("You haven't found anything yet. Go and look.", "Você ainda não encontrou nada. Vá procurar.", "Aún no has encontrado nada. Ve a buscar."),
    ("You know of: <1>. Say {sell} and the name to sell one.", "Você sabe de: <1>. Diga {sell} e o nome para vender um.", "Sabes de: <1>. Di {sell} y el nombre para vender uno."),
    ("Nobody has sold me anything yet.", "Ninguém me vendeu nada ainda.", "Nadie me ha vendido nada aún."),
]
