# R010 — reprodução e preservação

A execução preservada está em `rede/execucao_01/`. O transporte requer Linux e Python com `fork` e `resource`; as simulações usam Python, e as figuras usam matplotlib. Nenhum comando instala dependências. Executar em uma cópia de trabalho mantém a entrega original intacta.

## Nova realização UDP, finita

Na raiz `GPT2031_R010`, escolher saída inexistente:

```bash
python3 rede/ensaio_udp.py --output resultados_novos/udp_001
python3 rede/replay_causal.py --output resultados_novos/udp_001
```

O primeiro comando cria três processos próprios e portas somente em `127.0.0.1`; há 16 segundos de emissões, seguidos de drenagem e encerramento. O segundo usa os horários recebidos daquela pasta para simular as três políticas. Não é uma segunda transmissão. Ambos recusam reutilizar arquivos de evidência já existentes. Tempos e sequências de chegada podem variar entre hosts e execuções; a cobertura do comando fresco anterior à troca de geração precisa ser confirmada em cada realização.

`machine=executor_not_X9` e `X9_measured=false` são rótulos fixos desta edição, não resultados de autodetecção. Uma reprodução na X9 precisa de nota externa identificando operador, host, código executado e condições. Preservar os campos originais evita atribuir ao programa uma capacidade de autenticação que ele não tem.

## Casos determinísticos e auditoria do registro entregue

Os casos de fronteira recusam sobrescrever a evidência entregue. Copiar somente seus dois fontes para uma pasta inédita permite reproduzi-los:

```bash
python3 - <<'PY'
from pathlib import Path
import shutil
destino = Path('resultados_novos/fronteiras_001')
destino.mkdir(parents=True, exist_ok=False)
for nome in ('politica.py', 'testes_fronteira.py'):
    shutil.copy2(Path('rede') / nome, destino / nome)
PY
python3 resultados_novos/fronteiras_001/testes_fronteira.py
```

Para auditar novamente a entrega, em uma cópia de trabalho:

```bash
python3 notas/auditoria_independente_rede.py
python3 verificar_integracao.py
```

Esses comandos escrevem seus relatórios locais. A auditoria independente lê a única pasta `rede/execucao_*/configuracao.json` da entrega e recusa mais de uma configuração ali. Ela não analisa automaticamente `resultados_novos/`: devolver essa pasta completa permite preparar a auditoria identificada da nova realização sem substituir os originais.

## Escalonamento

Em uma cópia de trabalho:

```bash
python3 dual/margem_orcamento.py
```

O script usa as entradas preservadas em `dual/entrada_r009/`, sem precisar baixar dados externos. Regenera os resultados sintéticos, CSVs e figuras da pasta `dual`; os tempos de CPU e relógio dependem da nova execução. A carga é virtual: não configura watts ou frequência de nenhum processador.

## Integridade e abrangência

`MANIFESTO_COMPLETO.json` e `SHA256SUMS.txt` relacionam todos os arquivos do pacote, excluindo os próprios manifestos da raiz e caches de bytecode. Dados desfavoráveis e tarefas interrompidas fazem parte do conjunto. `PUBLICACAO.json` identifica a seleção pública no Git; a reprodução integral usa o ZIP da bancada BVG.

O coletor de telemetria permanece na R009, com as verificações de encerramento preservadas. Não houve mudança nele nesta rodada. Nenhum dos comandos desta página configura motores, altera alimentação ou instala firmware.
