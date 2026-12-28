-- Journal window (roadmap 6.1). Press J. Tabs ask the server (opcode 210, {t="journal", tab=...})
-- and show the text lines it sends back. Server side: lib/spirebound/journal.lua
SpireJournalUi = {}
local win = nil
local TABS = {
  { 'tonight', 'Tonight' }, { 'upgrade', 'Upgrade' }, { 'secrets', 'Secrets' }, { 'discoveries', 'Discoveries' }, { 'bestiary', 'Bestiary' }, { 'fishing', 'Fishing' }, { 'cooking', 'Cooking' }, { 'quests', 'Quests' },
  { 'task', 'Task' }, { 'chronicle', 'Chronicle' }, { 'top', 'Top' }, { 'memorial', 'Memorial' }, { 'howto', 'How do I' }, { 'commands', 'Commands' },
}
-- Roadmap R19: every chat command a player needs, one click away (the Commands tab sends it for you)
local COMMANDS = {
  { '!upgrade', 'My next upgrade: weapon, path and style' }, { '!style', 'My style tree and my next choice' },
  { '!hunt', 'Where should I hunt for my level?' }, { '!guide', 'Read the starter letter again' },
  { '!spells', 'Every spell of my path' }, { '!bless', 'Buy every blessing I lack: a death costs me less' }, { '!rules', 'The rules' },
  { '!taskshop', 'Spend task points' }, { '!top', 'Top climbers' }, { '!memorial', 'The fallen of the Death Game' }, { '!beacon', 'Floor Beacon fires' }, { '!camp', 'The Stair Camp: the server-wide effort before the Axe-Lord' }, { '!ledger', 'What the Arbiter has recorded about me' }, { '!petition', 'Tell the Arbiter: a bug, a wish, a complaint, or breach: ...' },
  { '!path', 'Season Path goals' }, { '!chronicle', 'My Spire Chronicle (this season)' }, { '!trophies', 'My boss trophies' }, { '!openhouse', 'Open my house to visitors' }, { '!manor', 'Spire Manor: what it offers (!manor recall at a gate)' }, { '!house', 'What this house can do; my paid house' }, { '!tour', 'Tour an unsold estate or the manor (at its door)' }, { '!rent', 'Rent a manor guest house that is to let (at its door)' },
  { '!portal', 'My house portals (travel, or !portal set <n>)' }, { '!private', 'Private boss hall (party leader, top of a labyrinth)' },
  { '!pvp', 'My PvP protection (from level 10: !pvp fight or !pvp safe)' }, { '!mentor', 'Mentor mode for your party (the leader: !mentor on or !mentor off)' }, { '!company', 'The Company Board: find a group, list yourself, or hire a companion' }, { '!dismiss', 'Send your hired companions away (their hire ends)' }, { '!lfg', 'Show or hide me as looking for a guild (Guildwarden Sela)' }, { '!language', 'Change language (en, pt, es)' },
  { '!arena join', 'Join the arena event' }, { '!snowball', 'Join the Snowball Fight in a town, then throw a snowball' }, { '!siege join', 'Join the Spire Siege' },
  { '!buyhouse', 'Buy the house whose door I face' }, { '!report', 'Report a player (add: name, what happened)', true },
  { '!summon', 'Summoning Circle in my house (add: boss name)', true }, { '!dice', 'Bet in a Fortune Hall (add: amount high|low)', true },
  { '!fortune', 'Make my house a Fortune Hall (add: license)', true }, { '!mannequin', 'Show my outfit on a house mannequin' },
  { '!cooking', 'My Cooking skill and the cooking window' }, { '!pond', 'My house pond' }, { '!garden', 'My house garden' }, { '!answer', 'Answer the Tower Quiz (add: your answer)', true }, { '!warroom', 'My guild war room' }, { '!journal', 'Open this Journal' },
  { '!dusk', 'My Dusk writ and Dusk Marks (from level 30)' }, { '!bestiary', 'My Floor 1 bestiary' },
  { '!finds', 'My Floor 1 Discoveries' }, { '!finds anonymous', 'Hide or show my name in find announcements' }, { '!aura', 'My auras (add: name or off)', true }, { '!title', 'My titles: choose the one others see (add: name or off)', true },
}
-- The first page: "How do I" for a climber below level 10, "Tonight" for everyone else (first-hours playtest,
-- 2026-12-23: a new player's first Journal was a wall of tonight's events). After that, the last tab opened.
local current = nil
local function firstTab()
  local player = g_game.getLocalPlayer()
  if player and player:getLevel() < 10 then
    return 'howto'
  end
  return 'tonight'
