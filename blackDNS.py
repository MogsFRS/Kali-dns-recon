import dns.resolver  # Importa o módulo dns.resolver para resolução de nomes de domínio
import sys  # Importa o módulo sys para acessar os argumentos da linha de comando
import subprocess  # Importa o módulo subprocess para executar comandos externos
import os

# Obtém o domínio de destino da linha de comando
target_domain = sys.argv[1]

# Definindo os tipos de registros que queremos obter
record_types = ["A", "AAAA", "CNAME", "MX", "NS", "SOA", "TXT"]

# Definindo os campos que queremos exibir do comando whois
wanted_fields = ["NetRange", "CIDR", "OrgName", "Country", "NetName"]

# Cria um objeto Resolver para realizar a resolução de nomes
resolver = dns.resolver.Resolver()

# Exibe um cabeçalho para o reconhecimento DNS
print(r"""
  |      |               |     __ \    \  |   ___|  
  __ \   |   _` |   __|  |  /  |   |    \ | \___ \  
  |   |  |  (   |  (       <   |   |  |\  |       | 
 _.__/  _| \__,_| \___| _|\_\ ____/  _| \_| _____/  
                                                    """)
print("-" * 50)



# Itera sobre os tipos de registros que queremos obter
for record_type in record_types:

    try:
        # Tenta resolver o domínio com o tipo de registro especificado
        answers = resolver.resolve(target_domain, record_type)
    except dns.resolver.NoAnswer:
        # Se não houver respostas, pula para o próximo tipo de registro
        continue

    # Exibe o cabeçalho para o tipo de registro atual
    print(f"\n[ {record_type} RECORD ]")

    # Itera sobre as respostas recebidas
    for rdata in answers:

        # Exibe o endereço IP encontrado
        print(f"\nIP Address: {rdata}\n")

        # Executa o comando whois para o endereço IP
        output = subprocess.getoutput(f"whois {rdata}")

        # Itera sobre as linhas de saída do comando whois
        for line in output.splitlines():
            # Verifica se algum dos campos desejados está presente na linha
            if any(field in line for field in wanted_fields):
                # Exibe o campo desejado
                print(f"  {line}")

        # Exibe um separador para melhorar a visualização
        print("-" * 50)

#consulta host
os.system(f"host {target_domain}")

print("-" * 50)

# Exibe um final para o reconhecimento DNS
print("See you space cowboy!!!")


