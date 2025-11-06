from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List
import pymorphy3

app = FastAPI(
    title="Сервис склонения русских имен",
    description="Сервис, который предоставляет варианты склонения русских ФИО в разных падежах",
    version="1.0.0"
)

# Инициализация анализатора pymorphy3 для русского языка
morph = pymorphy3.MorphAnalyzer(lang='ru')

class NameRequest(BaseModel):
    full_name: str

class DeclensionResponse(BaseModel):
    nominative: str      # Именительный (Иванов Иван Иванович)
    genitive: str        # Родительный (Иванова Ивана Ивановича)
    dative: str          # Дательный (Иванову Ивану Ивановичу)
    accusative: str      # Винительный (Иванова Ивана Ивановича)
    instrumental: str    # Творительный (Ивановым Иваном Ивановичем)
    prepositional: str   # Предложный (Иванове Иване Ивановиче)

def decline_word(word: str, case: str) -> str:
    """
    Склоняет одно слово в указанный падеж
    """
    if not word:
        return word
    
    # Разбор слова
    parsed = morph.parse(word)[0]
    
    # Получение формы в указанном падеже
    declined = parsed.inflect({case})
    
    # Возврат склоненной формы или оригинала, если склонение не удалось
    result = declined.word if declined else word
    
    # Возврат результата
    return result

def decline_full_name(full_name: str) -> Dict[str, str]:
    """
    Склоняет ФИО во все падежи
    """
    # Разделение ФИО на части (фамилия, имя, отчество)
    parts = full_name.strip().split()
    
    if not parts:
        return {
            "nominative": full_name,
            "genitive": full_name,
            "dative": full_name,
            "accusative": full_name,
            "instrumental": full_name,
            "prepositional": full_name
        }
    
    # Для именительного падежа, первая буква каждой части заглавная
    nominative_parts = [part.capitalize() for part in parts]
    
    # Склонение каждой части во все падежи
    declined_parts = {
        "nominative": nominative_parts,
        "genitive": [decline_word(part, 'gent') for part in parts],
        "dative": [decline_word(part, 'datv') for part in parts],
        "accusative": [decline_word(part, 'accs') for part in parts],
        "instrumental": [decline_word(part, 'ablt') for part in parts],
        "prepositional": [decline_word(part, 'loct') for part in parts]
    }
    
    # Объединение частей для каждого падежа
    result = {}
    for case, case_parts in declined_parts.items():
        # Объединение частей и капитализация первой буквы каждого слова
        joined = " ".join(case_parts)
        result[case] = " ".join(word.capitalize() for word in joined.split())
    
    return result

@app.get("/")
async def root():
    return {"message": "Сервис склонения русских имен"}

@app.post("/decline", response_model=DeclensionResponse)
async def decline_name(request: NameRequest):
    """
    Склоняет русское ФИО во все падежи
    """
    try:
        # Получение склонений для каждого падежа
        declensions = decline_full_name(request.full_name)
        
        result = DeclensionResponse(
            nominative=declensions["nominative"],
            genitive=declensions["genitive"],
            dative=declensions["dative"],
            accusative=declensions["accusative"],
            instrumental=declensions["instrumental"],
            prepositional=declensions["prepositional"]
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка обработки имени: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "работает"}