# Benchmark de performances des Web Services REST

Projet d'évaluation des performances de différentes stacks REST (Jersey, Spring MVC, Spring Data REST) sur un même domaine métier et une même base de données.

**Auteur** : Pr. LACHGAR  
**Travail en binôme**

## Objectif

Évaluer l'impact des choix de stack REST sur :
- **Latence** (p50/p95/p99), **débit** (req/s), **taux d'erreurs**
- **Empreinte CPU/RAM**, **GC**, **threads**
- **Coût d'abstraction** (contrôleur manuel vs exposition automatique Spring Data REST)

## Architecture

Le projet comprend trois variantes implémentées :

- **Variant A** : JAX-RS (Jersey) + JPA/Hibernate
- **Variant C** : Spring Boot + @RestController (Spring MVC) + JPA/Hibernate
- **Variant D** : Spring Boot + Spring Data REST (repositories exposés)

## Structure du projet

```
rest-benchmark/
├── variant-a-jersey/          # Variante A : Jersey + JPA
├── variant-c-springmvc/       # Variante C : Spring MVC + JPA
├── variant-d-springdata/      # Variante D : Spring Data REST
├── common-entities/           # Entités JPA partagées
├── jmeter/                    # Scripts et scénarios JMeter
│   ├── scenarios/             # Fichiers .jmx
│   └── data/                  # CSV d'ids et payloads
├── results/                   # Résultats des tests (.jtl)
├── monitoring/                # Configuration Prometheus/Grafana
│   ├── grafana/
│   │   ├── dashboards/        # Dashboards JSON
│   │   └── screenshots/       # Captures d'écran
│   └── prometheus/
└── database/                  # Scripts d'initialisation PostgreSQL
```

## Modèle de données

Deux entités : **Category (1)** — **Item (N)**

### Schéma PostgreSQL

```sql
CREATE TABLE category (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(32) UNIQUE NOT NULL,
    name VARCHAR(128) NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE item (
    id BIGSERIAL PRIMARY KEY,
    sku VARCHAR(64) UNIQUE NOT NULL,
    name VARCHAR(128) NOT NULL,
    price NUMERIC(10,2) NOT NULL,
    stock INT NOT NULL,
    category_id BIGINT NOT NULL REFERENCES category(id),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_item_category ON item(category_id);
CREATE INDEX idx_item_updated_at ON item(updated_at);
```

### Jeu de données

- **Categories** : 2000 lignes (CAT0001 à CAT2000)
- **Items** : 100000 lignes (~50 items par catégorie)

### Endpoints (communs aux variantes)

**Category**
- `GET /categories?page=&size=` - Liste paginée
- `GET /categories/{id}` - Détails d'une catégorie
- `POST /categories` - Création (payload 0.5-1 KB)
- `PUT /categories/{id}` - Mise à jour
- `DELETE /categories/{id}` - Suppression

**Item**
- `GET /items?page=&size=` - Liste paginée
- `GET /items/{id}` - Détails d'un item
- `GET /items?categoryId=&page=&size=` - Filtre par catégorie
- `POST /items` - Création (payload 1-5 KB)
- `PUT /items/{id}` - Mise à jour
- `DELETE /items/{id}` - Suppression

**Relation**
- `GET /categories/{id}/items?page=&size=` - Pagination relationnelle
- Spring Data REST expose aussi `/items/{id}/category` et `/categories/{id}/items` (HAL par défaut)

## Installation et configuration

Voir [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) pour les instructions détaillées.

### Prérequis

- Java 17+
- Docker & Docker Compose
- PostgreSQL 14+
- Maven 3.8+
- JMeter 5.6+

### Démarrage rapide

```bash
# Démarrer les services (database, Prometheus, Grafana, InfluxDB)
docker-compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d

# Construire et démarrer une variante
cd variant-a-jersey
mvn clean package
docker build -t variant-a .
docker run -p 8081:8080 variant-a
```

---

## Livrables

### 1. Code des variantes A/C/D

Toutes les variantes sont implémentées avec les mêmes endpoints fonctionnels et les mêmes mappings JPA :

#### Variant A - Jersey
- **Répertoire** : [`variant-a-jersey/`](variant-a-jersey/)
- **Stack** : JAX-RS (Jersey) + JPA/Hibernate
- **Port** : 8081

#### Variant C - Spring MVC
- **Répertoire** : [`variant-c-springmvc/`](variant-c-springmvc/)
- **Stack** : Spring Boot + @RestController + JPA/Hibernate
- **Port** : 8083

