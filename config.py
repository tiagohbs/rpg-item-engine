import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configurações do modelo
MAX_TOKENS = 2048
TEMPERATURE = 0.9  # Alta para garantir variedade nos itens gerados

# Raridades disponíveis
RARITIES = ["Comum", "Incomum", "Raro", "Épico", "Lendário"]

# Fontes de item disponíveis
ITEM_SOURCES = ["drop", "bau", "evento", "ferreiro_jogador", "ferreiro_npc"]

# Tags de atributo disponíveis
ATTRIBUTE_TAGS = ["Físico", "Arcano", "Divino", "Sombrio", "Natural"]

# Classes disponíveis
CLASSES = [
    "Guerreiro", "Paladino", "Bárbaro", "Mago", "Feiticeiro",
    "Bruxo", "Necromante", "Druida", "Ranger", "Ladino",
    "Clérigo", "Monge", "Ferreiro"
]