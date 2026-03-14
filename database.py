import os
from supabase import create_client, Client
from dotenv import load_dotenv
from models.item import Item

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def save_item(item: Item) -> bool:
    try:
        # Salvar item principal
        supabase.table("items").insert({
            "id": item.id,
            "name": item.name,
            "item_type": item.item_type,
            "rarity": item.rarity,
            "description": item.description,
            "image_url": item.image_url,
            "attributes": item.attributes,
            "attribute_tags": item.attribute_tags,
            "created_at": item.created_at
        }).execute()

        # Salvar proveniência
        if item.provenance:
            p = item.provenance
            supabase.table("provenance").insert({
                "item_id": item.id,
                "source": p.source,
                "creator_name": p.creator_name,
                "creator_id": p.creator_id,
                "creator_class": p.creator_class,
                "creator_reputation": p.creator_reputation,
                "location": p.location,
                "world_date": p.world_date,
                "materials": p.materials,
                "essences": p.essences
            }).execute()

        # Salvar memória de combate
        if item.combat_memory:
            cm = item.combat_memory
            supabase.table("combat_memory").insert({
                "item_id": item.id,
                "target": cm.target,
                "stage": cm.stage,
                "kill_count": cm.kill_count,
                "bonus_percent": cm.bonus_percent,
                "secondary_effect": cm.secondary_effect,
                "unique_effect": cm.unique_effect,
                "narrative_attribute": cm.narrative_attribute
            }).execute()

        print(f"💾 Item salvo: {item.name} ({item.id})")
        return True

    except Exception as e:
        print(f"❌ Erro ao salvar item: {e}")
        return False


def load_item(item_id: str) -> dict:
    try:
        item = supabase.table("items").select("*").eq("id", item_id).single().execute()
        prov = supabase.table("provenance").select("*").eq("item_id", item_id).single().execute()
        mem = supabase.table("combat_memory").select("*").eq("item_id", item_id).single().execute()
        history = supabase.table("bearer_history").select("*").eq("item_id", item_id).execute()

        return {
            "item": item.data,
            "provenance": prov.data,
            "combat_memory": mem.data,
            "bearer_history": history.data
        }
    except Exception as e:
        print(f"❌ Erro ao carregar item: {e}")
        return None


def save_bearer(item_id: str, bearer_id: str, bearer_name: str,
                bearer_class: str, resonance_coefficient: float) -> bool:
    try:
        supabase.table("bearer_history").insert({
            "item_id": item_id,
            "bearer_id": bearer_id,
            "bearer_name": bearer_name,
            "bearer_class": bearer_class,
            "resonance_coefficient": resonance_coefficient
        }).execute()
        print(f"💾 Portador registrado: {bearer_name} → {item_id}")
        return True
    except Exception as e:
        print(f"❌ Erro ao salvar portador: {e}")
        return False


def update_combat_memory(item_id: str, kill_count: int) -> bool:
    try:
        # Determinar estágio e bônus
        if kill_count >= 100:
            stage, bonus = "Transcendente", 70
        elif kill_count >= 50:
            stage, bonus = "Devotado", 45
        elif kill_count >= 20:
            stage, bonus = "Faminto", 25
        elif kill_count >= 5:
            stage, bonus = "Desperto", 10
        else:
            stage, bonus = "Latente", 0

        supabase.table("combat_memory").update({
            "kill_count": kill_count,
            "stage": stage,
            "bonus_percent": bonus
        }).eq("item_id", item_id).execute()

        print(f"🩸 Memória atualizada: {kill_count} abates → {stage} (+{bonus}%)")
        return True
    except Exception as e:
        print(f"❌ Erro ao atualizar memória: {e}")
        return False


def list_items(rarity: str = None, item_type: str = None) -> list:
    try:
        query = supabase.table("items").select(
            "id, name, item_type, rarity, attribute_tags, image_url"
        )
        if rarity:
            query = query.eq("rarity", rarity)
        if item_type:
            query = query.eq("item_type", item_type)
        result = query.execute()
        return result.data
    except Exception as e:
        print(f"❌ Erro ao listar itens: {e}")
        return []

        