import os
import json
from math import ceil
from typing import List


# --------------------------------------
# Diretório base para armazenar páginas
# --------------------------------------
BASE_PAGES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'data',
    'pages'
)

if not os.path.exists(BASE_PAGES_DIR):
    os.makedirs(BASE_PAGES_DIR, exist_ok=True)


# ---------------------------------------------------------
# Paginação em disco: grava páginas como arquivos JSON
# ---------------------------------------------------------
def paginate_and_store(resource_name: str, items: List[dict], page: int = 1, page_size: int = 10):
    total = len(items)
    pages = max(1, ceil(total / page_size))

    # Garantir que a página esteja no intervalo válido
    page = max(1, min(page, pages))

    start = (page - 1) * page_size
    end = start + page_size
    page_items = items[start:end]

    # Nome do arquivo ex: users_page_1.json
    filename = f"{resource_name}_page_{page}.json"
    filepath = os.path.join(BASE_PAGES_DIR, filename)

    payload = {
        "resource": resource_name,
        "page": page,
        "page_size": page_size,
        "total": total,
        "pages": pages,
        "items": page_items
    }

    # Grava em disco
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(payload, f, default=str, ensure_ascii=False, indent=2)

    return payload


# ---------------------------------------------------------
# Ler página do disco
# ---------------------------------------------------------
def read_page_from_disk(resource_name: str, page: int = 1):
    filename = f"{resource_name}_page_{page}.json"
    filepath = os.path.join(BASE_PAGES_DIR, filename)

    if not os.path.exists(filepath):
        return None

    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)