end
local LABELS = {
  pt = { tonight = 'Esta noite', bestiary = 'Bestiário', upgrade = 'Melhoria', secrets = 'Segredos', discoveries = 'Descobertas', fishing = 'Pesca', cooking = 'Culinária', quests = 'Missões', task = 'Tarefa', chronicle = 'Crônica', top = 'Top', memorial = 'Memorial', howto = 'Como faço', commands = 'Comandos', close = 'Fechar', journal = 'Diário', loading = 'carregando...' },
  es = { tonight = 'Esta noche', bestiary = 'Bestiario', upgrade = 'Mejora', secrets = 'Secretos', discoveries = 'Descubrimientos', fishing = 'Pesca', cooking = 'Cocina', quests = 'Misiones', task = 'Tarea', chronicle = 'Crónica', top = 'Top', memorial = 'Memorial', howto = 'Cómo hago', commands = 'Comandos', close = 'Cerrar', journal = 'Diario', loading = 'cargando...' },
}
-- The Commands tab's words in the other languages (tools/i18n_windows.py checks that every command has them)
local COMMAND_TEXT = {
  pt = {
    ['!bless'] = 'Comprar as bênçãos que me faltam: morrer custa menos',
    ['!upgrade'] = 'Minha próxima melhoria: arma, caminho e estilo',
    ['!style'] = 'Minha árvore de estilo e a próxima escolha',
    ['!hunt'] = 'Onde devo caçar no meu nível?',
    ['!guide'] = 'Ler de novo a carta inicial',
    ['!spells'] = 'Todas as magias do meu caminho',
    ['!rules'] = 'As regras',
    ['!taskshop'] = 'Gastar pontos de tarefa',
    ['!top'] = 'Melhores escaladores',
    ['!memorial'] = 'Os caídos do Death Game',
    ['!beacon'] = 'Os fogos do Floor Beacon',
    ['!camp'] = 'O Stair Camp: o esforço do servidor inteiro antes do Axe-Lord',
    ['!ledger'] = 'O que o Arbiter registrou sobre mim',
    ['!petition'] = 'Falar com o Arbiter: um erro, um desejo, uma queixa, ou breach: ...',
    ['!path'] = 'Metas do Season Path',
    ['!chronicle'] = 'Minha Spire Chronicle (esta temporada)',
    ['!trophies'] = 'Meus troféus de chefes',
    ['!openhouse'] = 'Abrir minha casa a visitantes',
    ['!manor'] = 'Spire Manor: o que ela oferece (!manor recall num portão)',
    ['!house'] = 'O que esta casa pode fazer; minha casa comprada',
    ['!tour'] = 'Visitar uma propriedade à venda ou a mansão (na porta)',
    ['!rent'] = 'Alugar uma casa de hóspedes livre da mansão (na porta)',
    ['!portal'] = 'Portais da minha casa (viajar, ou !portal set <n>)',
    ['!private'] = 'Salão de chefe particular (líder do grupo, topo de um labirinto)',
    ['!pvp'] = 'Minha proteção de PvP (do nível 10: !pvp fight ou !pvp safe)',
    ['!mentor'] = 'Modo mentor do seu grupo (o líder: !mentor on ou !mentor off)',
    ['!company'] = 'O Company Board: achar um grupo, anunciar-se ou contratar um companheiro',
    ['!dismiss'] = 'Dispensar seus companheiros contratados (o contrato acaba)',
    ['!lfg'] = 'Mostrar ou esconder que procuro uma guilda (Guildwarden Sela)',
    ['!language'] = 'Mudar o idioma (en, pt, es)',
    ['!arena join'] = 'Entrar no evento da arena',
    ['!snowball'] = 'Entrar na Guerra de Bolas de Neve numa cidade, depois atirar uma bola',
    ['!siege join'] = 'Entrar no Spire Siege',
    ['!buyhouse'] = 'Comprar a casa da porta à minha frente',
    ['!report'] = 'Denunciar um jogador (escreva: nome, o que houve)',
    ['!summon'] = 'Summoning Circle na minha casa (escreva: nome do chefe)',
    ['!dice'] = 'Apostar num Fortune Hall (escreva: valor high|low)',
    ['!fortune'] = 'Fazer da minha casa um Fortune Hall (escreva: license)',
    ['!mannequin'] = 'Mostrar meu traje num manequim da casa',
    ['!cooking'] = 'Minha Culinária e a janela de cozinhar',
    ['!pond'] = 'O lago da minha casa',
    ['!garden'] = 'O jardim da minha casa',
    ['!answer'] = 'Responder ao Tower Quiz (escreva: sua resposta)',
    ['!warroom'] = 'A sala de guerra da minha guilda',
    ['!journal'] = 'Abrir este Diário',
    ['!dusk'] = 'Minha ordem do crepúsculo e minhas Marcas (do nível 30)',
    ['!bestiary'] = 'Meu bestiário do Andar 1',
    ['!finds'] = 'Minhas Descobertas do Andar 1',
    ['!finds anonymous'] = 'Esconder ou mostrar meu nome nos anúncios de achados',
    ['!aura'] = 'Minhas auras (escreva: nome ou off)',
    ['!title'] = 'Meus títulos: escolha o que os outros veem (escreva: nome ou off)',
  },
  es = {
    ['!bless'] = 'Comprar las bendiciones que me faltan: morir cuesta menos',
    ['!upgrade'] = 'Mi próxima mejora: arma, camino y estilo',
    ['!style'] = 'Mi árbol de estilo y mi próxima elección',
    ['!hunt'] = '¿Dónde debo cazar en mi nivel?',
    ['!guide'] = 'Leer otra vez la carta inicial',
    ['!spells'] = 'Todos los hechizos de mi camino',
    ['!rules'] = 'Las reglas',
    ['!taskshop'] = 'Gastar puntos de tarea',
    ['!top'] = 'Mejores escaladores',
    ['!memorial'] = 'Los caídos del Death Game',
    ['!beacon'] = 'Los fuegos del Floor Beacon',
    ['!camp'] = 'El Stair Camp: el esfuerzo de todo el servidor antes del Axe-Lord',
    ['!ledger'] = 'Lo que el Arbiter ha registrado sobre mí',
    ['!petition'] = 'Hablar con el Arbiter: un error, un deseo, una queja, o breach: ...',
    ['!path'] = 'Metas del Season Path',
    ['!chronicle'] = 'Mi Spire Chronicle (esta temporada)',
    ['!trophies'] = 'Mis trofeos de jefes',
    ['!openhouse'] = 'Abrir mi casa a visitantes',
    ['!manor'] = 'Spire Manor: lo que ofrece (!manor recall en una puerta)',
    ['!house'] = 'Lo que puede hacer esta casa; mi casa comprada',
    ['!tour'] = 'Visitar una finca en venta o la mansión (en su puerta)',
    ['!rent'] = 'Alquilar una casa de huéspedes libre de la mansión (en su puerta)',
    ['!portal'] = 'Portales de mi casa (viajar, o !portal set <n>)',
    ['!private'] = 'Sala de jefe privada (líder del grupo, cima de un laberinto)',
    ['!pvp'] = 'Mi protección de PvP (desde el nivel 10: !pvp fight o !pvp safe)',
    ['!mentor'] = 'Modo mentor de tu grupo (el líder: !mentor on o !mentor off)',
    ['!company'] = 'El Company Board: encontrar un grupo, anunciarte o contratar un compañero',
    ['!dismiss'] = 'Despedir a tus compañeros contratados (su contrato termina)',
    ['!lfg'] = 'Mostrar u ocultar que busco un gremio (Guildwarden Sela)',
    ['!language'] = 'Cambiar el idioma (en, pt, es)',
    ['!arena join'] = 'Unirse al evento de la arena',
    ['!snowball'] = 'Unirse a la Guerra de Bolas de Nieve en una ciudad, luego lanzar una bola',
    ['!siege join'] = 'Unirse al Spire Siege',
    ['!buyhouse'] = 'Comprar la casa de la puerta que tengo delante',
    ['!report'] = 'Denunciar a un jugador (añade: nombre, qué pasó)',
    ['!summon'] = 'Summoning Circle en mi casa (añade: nombre del jefe)',
    ['!dice'] = 'Apostar en un Fortune Hall (añade: cantidad high|low)',
    ['!fortune'] = 'Hacer de mi casa un Fortune Hall (añade: license)',
    ['!mannequin'] = 'Mostrar mi atuendo en un maniquí de la casa',
    ['!cooking'] = 'Mi Cocina y la ventana de cocinar',
    ['!pond'] = 'El estanque de mi casa',
    ['!garden'] = 'El jardín de mi casa',
    ['!answer'] = 'Responder al Tower Quiz (añade: tu respuesta)',
    ['!warroom'] = 'La sala de guerra de mi gremio',
    ['!journal'] = 'Abrir este Diario',
    ['!dusk'] = 'Mi orden del crepúsculo y mis Marcas (desde el nivel 30)',
    ['!bestiary'] = 'Mi bestiario del Piso 1',
    ['!finds'] = 'Mis Descubrimientos del Piso 1',
    ['!finds anonymous'] = 'Ocultar o mostrar mi nombre en los anuncios de hallazgos',
    ['!aura'] = 'Mis auras (añade: nombre u off)',
    ['!title'] = 'Mis títulos: elige el que ven los demás (añade: nombre u off)',
  },
}
SpireJournalUi.lang = 'en'
local function label(key, english)
  local l = LABELS[SpireJournalUi.lang]
  return (l and l[key]) or english
