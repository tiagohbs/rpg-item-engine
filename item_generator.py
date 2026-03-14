from google import genai
from google.genai import types
import json
from config import GEMINI_API_KEY, TEMPERATURE
from prompts.item_prompts import get_item_generation_prompt, get_resonance_prompt
from models.item import Item, Provenance, CombatMemory

client = genai.Client(api_key=GEMINI_API_KEY)
GEMINI_MODEL = "gemini-2.5-flash"

def _call_gemini(prompt: str) -> str:
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=TEMPERATURE)
    )
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return raw.strip()

def generate_item(item_type: str, rarity: str, source: str,
                  materials: list = None, source_creature: str = None,
                  event_name: str = None, smith_name: str = None,
                  smith_id: str = None, smith_class: str = None,
                  smith_reputation: int = None, location: str = None,
                  world_date: str = None) -> tuple:

    print(f"\n⚔️  Gerando item: {item_type} | {rarity} | {source}...")

    prompt = get_item_generation_prompt(
        item_type=item_type, rarity=rarity, source=source,
        materials=materials, source_creature=source_creature,
        event_name=event_name, smith_name=smith_name,
        smith_reputation=smith_reputation
    )

    data = json.loads(_call_gemini(prompt))

    provenance = Provenance(
        source=source,
        creator_name=smith_name or source_creature,
        creator_id=smith_id,
        creator_class=smith_class,
        creator_reputation=smith_reputation,
        location=location,
        world_date=world_date,
        materials=materials or [],
        essences=data.get("attribute_tags", [])
    )

    combat_memory = CombatMemory(
        target=data.get("combat_memory_target", "Inimigos Desconhecidos"),
        stage="Latente", kill_count=0, bonus_percent=0
    )

    attributes = data.get("attributes", {})
    for i, attr in enumerate(data.get("special_attributes", [])):
        attributes[f"especial_{i+1}"] = attr

    item = Item(
        name=data.get("name", "Item Desconhecido"),
        item_type=data.get("item_type", item_type),
        rarity=data.get("rarity", rarity),
        description=data.get("description", ""),
        attributes=attributes,
        attribute_tags=data.get("attribute_tags", []),
        provenance=provenance,
        combat_memory=combat_memory
    )

    print(f"✅  Item gerado: {item.name}")
    return item, data.get("image_prompt", "")


def calculate_resonance(item: Item, bearer_class: str) -> dict:
    print(f"\n🔮 Calculando ressonância: {item.name} + {bearer_class}...")

    prompt = get_resonance_prompt(
        item_name=item.name,
        attribute_tags=item.attribute_tags,
        bearer_class=bearer_class,
        rarity=item.rarity
    )

    resonance = json.loads(_call_gemini(prompt))
    coef = resonance.get("resonance_coefficient", 1.0)

    modified_attributes = {}
    for key, value in item.attributes.items():
        if isinstance(value, (int, float)):
            modified_value = round(value * coef, 1)
            if item.rarity in ["Comum", "Incomum", "Raro"]:
                modified_value = max(0, modified_value)
            modified_attributes[key] = modified_value
        else:
            if coef < 0:
                modified_attributes[key] = "[BLOQUEADO — ressonância negativa]"
            elif coef < 0.3:
                modified_attributes[key] = "[INATIVO — ressonância insuficiente]"
            else:
                modified_attributes[key] = value

    resonance["modified_attributes"] = modified_attributes

    if item.combat_memory and item.combat_memory.bonus_percent > 0:
        raw_bonus = item.combat_memory.bonus_percent
        resonance["combat_memory_bonus"] = {
            "target": item.combat_memory.target,
            "stage": item.combat_memory.stage,
            "raw_bonus": raw_bonus,
            "resonance_coefficient": coef,
            "real_bonus": round(raw_bonus * max(coef, 0), 1)
        }

    print(f"✅  Ressonância calculada: coeficiente {coef}")
    return resonance