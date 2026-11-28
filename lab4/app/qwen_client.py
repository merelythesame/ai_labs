import os
from openai import AsyncOpenAI


async def summarize(text: str) -> str:
    async with AsyncOpenAI(base_url=os.getenv("QWEN_BASE_URL"), api_key="local", timeout=120) as client:
        response = await client.chat.completions.create(
            model="local",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Стисло підсумовуй повідомлення в 1-2 речення українською мовою. "
                        "Зберігай ключові факти, числа та терміни. "
                        "Не вигадуй інформацію. "
                        "Враховуй заперечення та невизначеність. "
                        "У разі самовиправлення зберігай актуальну інформацію. "
                        "Видаляй слова-паразити та повторення. "
                        "Повертай лише короткий зміст повідомлення."
                    ),
                },
                {
                    "role": "user",
                    "content": text,
                },
            ],
            temperature=0,
            max_tokens=512,
        )

        return response.choices[0].message.content or ""