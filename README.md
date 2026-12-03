# DNS Recon — Python

Script de reconhecimento DNS desenvolvido em Python para Kali Linux. A ferramenta consulta diferentes tipos de registros DNS de um domínio, executa consultas WHOIS sobre os valores retornados e utiliza o comando `host` para obter informações adicionais.

O objetivo é reunir informações básicas de infraestrutura e endereçamento de um domínio em uma única execução, facilitando a etapa inicial de reconhecimento (*reconnaissance*) durante uma análise de segurança.

## 1. Visão geral

O script utiliza Python e ferramentas nativas do Linux para realizar três atividades:

- **DNS Enumeration:** consulta registros DNS de diferentes tipos.
- **WHOIS Lookup:** tenta obter informações de registro e alocação de rede relacionadas aos valores encontrados.
- **Host Lookup:** executa o comando `host` para realizar uma consulta complementar sobre o domínio.

A ferramenta foi desenvolvida com foco no Kali Linux, mas pode funcionar em outras distribuições Linux desde que suas dependências estejam instaladas.

## 2. Como funciona

O funcionamento é dividido em quatro etapas.

### 2.1. Recebimento do domínio

O domínio é recebido como argumento da linha de comando:

```python
target_domain = sys.argv[1]
```

Isso permite executar o script informando o alvo diretamente no terminal:

```bash
python3 blackDNS.py example.com
```

O valor recebido é utilizado nas consultas DNS seguintes.

### 2.2. Consulta de registros DNS

O script utiliza a biblioteca `dns.resolver`, pertencente ao projeto dnspython, para consultar os seguintes registros:

```python
record_types = ["A", "AAAA", "CNAME", "MX", "NS", "SOA", "TXT"]
```

| Registro | Função |
|---|---|
| A | Retorna endereços IPv4 associados ao domínio. |
| AAAA | Retorna endereços IPv6 associados ao domínio. |
| CNAME | Identifica um nome alternativo associado a outro nome de domínio. |
| MX | Identifica os servidores responsáveis pelo recebimento de e-mails. |
| NS | Identifica os servidores DNS autoritativos do domínio. |
| SOA | Apresenta informações administrativas da zona DNS. |
| TXT | Retorna registros de texto, frequentemente utilizados em verificações de domínio e configurações de e-mail. |

Para cada tipo de registro, o programa tenta realizar uma resolução:

```python
answers = resolver.resolve(target_domain, record_type)
```

Caso não exista uma resposta para aquele tipo de registro, o script captura `dns.resolver.NoAnswer` e continua para o próximo registro.

### 2.3. Consulta WHOIS

Depois de receber uma resposta DNS, o script executa o comando `whois` sobre o valor retornado:

```python
output = subprocess.getoutput(f"whois {rdata}")
```

A saída é analisada e somente as linhas que contêm determinados campos são exibidas:

```python
wanted_fields = [
    "NetRange",
    "CIDR",
    "OrgName",
    "Country",
    "NetName"
]
```

Esses campos podem apresentar informações como:

| Campo | Informação |
|---|---|
| NetRange | Intervalo de endereços IP associado a um registro de rede. |
| CIDR | Representação de um bloco de endereços em notação CIDR. |
| OrgName | Nome da organização associada ao registro, quando disponível. |
| Country | Código ou identificação do país informado no registro. |
| NetName | Nome atribuído ao objeto de rede. |

**Importante:** os campos não são padronizados em todas as bases WHOIS. Dependendo do registro consultado, alguns podem não aparecer. O programa também não interpreta todos os formatos de resposta: ele simplesmente procura as palavras definidas em `wanted_fields`.

### 2.4. Consulta com o comando host

Depois de finalizar as consultas anteriores, o script executa:

```python
os.system(f"host {target_domain}")
```

O `host` é um utilitário de consulta DNS disponível no Linux. Ele pode apresentar informações de resolução do domínio, como endereços IP e servidores de e-mail, dependendo das respostas DNS.

