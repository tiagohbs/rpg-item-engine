from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import uuid

@dataclass
class Provenance:
    source: str                          # drop, bau, evento, ferreiro_jogador, ferreiro_npc
    creator_name: Optional[str] = None   # nome do ferreiro ou criatura
    creator_id: Optional[str] = None     # ID do jogador se for ferreiro jogador
    creator_class: Optional[str] = None  # classe do ferreiro
    creator_reputation: Optional[int] = None
    location: Optional[str] = None       # local no mundo
    world_date: Optional[str] = None     # data no mundo do jogo
    materials: list = field(default_factory=list)  # materiais usados na forja
    essences: list = field(default_factory=list)   # essências herdadas

@dataclass
class CombatMemory:
    target: str                          # alvo do bônus (ex: "Mortos-Vivos")
    stage: str = "Latente"               # Latente, Desperto, Faminto, Devotado, Transcendente
    kill_count: int = 0                  # contador de abates
    bonus_percent: int = 0               # bônus atual contra o alvo
    secondary_effect: Optional[str] = None  # efeito secundário desbloqueado
    unique_effect: Optional[str] = None     # efeito único (Devotado+)
    narrative_attribute: Optional[str] = None  # atributo narrativo (Transcendente)

@dataclass
class Item:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    item_type: str = ""                  # arma, armadura, relíquia, poção, etc
    rarity: str = ""
    description: str = ""
    image_url: Optional[str] = None

    # Atributos base
    attributes: dict = field(default_factory=dict)
    attribute_tags: list = field(default_factory=list)

    # As três camadas
    provenance: Optional[Provenance] = None
    combat_memory: Optional[CombatMemory] = None

    # Ressonância — calculada dinamicamente, não armazenada no item
    # mas registrada por portador no banco de dados

    # Histórico de portadores
    bearer_history: list = field(default_factory=list)

    created_at: str = field(default_factory=lambda: datetime.now().isoformat())