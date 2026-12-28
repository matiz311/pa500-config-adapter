# Risorse esterne

Strumenti esterni e repository pubbliche che gli agenti AI usano per gestire le richieste in questa repository. Chat e agenti configurati in modo diverso partono da qui, così lavorano con le stesse risorse.

## Regole

1. Prima di iniziare usa le risorse di riferimento e, per richieste simili, quelle già registrate.
2. Per ogni richiesta che modifica la repository aggiungi un file in `docs/risorse-esterne/`, nella stessa PR o nello stesso commit, senza modificare quelli delle altre richieste. Per attività ripetute con le stesse risorse basta il primo file: aggiungine un altro quando le risorse cambiano.
3. Dichiara anche ciò che arriva dalla tua configurazione: istruzioni personali, memoria, skill, plugin, connettori, server MCP. Gli altri agenti non possono vederlo. Bastano i nomi: non copiare il contenuto di istruzioni o memoria.
4. Se usi una risorsa diversa da quelle di riferimento, scrivi il motivo. Diventa di riferimento solo con l'approvazione del proprietario.
5. Se non puoi scrivere nella repository, o la richiesta non la modifica, riporta le stesse voci nella risposta in chat.
6. Non inserire credenziali, dati personali o dati di clienti. Nelle repository pubbliche non citare repository private.

## Risorse di riferimento

Nessuna risorsa indicata dal proprietario.

## Registro delle richieste

Ogni richiesta ha un suo file in [docs/risorse-esterne/](risorse-esterne/), così due PR aperte insieme non vanno in conflitto. Il nome è `AAAA-MM-GG-agente-argomento.md`, per esempio `2026-12-27-claude-registro-per-file.md`. Il contenuto segue questo modello:

```markdown
# <richiesta in una frase, con link a issue o PR>

- **Data:** AAAA-MM-GG
- **Agente:** <prodotto e ambiente, es. ChatGPT web>
- **Strumenti esterni:** <MCP, connettori, plugin, skill, CLI, API, siti; oppure Nessuno>
- **Repository pubbliche:** <URL e commit o tag; oppure Nessuna>
- **Uso e scostamenti:** <a cosa sono serviti; motivo se diversi dal riferimento>
```

Git, editor e shell non contano come strumenti esterni. Le librerie del progetto restano nei file delle dipendenze.
