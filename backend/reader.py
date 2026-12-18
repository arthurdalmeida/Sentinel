def read_logs(file_path):
    with open(file_path, "r", encoding="utf-8") as arquivo:
        logs = []
        for linha in arquivo:
            linha = linha.strip()
            if linha:
                logs.append(linha)
        return logs