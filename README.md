# Expense Tracker

Um Gerenciador de Despesas para o gerenciamento de gastos.
Projeto baseado nas ideias de projeitos do site [Roadmap](https://roadmap.sh/backend/projects).
Link da ideia de projeto: https://roadmap.sh/projects/expense-tracker

## Features

- Adicionar despesa (com categoria opcional)
- Atualizar despesa (descrição, valor, categoria)
- Deletar despesa (individual ou todas)
- Listar despesas (com filtro opcional por categoria)
- Resumo total
- Resumo por mês (ano atual)
- Categorias + filtro por categoria
- Orçamento mensal com aviso de estouro
- Exportação para CSV

## Requisitos

- Python 3.x
- tabulate

## Instalação

1. Clone o repositório:
```bash
   git clone https://github.com/devgustavoff/expense-tracker.git
   cd expense-tracker
```

2. Instale a dependência (`tabulate`):
```bash
   pip install tabulate
```

3. Rode o programa:
```bash
   python expense_tracker.py --help
```

## Uso

Os exemplos abaixo assumem um `~/.expense_tracker/data.json` vazio no início de cada seção. Rode `rm ~/.expense_tracker/data.json` entre elas se for testar por conta própria.

### Despesas básicas

```bash
$ python expense_tracker.py add --description "Lunch" --amount 20
Expense added successfully (ID: 1)

$ python expense_tracker.py add --description "Dinner" --amount 10
Expense added successfully (ID: 2)

$ python expense_tracker.py list
====  ==========  =============  ========  ==========
  ID  Date        Description      Amount  Category
====  ==========  =============  ========  ==========
   1  2024-08-06  Lunch                20  -
   2  2024-08-06  Dinner               10  -
====  ==========  =============  ========  ==========

$ python expense_tracker.py summary
Total expenses: $30.00

$ python expense_tracker.py delete --id 2
Expense deleted successfully (ID: 2)

$ python expense_tracker.py summary
Total expenses: $20.00

$ python expense_tracker.py summary --month 8
Total expenses for August: $20.00
```

### Atualizando e removendo despesas

```bash
$ python expense_tracker.py update --id 1 --amount 25 --description "Lunch (updated)"
Expense updated successfully (ID: 1)

$ python expense_tracker.py delete --all
Deleted all expenses.
```

### Categorias

```bash
$ python expense_tracker.py add --description "Bus" --amount 5 --category transport
Expense added successfully (ID: 3)

$ python expense_tracker.py category --id 1 -c food
Category added successfully (ID: 1)

$ python expense_tracker.py list --category transport
====  ==========  =============  ========  ==========
  ID  Date        Description      Amount  Category
====  ==========  =============  ========  ==========
   3  2024-08-06  Bus                   5  Transport
====  ==========  =============  ========  ==========
```

### Orçamento mensal

```bash
$ python expense_tracker.py budget --month 8 --value 25
Budget added to August successfully.

$ python expense_tracker.py add --description "Party" --amount 50
Expense added successfully (ID: 4)
You have exceeded the budget of month August.
Budget: $25.00
```

### Exportando para CSV

```bash
$ python expense_tracker.py csv
Expenses exported to CSV file
```
Gera o arquivo `~/expenses.csv` com as colunas `ID, Description, Amount, Date, Category`.

## Estrutura dos dados

Os dados ficam salvos localmente em formato JSON, sem depender de banco de dados externo.

### Despesas e orçamentos

Local: `~/.expense_tracker/data.json`

```json
{
    "next_id": 3,
    "expenses": {
        "1": {
            "description": "Lunch",
            "amount": 20.0,
            "date": "2024-08-06",
            "category": "Food"
        },
        "2": {
            "description": "Bus",
            "amount": 5.0,
            "date": "2024-08-06",
            "category": null
        }
    },
    "budgets": {
        "8": 25.0
    }
}
```

- **`next_id`**: contador incremental usado para gerar o próximo ID de despesa. Nunca reutiliza um ID já usado, mesmo depois de deletar despesas.
- **`expenses`**: dicionário de despesas, indexado pelo ID (como string, por limitação do formato JSON). Cada despesa guarda descrição, valor, data de criação (`YYYY-MM-DD`) e categoria (`null` quando não informada).
- **`budgets`**: dicionário de orçamentos mensais, indexado pelo número do mês (`"1"` a `"12"`, como string). Só existe entrada para os meses em que um orçamento foi definido via `budget --month --value`.

### Exportação CSV

Local: `~/expenses.csv`

Gerado sob demanda pelo comando `csv`, com as colunas:

| ID | Description | Amount | Date | Category |
|----|--------------|--------|------|----------|

Reflete o estado das despesas no momento da exportação — não é atualizado automaticamente depois disso.

## Licença

Este projeto está sob a licença MIT. Sinta-se livre para usar, modificar e distribuir.