# Installation pas à pas

Cette première version cible exclusivement la **RG40XX H sous KNULLI Scarab du 11 mai 2026**. L’installation publique complète est encore une candidate à tester : consulter [VALIDATION.md](VALIDATION.md) avant de la proposer comme version stable.

## Préparer les cartes

Démarre d’abord KNULLI normalement avec ses deux cartes. Configure le stockage des jeux sur la seconde carte depuis KNULLI, puis éteins complètement la console. Le logiciel ne crée pas les partitions et ne formate rien. La carte JEUX doit déjà contenir `roms` et `system` et être lisible sur l’ordinateur.

Télécharge le paquet de ton système dans les Releases et décompresse-le entièrement. Sur Mac, ouvre **KNULLI Switch Home.app**. Si le système demande l’autorisation d’ouvrir une application non notarifiée, utilise la procédure normale « Ouvrir » / « Ouvrir quand même » après avoir vérifié la provenance du paquet. Ne désactive pas les protections du système globalement. Sur Windows, lance l’exécutable du dossier extrait ; sur Linux, lance le binaire du dossier extrait.

L’application ouvre une page sur `127.0.0.1`. Aucune installation à distance n’est possible. Garde l’application ouverte pendant les copies.

## Carte OS

1. Branche la carte OS et ouvre **Le menu**.
2. Sélectionne sa partition KNULLI dans la liste. Le nom de volume et l’UUID peuvent être différents de ceux d’un autre utilisateur : aucun identifiant de la console du créateur n’est requis.
3. Clique sur **Installer le menu**. Le contrôle complet de l’image KNULLI peut prendre plusieurs minutes.
4. Attends « Terminé ». Le programme original est extrait de ta carte ; le nouveau menu et un lanceur de secours sont copiés. Le hook n’est activé qu’en dernier.
5. Clique sur **Éjecter cette carte**, ou utilise l’éjection du système si elle n’est pas proposée automatiquement.

Si un `boot-custom.sh` ou un dossier `switch-home` existe déjà, l’assistant s’arrête. Il ne fusionne pas un script de démarrage inconnu.

## Carte JEUX

1. Branche la carte JEUX, ouvre **Le thème** et actualise la détection.
2. Clique sur **Installer le thème**. Le thème est placé dans un dossier distinct et les réglages d’accueil sont sauvegardés avant modification.
3. Ouvre **Les jaquettes**, choisis la carte et clique sur **Analyser les jeux**.
4. Prépare les images tout de suite ou plus tard. Les jeux n’ont pas besoin d’une jaquette pour démarrer.
5. Éjecte la carte. Console éteinte, remets OS dans TF1 et JEUX dans TF2.

## Première utilisation

Le carrousel propose jusqu’à 12 jeux récents. Sa dernière tuile ouvre la bibliothèque complète. La barre du bas ouvre les paramètres et la confirmation d’arrêt. **Start** ouvre aussi les paramètres. Les outils tels que PortMaster et les lanceurs d’émulateurs arrivent après les jeux dans la bibliothèque et sont exclus du carrousel récent.

Les pages de paramètres gardent les fonctions KNULLI natives. Les rubriques, options imbriquées, choix et dialogues partagent le nouvel habillage. Les options propres à certains matériels apparaissent selon les capacités de la console.

## Restauration

Les sauvegardes restent dans **Documents/KNULLI Switch Home/Backups** sur cet ordinateur. Conserve ce dossier. Pour annuler une opération, branche la même carte, ouvre **Restaurer**, sélectionne sa sauvegarde et clique sur **Restaurer cette opération**.

Pour les jaquettes modifiées plusieurs fois, annule les opérations de la plus récente à la plus ancienne. Les fichiers modifiés après installation ne sont pas écrasés aveuglément : l’assistant s’arrête et laisse les sauvegardes disponibles. Les champs XML restaurés sont fusionnés avec la liste actuelle afin de conserver les statistiques de jeu récentes.

Secours manuel du menu natif : console éteinte, créer un fichier vide `switch-home/DISABLED` sur la partition OS. Le lanceur reviendra au programme original conservé sur la carte. [Dépannage](TROUBLESHOOTING.md).

Le paquet Mac préparé localement pour cette candidate vise **Apple Silicon (ARM64)**. Aucun paquet Mac Intel, Windows ou Linux n’a encore été validé localement.
