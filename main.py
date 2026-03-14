from item_generator import generate_item, calculate_resonance
from database import save_item, load_item, save_bearer, update_combat_memory, list_items


def print_item(item, resonance=None):
    print("\n" + "="*60)
    print(f"  {item.rarity.upper()} — {item.name}")
    print("="*60)
    print(f"\n📖 {item.description}\n")

    print("📦 PROVENIÊNCIA")
    p = item.provenance
    print(f"  Fonte      : {p.source}")
    if p.creator_name:
        print(f"  Criador    : {p.creator_name}")
    if p.creator_class:
        print(f"  Classe     : {p.creator_class}")
    if p.creator_reputation:
        print(f"  Reputação  : {p.creator_reputation} itens forjados")
    if p.location:
        print(f"  Local      : {p.location}")
    if p.materials:
        print(f"  Materiais  : {', '.join(p.materials)}")
    print(f"  Essências  : {', '.join(p.essences)}")

    print("\n⚔️  ATRIBUTOS BASE")
    for key, value in item.attributes.items():
        if not key.startswith("especial"):
            print(f"  {key.capitalize():<15}: {value}")

    specials = {k: v for k, v in item.attributes.items() if k.startswith("especial")}
    if specials:
        print("\n✨ ATRIBUTOS ESPECIAIS")
        for key, value in specials.items():
            print(f"  ★ {value}")

    print(f"\n🏷️  TAGS: {', '.join(item.attribute_tags)}")

    print("\n🩸 MEMÓRIA DE COMBATE")
    cm = item.combat_memory
    print(f"  Alvo       : {cm.target}")
    print(f"  Estágio    : {cm.stage}")
    print(f"  Abates     : {cm.kill_count}")
    print(f"  Bônus      : {cm.bonus_percent}%")

    if resonance:
        print(f"\n🔮 RESSONÂNCIA — {resonance['bearer_class']}")
        print(f"  Coeficiente: {resonance['resonance_coefficient']}")
        print(f"  {resonance['resonance_description']}")
        print(f"  Tags ativas  : {', '.join(resonance.get('active_tags', []))}")
        print(f"  Tags inativas: {', '.join(resonance.get('inactive_tags', []))}")
        print("\n  Atributos modificados pela ressonância:")
        for key, value in resonance.get("modified_attributes", {}).items():
            print(f"  {key.capitalize():<15}: {value}")

    print("\n" + "="*60)


def test_full_flow():
    print("\n🐉 TESTE — Fluxo Completo com Banco de Dados\n")

    # 1. Gerar item
    item, image_prompt = generate_item(
        item_type="espada",
        rarity="Épico",
        source="drop",
        source_creature="Dragão de Fogo Ancião",
        location="Montanhas de Cinza",
        world_date="Era das Cinzas, Dia 312"
    )
    print_item(item)

    # 2. Salvar no banco
    save_item(item)

    # 3. Calcular e registrar ressonância do primeiro portador
    resonance = calculate_resonance(item, "Guerreiro")
    save_bearer(
        item_id=item.id,
        bearer_id="player_0001",
        bearer_name="Aldric, o Guerreiro",
        bearer_class="Guerreiro",
        resonance_coefficient=resonance["resonance_coefficient"]
    )
    print_item(item, resonance)

    # 4. Simular evolução da memória de combate
    print("\n⚔️  Simulando 25 abates de Gigantes de Gelo...")
    update_combat_memory(item.id, kill_count=25)

    # 5. Recarregar do banco e exibir
    print("\n📂 Recarregando item do banco de dados...")
    data = load_item(item.id)
    if data:
        print(f"\n  Item     : {data['item']['name']}")
        print(f"  Raridade : {data['item']['rarity']}")
        print(f"  Memória  : {data['combat_memory']['stage']} — {data['combat_memory']['kill_count']} abates — +{data['combat_memory']['bonus_percent']}%")
        print(f"  Portadores registrados: {len(data['bearer_history'])}")

    # 6. Listar todos os itens Épicos
    print("\n📋 Itens Épicos no banco:")
    epicos = list_items(rarity="Épico")
    for i in epicos:
        print(f"  [{i['rarity']}] {i['name']} — {i['item_type']} — Tags: {', '.join(i['attribute_tags'])}")

    print("\n✅ Fluxo completo concluído.")


if __name__ == "__main__":
    print("🗡️  RPG ITEM ENGINE — Teste com Supabase\n")
    test_full_flow()

    