Essa etapa funciona como uma consulta complementar e não substitui as consultas individuais realizadas com `dns.resolver`.

## 3. Requisitos

O script depende de:

| Dependência | Finalidade |
|---|---|
| Python 3 | Interpretar e executar o código. |
| dnspython | Realizar consultas DNS através de `dns.resolver`. |
| whois | Executar consultas WHOIS pelo terminal. |
| host | Realizar consultas DNS complementares. |

## 4. Instalação no Kali Linux

Atualize os repositórios:

```bash
sudo apt update
```

Instale as dependências:

```bash
sudo apt install python3 python3-dnspython whois bind9-host
```

O pacote `python3-dnspython` disponibiliza a biblioteca utilizada pelo código. O pacote `whois` fornece o cliente WHOIS e `bind9-host` disponibiliza o comando `host`.

Confira se os comandos estão disponíveis:

```bash
python3 --version
whois --version
host -V
```

Teste a biblioteca Python:

```bash
python3 -c "import dns.resolver; print('dnspython OK')"
```

Se a importação funcionar, a dependência DNS está disponível.

## 5. Execução

Salve o código em um arquivo chamado:

```text
blackDNS.py
```

Execute informando o domínio:

```bash
python3 blackDNS.py example.com
```

Outro exemplo:

```bash
python3 blackDNS.py cloudflare.com
```

O domínio deve ser informado como argumento. Na versão atual, executar o script sem fornecer um domínio provoca um erro porque o código tenta acessar `sys.argv[1]` sem verificar se o argumento existe.

## 6. Entendendo a saída

O programa apresenta os resultados separados pelo tipo de registro consultado.

Uma saída poderá seguir esta estrutura:

```text
[ A RECORD ]

IP Address: 192.0.2.10

  NetRange: ...
  CIDR: ...
  OrgName: ...
  Country: ...
  NetName: ...
--------------------------------------------------

[ MX RECORD ]

IP Address: ...
--------------------------------------------------
```

O exemplo acima é apenas ilustrativo. Os valores reais dependem das respostas DNS e das informações disponibilizadas pelos servidores WHOIS.

### O que observar durante a análise

- **A e AAAA:** identifique os endereços IPv4 e IPv6 associados ao domínio.
- **CNAME:** observe possíveis nomes alternativos e dependências de outros domínios.
- **MX:** identifique a infraestrutura de recebimento de e-mails.
- **NS:** observe quais servidores DNS estão associados à zona.
- **SOA:** examine informações administrativas e de sincronização da zona.
- **TXT:** procure informações públicas de configuração, como SPF, verificações de serviços e políticas relacionadas ao domínio.
- **WHOIS:** observe os dados de alocação e organização associados aos endereços consultados.

Os resultados devem ser correlacionados antes de qualquer conclusão. Um endereço IP encontrado em um registro DNS não significa, por si só, que ele pertence exclusivamente à organização analisada.

## 7. Limitações da versão atual

O script foi desenvolvido para automatizar consultas básicas, mas existem limitações importantes.

### 7.1. Consulta WHOIS para todos os tipos de registro

Atualmente, o programa executa WHOIS para cada valor retornado, independentemente do tipo de registro:

```python
output = subprocess.getoutput(f"whois {rdata}")
```

Isso significa que ele também pode tentar consultar valores de registros CNAME, MX, NS, SOA e TXT.

Nem todos esses valores são endereços IP. Por isso, a consulta WHOIS pode retornar informações irrelevantes ou não produzir resultados úteis.

Uma melhoria seria executar WHOIS somente para endereços IP válidos, por exemplo, nos resultados dos registros A e AAAA, utilizando o módulo `ipaddress` do Python para validar os valores.

### 7.2. Identificação incorreta dos resultados

O código utiliza:

```python
print(f"\nIP Address: {rdata}\n")
```

Essa mensagem é exibida para todos os tipos de registros. Entretanto, um resultado MX, NS ou TXT não é necessariamente um endereço IP.

O ideal seria utilizar uma identificação genérica, como `Record Value`, ou exibir o tipo de dado correspondente.

