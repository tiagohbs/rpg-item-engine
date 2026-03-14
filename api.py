from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from item_generator import generate_item, calculate_resonance
from database import save_item, load_item, save_bearer, update_combat_memory, list_items
from image_generator import generate_item_image, update_item_image
from fastapi.middleware.cors import CORSMiddleware
from player_engine import (create_player, get_player, add_experience,
                            register_kill, create_item_job, get_item_job)


app = FastAPI(
    title="RPG Item Engine API",
    description="Engine de geração de itens para RPG Fantasy",
    version="0.2.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Schemas de entrada ──────────────────────────────────────

class GenerateItemRequest(BaseModel):
    item_type: str
    rarity: str
    source: str
    materials: Optional[list] = None
    source_creature: Optional[str] = None
    event_name: Optional[str] = None
    smith_name: Optional[str] = None
    smith_id: Optional[str] = None
    smith_class: Optional[str] = None
    smith_reputation: Optional[int] = None
    location: Optional[str] = None
    world_date: Optional[str] = None

class EquipRequest(BaseModel):
    bearer_id: str
    bearer_name: str
    bearer_class: str

class CombatUpdateRequest(BaseModel):
    kill_count: int

# ── Endpoints ───────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "online", "engine": "RPG Item Engine", "version": "0.2.0"}


@app.post("/items/generate")
def api_generate_item(req: GenerateItemRequest):
    try:
        item, image_prompt = generate_item(
            item_type=req.item_type,
            rarity=req.rarity,
            source=req.source,
            materials=req.materials,
            source_creature=req.source_creature,
            event_name=req.event_name,
            smith_name=req.smith_name,
            smith_id=req.smith_id,
            smith_class=req.smith_class,
            smith_reputation=req.smith_reputation,
            location=req.location,
            world_date=req.world_date
        )
        save_item(item)

        # Gerar imagem e atualizar banco
        if image_prompt:
            image_url = generate_item_image(image_prompt, item.id, item.name)
            if image_url:
                update_item_image(item.id, image_url)
                item.image_url = image_url
        return {
            "id": item.id,
            "name": item.name,
            "item_type": item.item_type,
            "rarity": item.rarity,
            "description": item.description,
            "attributes": item.attributes,
            "attribute_tags": item.attribute_tags,
            "image_url": item.image_url,
            "combat_memory": {
                "target": item.combat_memory.target,
                "stage": item.combat_memory.stage,
                "kill_count": item.combat_memory.kill_count,
                "bonus_percent": item.combat_memory.bonus_percent
            },
            "provenance": {
                "source": item.provenance.source,
                "creator_name": item.provenance.creator_name,
                "creator_id": item.provenance.creator_id,
                "creator_class": item.provenance.creator_class,
                "creator_reputation": item.provenance.creator_reputation,
                "location": item.provenance.location,
                "world_date": item.provenance.world_date,
                "materials": item.provenance.materials,
                "essences": item.provenance.essences
            },
            "image_prompt": image_prompt
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/items")
def api_list_items(rarity: Optional[str] = None, item_type: Optional[str] = None):
    items = list_items(rarity=rarity, item_type=item_type)
    return {"total": len(items), "items": items}


@app.get("/items/{item_id}")
def api_get_item(item_id: str):
    data = load_item(item_id)
    if not data:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return data


@app.post("/items/{item_id}/equip")
def api_equip_item(item_id: str, req: EquipRequest):
    data = load_item(item_id)
    if not data:
        raise HTTPException(status_code=404, detail="Item não encontrado")

    # Reconstruir objeto mínimo para calcular ressonância
    from models.item import Item, Provenance, CombatMemory
    item_data = data["item"]
    item = Item(
        id=item_data["id"],
        name=item_data["name"],
        item_type=item_data["item_type"],
        rarity=item_data["rarity"],
        attributes=item_data["attributes"],
        attribute_tags=item_data["attribute_tags"]
    )

    resonance = calculate_resonance(item, req.bearer_class)
    save_bearer(
        item_id=item_id,
        bearer_id=req.bearer_id,
        bearer_name=req.bearer_name,
        bearer_class=req.bearer_class,
        resonance_coefficient=resonance["resonance_coefficient"]
    )
    return {
        "item_id": item_id,
        "bearer": req.bearer_name,
        "bearer_class": req.bearer_class,
        "resonance": resonance
    }


@app.patch("/items/{item_id}/combat")
def api_update_combat(item_id: str, req: CombatUpdateRequest):
    data = load_item(item_id)
    if not data:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    success = update_combat_memory(item_id, req.kill_count)
    if not success:
        raise HTTPException(status_code=500, detail="Erro ao atualizar memória de combate")
    return {
        "item_id": item_id,
        "kill_count": req.kill_count,
        "updated": True
    }

# ── Schemas de Personagem ───────────────────────────────────

class CreatePlayerRequest(BaseModel):
    player_id: str
    name: str
    player_class: str
    subclass: Optional[str] = None
    alignment: Optional[str] = "neutro"

class AddXPRequest(BaseModel):
    xp_amount: int
    source: Optional[str] = "combat"

class RegisterKillRequest(BaseModel):
    enemy_type: str
    xp_reward: int

class ItemJobRequest(BaseModel):
    trigger_event: str
    item_type: str
    rarity: str
    source: str
    source_creature: Optional[str] = None
    event_name: Optional[str] = None
    smith_name: Optional[str] = None
    materials: Optional[list] = None
    location: Optional[str] = None
    world_date: Optional[str] = None
    player_context: Optional[dict] = None

# ── Endpoints de Personagem ─────────────────────────────────

@app.post("/players")
def api_create_player(req: CreatePlayerRequest):
    player = create_player(
        player_id=req.player_id,
        name=req.name,
        player_class=req.player_class,
        subclass=req.subclass,
        alignment=req.alignment
    )
    if not player:
        raise HTTPException(status_code=500, detail="Erro ao criar personagem")
    return player


@app.get("/players/{player_id}")
def api_get_player(player_id: str):
    player = get_player(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return player


@app.post("/players/{player_id}/xp")
def api_add_xp(player_id: str, req: AddXPRequest):
    if req.xp_amount <= 0 or req.xp_amount > 10000:
        raise HTTPException(status_code=400, detail="XP inválido")
    result = add_experience(player_id, req.xp_amount, req.source)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@app.post("/players/{player_id}/kill")
def api_register_kill(player_id: str, req: RegisterKillRequest):
    if req.xp_reward <= 0 or req.xp_reward > 10000:
        raise HTTPException(status_code=400, detail="XP reward inválido")
    result = register_kill(player_id, req.enemy_type, req.xp_reward)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


# ── Endpoints de Fila Assíncrona ────────────────────────────

@app.post("/jobs/item")
async def api_create_item_job(req: ItemJobRequest):
    import asyncio
    from item_generator import generate_item, calculate_resonance
    from database import save_item
    from image_generator import generate_item_image, update_item_image

    # Criar job imediatamente — retorna job_id para o Godot
    payload = req.dict()
    job_id = create_item_job(req.trigger_event, payload)
    if not job_id:
        raise HTTPException(status_code=500, detail="Erro ao criar job")

    # Gerar item em background
    async def process_job():
        try:
            from supabase import create_client
            import os
            sb = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

            item, image_prompt = generate_item(
                item_type=req.item_type,
                rarity=req.rarity,
                source=req.source,
                source_creature=req.source_creature,
                event_name=req.event_name,
                smith_name=req.smith_name,
                materials=req.materials,
                location=req.location,
                world_date=req.world_date
            )
            save_item(item)

            if image_prompt:
                image_url = generate_item_image(image_prompt, item.id, item.name)
                if image_url:
                    update_item_image(item.id, image_url)
                    item.image_url = image_url

            # Atualizar job como completo
            sb.table("item_jobs").update({
                "status": "completed",
                "result_item_id": item.id,
                "completed_at": __import__("datetime").datetime.now().isoformat()
            }).eq("id", job_id).execute()

            print(f"✅ Job {job_id} completo — {item.name}")

        except Exception as e:
            from supabase import create_client
            import os
            sb = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
            sb.table("item_jobs").update({
                "status": "failed",
                "error_message": str(e)
            }).eq("id", job_id).execute()
            print(f"❌ Job {job_id} falhou: {e}")

    asyncio.create_task(process_job())

    return {"job_id": job_id, "status": "pending"}


@app.get("/jobs/item/{job_id}")
def api_get_item_job(job_id: str):
    job = get_item_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    return job

