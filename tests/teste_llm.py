from config import criar_llm

llm = criar_llm()

resposta = llm.call(
    messages=[
        {
            "role": "user",
            "content": "Responda apenas: Conexão realizada com sucesso."
        }
    ]
)

print(resposta)