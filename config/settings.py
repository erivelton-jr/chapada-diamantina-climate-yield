import os.path

#baixar dados climaticos
DADOS_CLIMATICOS_URL = {}
for ano in range(2015, 2025 + 1):
    DADOS_CLIMATICOS_URL[ano] = f'https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip'

#definir cidades da chapada diamantina
chapada_cities = {
    "ABAIRA": 2900108,
    "ANDARAI": 2901304,
    "BARRA DA ESTIVA": 2902807,
    "BARRA DO MENDES": 2903003,
    "BONINAL": 2904001,
    "BONITO": 2904050,
    "BROTAS DE MACAUBAS": 2904506,
    "ERICO CARDOSO": 2900504,
    "IBICOARA": 2912202,
    "IBITIARA": 2913002,
    "IRAMAIA": 2914307,
    "IRAQUARA": 2914406,
    "ITAETE": 2915007,
    "ITUACU": 2917201,
    "JACOBINA": 2917508,
    "JUSSIAPE": 2918605,
    "LENCOIS": 2919306,
    "MARCIONILIO SOUZA": 2920809,
    "MORRO DO CHAPEU": 2921708,
    "MUCUGE": 2921906,
    "NOVA REDENCAO": 2922854,
    "NOVO HORIZONTE": 2923035,
    "PALMEIRAS": 2923506,
    "PARAMIRIM": 2923605,
    "PIATA": 2924306,
    "RIO DE CONTAS": 2926707,
    "RIO DO PIRES": 2926905,
    "RUY BARBOSA": 2927200,
    "SEABRA": 2929909,
    "SOUTO SOARES": 2930808,
    "TAPIRAMUTA": 2931301,
    "UTINGA": 2932804,
    "WAGNER": 2933406
}

print(chapada_cities.values())