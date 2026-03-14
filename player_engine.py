import os
from supabase import create_client
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# ── Tabela de XP por nível ──────────────────────────────────
def xp_for_level(level: int) -> int:
    return int(100 * (level ** 1.5))

# ── Atributos ganhos por nível e classe ────────────────────
LEVEL_UP_ATTRIBUTES = {
    "Guerreiro":   {"strength": 3, "dexterity": 1, "vitality": 2, "intelligence": 0, "luck": 1},
    "Bárbaro":     {"strength": 4, "dexterity": 1, "vitality": 3, "intelligence": 0, "luck": 0},
    "Paladino":    {"strength": 2, "dexterity": 1, "vitality": 2, "intelligence": 1, "luck": 1},
    "Mago":        {"strength": 0, "dexterity": 1, "vitality": 1, "intelligence": 4, "luck": 1},
    "Feiticeiro":  {"strength": 0, "dexterity": 2, "vitality": 1, "intelligence": 3, "luck": 1},
    "Bruxo":       {"strength": 0, "dexterity": 2, "vitality": 1, "intelligence": 3, "luck": 2},
    "Necromante":  {"strength": 0, "dexterity": 1, "vitality": 1, "intelligence": 4, "luck": 2},
    "Druida":      {"strength": 1, "dexterity": 2, "vitality": 2, "intelligence": 2, "luck": 1},
    "Ranger":      {"strength": 1, "dexterity": 3, "vitality": 2, "intelligence": 1, "luck": 1},
    "Ladino":      {"strength": 1, "dexterity": 4, "vitality": 1, "intelligence": 1, "luck": 2},
    "Clérigo":     {"strength": 1, "dexterity": 1, "vitality": 2, "intelligence": 3, "luck": 1},
    "Monge":       {"strength": 2, "dexterity": 3, "vitality": 2, "intelligence": 0, "luck": 1},
    "Ferreiro":    {"strength": 2, "dexterity": 2, "vitality": 2, "intelligence": 2, "luck": 0},
}

DEFAULT_ATTRIBUTES = {"strength": 1, "dexterity": 1, "vitality": 1, "intelligence": 1, "luck": 1}


def create_player(player_id: str, name: str, player_class: str,
                  subclass: str = None, alignment: str = "neutro") -> dict:
    try:
        player = {
            "id": player_id,
            "name": name,
            "class": player_class,
            "subclass": subclass,
            "level": 1,
            "experience": 0,
            "experience_next_level": xp_for_level(2),
            "attribute_strength": 10,
            "attribute_dexterity": 10,
            "attribute_intelligence": 10,
            "attribute_vitality": 10,
            "attribute_luck": 10,
            "kills_by_type": {},
            "dominant_tag": "Físico",
            "alignment": alignment,
            "world_date": "Era das Cinzas, Dia 1"
        }
        supabase.table("players").insert(player).execute()
        print(f"✅ Personagem criado: {name} ({player_class})")
        return player
    except Exception as e:
        print(f"❌ Erro ao criar personagem: {e}")
        return None


def get_player(player_id: str) -> dict:
    try:
        res = supabase.table("players").select("*").eq("id", player_id).single().execute()
        return res.data
    except Exception as e:
        print(f"❌ Erro ao buscar personagem: {e}")
        return None


def add_experience(player_id: str, xp_amount: int,
                   source: str = "combat") -> dict:
    player = get_player(player_id)
    if not player:
        return {"error": "Personagem não encontrado"}

    level_before = player["level"]
    xp_before = player["experience"]
    xp_after = xp_before + xp_amount

    updates = {
        "experience": xp_after,
        "updated_at": datetime.now().isoformat()
    }

    leveled_up = False
    levels_gained = 0
    attributes_gained = {}

    # Verificar subidas de nível
    current_level = level_before
    while xp_after >= xp_for_level(current_level + 1):
        current_level += 1
        leveled_up = True
        levels_gained += 1

        # Calcular atributos ganhos
        gains = LEVEL_UP_ATTRIBUTES.get(player["class"], DEFAULT_ATTRIBUTES)
        for attr, val in gains.items():
            attributes_gained[attr] = attributes_gained.get(attr, 0) + val

    if leveled_up:
        updates["level"] = current_level
        updates["experience_next_level"] = xp_for_level(current_level + 1)
        updates["attribute_strength"] = player["attribute_strength"] + attributes_gained.get("strength", 0)
        updates["attribute_dexterity"] = player["attribute_dexterity"] + attributes_gained.get("dexterity", 0)
        updates["attribute_intelligence"] = player["attribute_intelligence"] + attributes_gained.get("intelligence", 0)
        updates["attribute_vitality"] = player["attribute_vitality"] + attributes_gained.get("vitality", 0)
        updates["attribute_luck"] = player["attribute_luck"] + attributes_gained.get("luck", 0)

    # Aplicar atualizações
    supabase.table("players").update(updates).eq("id", player_id).execute()

    # Registrar evento no log
    supabase.table("player_events").insert({
        "player_id": player_id,
        "event_type": "xp_gain",
        "payload": {"xp_gained": xp_amount, "source": source},
        "xp_before": xp_before,
        "xp_after": xp_after,
        "level_before": level_before,
        "level_after": current_level
    }).execute()

    result = {
        "player_id": player_id,
        "xp_gained": xp_amount,
        "xp_before": xp_before,
        "xp_after": xp_after,
        "level_before": level_before,
        "level_after": current_level,
        "leveled_up": leveled_up,
        "levels_gained": levels_gained,
        "attributes_gained": attributes_gained if leveled_up else {}
    }

    if leveled_up:
        print(f"🎉 {player['name']} subiu para nível {current_level}! Atributos: {attributes_gained}")
    else:
        print(f"⚡ {player['name']} ganhou {xp_amount} XP ({xp_after}/{xp_for_level(current_level + 1)})")

    return result


def register_kill(player_id: str, enemy_type: str, xp_reward: int) -> dict:
    player = get_player(player_id)
    if not player:
        return {"error": "Personagem não encontrado"}

    # Atualizar kills por tipo
    kills = player.get("kills_by_type", {})
    kills[enemy_type] = kills.get(enemy_type, 0) + 1

    supabase.table("players").update({
        "kills_by_type": kills,
        "updated_at": datetime.now().isoformat()
    }).eq("id", player_id).execute()

    # Registrar evento
    supabase.table("player_events").insert({
        "player_id": player_id,
        "event_type": "kill",
        "payload": {"enemy_type": enemy_type, "xp_reward": xp_reward},
        "xp_before": player["experience"],
        "xp_after": player["experience"],
        "level_before": player["level"],
        "level_after": player["level"]
    }).execute()

    # Adicionar XP
    xp_result = add_experience(player_id, xp_reward, source=f"kill:{enemy_type}")
    xp_result["kill_registered"] = enemy_type
    xp_result["total_kills_of_type"] = kills[enemy_type]
    return xp_result


def create_item_job(trigger_event: str, request_payload: dict) -> str:
    try:
        res = supabase.table("item_jobs").insert({
            "trigger_event": trigger_event,
            "request_payload": request_payload,
            "status": "pending"
        }).execute()
        job_id = res.data[0]["id"]
        print(f"📋 Job criado: {job_id} ({trigger_event})")
        return job_id
    except Exception as e:
        print(f"❌ Erro ao criar job: {e}")
        return None


def get_item_job(job_id: str) -> dict:
    try:
        res = supabase.table("item_jobs").select("*").eq("id", job_id).single().execute()
        return res.data
    except Exception as e:
        print(f"❌ Erro ao buscar job: {e}")
        return None