end

-- Commands the server says are switched off (the Fortune Hall in Season 1, FB7): every Journal page carries the
-- list, and the Commands tab leaves them out.
local closedCommands = {}

local function showCommands()
  if not win then
    return
  end
  win:setText(label('journal', 'Journal') .. ' - ' .. label('commands', 'Commands'))
  local body = win:getChildById('body')
  body:destroyChildren()
  for _, c in ipairs(COMMANDS) do
   if not closedCommands[c[1]] then -- (a command the server has switched off this season is not offered)
    local b = g_ui.createWidget('Button', body)
    local said = COMMAND_TEXT[SpireJournalUi.lang]
    b:setText(c[1] .. '   ' .. (said and said[c[1]] or c[2]))
    b:setHeight(20)
    b.onClick = function()
      if c[3] then -- the command needs more words: put it in the chat line to finish
        modules.game_console.setTextEditText(c[1] .. ' ')
      else
        g_game.talk(c[1])
      end
    end
   end
  end
end

local function request(tab)
  current = tab
  if tab == 'commands' then
    showCommands()
    return
  end
  local protocol = g_game.getProtocolGame()
  if protocol then
    protocol:sendExtendedJSONOpcode(210, { t = 'journal', tab = tab })
  end
  if win then
    win:setText(label('journal', 'Journal') .. ' - ' .. label('loading', 'loading...'))
  end
