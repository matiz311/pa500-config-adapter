# Risorse esterne

Strumenti esterni e repository pubbliche che gli agenti AI usano per gestire le richieste in questa repository. Chat e agenti configurati in modo diverso partono da qui, così lavorano con le stesse risorse.

## Regole

1. Prima di iniziare usa le risorse di riferimento e, per richieste simili, quelle già registrate.
2. Per ogni richiesta che modifica la repository aggiungi una riga in fondo al registro, nella stessa PR o nello stesso commit. Per attività ripetute con le stesse risorse basta la prima riga: aggiungine un'altra quando le risorse cambiano.
3. Dichiara anche ciò che arriva dalla tua configurazione: istruzioni personali, memoria, skill, plugin, connettori, server MCP. Gli altri agenti non possono vederlo.
4. Se usi una risorsa diversa da quelle di riferimento, scrivi il motivo. Diventa di riferimento solo con l'approvazione del proprietario.
5. Se non puoi scrivere nella repository, o la richiesta non la modifica, riporta la stessa riga nella risposta in chat.
6. Non inserire credenziali, dati personali o dati di clienti. Nelle repository pubbliche non citare repository private.

## Risorse di riferimento

Nessuna risorsa indicata dal proprietario.

## Registro delle richieste

In caso di conflitto Git tra due PR si tengono tutte le righe.

| Data | Agente | Richiesta | Strumenti esterni | Repository pubbliche | Uso e scostamenti |
|---|---|---|---|---|---|
| 2026-12-22 | Claude Code (cloud) | Introdurre questo registro, su richiesta del proprietario | API di GitHub tramite `gh` | Nessuna | Lettura di file e PR aperte, apertura della PR |

Git, editor e shell non contano come strumenti esterni. Le librerie del progetto restano nei file delle dipendenze.