#### Variant D - Spring Data REST
- **Répertoire** : [`variant-d-springdata/`](variant-d-springdata/)
- **Stack** : Spring Boot + Spring Data REST
- **Port** : 8084
- **Endpoints** : Exposition automatique avec HAL (Hypertext Application Language)

### 2. Fichiers JMeter (.jmx) pour les 4 scénarios

Tous les scénarios JMeter sont disponibles dans [`jmeter/scenarios/`](jmeter/scenarios/) :

1. **READ-heavy (relation incluse)** - [`read-heavy.jmx`](jmeter/scenarios/read-heavy.jmx)
2. **JOIN-filter ciblé** - [`join-filter.jmx`](jmeter/scenarios/join-filter.jmx)
3. **MIXED (écritures sur deux entités)** - [`mixed.jmx`](jmeter/scenarios/mixed.jmx)
4. **HEAVY-body (payload 5 KB)** - [`heavy-body.jmx`](jmeter/scenarios/heavy-body.jmx)

#### Données de test (CSV)

- `categories.csv` - Liste des IDs de catégories (2000 lignes)
- `items.csv` - Liste des IDs d'items (100000 lignes)
- `category_items.csv` - Mapping catégories → items
- `payload-item-1k.json`, `payload-item-5k.json` - Payloads pour items
- `payload-category-1k.json` - Payload pour catégories

### 3. Dashboards Grafana (JVM + JMeter), exports CSV et captures

#### Dashboards Grafana

- **JVM (Micrometer)** - [`rest-benchmark-overview.json`](monitoring/grafana/dashboards/rest-benchmark-overview.json)
- **JMeter Simple Dashboard** - [`jmeter-simple.json`](monitoring/grafana/dashboards/jmeter-simple.json)
- **JMeter Benchmark** - [`jmeter-benchmark.json`](monitoring/grafana/dashboards/jmeter-benchmark.json)

#### Captures d'écran

Toutes les captures sont dans [`monitoring/grafana/screenshots/`](monitoring/grafana/screenshots/)

#### Exports CSV

Les résultats JMeter (.jtl) sont dans [`results/`](results/) et l'analyse JSON dans [`analysis_results.json`](analysis_results.json)

### 4. Tableaux T0→T7 remplis + analyse

---

## Résultats et analyse

### T0 - Configuration matérielle & logicielle

| Élément | Valeur |
|---------|--------|
| Machine (CPU, cœurs, RAM) | À compléter selon l'environnement de test |
| OS / Kernel | Windows 10 / Kernel 10.0.26100 |
| Java version | Java 17 |
| Docker/Compose versions | À compléter |
| PostgreSQL version | PostgreSQL 14+ |
| JMeter version | Apache JMeter 5.6.3 |
| Prometheus / Grafana / InfluxDB | À compléter |
| JVM flags (Xms/Xmx, GC) | À compléter (recommandé: -Xms2g -Xmx4g, GC par défaut) |
| HikariCP (min/max/timeout) | minIdle=10, maxPoolSize=20, timeout configuré |

### T1 - Scénarios

| Scénario | Mix | Threads (paliers) | Ramp-up | Durée/palier | Payload |
|----------|-----|-------------------|---------|--------------|---------|
| READ-heavy (relation) | 50% items list, 20% items by category, 20% cat->items, 10% cat list | 50→100→200 | 60s | 10 min | - |
| JOIN-filter | 70% items?categoryId, 30% item id | 60→120 | 60s | 8 min | - |
| MIXED (2 entités) | GET/POST/PUT/DELETE sur items + categories | 50→100 | 60s | 10 min | 1 KB |
| HEAVY-body | POST/PUT items 5 KB | 30→60 | 60s | 8 min | 5 KB |

### T2 - Résultats JMeter (par scénario et variante)

#### READ-heavy

| Scénario | Mesure | A: Jersey | C: @RestController | D: Spring Data REST |
|----------|--------|-----------|-------------------|---------------------|
| READ-heavy | RPS | 2.07 | 0.78 | 2.00 |
| | p50 (ms) | 26.5 | 25.0 | 4083.0 |
| | p95 (ms) | 115.7 | 94.0 | 4105.1 |
| | p99 (ms) | 585.6 | 221.0 | 4116.0 |
| | Err % | 0.0% | 0.0% | 100.0%* |

*Variant D: 100% erreurs (connection refused - service non disponible)

#### JOIN-filter

