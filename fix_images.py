from supabase import create_client
from dotenv import load_dotenv
from image_generator import generate_item_image, update_item_image
import os

load_dotenv()
sb = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
res = sb.table('items').select('id, name, image_url').execute()

for item in res.data:
    if item['image_url'] is None:
        print(f"Gerando imagem para: {item['name']}")
        prompt = f"fantasy RPG item, {item['name']}, dark fantasy style, isolated on black background, detailed illustration"
        url = generate_item_image(prompt, item['id'], item['name'])
        if url:
            update_item_image(item['id'], url)
        else:
            print(f"Falhou: {item['name']}")

print('Concluído.')