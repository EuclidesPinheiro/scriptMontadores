import csv
import sys
import os


def read_ids_from_csv(filepath: str) -> list[str]:
    """Lê os IDs do CSV, ignorando linhas vazias e vírgulas extras."""
    ids = []
    with open(filepath, newline='', encoding='utf-8') as f:
        for line in f:
            # Remove espaços, quebras de linha e vírgulas
            value = line.strip().rstrip(',').strip()
            if value:
                ids.append(value)
    return ids


def chunk(lst: list, size: int):
    """Divide a lista em sublistas de tamanho `size`."""
    for i in range(0, len(lst), size):
        yield lst[i:i + size]


def generate_sql(ids: list[str], batch_size: int = 800) -> str:
    batches = list(chunk(ids, batch_size))

    union_blocks = []
    for idx, batch in enumerate(batches, start=1):
        # Garante que não há vírgula no final — join já cuida disso
        values = ", ".join(batch)
        block = (
            f"        SELECT COLUMN_VALUE AS ID_CREDITO\n"
            f"        FROM TABLE(SYS.ODCINUMBERLIST({values}))"
        )
        union_blocks.append(block)

    union_sql = "\n        UNION\n".join(union_blocks)

    sql = (
        "WITH ID_CREDITOS AS (\n"
        f"{union_sql}\n"
        "    )"
    )
    return sql


def main():
    if len(sys.argv) < 2:
        print("Uso: python generate_odci_sql.py <arquivo.csv> [tamanho_lote]")
        print("  tamanho_lote: opcional, padrão 800")
        sys.exit(1)

    filepath = sys.argv[1]
    batch_size = int(sys.argv[2]) if len(sys.argv) >= 3 else 800

    if not os.path.exists(filepath):
        print(f"Erro: arquivo '{filepath}' não encontrado.")
        sys.exit(1)

    ids = read_ids_from_csv(filepath)
    if not ids:
        print("Erro: nenhum ID encontrado no CSV.")
        sys.exit(1)

    print(f"IDs lidos: {len(ids)} | Lotes de {batch_size}: {-(-len(ids) // batch_size)}")

    sql = generate_sql(ids, batch_size)

    # Salva o resultado em arquivo .sql
    output_path = filepath.rsplit('.', 1)[0] + "_query.sql"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(sql)

    print(f"SQL gerado em: {output_path}")
    print("\n--- PREVIEW ---\n")
    print(sql[:1000] + ("..." if len(sql) > 1000 else ""))


if __name__ == "__main__":
    main()