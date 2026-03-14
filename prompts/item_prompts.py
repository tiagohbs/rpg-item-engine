def get_item_generation_prompt(item_type: str, rarity: str, source: str, 
                                materials: list = None, source_creature: str = None,
                                event_name: str = None, smith_name: str = None,
                                smith_reputation: int = None) -> str:

    materials_context = ""
    if materials:
        materials_context = f"Materiais usados na forja: {', '.join(materials)}. O item deve herdar as essências desses materiais."

    source_context = {
        "drop": f"Este item foi arrancado de uma criatura ({source_creature or 'desconhecida'}). Ele carrega a essência e a memória daquele ser.",
        "bau": "Este item estava escondido num baú. Alguém o deixou ali intencionalmente. Ele carrega um legado misterioso.",
        "evento": f"Este item nasceu durante um evento único no mundo ({event_name or 'evento desconhecido'}). Ele é uma testemunha daquele momento.",
        "ferreiro_jogador": f"Este item foi forjado por {smith_name or 'um ferreiro jogador'} (reputação: {smith_reputation or 0} itens). É uma expressão de habilidade e identidade.",
        "ferreiro_npc": f"Este item foi forjado por {smith_name or 'um ferreiro NPC'}. Representa tradição e ofício consolidado."
    }.get(source, "Origem desconhecida.")

    rarity_guidelines = {
        "Comum":    "Atributos simples entre 5-15. Sem atributos especiais. Item mundano e funcional.",
        "Incomum":  "Atributos entre 16-30. Sem atributos especiais. Levemente acima do comum.",
        "Raro":     "Atributos entre 31-50. Sem atributos especiais. Claramente superior ao padrão.",
        "Épico":    "Atributos entre 51-75. Inclua EXATAMENTE 1 atributo especial único e poderoso.",
        "Lendário": "Atributos entre 76-100. Inclua EXATAMENTE 2 atributos especiais únicos e extraordinários."
    }.get(rarity, "Atributos moderados.")

    return f"""Você é um gerador de itens para um RPG de fantasia sombria.

Crie um item com as seguintes características:
- Tipo: {item_type}
- Raridade: {rarity}
- Fonte: {source_context}
{materials_context}

Diretrizes de atributos para raridade {rarity}: {rarity_guidelines}

Responda APENAS com um JSON válido, sem texto adicional, sem markdown, sem backticks.

O JSON deve seguir exatamente esta estrutura:
{{
  "name": "Nome evocativo do item em português",
  "item_type": "{item_type}",
  "rarity": "{rarity}",
  "description": "Descrição narrativa e imersiva de 2-3 frases no estilo RPG medieval sombrio",
  "attributes": {{
    "ataque": 0,
    "defesa": 0,
    "magia": 0,
    "durabilidade": 0,
    "velocidade": 0
  }},
  "attribute_tags": ["lista de tags: Físico, Arcano, Divino, Sombrio ou Natural"],
  "special_attributes": ["lista de atributos especiais se Épico ou Lendário, senão lista vazia"],
  "combat_memory_target": "Um tipo de inimigo, raça ou criatura aleatório e temático",
  "image_prompt": "Prompt em inglês para geração de imagem: fantasy RPG item, [detalhes visuais], dark fantasy style, isolated on black background, detailed illustration"
}}"""


def get_resonance_prompt(item_name: str, attribute_tags: list, 
                          bearer_class: str, rarity: str) -> str:
    return f"""Você é um sistema de ressonância de itens para um RPG de fantasia.

Calcule a ressonância entre o item e o portador.

Item: {item_name}
Tags de atributo do item: {', '.join(attribute_tags)}
Classe do portador: {bearer_class}
Raridade do item: {rarity}

Regras de ressonância:
- Ressonância é um coeficiente entre -0.5 e 1.0
- Classes com afinidade natural com as tags do item recebem coeficiente alto (0.7 a 1.0)
- Classes neutras recebem coeficiente médio (0.3 a 0.6)
- Classes incompatíveis recebem coeficiente baixo ou negativo
- Para itens Épicos e Lendários: coeficiente negativo pode chegar a -0.5 (o item resiste ativamente)
- Para itens Comum, Incomum e Raro: coeficiente mínimo é 0.0 (nunca prejudica)

Afinidades naturais por tag:
- Físico: Guerreiro, Paladino, Bárbaro têm alta afinidade
- Arcano: Mago, Feiticeiro, Bruxo têm alta afinidade  
- Divino: Paladino, Clérigo, Druida têm alta afinidade
- Sombrio: Necromante, Bruxo, Ladino têm alta afinidade
- Natural: Druida, Ranger, Monge têm alta afinidade

Responda APENAS com um JSON válido, sem texto adicional, sem markdown, sem backticks.

{{
  "bearer_class": "{bearer_class}",
  "resonance_coefficient": 0.0,
  "resonance_description": "Descrição em 1 frase de como o portador interage com o item",
  "active_tags": ["tags que estão ativas para este portador"],
  "inactive_tags": ["tags que estão inativas ou resistindo"]
}}"""