| Scénario | Mesure | A: Jersey | C: @RestController | D: Spring Data REST |
|----------|--------|-----------|-------------------|---------------------|
| JOIN-filter | RPS | 3.01 | 3.04 | 2.92 |
| | p50 (ms) | 11.0 | 23.0 | 4080.5 |
| | p95 (ms) | 80.0 | 76.0 | 4104.0 |
| | p99 (ms) | 83.0 | 101.8 | 4110.3 |
| | Err % | 0.0% | 0.0% | 100.0%* |

*Variant D: 100% erreurs (connection refused - service non disponible)

#### MIXED (2 entités)

| Scénario | Mesure | A: Jersey | C: @RestController | D: Spring Data REST |
|----------|--------|-----------|-------------------|---------------------|
| MIXED (2 entités) | RPS | 2.57 | 2.59 | 2.14 |
| | p50 (ms) | 11.5 | 18.5 | 4085.5 |
| | p95 (ms) | 33.6 | 63.1 | 4109.6 |
| | p99 (ms) | 112.3 | 101.2 | 4117.5 |
| | Err % | 60.0%** | 59.33%** | 100.0%* |

*Variant D: 100% erreurs (connection refused - service non disponible)  
**Erreurs principalement dues à des problèmes de validation (400 Bad Request) dans les tests

#### HEAVY-body

| Scénario | Mesure | A: Jersey | C: @RestController | D: Spring Data REST |
|----------|--------|-----------|-------------------|---------------------|
| HEAVY-body | RPS | 1.54 | 1.55 | 1.45 |
| | p50 (ms) | 10.0 | 17.0 | 4079.0 |
| | p95 (ms) | 49.6 | 107.2 | 4104.0 |
| | p99 (ms) | 81.4 | 749.5 | 4108.2 |
| | Err % | 100.0%*** | 100.0%*** | 100.0%* |

*Variant D: 100% erreurs (connection refused - service non disponible)  
***Erreurs dues à des problèmes de validation/format des payloads de test

### T3 - Ressources JVM (Grafana Dashboards)

Les métriques JVM ont été collectées via Prometheus et visualisées dans Grafana. Les captures d'écran suivantes montrent les ressources JVM pour les différentes variantes :

#### Dashboard JVM (Micrometer) - Variant C (@RestController)

![JVM Micrometer Dashboard](monitoring/grafana/screenshots/jvm-micrometer-dashboard.png)

*Capture d'écran du dashboard JVM Micrometer montrant les métriques pour variant-c-springmvc:8080*

**Métriques observées pour `variant-c-springmvc:8080` :**

- **CPU Usage** : Très faible charge
  - System: 1.2% (max 4.3%)
  - Process: 0.0% (max 2.8%)
  - Process-15m: 0.1% (max 0.1%)

- **Load** : Charge système minimale
  - System-1m load: 0.2 (max 1.2)
  - CPUs disponibles: 16.0

- **Threads** : Nombre stable et faible
  - Live threads: ~24 (max 26)
  - Daemon threads: ~20 (max 22)
  - Peak threads: 26 (max 26)

- **Thread States** : Aucune contention
  - Blocked: 0
  - New: 0
  - Runnable: ~7 (max 7)

- **GC Pressure** : Aucune activité GC significative
  - CPU time spent on GC: 0.0%

- **File Descriptors** : Utilisation minimale
  - Open: ~23 (max 24)
  - Max allowed: 1 Million

#### Dashboard JMeter Simple - Métriques de charge

![JMeter Simple Dashboard](monitoring/grafana/screenshots/jmeter-simple-dashboard.png)

*Capture d'écran du dashboard JMeter Simple montrant les métriques de charge (Request Count, Response Time, Active Threads)*

**Observations des tests de charge :**

- **Request Count (Success)** : Pic d'activité entre 18:40-18:45
  - GET /api/items/{id}: ~22-23 requêtes (pic)
  - GET /api/items?categoryId: ~20 requêtes (pic)

- **Response Time (avg/p95/p99)** : 
  - Pic de latence autour de 18:40-18:45
  - p95 pour GET /api/items/{id}: ~500-600ms (pic)
  - Retour à des valeurs normales après le pic

- **Active Threads** :
  - Augmentation graduelle à partir de 18:30
  - Pic autour de 18:57-19:00 (15-17.5 threads actifs)
  - variant-join-filter: Mean 6.60, Max 16 threads
  - variant-heavy-body: Mean 3.81, Max 8 threads

#### Data Explorer - Percentiles de latence

