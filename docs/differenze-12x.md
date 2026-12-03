# Cosa cambia nella config da una release precedente alla 12.1

Elenco dei cambi che toccano una configurazione esportata da PAN-OS 10.x o 11.x e caricata su un firewall 12.1, con la fonte di ciascuno e come lo gestisce lo strumento.

PAN-OS applica le proprie migrazioni anche a una config **caricata da file**, in base alla versione dichiarata nell'XML: nel caso di compatibilità coperto dai test, gli IKE gateway di una sorgente 10.2 senza versione ricevono `ikev1` esplicito. Per questo lo strumento **non modifica** gli attributi `version` e `detail-version` della sorgente. Le regole di versione dello strumento producono lo stesso risultato in anticipo, così il report mostra cosa cambierà, ma non sostituiscono le migrazioni di PAN-OS.

## Cambi che modificano la config

| Release | Cambio | Effetto su una config vecchia | Cosa fa lo strumento | Fonte |
|---|---|---|---|---|
| 10.2 → 12.1.2 | Advanced Routing Engine; sui PA-500 è l'unico motore | `network/virtual-router` non è accettato, il commit fallisce con `Disabling advanced routing is not allowed on this platform` | Converte i virtual router in logical router, imposta `advance-routing` a `yes` (regola «Advanced Routing») | [Enable Advanced Routing][are], [LIVEcommunity][live] |
| 10.2+ | Nomi delle static route: nel motore legacy ammettono spazi, nell'Advanced Routing no | Una route con uno spazio nel nome non è valida nel logical router | Sostituisce gli spazi con `_`, per esempio `rotta laboratorio` → `rotta_laboratorio` (esempio inventato). I punti nei nomi non vengono modificati: verificare il risultato con `validate full` | [Create a Static Route (ARE)][sr-are], [Static Routes (legacy)][sr-vr] |
| 10.2 | URL Filtering: l'Inline ML della 10.1 diventa Inline Categorization | `mlav-engine-urlbased-enabled` non esiste più nei profili URL Filtering; al suo posto `local-inline-cat` e `cloud-inline-cat` | Toglie l'elemento da ogni profilo e lascia a PAN-OS i default della Inline Categorization. Se l'Inline ML era attiva (azione diversa da `allow`) chiede di verificare la Inline Categorization: quella cloud richiede Advanced URL Filtering, quella locale una licenza URL Filtering legacy. `mlav-category-exception` esiste ancora e resta | [Configure Inline Categorization][inlinecat], schema di [pan-os-codegen][codegen] |
| 10.2+ | Path monitoring HA con Advanced Routing | `path-group/virtual-router` va sostituito da `path-group/logical-router` | Sposta le entry, struttura invariata (`destination-ip-group`) | [HA Link and Path Monitoring][pathmon], test sintetici ARE |
| 11.1 | SSL/TLS service profile: aggiunto TLS 1.3 | Con versione massima «Max» l'upgrade ufficiale imposta TLSv1.2; una config caricata da file con «Max» abiliterebbe TLS 1.3 | Se la sorgente è < 11.1, `max-version` «Max» o assente diventa `tls1-2` | [Upgrade considerations][upg] |
| 11.1 | Cifrario ChaCha20-Poly1305 nei profili SSL/TLS | Il vecchio `enc-algo-chacha20-poly1305` fa fallire il commit («unexpected here»); nelle config 12.x l'elemento è `enc-algo-aes-chacha20-poly1305` | Rinomina e segnala da verificare. Nei decryption profile il nome non cambia e non viene toccato | [Upgrade considerations][upg], test sintetici 12.1 |
| 11.2 | Versione IKE predefinita: da IKEv1 a IKEv2 | Un IKE gateway senza `protocol/version` passa a IKEv2 e la VPN con un peer IKEv1 non si stabilisce | Se la sorgente è < 11.2, imposta `protocol/version` = `ikev1` sui gateway che non la indicano | [Changes to default behavior 11.2][cdb112], [12.1][cdb121] |

## Cambi di comportamento da verificare