end

function SpireJournalUi.show(data)
  if type(data.off) == 'table' then
    closedCommands = {}
    for _, c in ipairs(data.off) do
      closedCommands[c] = true
    end
    if win and current == 'commands' and data.tab ~= 'commands' then
      showCommands()
    end
  end
  if data.open and data.tab then -- the server asked to open the window on this tab (!upgrade)
    current = data.tab
    if not win then
      SpireJournalUi.toggle()
      return
    end
  end
  if not win or data.tab ~= current then
    return
  end
  win:setText(label('journal', 'Journal') .. ' - ' .. (data.title or ''))
  local body = win:getChildById('body')
  body:destroyChildren()
  for _, line in ipairs(data.lines or {}) do
    local l = g_ui.createWidget('Label', body)
    l:setTextWrap(true)
    l:setTextAutoResize(true)
    l:setFont('verdana-11px-rounded')
    l:setText(line)
    if line:sub(1, 3) == '[x]' then
      l:setColor('#9fe0a0')
    elseif line:sub(1, 3) ~= '[ ]' and not line:find('^%s') and #(data.lines) > 1 then
      l:setColor('#ffd27f')
    end
  end
end

function SpireJournalUi.hide()
  if win then
    win:destroy()
    win = nil
  end
end

function SpireJournalUi.toggle()
  if win then
    SpireJournalUi.hide()
    return
  end
  if not g_game.isOnline() then
    return
  end
  win = g_ui.loadUI('/modules/game_spirebound/journal', g_ui.getRootWidget())
  local tabs = win:getChildById('tabs')
  for _, t in ipairs(TABS) do
    local b = g_ui.createWidget('SpireTabButton', tabs)
    b:setText(label(t[1], t[2]))
    b.onClick = function() request(t[1]) end
  end
  win:getChildById('closeButton'):setText(label('close', 'Close'))
  win:show()
  win:raise()
  win:focus()
  request(current or firstTab())
end
