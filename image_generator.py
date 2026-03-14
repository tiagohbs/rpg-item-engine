import os
import requests
from dotenv import load_dotenv

load_dotenv()

from supabase import create_client
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
BUCKET = "item-images"

HF_TOKEN = os.getenv("HF_TOKEN")
HF_API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"


def generate_item_image(image_prompt: str, item_id: str, item_name: str) -> str | None:
    print(f"\n🎨 Gerando imagem: {item_name}...")

    try:
        headers = {"Authorization": f"Bearer {HF_TOKEN}"}
        payload = {
            "inputs": image_prompt,
            "parameters": {
                "width": 512,
                "height": 512,
                "num_inference_steps": 30,
                "guidance_scale": 7.5
            }
        }

        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=120)

        if response.status_code == 503:
            print("⏳ Modelo carregando, aguarde ~20s e tente novamente...")
            return None

        if response.status_code != 200:
            print(f"❌ Hugging Face retornou status {response.status_code}: {response.text[:200]}")
            return None

        image_bytes = response.content
        filename = f"{item_id}.png"

        # Upload para Supabase Storage
        supabase.storage.from_(BUCKET).upload(
            path=filename,
            file=image_bytes,
            file_options={"content-type": "image/png"}
        )

        # URL pública
        public_url = f"{os.getenv('SUPABASE_URL')}/storage/v1/object/public/{BUCKET}/{filename}"
        print(f"✅ Imagem salva: {public_url}")
        return public_url

    except Exception as e:
        print(f"❌ Erro ao gerar imagem: {e}")
        return None


def update_item_image(item_id: str, image_url: str):
    try:
        supabase.table("items").update(
            {"image_url": image_url}
        ).eq("id", item_id).execute()
        print(f"💾 image_url atualizado no banco.")
    except Exception as e:
        print(f"❌ Erro ao atualizar image_url: {e}")