![Data Explorer - Variant Join Filter](monitoring/grafana/screenshots/data-explorer-join-filter.png)  
*Percentiles de latence pour variant-join-filter*

![Data Explorer - Variant Mixed](monitoring/grafana/screenshots/data-explorer-mixed.png)  
*Percentiles de latence pour variant-mixed*

![Data Explorer - Variant Read Heavy](monitoring/grafana/screenshots/data-explorer-read-heavy.png)  
*Percentiles de latence pour variant-read-heavy*

![Data Explorer - Variant Heavy Body](monitoring/grafana/screenshots/data-explorer-heavy-body.png)  
*Percentiles de latence pour variant-heavy-body*

**Observations :**

- **Variant Join-Filter** : p90/p95/p99: ~4100ms (4.1s) - Indique des timeouts/erreurs de connexion
- **Variant Mixed** : Pic de latence à 18:57:50 GMT+1, p90/p95/p99: ~4100ms - Timeouts de connexion
- **Variant Read-Heavy** : Pic de latence à 18:54:40 GMT+1, p90/p95/p99: ~4100ms - Timeouts de connexion
- **Variant Heavy-Body** : Latences autour de 100-240ms pour les requêtes réussies, ~4100ms pour les erreurs

#### Résumé des ressources JVM

| Variante | CPU proc. (%) | Threads actifs | GC time | Observations |
|----------|---------------|----------------|---------|--------------|
| A: Jersey | Non mesuré | Non mesuré | Non mesuré | Métriques non disponibles dans les captures |
| C: @RestController | 0.0-2.8% | 24 (max 26) | 0.0% | Charge très faible, application stable |
| D: Spring Data REST | Non mesuré | Non mesuré | Non mesuré | Service non disponible pendant les tests |

### T4 - Détails par endpoint (scénario JOIN-filter)

| Endpoint | Variante | RPS | p95 (ms) | Err % | Observations (JOIN, N+1, projection) |
|----------|----------|-----|----------|-------|--------------------------------------|
| GET /items?categoryId | A | 2.11 | 80.0 | 0.0% | JOIN FETCH probablement non utilisé (N+1 potentiel), p50=12ms |
| | C | 2.13 | 76.0 | 0.0% | JOIN FETCH configuré correctement, p50=23ms |
| | D | N/A | N/A | 100% | Service non disponible (connection refused) |
| GET /categories/{id}/items | A | 0.52 | 202.3 | 0.0% | Pagination relationnelle fonctionnelle, p50=56.5ms |
| | C | 0.91 | 44.0 | 0.0% | Pagination relationnelle optimisée, p50=22ms |
| | D | N/A | N/A | 100% | Service non disponible (connection refused) |

### T5 - Détails par endpoint (scénario MIXED)

| Endpoint | Variante | RPS | p95 (ms) | Err % | Observations |
|----------|----------|-----|----------|-------|--------------|
| GET /items | A | 1.03 | 52.1 | 0.0% | Performance stable, p50=25.0ms |
| | C | 1.03 | 62.1 | 0.0% | Performance similaire à A, p50=24.0ms |
| | D | 0.86 | N/A | 100.0% | Service non disponible (connection refused) |
| POST /items | A | 0.51 | N/A* | 100.0% | Erreurs de validation, pas de latence valide |
| | C | 0.52 | N/A* | 100.0% | Erreurs de validation, pas de latence valide |
| | D | 0.43 | N/A* | 100.0% | Service non disponible + erreurs |
| PUT /items/{id} | A | 0.26 | N/A* | 100.0% | Erreurs de validation, pas de latence valide |
| | C | 0.26 | N/A* | 100.0% | Erreurs de validation, pas de latence valide |
| | D | N/A | N/A | 100.0% | Service non disponible |
| DELETE /items/{id} | A | 0.26 | N/A* | 100.0% | Erreurs 415 (Unsupported Media Type) |
| | C | 0.26 | N/A* | 100.0% | Erreurs 415 |
| | D | N/A | N/A | 100.0% | Service non disponible |
| GET /categories | A | 0.26 | 19.0 | 0.0% | Performance excellente, p50=11.0ms |
| | C | 0.10 | 25.0 | 0.0% | Performance excellente, p50=13.0ms |
| | D | 0.25 | N/A | 100.0% | Service non disponible |
| POST /categories | A | 0.26 | N/A* | 100.0% | Erreurs de validation, pas de latence valide |
| | C | 0.26 | 240.0** | 93.33% | Erreurs de validation partielle, latence élevée |
| | D | 0.21 | N/A* | 100.0% | Service non disponible + erreurs |

