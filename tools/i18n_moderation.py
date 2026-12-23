# Portuguese and Spanish for PL14's lines (moderation for strangers, 2026-12-22): a report's number, a gamemaster's
# answer, and the ban a player reads. Merged into tools/gen_i18n.py's tables like tools/i18n_recent.py's rows, with the
# same marks (<1>, <2>... a part the script adds; {braces} stay English; names stay English, Q159). The date in a ban
# ("23 Dec 2026 18:00") is the server's and stays as it is.

ROWS = [
    ("Your report is number <1>. A gamemaster's answer reaches you here, also if you are offline when it is written.",
     "Sua denúncia é a número <1>. A resposta de um gamemaster chega aqui, mesmo se você estiver offline quando ela for escrita.",
     "Tu denuncia es la número <1>. La respuesta de un gamemaster te llega aquí, aunque estés desconectado cuando se escriba."),
    ("A gamemaster (<1>) answered your report #<2>: <3>",
     "Um gamemaster (<1>) respondeu à sua denúncia nº <2>: <3>",
     "Un gamemaster (<1>) respondió a tu denuncia n.º <2>: <3>"),
    ("This character is banned until <1>. Reason: <2>. The rules are on the website and in !rules.",
     "Este personagem está banido até <1>. Motivo: <2>. As regras estão no site e em !rules.",
     "Este personaje está baneado hasta <1>. Motivo: <2>. Las reglas están en la web y en !rules."),
    ("This character is banned for good. Reason: <1>. The rules are on the website and in !rules.",
     "Este personagem está banido para sempre. Motivo: <1>. As regras estão no site e em !rules.",
     "Este personaje está baneado para siempre. Motivo: <1>. Las reglas están en la web y en !rules."),
    ("Your account is banned until <1>. Reason: <2>. The rules are on the website and in !rules.",
     "Sua conta está banida até <1>. Motivo: <2>. As regras estão no site e em !rules.",
     "Tu cuenta está baneada hasta <1>. Motivo: <2>. Las reglas están en la web y en !rules."),
    ("Your account is banned for good. Reason: <1>. The rules are on the website and in !rules.",
     "Sua conta está banida para sempre. Motivo: <1>. As regras estão no site e em !rules.",
     "Tu cuenta está baneada para siempre. Motivo: <1>. Las reglas están en la web y en !rules."),
]
ITEMS = []
