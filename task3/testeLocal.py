def handler1(input, context):
    print("funcao de usuario zipada chamada")
    return {
        "status": "sucesso",
        "recebido": input,
        "quem_sou_eu": "handler1 do zip"
    }
