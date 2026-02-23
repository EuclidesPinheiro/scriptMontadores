# montarquery.py

Script Python que lê uma lista de IDs de um arquivo CSV e gera um SQL compatível com Oracle, usando `SYS.ODCINUMBERLIST` dentro de uma CTE (`WITH`).

---

## Requisitos

- Python 3.9 ou superior

---

## Como usar

```bash
python montarquery.py <arquivo.csv> [tamanho_lote]
```

### Parâmetros

| Parâmetro       | Obrigatório | Descrição                                      | Padrão |
|-----------------|-------------|------------------------------------------------|--------|
| `arquivo.csv`   | Sim         | Caminho para o arquivo CSV com os IDs          | —      |
| `tamanho_lote`  | Não         | Quantidade máxima de IDs por bloco `UNION`     | 800    |

### Exemplos

```bash
# Usando o lote padrão de 800
python montarquery.py casos.csv

# Usando lote customizado de 500
python montarquery.py casos.csv 500
```

---

## Formato do CSV de entrada

O arquivo CSV deve conter um ID numérico por linha. Linhas vazias e vírgulas no final são ignoradas automaticamente.

```
801406977,
769394454,
790378168,
```

---

## Arquivo de saída

O script gera um arquivo `.sql` no mesmo diretório do CSV, com o sufixo `_query` no nome.

**Exemplo:** `casos.csv` → `casos_query.sql`

### Formato do SQL gerado

```sql
WITH ID_CREDITOS AS (
        SELECT COLUMN_VALUE AS ID_CREDITO
        FROM TABLE(SYS.ODCINUMBERLIST(801406977, 769394454, 790378168, ...))
        UNION
        SELECT COLUMN_VALUE AS ID_CREDITO
        FROM TABLE(SYS.ODCINUMBERLIST(outro_lote_de_800_ids...))
    )
```

Cada bloco `UNION` contém até `tamanho_lote` IDs. Essa divisão é necessária pois o Oracle possui limite no número de elementos passados para `ODCINUMBERLIST` em uma única chamada.

---

## Exemplo de execução

```
IDs lidos: 21585 | Lotes de 800: 27
SQL gerado em: casos_query.sql

--- PREVIEW ---

WITH ID_CREDITOS AS (
        SELECT COLUMN_VALUE AS ID_CREDITO
        FROM TABLE(SYS.ODCINUMBERLIST(801406977, 769394454, ...))
        ...
    )
```