| Release | Cambio | Cosa fa lo strumento | Fonte |
|---|---|---|---|
| 11.1.1 | Authentication sequence: «Exit the sequence on failed authentication» non dipende più da «Use domain to determine authentication profile» | Segnala le sequenze se la sorgente è < 11.1.1 | [Upgrade considerations][upg] |
| 11.2.0 | Con Advanced Routing, multicast non supportato e BGP dampening non applicato (solo 11.2.0) | Multicast e dampening finiscono nel report come attività manuali | [Upgrade considerations][upg] |
| 12.1 | TLS 1.3 in SSL Forward Proxy solo con X25519, X448, secp256r1, secp384r1, secp521r1 | Segnala i decryption profile con forward proxy e TLS 1.3 se la sorgente è < 12.1 | [Changes to default behavior 12.1][cdb121] |
| 12.1 | Il caricamento di una config salvata chiede conferma; un caricamento parziale può essere interrotto | Nota nella scheda «Caricamento» | [Changes to default behavior 12.1][cdb121] |
| Tutte | EDL predefinite di Palo Alto (`panw-bulletproof-ip-list`, `panw-highrisk-ip-list`, `panw-known-ip-list`, `panw-torexit-ip-list`): arrivano con i contenuti dinamici. Su un PA-500 appena inizializzato non esistono finché non si attiva la licenza Threat Prevention e si installano Applications and Threats e poi Antivirus | Segnala le regole che le usano, senza toccarle. Con l'errore di commit `'panw-…' is not a valid reference`, il passo 4 suggerisce di installare i contenuti invece di togliere la regola | [External Dynamic Lists][edl], [LIVEcommunity][edl-live] |
| 12.1 | Password del maintenance mode da cambiare, il seriale non vale più | Nessuna: non è nella config | [Changes to default behavior 12.1][cdb121] |
| 12.1 | Per i VPN cluster restano solo IKEv2; spariscono «IKEv1 only» e «IKEv2 preferred» | Nessuna: i PA-500 non hanno VPN cluster. Sui gateway normali `ikev2-preferred` resta valido (presente in un export 12.1.7) | [Changes to default behavior 12.1][cdb121] |

## Struttura ARE coperta dai test

`test/pa550-are-funzionante.xml` è un esempio sintetico per verificare:

- `deviceconfig/setting/advance-routing` a `yes` e assenza di `network/virtual-router`;
- logical router con VRF `default`, distanze amministrative ARE e protocolli disattivati;
- static route con `bfd/profile` a `None`, con o senza next hop e interfaccia;
- path group HA `logical-router` con `destination-ip-group`;
- import delle sole interfacce nelle configurazioni single-vsys.

Gli elementi del logical router sono verificati contro gli schemi di [pan-os-codegen][codegen].

## Esempi di migrazione 10.2 → 12.1

La coppia `test/schema/prima-10.2.xml` e `dopo-12.1.xml` è scritta da zero, con nomi inventati e indirizzi RFC 5737. Il risultato atteso è scritto a mano, indipendentemente dal convertitore. Non riproduce topologie, regole o numerazione delle reti dei clienti.

`test/test_schema_migrazione.py` verifica:

- destinazione, next hop, metrica e presenza dell'interfaccia delle route;
- rimozione di `route-table/unicast` e spazi nei nomi;
- omissione della distanza OSPF interna legacy al default;
- versione IKE esplicita solo dove mancava;
- passaggio invariato della configurazione sintetica 12.1.

Un'aggiunta sintetica nel risultato atteso esercita l'esclusione delle modifiche esterne alla conversione. `test/test_migrazione_102.py` copre anche protocolli spenti e collisioni dopo la rinomina delle route.

Per la mappatura delle porte, verificare sempre zone, route, NAT, DHCP e DNS proxy dopo la conversione: i riferimenti alle interfacce devono essere aggiornati coerentemente. Il passaggio da una porta fisica a una sub-interfaccia di aggregata resta un limite tracciato nella issue #17.

## Esempi di migrazione 10.1 → 12.1

`test/test_migrazione_101.py` usa dati sintetici per verificare:

- rimozione di `mlav-engine-urlbased-enabled` e conservazione di `mlav-category-exception`;
- segnalazione delle EDL predefinite mancanti, conservando le regole;
- conservazione dell'account di sistema `__telemetryuser` e di `password-complexity` dalla destinazione;
- rimozione dei marcatori candidate `admin`, `dirtyId`, `time` e dei nodi `deleted`.

Per i caricamenti parziali usare il file convertito e verificare l'eventuale virtual router legacy residuo. Le impostazioni non sincronizzate dall'HA vanno controllate su ciascun nodo, secondo [Reference: HA Synchronization][hasync]. Il comportamento dell'account di sistema è descritto in [__telemetryuser System Account][telemetry].

## Dati ammessi nel repository

Le configurazioni pubblicate sono esempi sintetici. Gli export reali, anche con nomi e indirizzi sostituiti, restano fuori dal repository: struttura, conteggi, VLAN, porte e parte della numerazione possono ancora descrivere una rete reale. `tools/anonimizza.py` può aiutare l'analisi locale, ma il suo output non è una garanzia di anonimato né un file da pubblicare. Per aggiungere una regressione, ricostruire da zero il caso minimo e il risultato atteso.

## Novità che una config vecchia non ha

Nel confronto tra formati PAN-OS 12.1 e gli schemi di pan-os-codegen (allineati alla 11.0) risultano nuovi, e quindi assenti nelle config precedenti, senza bisogno di conversione: IKEv2 post-quantum (`pq-kem`, `pq-ppk`, `pq-qkd`) e `ikev2-fragment`; `encrypted-dns` nel DNS proxy; `gp-gw-dhcp` nel gateway GlobalProtect; `use-default-browser` nel portale; `tls1-3` e `enc-algo-aes-chacha20-poly1305` nei profili SSL/TLS; `ipv6-enable` nelle impostazioni SD-WAN delle aggregate.

## Limiti

Il confronto con gli schemi trova gli elementi **aggiunti** dopo la 11.0, non quelli **rimossi o rinominati**: per quelli servono le note di rilascio, un confronto locale del formato legacy (senza pubblicare export) e gli errori di validate sul PA-500, che il passo 4 della pagina trasforma in regole.

[are]: https://docs.paloaltonetworks.com/ngfw/networking/advanced-routing/enable-advanced-routing
[live]: https://live.paloaltonetworks.com/t5/next-generation-firewall/migration-problem-from-pa220-to-pa540-virtual-router/td-p/1247661
[pathmon]: https://docs.paloaltonetworks.com/pan-os/11-2/pan-os-web-interface-help/device/device-high-availability/ha-link-and-path-monitoring
[upg]: https://docs.paloaltonetworks.com/pan-os/11-1/pan-os-upgrade/upgrade-pan-os/upgradedowngrade-considerations
[cdb112]: https://docs.paloaltonetworks.com/pan-os/11-2/pan-os-release-notes/changes-to-default-behavior/changes-to-default-behavior-in-pan-os-11-2
[cdb121]: https://docs.paloaltonetworks.com/ngfw/release-notes/12-1/changes-to-default-behavior/changes-to-default-behavior-in-pan-os-12-1
[codegen]: https://github.com/PaloAltoNetworks/pan-os-codegen
[inlinecat]: https://docs.paloaltonetworks.com/pan-os/10-2/pan-os-admin/url-filtering/configure-url-filtering-inline-ml
[edl]: https://docs.paloaltonetworks.com/network-security/security-policy/objects/external-dynamic-lists
[edl-live]: https://live.paloaltonetworks.com/t5/general-topics/paloalto-predefined-ip-lists-not-appearing/td-p/579833
[hasync]: https://docs.paloaltonetworks.com/pan-os/10-1/pan-os-admin/high-availability/reference-ha-synchronization/what-settings-dont-sync-in-activepassive-ha
[telemetry]: https://docs.paloaltonetworks.com/ngfw/administration/device-telemetry/telemetryuser-system-account
[sr-are]: https://docs.paloaltonetworks.com/pan-os/10-2/pan-os-networking-admin/advanced-routing/create-a-static-route
[sr-vr]: https://docs.paloaltonetworks.com/pan-os/11-0/pan-os-web-interface-help/network/network-virtual-routers/static-routes