### 7.3. Tratamento de erros DNS

A versão atual captura apenas:

```python
except dns.resolver.NoAnswer:
    continue
```

Outros problemas podem interromper a execução, como:

- `dns.resolver.NXDOMAIN`: o nome consultado não existe.
- `dns.resolver.NoNameservers`: nenhum servidor DNS disponível conseguiu responder.
- `dns.resolver.LifetimeTimeout`: o tempo limite da resolução foi atingido.

A documentação do dnspython descreve essas exceções e seus comportamentos.

### 7.4. Dependência de ferramentas externas

O código depende dos comandos `whois` e `host` estarem instalados e disponíveis no PATH do sistema.

Se algum deles não estiver instalado, as etapas correspondentes poderão falhar.

### 7.5. Segurança na execução de comandos

A versão original utiliza `subprocess.getoutput()` e `os.system()` com strings construídas a partir de valores variáveis.

Essa abordagem pode introduzir riscos de injeção de comandos quando dados externos são incorporados a comandos do sistema. Em uma versão mais robusta, prefira `subprocess.run()` com uma lista de argumentos, sem utilizar o interpretador de comandos, além de validar a entrada recebida.

## 8. Possíveis melhorias

Algumas melhorias que podem ser implementadas em versões futuras:

- Validar se o domínio foi informado antes de iniciar a execução.
- Tratar diferentes exceções de resolução DNS.
- Consultar WHOIS somente para endereços IPv4 e IPv6 válidos.
- Exibir corretamente o tipo de informação retornada.
- Substituir chamadas de shell por `subprocess.run()` com argumentos separados.
- Implementar timeout para as consultas externas.
- Adicionar suporte à exportação dos resultados em TXT, JSON ou CSV.
- Permitir a seleção dos tipos de registros DNS por argumento.
- Adicionar suporte a servidores DNS personalizados.
- Implementar resolução de nomes encontrados em registros MX, NS e CNAME para obter seus endereços IP.

## 9. Aplicação em reconhecimento

A ferramenta pode ser utilizada como uma etapa inicial de coleta de informações sobre um domínio.

Um fluxo possível de reconhecimento seria:

1. Informar o domínio de interesse.
2. Identificar os registros DNS publicados.
3. Coletar os endereços IPv4 e IPv6 encontrados.
4. Consultar informações WHOIS dos endereços válidos.
5. Identificar servidores de e-mail e servidores DNS.
6. Correlacionar os resultados com outras ferramentas de reconhecimento.

Ela pode complementar ferramentas como:

- `whois`: consultas de registro e alocação.
- `host`: consultas DNS.
- `dig`: consultas DNS detalhadas.
- `Subfinder`: descoberta passiva de subdomínios.
- `Amass`: descoberta e mapeamento de ativos.
- `Nmap`: identificação de serviços e portas em sistemas autorizados.

O script não realiza descoberta de subdomínios, varredura de portas ou identificação de vulnerabilidades. Seu foco é a coleta inicial de informações DNS e WHOIS.

## 10. Referências

- [dnspython — Documentação oficial](https://dnspython.readthedocs.io/en/latest/)
- [dnspython — Resolver](https://dnspython.readthedocs.io/en/latest/resolver-class.html)
- [Kali Linux — whois](https://www.kali.org/tools/whois/)
- [Kali Linux — bind9](https://www.kali.org/tools/bind9/)
- [RFC 1035 — Domain Names](https://www.rfc-editor.org/rfc/rfc1035)
- [RFC 3912 — WHOIS Protocol](https://www.rfc-editor.org/rfc/rfc3912)

## 11. Uso responsável

Utilize a ferramenta em domínios próprios, ambientes de laboratório ou alvos para os quais exista autorização para realizar atividades de reconhecimento.

As consultas DNS e WHOIS são utilizadas para coletar informações públicas, mas os resultados devem ser interpretados com cuidado e não devem ser tratados isoladamente como evidência de vulnerabilidade.