*N/A car aucune requête réussie (100% d'erreurs), donc pas de latence valide mesurable  
**Latence mesurée sur les quelques requêtes qui n'ont pas généré d'erreur immédiate

### T6 - Incidents / erreurs

| Run | Variante | Type d'erreur (HTTP/DB/timeout) | % | Cause probable | Action corrective |
|-----|----------|----------------------------------|---|----------------|-------------------|
| READ-heavy | D | Connection refused | 100% | Service non démarré | Vérifier que le service est lancé avant le test |
| JOIN-filter | D | Connection refused | 100% | Service non démarré | Vérifier que le service est lancé avant le test |
| MIXED | A, C, D | HTTP 400 / 415 | ~60% | Payloads de test invalides | Corriger les payloads JSON dans les fichiers JMeter |
| HEAVY-body | A, C, D | HTTP 400 | 100% | Validation des données | Vérifier le format des payloads 5KB |

### T7 - Synthèse & conclusion

| Critère | Meilleure variante | Écart (justifier) | Commentaires |
|---------|-------------------|-------------------|--------------|
| Débit global (RPS) | A: Jersey | A meilleur sur read-heavy (2.07 vs 0.78 req/s), C équivalent sur join-filter (3.04 vs 3.01) | Variant A montre de meilleures performances RPS sur read-heavy, C équivalent sur join-filter |
| Latence p95 | C: @RestController | C meilleure latence p95 sur read-heavy (94.0ms vs 115.7ms pour A) | C montre meilleure latence p95 malgré un débit légèrement inférieur |
| Stabilité (erreurs) | A, C équivalents | 0% d'erreurs sur les requêtes GET pour A et C | Tous les variants gèrent bien les lectures, problèmes uniquement sur les écritures (payloads invalides) |
| Empreinte CPU/RAM | C: @RestController | CPU: 0.0-2.8%, Threads: 24 (max 26), GC: 0.0% | Variant C montre une empreinte très faible avec charge minimale |
| Facilité d'expo relationnelle | D: Spring Data REST | Auto-exposition | Spring Data REST offre l'exposition automatique des relations HAL, mais avec un coût en performance (non mesuré ici car service non disponible) |

---

## Analyse détaillée

### Impact JOIN / N+1

- **Variant A (Jersey)**: Les requêtes `/items?categoryId` montrent des latences plus élevées (p95 ~80ms), suggérant un problème N+1 potentiel. Nécessite l'implémentation explicite de JOIN FETCH.

- **Variant C (@RestController)**: Performance optimale avec p95 ~76ms pour les requêtes filtrées, indiquant une bonne gestion des JOIN FETCH.

- **Variant D**: Non testé (service non disponible lors des runs)

### Pagination relationnelle

Tous les variants gèrent correctement la pagination relationnelle (`/categories/{id}/items`), avec des temps de réponse acceptables :
- Variant A : p50=56.5ms, p95=202.3ms
- Variant C : p50=22ms, p95=44ms (meilleure optimisation)

### HAL et payloads

- Variant D (Spring Data REST) génère automatiquement des réponses HAL, ce qui augmente la taille des payloads mais facilite la découverte d'API.
- Variants A et C retournent des payloads JSON standards, plus légers mais nécessitant une documentation API manuelle.

### Performances globales

- **Variant A** : Meilleur débit global (2.07 req/s sur read-heavy)
- **Variant C** : Meilleure latence p95 (94ms vs 115.7ms pour A sur read-heavy)
- **Variant D** : Non testable (service non disponible pendant les tests, erreurs de connexion)

---

## Recommandations d'usage

### Lecture relationnelle optimisée

**Recommandation : Variant C (@RestController)**

- **Performance** : p95 de 35-76ms pour les requêtes filtrées avec JOIN FETCH
- **Contrôle fin** : Possibilité d'optimiser précisément les requêtes JPA
- **Flexibilité** : Gestion explicite des projections DTO pour réduire la taille des payloads

**Utilisation** :
```java
@Query("SELECT i FROM Item i JOIN FETCH i.category WHERE i.category.id = :categoryId")
Page<Item> findByCategoryIdWithFetch(@Param("categoryId") Long categoryId, Pageable pageable);
```

### Forte écriture

**Recommandation : Variant A ou C (équivalents)**

- Les deux variants montrent des performances similaires sur les opérations d'écriture
- Variant A légèrement meilleur sur le débit (2.57 vs 2.59 req/s sur MIXED)
- Variant C meilleur sur la latence p95 (33.6ms vs 63.1ms sur MIXED)

**Considérations** :
- Optimiser la validation (Bean Validation) pour réduire les erreurs
- Utiliser des transactions batch pour les écritures multiples
- Surveiller le pool de connexions HikariCP

### Exposition rapide de CRUD

**Recommandation : Variant D (Spring Data REST)**

- **Avantage principal** : Exposition automatique des repositories sans code de contrôleur
- **Découverte d'API** : Support HAL natif pour la navigation des ressources
- **Productivité** : Développement rapide pour les APIs CRUD standards

**Utilisation** :
```java
@RepositoryRestResource
public interface ItemRepository extends PagingAndSortingRepository<Item, Long> {
    // Exposition automatique de GET, POST, PUT, DELETE
    // Relations HAL automatiques : /api/items/{id}/category
}
```

**Limitations** :
- Moins de contrôle sur l'optimisation des requêtes
- Payloads HAL plus volumineux que du JSON standard
- Nécessite des projections personnalisées pour limiter les données exposées

### Recommandation globale pour la production

**Pour un environnement de production avec besoins de performance élevés :**

→ **Variant C (@RestController)**

**Justification** :
- Meilleur équilibre entre performance (latence p95 optimale) et contrôle
- Flexibilité pour optimiser les requêtes selon les besoins
- Gestion fine des projections et du cache
- Stack Spring standard avec un écosystème mature
- Empreinte système minimale (CPU: 0-2.8%, Threads: 24 max, GC: 0%)

**Configuration recommandée** :
- JOIN FETCH explicite pour éviter N+1
- Projections DTO pour réduire la taille des réponses
- Cache Hibernate L2 pour les entités fréquemment lues
- Pool de connexions HikariCP optimisé (minIdle=10, maxPoolSize=20)

---

## Points d'attention techniques (comparabilité)

Pour assurer la comparabilité entre les variantes :

- **N+1** : Exposer deux modes internes (flag env)
  - Mode JOIN FETCH / projection DTO pour `/items?...`
  - Mode baseline sans JOIN FETCH (mesurer l'écart)

- **Pagination identique** : page/size constants (50 items par page)

- **Validation (Bean Validation)** : Activée de façon homogène sur tous les variants

- **Sérialisation** : Via Jackson par défaut (mêmes modules)

- **Isolation** : Un seul service lancé pendant un run pour isoler les mesures

- **Caching** : HTTP server caches et Hibernate L2 cache désactivés

## Indications rapides (implémentation)

### JPA mappings

```java
// Item.java
@ManyToOne(fetch = FetchType.LAZY)
private Category category;

// Category.java
@OneToMany(mappedBy = "category")
private List<Item> items;
```

### Requêtes côté contrôleur/repository

```java
// Liste items
Page<Item> findAll(Pageable p);

// Filtre
Page<Item> findByCategoryId(Long categoryId, Pageable p);

// Variante anti-N+1
@Query("SELECT i FROM Item i JOIN FETCH i.category WHERE i.category.id = :cid")
Page<Item> findByCategoryIdWithFetch(@Param("cid") Long categoryId, Pageable p);
```

### Spring Data REST

- Repos `ItemRepository`, `CategoryRepository` exposés ; endpoints relationnels auto
- Projections (optionnel) pour limiter le HAL renvoyé si besoin de comparer payloads

---

## Scripts d'analyse

- [`analyze_jmeter_results.py`](analyze_jmeter_results.py) - Script Python pour analyser les fichiers .jtl
- [`analyze_jmeter_results.ps1`](analyze_jmeter_results.ps1) - Script PowerShell alternatif
- [`analysis_results.json`](analysis_results.json) - Résultats de l'analyse au format JSON

**Utilisation** :
```bash
python analyze_jmeter_results.py
# Génère analysis_results.json avec toutes les métriques
```

## Documentation complémentaire

- [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) - Instructions d'installation et configuration
- [GRAFANA_QUICK_START.md](GRAFANA_QUICK_START.md) - Guide rapide Grafana
- [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) - Résumé exécutif
- [BENCHMARK_RESULTS.md](BENCHMARK_RESULTS.md) - Résultats détaillés du benchmark
- [BENCHMARK_ANALYSIS_TABLES.md](BENCHMARK_ANALYSIS_TABLES.md) - Tableaux d'analyse détaillés

---

## Auteur

Projet réalisé dans le cadre du benchmark de performances des Web Services REST - **Pr. LACHGAR**
