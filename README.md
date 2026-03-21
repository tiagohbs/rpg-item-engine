# RPG Item Engine

Engine de geração de itens para RPG Fantasy com IA generativa. Cada item é único, possui história, reage diferente a cada portador e evolui com o uso.

## Visão Geral

O sistema gera itens com três camadas independentes:

- **Proveniência** — origem imutável do item (quem criou, onde, quando)
- **Ressonância de Classe** — como o item reage a cada portador (coeficiente dinâmico)
- **Memória de Combate** — bônus latente que evolui conforme o item é usado

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.13 + FastAPI + Uvicorn |
| IA de Texto | Google Gemini 2.5 Flash |
| IA de Imagens | Hugging Face SDXL |
| Banco de Dados | Supabase (PostgreSQL) |
| Storage | Supabase Storage |
| Motor de Jogo | Godot 4.6.1 |
| Interface Web | HTML + CSS + JS |

## Estrutura do Projeto

```
rpg-item-engine/
├── api.py                  # FastAPI — 11 endpoints REST
├── item_generator.py       # Geração de itens via Gemini
├── image_generator.py      # Geração de imagens via Hugging Face
├── database.py             # Operações Supabase
├── player_engine.py        # Progressão de personagem
├── config.py               # Configurações e constantes
├── main.py                 # Testes locais
├── fix_images.py           # Utilitário de geração retroativa de imagens
├── combat_memory.py        # (reservado para expansão)
├── resonance.py            # (reservado para expansão)
├── models/
│   └── item.py             # Dataclasses: Item, Provenance, CombatMemory
├── prompts/
│   └── item_prompts.py     # Prompts calibrados do Gemini
├── inventory_ui.html       # Interface web de desenvolvimento
├── cliente/
│   └── rpg-item-engine-client/  # Projeto Godot
├── .env.example            # Template de variáveis de ambiente
├── requirements.txt        # Dependências Python
└── .gitignore
```

## Instalação

### Pré-requisitos

- Python 3.13+
- Conta no [Supabase](https://supabase.com)
- Chave de API do [Google AI Studio](https://aistudio.google.com)
- Token do [Hugging Face](https://huggingface.co/settings/tokens)

### Passos

**1. Clonar o repositório**
```bash
git clone https://github.com/tiagohbs/rpg-item-engine.git
cd rpg-item-engine
```

**2. Criar e ativar o ambiente virtual**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**3. Instalar dependências**
```bash
pip install -r requirements.txt
```

**4. Configurar variáveis de ambiente**
```bash
cp .env.example .env
# Edite o .env com suas chaves
```

**5. Criar as tabelas no Supabase**

Execute os scripts SQL abaixo no SQL Editor do Supabase:

```sql
CREATE TABLE items (
  id UUID PRIMARY KEY,
  name TEXT NOT NULL,
  item_type TEXT NOT NULL,
  rarity TEXT NOT NULL,
  description TEXT,
  image_url TEXT,
  attributes JSONB,
  attribute_tags TEXT[],
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE provenance (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  item_id UUID REFERENCES items(id) ON DELETE CASCADE,
  source TEXT NOT NULL,
  creator_name TEXT,
  creator_id TEXT,
  creator_class TEXT,
  creator_reputation INTEGER,
  location TEXT,
  world_date TEXT,
  materials TEXT[],
  essences TEXT[]
);

CREATE TABLE combat_memory (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  item_id UUID REFERENCES items(id) ON DELETE CASCADE,
  target TEXT NOT NULL,
  stage TEXT DEFAULT 'Latente',
  kill_count INTEGER DEFAULT 0,
  bonus_percent INTEGER DEFAULT 0,
  secondary_effect TEXT,
  unique_effect TEXT,
  narrative_attribute TEXT
);

CREATE TABLE bearer_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  item_id UUID REFERENCES items(id) ON DELETE CASCADE,
  bearer_id TEXT NOT NULL,
  bearer_name TEXT,
  bearer_class TEXT,
  resonance_coefficient FLOAT,
  equipped_at TIMESTAMPTZ DEFAULT NOW(),
  unequipped_at TIMESTAMPTZ
);

CREATE TABLE players (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  class TEXT NOT NULL,
  subclass TEXT,
  level INTEGER DEFAULT 1,
  experience INTEGER DEFAULT 0,
  experience_next_level INTEGER DEFAULT 100,
  attribute_strength INTEGER DEFAULT 10,
  attribute_dexterity INTEGER DEFAULT 10,
  attribute_intelligence INTEGER DEFAULT 10,
  attribute_vitality INTEGER DEFAULT 10,
  attribute_luck INTEGER DEFAULT 10,
  kills_by_type JSONB DEFAULT '{}',
  dominant_tag TEXT DEFAULT 'Físico',
  alignment TEXT DEFAULT 'neutro',
  world_date TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE player_events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  player_id TEXT REFERENCES players(id),
  event_type TEXT NOT NULL,
  payload JSONB NOT NULL,
  xp_before INTEGER,
  xp_after INTEGER,
  level_before INTEGER,
  level_after INTEGER,
  server_validated BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE item_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  status TEXT DEFAULT 'pending',
  trigger_event TEXT NOT NULL,
  request_payload JSONB NOT NULL,
  result_item_id UUID REFERENCES items(id),
  error_message TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  completed_at TIMESTAMPTZ
);
```

**6. Criar o bucket de imagens no Supabase**

No painel do Supabase, vá em Storage → New bucket:
- Nome: `item-images`
- Public bucket: ativado

Execute as políticas RLS:
```sql
CREATE POLICY "allow public upload"
ON storage.objects FOR INSERT TO public
WITH CHECK (bucket_id = 'item-images');

CREATE POLICY "allow public read"
ON storage.objects FOR SELECT TO public
USING (bucket_id = 'item-images');
```

**7. Subir o servidor**
```bash
uvicorn api:app --reload
```

O servidor estará disponível em `http://127.0.0.1:8000`.
A documentação interativa estará em `http://127.0.0.1:8000/docs`.

## API — Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/` | Status do servidor |
| POST | `/items/generate` | Gera item completo com texto e imagem |
| GET | `/items` | Lista itens (filtros: rarity, item_type) |
| GET | `/items/{id}` | Retorna item completo |
| POST | `/items/{id}/equip` | Calcula ressonância e registra portador |
| PATCH | `/items/{id}/combat` | Atualiza memória de combate |
| POST | `/players` | Cria personagem |
| GET | `/players/{id}` | Retorna estado do personagem |
| POST | `/players/{id}/xp` | Adiciona XP com validação server-side |
| POST | `/players/{id}/kill` | Registra kill e concede XP |
| POST | `/jobs/item` | Cria job assíncrono de geração |
| GET | `/jobs/item/{id}` | Consulta status do job |

## Interface Web

Abra `inventory_ui.html` diretamente no navegador com o servidor rodando para acessar o painel de desenvolvimento — geração de itens, galeria, filtros e cálculo de ressonância.

## Cliente Godot

O projeto Godot está em `cliente/rpg-item-engine-client/`. Abra com Godot 4.6+ e execute com F5. O servidor Python precisa estar rodando.

## Variáveis de Ambiente

Veja `.env.example` para a lista completa de variáveis necessárias.

## Licença

Projeto privado — todos os direitos reservados.
