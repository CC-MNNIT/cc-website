+++
title = "System Design Roadmap"
description = "A practical guide to designing backends that scale and survive failure: estimation, databases, caching, networking, APIs, messaging, distributed data, coordination, reliability, architecture, low-level design, and the HLD/LLD interview method."
weight = 16

[extra]
difficulty = "Intermediate to Advanced"
estimated_time = "Ongoing Practice (10 weeks for an interview-ready foundation)"
prerequisites = "You can build a CRUD backend with a database; basic DSA and networking. The Java & Spring Boot or Web Development roadmap covers this."
badge = "ARCHITECTURE"
toc_expand = true

# Landing page carousel
carousel_image = "roadmaps/interview-prep-cyber.webp"
carousel_title = "System Design"
carousel_description = "Design backends that scale: caching, databases, queues, distributed systems, LLD, and the HLD interview playbook."
+++

System design is the work of deciding how the pieces of a software system fit together: which components exist, how data flows between them, where it is stored, and what happens when something breaks. Writing a correct function is a coding problem. Keeping that function correct when it runs on 40 machines, behind a load balancer, talking to a database that occasionally stalls, is a design problem.

This roadmap is designed by the **Computer Coding Club (CC), MNNIT Allahabad** to take you from "I can build a CRUD app" to "I can design, defend, and debug a real backend." It is equally useful for placement interviews, where HLD and LLD rounds are now standard for SDE roles, and for your first internship, where you will be asked to build something that has to stay up.

{% <alert_info> %}
**Where the deep content lives**: each module below gives you the core ideas, then links to the matching lessons and a capstone walkthrough on **[Archon](https://archon.ayushjadaun.com/system-design/course)**, a free and open-source engineering knowledge base. The modules here follow Archon's System Design and LLD courses in the same order, and Archon tracks your lesson progress if you work through them there.
{% </alert_info> %}

---

## 1. Orientation

### 1.1 What System Design Actually Covers

Every design question is a trade-off between a handful of properties. You cannot maximise all of them, so the job is to pick deliberately and explain why.

| Property | The Question | Typical Lever |
| :--- | :--- | :--- |
| **Scalability** | Can it handle 10x the load? | Horizontal scaling, sharding, caching |
| **Availability** | Is it up when users need it? | Replication, redundancy, failover |
| **Latency** | How fast does one request finish? | Caching, CDNs, async processing, data locality |
| **Consistency** | Does every reader see the latest write? | Replication mode, quorums, transactions |
| **Durability** | Does written data survive crashes? | Replication, write-ahead logs, backups |
| **Cost & Simplicity** | Can a small team run it? | Fewer moving parts, managed services |

### 1.2 HLD vs. LLD

* **High-Level Design (HLD)**: boxes and arrows. Services, databases, caches, queues, and how requests flow between them. Interview prompts sound like "Design a URL shortener" or "Design a chat app." Modules 1-11 cover HLD.
* **Low-Level Design (LLD)**: classes and interfaces inside one service. Object modelling, design patterns, clean extensible code. Prompts sound like "Design a parking lot" or "Design Splitwise." Module 12 covers LLD.

Most Indian product companies run one round of each for SDE-1 and above. Service companies and early internship rounds lean towards LLD and OOP.

### 1.3 Where Are You Starting From?

{% <mermaid> %}
graph TD
    Start["Your Starting Point"] --> T1["Track A: 2nd year, built a few CRUD apps"]
    Start --> T2["Track B: Placement season in 3 months"]
    Start --> T3["Track C: Intern or new grad shipping real backends"]

    T1 --> R1["Modules 1-6 in order, one small project per building block"]
    T2 --> R2["All 11 HLD modules at speed, Module 12 in parallel, then mocks"]
    T3 --> R3["Modules 6-10 and the Pulse case study. Read DDIA alongside work"]
{% </mermaid> %}

{% <alert_warning> %}
**Memorising "the answer" to *[Design Twitter](https://archon.ayushjadaun.com/system-design-interviews/twitter-feed)* does not work.** Interviewers change one constraint and watch what you do. Learn the building blocks and their trade-offs until you can derive a design from requirements. Treat case studies as practice problems for that skill, not scripts to recite.
{% </alert_warning> %}

---

## 2. Module 1: Foundations, Scaling & Estimation

**Goal**: trace a request from browser to server, explain why one server stops being enough, and size a system with back-of-the-envelope numbers.

### 2.1 The Request Path

You should be able to narrate this end to end, because every component in later modules sits somewhere on this path.

{% <mermaid> %}
graph LR
    B["Browser"] -->|"1. DNS lookup"| D["DNS Resolver"]
    D -->|"IP address"| B
    B -->|"2. TCP + TLS handshake"| CDN["CDN Edge"]
    CDN -->|"3. cache miss"| LB["Load Balancer"]
    LB --> S1["App Server 1"]
    LB --> S2["App Server 2"]
    S1 --> C[("Cache")]
    S1 --> DB[("Database")]
{% </mermaid> %}

### 2.2 From One Server to a Million Users

The classic scaling story, in the order you usually need each step:

1. **One box** runs the app and the database. Fine for a college project.
2. **Separate the database** onto its own machine so app and data scale independently.
3. **Make app servers stateless** (sessions in Redis or a signed token), then put several behind a **load balancer**. This is horizontal scaling.
4. **Add a cache** for hot reads and a **CDN** for static assets.
5. **Add read replicas** when reads still overwhelm the database.
6. **Move slow work to queues** so requests return quickly.
7. **Shard the data** only when one database can no longer take the writes or hold the data.

**Vertical scaling** (a bigger machine) is simpler and often enough for longer than you would expect. **Horizontal scaling** (more machines) has no hard ceiling but requires stateless services and changes how you handle data.

### 2.3 Requirements Come First

Split every problem into **functional requirements** (what the system does: "users can shorten a URL") and **non-functional requirements** (how well it does it: "redirects in under 50 ms at p99, 99.99% available, links never lost"). Non-functional requirements drive almost every design decision, so pin them down with numbers.

### 2.4 Latency Numbers Worth Memorising

Exact values change with hardware. The **orders of magnitude** are what matter, because they tell you where time goes.

| Operation | Approximate Time |
| :--- | :--- |
| L1 cache reference | ~1 ns |
| Main memory reference | ~100 ns |
| Read 1 MB sequentially from memory | ~10-50 µs |
| SSD random read | ~100 µs |
| Round trip within the same datacenter | ~0.5 ms |
| Redis `GET` over the network (same region) | ~0.5-1 ms |
| Read 1 MB sequentially from SSD | ~1 ms |
| Spinning-disk seek | ~10 ms |
| Round trip India ↔ US East | ~200-250 ms |

Three takeaways that drive most designs:

1. Memory is roughly 1,000x faster than a network hop, which is why caches exist.
2. A network round trip inside a datacenter costs about as much as reading 1 MB from SSD, so **batching** requests matters more than micro-optimising code.
3. Cross-continent round trips are slow and physics will not fix that, which is why CDNs and regional deployments exist.

### 2.5 Back-of-the-Envelope Estimation

Interviewers want to see that your numbers are in the right ballpark and that they change your design. Round aggressively.

**Constants to remember**: 1 day ≈ 86,400 s ≈ **10⁵ s**. 1 month ≈ 2.5 × 10⁶ s. 1 million requests/day ≈ **12 requests/s**. Peak traffic is typically 2-5x average.

**Worked example: a URL shortener with 100 million new links per month.**

* **Writes**: 100M / 2.5M s ≈ **40 writes/s** average, maybe 200/s at peak. One database handles this easily.
* **Reads**: assume a 100:1 read:write ratio, so **~4,000 redirects/s**, peaking near 20,000/s. This is the number that shapes the design: a read-heavy workload means caching matters most.
* **Storage**: ~500 bytes per row × 100M/month × 12 × 5 years ≈ 6 × 10⁹ rows × 500 B ≈ **3 TB**. Fits on one large database, but plan for a key-value store or sharding.
* **Keyspace**: 7 characters of base62 gives 62⁷ ≈ **3.5 trillion** codes, far more than the 6 billion needed.

{% <alert_success> %}
**Interview habit**: end every estimate with a sentence that connects it to the design, such as "4,000 reads/s with a hot head of popular links, so I'll put a cache in front of the database and expect a high hit rate."
{% </alert_success> %}

### 2.6 Capstone Sketch: URL Shortener

{% <mermaid> %}
graph LR
    U["User"] --> LB["Load Balancer"]
    LB --> API["Shortener API"]
    API --> C[("Redis cache<br/>code → URL")]
    API --> DB[("Key-value / SQL<br/>code → URL")]
    API -.->|"click event"| Q["Queue"] --> AN[("Analytics store")]
{% </mermaid> %}

* **Code generation**: hashing the URL (collisions need handling) vs. a counter encoded in base62 (needs a distributed ID source, and codes are guessable unless shuffled) vs. pre-generated random keys handed out to servers in batches.
* **Redirect type**: `301` is cached by browsers (fewer hits, worse analytics); `302` sends every click through you.
* **Analytics** must not slow redirects, so emit click events to a queue and aggregate them asynchronously.

#### Go Deeper on Archon

* [How the Internet Works](https://archon.ayushjadaun.com/system-design/fundamentals/how-the-internet-works) (20 min)
* [Requirements: Functional vs Non-Functional](https://archon.ayushjadaun.com/system-design/fundamentals/requirements) (30 min)
* [Zero to a Million Users](https://archon.ayushjadaun.com/system-design/fundamentals/zero-to-million-users) (15 min)
* [Estimation Cheat Sheet](https://archon.ayushjadaun.com/system-design/interview/estimation-cheat-sheet) (10 min) and [Estimation Practice](https://archon.ayushjadaun.com/system-design/fundamentals/estimation-practice) (15 min)
* **Capstone**: [Design a URL Shortener](https://archon.ayushjadaun.com/system-design-interviews/url-shortener)

---

## 3. Module 2: Storage & Databases

**Goal**: pick the right database for a workload, explain how it stores and indexes data on disk, and design a schema around access patterns.

### 3.1 Picking a Family

| Family | Examples | Good At | Weak At |
| :--- | :--- | :--- | :--- |
| **Relational (SQL)** | PostgreSQL, MySQL | Transactions, joins, constraints, flexible queries | Horizontal write scaling needs extra work |
| **Key-value** | Redis, DynamoDB | Very fast lookups by key, simple scaling | Queries by anything other than the key |
| **Wide-column** | Cassandra, ScyllaDB, Bigtable | Massive write throughput, time-ordered data per partition | Ad-hoc queries, joins, transactions |
| **Document** | MongoDB | Nested, evolving shapes read as a whole | Cross-document transactions and joins (possible, not natural) |
| **Columnar / OLAP** | ClickHouse, BigQuery, Snowflake | Aggregations over billions of rows | Single-row updates, high-QPS point lookups |
| **Search** | Elasticsearch, OpenSearch | Full-text search, relevance, faceting | Being the primary source of truth |
| **Graph** | Neo4j | Multi-hop relationship queries | Everything else |

{% <alert_info> %}
**Default to PostgreSQL.** It handles far more than most student projects and startups ever need, and it is easier to move a well-modelled Postgres schema to something specialised later than the reverse. Reach for another store when you can name the specific access pattern Postgres handles badly.
{% </alert_info> %}

### 3.2 How Databases Store and Find Data

* **B-trees** (most SQL databases) keep sorted pages on disk and update them in place. Reads and range scans are fast.
* **LSM-trees** (Cassandra, RocksDB, ScyllaDB) buffer writes in memory, flush them as sorted immutable files, and merge those files in the background (compaction). Writes are fast and sequential; reads may check several files, which Bloom filters help with.
* **Indexes** turn full scans into lookups, and every index speeds up reads at the cost of slower writes and more storage. **Composite indexes** follow the leftmost-prefix rule: an index on `(user_id, created_at)` serves `WHERE user_id = ?` and `WHERE user_id = ? ORDER BY created_at`, but not `WHERE created_at > ?` on its own.
* **OLTP vs. OLAP**: transactional workloads (many small reads and writes by key) want row stores like Postgres; analytical workloads (scan and aggregate millions of rows) want columnar stores like ClickHouse. Running heavy analytics on your OLTP database is a common way to slow down production.

### 3.3 Transactions & Concurrent Updates

* **ACID** transactions group writes so they commit or roll back together.
* **Isolation levels**: *read committed* (Postgres default) prevents dirty reads; *repeatable read* gives each transaction a consistent snapshot; *serializable* behaves as if transactions ran one at a time.
* **Lost updates**: two requests read a balance of 100, both subtract 30, both write 70. Prevent it with an atomic update (`SET balance = balance - 30`), a row lock (`SELECT ... FOR UPDATE`), or optimistic locking with a version column.

### 3.4 Schema Design for Access Patterns

Start from the queries, not the entities. List the top reads and writes with their frequency, then design tables and indexes so each common query touches as few rows and partitions as possible. Normalise by default in SQL; denormalise deliberately (counters, precomputed feeds) when a hot read path needs it. In NoSQL stores, the table design *is* the query design, so you often keep one table per access pattern.

### 3.5 Blob & Object Storage

Object storage (S3, GCS, Cloudflare R2, MinIO) holds images, videos, backups, and logs. It is cheap, very durable, and effectively unlimited. Store the file in object storage and its metadata and URL in your database. Let clients upload directly with **pre-signed URLs** so large files never pass through your app servers.

#### Go Deeper on Archon

* [SQL vs NoSQL](https://archon.ayushjadaun.com/system-design/fundamentals/sql-vs-nosql) (15 min)
* [Indexing](https://archon.ayushjadaun.com/system-design/databases/indexing-deep-dive) (45 min)
* [Storage Engines: B-Trees vs LSM Trees](https://archon.ayushjadaun.com/system-design/databases/storage-engines) (55 min)
* [Choosing a Database](https://archon.ayushjadaun.com/system-design/databases/database-selection-guide) (20 min)
* [Schema Design for Access Patterns](https://archon.ayushjadaun.com/system-design/databases/schema-design-social) (40 min)
* **Capstone**: [Design Dropbox / Google Drive](https://archon.ayushjadaun.com/system-design-interviews/dropbox): chunk and deduplicate files, keep metadata consistent, sync across devices.

---

## 4. Module 3: Caching

**Goal**: put caches in the right places, keep them correct when data changes, and survive cache failures and stampedes.

Caching is the highest-leverage tool in system design and the most common source of subtle bugs. Caches appear at every layer: the browser, the CDN, an in-process map, a shared Redis cluster, and the database's own buffer pool.

### 4.1 Strategies

| Strategy | How It Works | Use When |
| :--- | :--- | :--- |
| **Cache-aside** | App reads cache; on miss reads DB and fills cache | The default for read-heavy workloads |
| **Read-through** | Cache library loads from DB on miss | Same as cache-aside, with the logic in the cache layer |
| **Write-through** | Writes go to cache and DB synchronously | Reads must see fresh data right after a write |
| **Write-back** | Writes go to cache; DB is updated later | Very write-heavy, can tolerate losing recent writes |
| **Write-around** | Writes go to DB only; cache fills on read | Data written once and rarely read back soon |

{% <mermaid> %}
graph LR
    App["App Server"] -->|"1. GET key"| Cache[("Redis")]
    Cache -->|"2. miss"| App
    App -->|"3. SELECT"| DB[("Database")]
    DB -->|"4. row"| App
    App -->|"5. SET key, TTL"| Cache
{% </mermaid> %}

### 4.2 The Problems You Must Be Able to Discuss

* **Invalidation**: on update, *delete* the cache key rather than writing the new value, so a slow concurrent writer cannot overwrite fresh data with stale data. Always set a TTL as a safety net.
* **Eviction**: LRU (least recently used) is the default. LFU (least frequently used) is better when a few keys stay hot for a long time.
* **Stampede (thundering herd)**: a popular key expires and thousands of requests hit the database at once. Fixes are request coalescing (one request recomputes and the rest wait, such as Go's `singleflight`), a short lock on recompute, serving stale data while one request refreshes, or refreshing slightly before expiry with random jitter on TTLs.
* **Hot keys**: one key gets so much traffic that a single cache node saturates. Replicate that key across nodes or add a small in-process cache in front of Redis.
* **Cache penetration**: requests for keys that do not exist always miss and hit the database. Cache the "not found" result briefly, or use a Bloom filter.
* **Cache failure**: if the cache cluster goes down, can the database survive the full load? If not, you need rate limiting or degraded responses, not just a cache.

### 4.3 Consistent Hashing

A cache cluster spreads keys across nodes. With `hash(key) % N`, adding one node remaps almost every key and empties the cache. **Consistent hashing** places nodes and keys on a ring so adding or removing a node moves only about 1/N of the keys. **Virtual nodes** (each server appears many times on the ring) smooth out uneven load. The same technique shows up again in sharding (Module 7).

#### Go Deeper on Archon

* [Caching Strategies](https://archon.ayushjadaun.com/system-design/caching/caching-strategies) (25 min)
* [Cache Invalidation](https://archon.ayushjadaun.com/system-design/caching/cache-invalidation) (25 min)
* [Thundering Herd & Stampedes](https://archon.ayushjadaun.com/system-design/caching/thundering-herd) (20 min)
* [Consistent Hashing](https://archon.ayushjadaun.com/system-design/distributed-systems/consistent-hashing) (15 min)
* **Capstone**: [Design a Distributed Cache](https://archon.ayushjadaun.com/system-design-interviews/distributed-cache)

---

## 5. Module 4: Networking, CDNs & Load Balancing

**Goal**: explain how traffic is routed from a user to the right healthy server, and where DNS, CDNs, and load balancers sit in that path.

### 5.1 Protocols in One Pass

* **DNS** resolves a name to an IP. Records are cached at every layer according to their TTL, which is why DNS changes "take time to propagate." GeoDNS returns different IPs per region and is a cheap way to route users to the nearest datacenter.
* **TCP vs. UDP**: TCP gives you ordered, reliable delivery with congestion control, at the cost of a handshake and head-of-line blocking. UDP gives you raw datagrams. Use it when late data is useless (voice, video, games) or when a protocol builds its own reliability on top, as QUIC does.
* **HTTP/1.1, HTTP/2, HTTP/3**: HTTP/1.1 handles one request at a time per connection, so browsers open several connections. HTTP/2 multiplexes many streams over one TCP connection, but a lost TCP packet still stalls every stream. HTTP/3 runs over **QUIC** on UDP, so a lost packet only stalls its own stream, and connection setup is faster.
* **TLS** encrypts and authenticates the connection. TLS 1.3 needs one round trip for a fresh handshake. TLS is usually terminated at the load balancer or reverse proxy.

### 5.2 CDNs

A Content Delivery Network caches content at edge locations close to users. Static assets are the obvious use; modern CDNs also cache API responses with short TTLs and run code at the edge.

* **Pull CDN**: the edge fetches from your origin on the first miss. This is the default.
* **Push CDN**: you upload content ahead of time. Useful for large files you know will be requested.
* **Cache busting**: put a content hash in asset filenames (`app.3f9a1c.js`) so you can cache them forever and still deploy new versions instantly.

### 5.3 Load Balancers & Reverse Proxies

| | L4 Load Balancer | L7 Load Balancer |
| :--- | :--- | :--- |
| **Sees** | IP addresses and ports | Full HTTP request: path, headers, cookies |
| **Can do** | Fast, protocol-agnostic forwarding | Path-based routing, TLS termination, retries, header rewrites |
| **Examples** | AWS NLB, HAProxy in TCP mode | AWS ALB, Nginx, Envoy |

* **Algorithms**: round robin (default), least connections (when request costs vary), and consistent hashing (when the same key should keep hitting the same backend).
* **Health checks** remove dead instances. Make the health endpoint check what the instance needs to serve traffic, not every downstream dependency, or one slow database will pull every instance out of rotation at once.
* **Reverse proxies** (Nginx, Caddy, Envoy) sit in front of app servers to terminate TLS, compress, buffer slow clients, serve static files, and rate-limit.

{% <alert_warning> %}
**Avoid sticky sessions** when you can. If session state lives in one app server's memory, losing that server logs users out, and uneven stickiness creates hot servers. Keep app servers **stateless** and put session state in Redis or a signed token.
{% </alert_warning> %}

#### Go Deeper on Archon

* [DNS](https://archon.ayushjadaun.com/system-design/networking/dns-deep-dive) (20 min)
* [CDNs](https://archon.ayushjadaun.com/system-design/caching/cdn-deep-dive) (30 min)
* [L4 vs L7 Load Balancing](https://archon.ayushjadaun.com/system-design/load-balancing/l4-vs-l7) (20 min)
* [Load Balancing Algorithms](https://archon.ayushjadaun.com/system-design/load-balancing/algorithms) (20 min)
* [Health Checks](https://archon.ayushjadaun.com/system-design/load-balancing/health-checks) (20 min)
* **Capstone**: [Design a CDN](https://archon.ayushjadaun.com/system-design-interviews/cdn)

---

## 6. Module 5: APIs & Real-Time Communication

**Goal**: design clean, paginated, rate-limited APIs and choose the right communication style for each interaction.

### 6.1 Choosing a Communication Style

| Style | Transport | Best For | Watch Out For |
| :--- | :--- | :--- | :--- |
| **REST + JSON** | HTTP | Public APIs, CRUD, cacheable reads | Over-fetching; many round trips for nested data |
| **gRPC** | HTTP/2 + Protobuf | Internal service-to-service calls, streaming | Not browser-native; harder to debug by hand |
| **GraphQL** | HTTP | Clients with varied data needs (many screens, mobile) | Caching is harder; resolver N+1 queries; query cost limits |
| **WebSockets** | Persistent TCP | Bidirectional real-time: chat, multiplayer, collaboration | Stateful connections complicate load balancing and deploys |
| **Server-Sent Events** | HTTP | Server → client streams: notifications, live scores, LLM tokens | One direction only |
| **Long polling** | HTTP | Real-time when nothing else is allowed | Wasteful at scale |
| **Webhooks** | HTTP callback | Notifying *other* systems of events | Retries, signatures, and idempotency are on you |

### 6.2 Details Interviewers Probe

* **Pagination**: `OFFSET` pagination gets slower as the offset grows and skips or repeats rows when data changes. **Cursor (keyset) pagination** (`WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 20`) is stable and fast. Use it for feeds.
* **Versioning**: prefer additive, backward-compatible changes. When you must break, version explicitly (`/v2/` or a header) and run both versions during migration.
* **Errors**: consistent error bodies with a machine-readable code. RFC 9457 problem details is a reasonable standard.
* **Schema evolution**: use expand-contract migrations (add the new column, write both, backfill, switch reads, drop the old column later), and never reuse a Protobuf field number. Events other teams consume are a public API too.

### 6.3 Rate Limiting

| Algorithm | Idea | Trade-off |
| :--- | :--- | :--- |
| **Fixed window** | Count requests per calendar minute | Simple; allows 2x bursts at window boundaries |
| **Sliding window log** | Store every request timestamp, count those in the last 60 s | Exact; memory grows with traffic |
| **Sliding window counter** | Weighted mix of current and previous window counts | Close to exact, constant memory. A good default |
| **Token bucket** | Tokens refill at rate r up to capacity b; each request takes one | Allows controlled bursts. Widely used for APIs |
| **Leaky bucket** | Requests queue and drain at a fixed rate | Smooths output; adds latency |

In a distributed setup the counters live in Redis, and the check-and-increment must be atomic (a Lua script, or `INCR` with `EXPIRE`), or two servers can both allow the last request. Decide whether the limiter **fails open** (allow traffic if Redis is down; protects availability) or **fails closed** (protects the backend). Return `429` with a `Retry-After` header so well-behaved clients back off.

### 6.4 Real-Time Example: Chat

{% <mermaid> %}
sequenceDiagram
    participant A as Sender
    participant G1 as Gateway (A's connection)
    participant MS as Message Service
    participant DB as Message Store
    participant G2 as Gateway (B's connection)
    participant B as Recipient
    A->>G1: send(msg, client_msg_id)
    G1->>MS: forward
    MS->>DB: append with per-conversation seq
    MS-->>G1: ack (seq)
    MS->>G2: route via session registry
    G2->>B: deliver
    B-->>G2: delivered receipt
{% </mermaid> %}

Clients hold WebSocket connections to stateful **gateway** servers, and a **session registry** (Redis) maps each online user to their gateway. Messages are stored partitioned by `conversation_id` and ordered by a per-conversation sequence number. The client attaches its own message ID so a retried send is not stored twice. Offline users get a push notification and sync from their last seen sequence number when they reconnect.

#### Go Deeper on Archon

* [REST Best Practices](https://archon.ayushjadaun.com/system-design/api-design/rest-best-practices) (10 min)
* [RPC Fundamentals](https://archon.ayushjadaun.com/system-design/api-design/rpc-fundamentals) (20 min)
* [Communication Patterns](https://archon.ayushjadaun.com/system-design/patterns/communication-patterns) (10 min)
* [Rate Limiting](https://archon.ayushjadaun.com/system-design/distributed-systems/rate-limiting) (15 min)
* **Capstone**: [Design a Rate Limiter](https://archon.ayushjadaun.com/system-design-interviews/rate-limiter). For the real-time side, also try [Design a Chat System](https://archon.ayushjadaun.com/system-design-interviews/chat-system).

---

## 7. Module 6: Asynchronous Processing & Messaging

**Goal**: move slow work off the request path with queues and background jobs, and make producers and consumers safe under retries and overload.

### 7.1 Why Queues

A queue decouples the code that produces work from the code that does it. It absorbs bursts, lets slow consumers catch up, and lets one event fan out to many consumers. If a user does not need the result to see the next screen (sending an email, resizing an image, updating analytics), it belongs in a queue.

| | Kafka | RabbitMQ | AWS SQS | Redis Streams |
| :--- | :--- | :--- | :--- | :--- |
| **Model** | Append-only partitioned log | Broker with exchanges and queues | Managed queue | Append-only log in Redis |
| **After consumption** | Retained for a configured period; consumers can replay | Deleted once acknowledged | Deleted once acknowledged | Retained until trimmed |
| **Ordering** | Per partition | Per queue (with one consumer) | None (Standard), per group (FIFO) | Per stream |
| **Strength** | Very high throughput, replay, many independent consumers | Flexible routing, per-message acks, priorities | Zero operations | Simple, you probably already run Redis |
| **Use for** | Event pipelines, CDC, analytics firehoses | Task queues, work dispatch | Background jobs on AWS | Moderate-volume buffers and job queues |

### 7.2 Concepts to Know

* **Consumer groups**: consumers in a group share partitions, so each message is processed once per group; different groups each get every message.
* **Delivery guarantees**: *at-most-once* (may lose), *at-least-once* (may duplicate, the common default), and *exactly-once* (see Module 8).
* **Dead-letter queues (DLQ)**: messages that keep failing move aside after N attempts so they do not block the queue. Someone must alert on and inspect the DLQ.
* **Backpressure**: if producers outpace consumers, the queue grows. Monitor **consumer lag**, alert on it, and decide in advance whether to scale consumers, slow producers, or shed load.

### 7.3 Idempotency & Safe Retries

Networks fail ambiguously: if a request times out, you do not know whether the server processed it. Clients and queues retry, and every retry can cause a duplicate.

* **Idempotency keys**: the client sends a unique key with each logical operation (an `Idempotency-Key` header). The server stores the key with the result and returns the stored result on a retry instead of charging the card twice.
* **Natural idempotency**: `SET status = 'paid'` is idempotent; `balance = balance - 100` is not. Prefer the former, or deduplicate by event ID with a unique constraint.

### 7.4 Capstone Sketch: Notification System

{% <mermaid> %}
graph LR
    S["Producer Services"] --> API["Notification API<br/>validate, dedupe, prefs"]
    API --> Q1["Push Queue"]
    API --> Q2["SMS Queue"]
    API --> Q3["Email Queue"]
    Q1 --> W1["Push Workers"] --> P1["FCM / APNs"]
    Q2 --> W2["SMS Workers"] --> P2["SMS Providers"]
    Q3 --> W3["Email Workers"] --> P3["Email Provider"]
    W1 -.-> DLQ["Dead-letter Queue"]
{% </mermaid> %}

Separate queues per channel so a slow SMS provider does not delay push notifications. An idempotency key per (user, event) prevents double sends on retry. Per-provider circuit breakers let SMS fail over to a secondary provider, and a per-user rate limit stops a bug from sending someone 500 messages.

#### Go Deeper on Archon

* [Event-Driven vs Request-Driven](https://archon.ayushjadaun.com/system-design/patterns/event-vs-request) (10 min)
* [Message Queues](https://archon.ayushjadaun.com/system-design/message-queues/index) (10 min)
* [Idempotency & Safe Retries](https://archon.ayushjadaun.com/system-design/api-design/idempotency) (5 min)
* [Kafka Internals](https://archon.ayushjadaun.com/system-design/message-queues/kafka-internals) (35 min)
* [Backpressure](https://archon.ayushjadaun.com/system-design/message-queues/backpressure-patterns) (20 min)
* **Capstone**: [Design a Notification System](https://archon.ayushjadaun.com/system-design-interviews/notification-system)

---

## 8. Module 7: Distributed Data: Replication, Partitioning & Consistency

**Goal**: replicate and shard data across machines, and reason precisely about what consistency each design gives you under failure.

### 8.1 Replication

{% <mermaid> %}
graph TD
    W["Writes"] --> L[("Leader")]
    L -->|"replication log"| F1[("Follower 1")]
    L -->|"replication log"| F2[("Follower 2")]
    R["Reads"] --> F1
    R --> F2
{% </mermaid> %}

* **Leader-follower**: one node takes writes; followers replicate and serve reads. Followers lag, so a user may not see their own write if the next read hits a follower. Fix it by reading a user's recent writes from the leader.
* **Synchronous vs. asynchronous**: synchronous replication waits for followers before acknowledging, which is safer but slower. Many setups use async, or one synchronous follower plus async for the rest.
* **Multi-leader**: writes accepted in several regions. Needed for multi-region writes, but concurrent conflicting writes must be resolved somehow.
* **Leaderless (Dynamo-style)**: clients write to and read from several replicas. With N replicas, writing to W and reading from R where **W + R > N** guarantees the read set overlaps the latest write. Cassandra and DynamoDB descend from this design.

### 8.2 CAP and PACELC

**CAP**: when a network **partition** happens, a distributed data store must choose between **consistency** (every read sees the latest write, or errors) and **availability** (every request gets a non-error response, possibly stale). Partitions are unavoidable in real networks, so the real choice is C or A *during a partition*.

**PACELC** adds the common case: if there is a Partition, choose A or C; **E**lse, when everything is healthy, choose between **L**atency and **C**onsistency. Synchronous cross-region replication is consistent but slow on every request, not only during failures.

* **PA/EL** (Dynamo-style stores such as Cassandra by default): stay available, answer fast, reconcile later.
* **PC/EC** (systems like Google Spanner): pay latency for consistency.

### 8.3 Consistency Models

From strongest to weakest, roughly:

* **Linearizable**: the system behaves as if there is one copy of the data and every operation happens at a single instant. Needed for locks and unique usernames.
* **Causal**: everyone sees operations in an order that respects cause and effect. A reply never appears before the message it replies to.
* **Read-your-writes**: you always see your own updates, even if others see them later.
* **Monotonic reads**: you never see data go backwards in time between two reads.
* **Eventual**: if writes stop, replicas converge. No promise about when.

In interviews, say which guarantee each piece of data needs. A bank balance and a like counter do not need the same model, and using the strongest everywhere is slow and expensive.

### 8.4 Partitioning & Sharding

When one machine cannot hold the data or absorb the writes, split the data by a **partition key**.

* **Range partitioning** (A-M, N-Z, or by date) keeps range queries efficient but creates hot spots when traffic clusters, such as every write going to "today."
* **Hash partitioning** spreads load evenly but makes range queries scatter across every shard. Consistent hashing (Module 3) keeps rebalancing cheap.
* **Choosing the key** is the decision that matters. Pick the key most queries filter by (`user_id` for a social app, `conversation_id` for chat) so a typical request touches one shard. Watch for **celebrity keys** that concentrate traffic on one shard.

{% <alert_warning> %}
**Shard last, not first.** Sharding makes joins, transactions, unique constraints, and schema changes much harder. Before sharding, exhaust indexing, query fixes, caching, read replicas, and a bigger machine. A single well-tuned Postgres instance handles a lot more than students expect.
{% </alert_warning> %}

#### Go Deeper on Archon

* [CAP Theorem](https://archon.ayushjadaun.com/system-design/distributed-systems/cap-theorem) (15 min)
* [Replication Strategies](https://archon.ayushjadaun.com/system-design/distributed-systems/replication) (5 min)
* [Consistency Patterns](https://archon.ayushjadaun.com/system-design/patterns/consistency-patterns) (15 min)
* [Data Partitioning](https://archon.ayushjadaun.com/system-design/patterns/data-partitioning) (15 min)
* [Sharding](https://archon.ayushjadaun.com/system-design/databases/sharding) (45 min)
* **Capstone**: [Design a Distributed Key-Value Store](https://archon.ayushjadaun.com/system-design-interviews/key-value-store)

---

## 9. Module 8: Coordination: Time, Leaders & Transactions

**Goal**: order events without a global clock, elect a leader safely, and keep multi-service operations correct.

### 9.1 Time and Ordering

* Machine clocks drift, and NTP corrections can move them backwards. **Never rely on wall-clock timestamps from different machines to order events.** "Last write wins" by timestamp silently loses data under clock skew.
* **Lamport clocks** give a logical ordering consistent with causality. **Vector clocks** can also detect that two writes were concurrent.
* For ordering within one entity (messages in a chat), have a single authority assign a **sequence number** per partition.
* **ID generation**: auto-increment does not work across shards. Use **UUIDv7** or **Snowflake-style IDs** (timestamp + machine ID + per-machine sequence), which are unique without coordination and roughly time-sortable, which keeps B-tree indexes efficient.

### 9.2 Leader Election, Consensus & Locks

Consensus lets a group of machines agree on a sequence of values even when some crash. **Raft** is the version to understand:

* Nodes elect a **leader** for a numbered **term**. If followers stop hearing heartbeats, one times out (randomised timeout) and calls an election.
* The leader appends commands to its log and replicates them. An entry is **committed** once a **majority** has stored it.
* A cluster of **2f + 1** nodes tolerates **f** failures, which is why clusters have 3 or 5 nodes: 4 nodes tolerate no more failures than 3.

You will rarely implement consensus, but you will depend on it. "Use etcd or ZooKeeper for leader election" is a valid design move. **Distributed locks** need a **lease** (they expire if the holder dies) and a **fencing token** (an increasing number the storage layer checks), because a paused process can wake up still believing it holds an expired lock.

### 9.3 Distributed Transactions: 2PC, Sagas & the Outbox

When one business action touches several services or databases, you cannot wrap it in a single local transaction.

* **Two-phase commit (2PC)**: a coordinator asks every participant to prepare, then to commit. It is correct, but a crashed coordinator can leave participants blocked holding locks. Rare across microservices.
* **Sagas**: split the action into local transactions, each with a **compensating action**. "Reserve seat → charge card → issue ticket"; if the charge fails, run "release seat." Coordinate with an **orchestrator** service or by **choreography** (services react to each other's events).
* **Transactional outbox**: the classic bug is "write to the DB, then publish an event," where the process crashes in between and the event is lost. Write the event into an `outbox` table **in the same DB transaction**, then have a relay or CDC tool (such as Debezium) publish it.

{% <mermaid> %}
graph LR
    S["Order Service"] -->|"one transaction"| DB[("orders + outbox")]
    DB -->|"relay / CDC"| Q["Message Queue"]
    Q --> P["Payment Service"]
    Q --> N["Notification Service"]
{% </mermaid> %}

### 9.4 The Exactly-Once Myth

Exactly-once *delivery* across a network is not achievable in general. What systems provide is **at-least-once delivery + idempotent processing = effectively-once results**. Kafka's exactly-once semantics cover reads and writes inside Kafka's own transactions; side effects outside Kafka, such as calling a payment provider, still need idempotency keys.

**Capstone thinking for payments**: every charge carries an idempotency key, the payment record moves through an explicit state machine (created → pending → succeeded/failed), provider webhooks are deduplicated, and a daily reconciliation job compares your ledger with the provider's report, because something will eventually disagree.

#### Go Deeper on Archon

* [Logical Clocks](https://archon.ayushjadaun.com/system-design/distributed-systems/vector-clocks-lamport-timestamps) (40 min)
* [Leader Election](https://archon.ayushjadaun.com/system-design/distributed-systems/leader-election) (5 min)
* [Distributed Locking](https://archon.ayushjadaun.com/system-design/distributed-systems/distributed-locking) (15 min)
* [Distributed Transactions](https://archon.ayushjadaun.com/system-design/distributed-systems/distributed-transactions) (40 min)
* [Exactly-Once Semantics](https://archon.ayushjadaun.com/system-design/distributed-systems/exactly-once-semantics) (5 min)
* **Capstone**: [Design a Payment System](https://archon.ayushjadaun.com/system-design-interviews/payment-system). For Raft and Paxos in depth, see Archon's [Distributed Systems course](https://archon.ayushjadaun.com/distributed-systems/).

---

## 10. Module 9: Reliability, Security & Observability

**Goal**: design systems that degrade gracefully instead of cascading, protect themselves at the edge, and can be debugged in production.

Most outages are not caused by a lack of capacity. They are caused by one slow dependency and a system that reacts badly to it.

### 10.1 Stability Patterns

* **Timeouts on every network call.** A call without one can hang forever and hold a thread, a connection, and memory with it. Set timeouts from measured latency (a little above p99), not round numbers.
* **Retry only what is safe** (idempotent operations, transient errors such as timeouts and `503`), with **exponential backoff and jitter**. Without jitter, every client that failed together retries together and knocks the recovering service over again (a **retry storm**). Retries at every layer multiply: 3 retries across 3 layers is 27 attempts, so cap them with a retry budget.
* **Circuit breakers**: after N consecutive failures to a dependency, stop calling it for a cooldown and fail fast, then let a few trial requests through (**half-open**). This protects both the caller's resources and the struggling dependency.
* **Bulkheads**: separate connection or worker pools per dependency so one slow dependency cannot use up every thread.
* **Load shedding**: when overloaded, reject excess work quickly (`429` / `503`) rather than queueing it until everything times out.
* **Graceful degradation**: decide in advance what the product does when each dependency is down. Recommendations are down: show trending items. Analytics is down: checkout still works.

### 10.2 Security in Design

* Authenticate at the edge (API gateway), authorise in the service that owns the data, and enforce **tenant isolation** in one shared place so no individual query can forget it.
* Validate input at every trust boundary. Never build SQL from user-supplied identifiers; use allow-lists for column names and bound parameters for values.
* Return only the fields a client needs. Serialising whole internal objects leaks data the moment someone adds a field.
* Keep secrets in a secrets manager, rotate them, and give each service the least privilege it needs. Encrypt in transit (TLS) and at rest.

### 10.3 Observability & SLOs

* **Metrics, logs, traces**: metrics tell you *that* something is wrong, logs tell you *what* happened, and distributed traces show *where* time went across services (OpenTelemetry).
* **Measure percentiles, not averages.** A p50 of 20 ms with a p99 of 4 s means 1 in 100 requests is terrible, and a page that makes 50 backend calls hits that tail on most loads.
* **SLIs, SLOs, error budgets**: an SLI is a measured signal (fraction of requests under 300 ms), an SLO is the target (99.9% over 30 days), and the error budget is the 0.1% you are allowed to fail. When it runs out, reliability work takes priority over features.

The [DevOps Roadmap](@/roadmaps/devops.md) covers running Prometheus, Grafana, and alerting in practice.

#### Go Deeper on Archon

* [Availability Patterns](https://archon.ayushjadaun.com/system-design/patterns/availability-patterns) (15 min)
* [Circuit Breakers](https://archon.ayushjadaun.com/system-design/distributed-systems/circuit-breaker) (10 min)
* [Stability Patterns](https://archon.ayushjadaun.com/system-design/patterns/stability-patterns) (10 min)
* [Observability](https://archon.ayushjadaun.com/system-design/advanced/observability-in-design) (10 min)
* [Security in Design](https://archon.ayushjadaun.com/system-design/advanced/security-in-design) (10 min)
* **Capstone**: [Design an API Gateway](https://archon.ayushjadaun.com/system-design-interviews/api-gateway)

---

## 11. Module 10: Advanced Architecture

**Goal**: choose service boundaries and data ownership, design for multiple regions, and add specialised subsystems such as search and geospatial.

### 11.1 Monolith → Modular Monolith → Microservices

{% <mermaid> %}
graph LR
    M["Monolith<br/>one codebase, one deploy"] --> MM["Modular Monolith<br/>one deploy, enforced internal boundaries"]
    MM --> MS["Microservices<br/>many deploys, network boundaries"]
{% </mermaid> %}

* **Monolith**: one deployable. Fastest to build, simplest to debug, and transactions are free. It becomes painful when many teams step on each other, or when one part needs very different scaling.
* **Modular monolith**: still one deployable, organised into modules with explicit interfaces and no reaching into each other's tables. You get most of the structure of microservices without network calls or distributed transactions.
* **Microservices**: independently deployable services, each owning its data (**database per service**). They solve an **organisational** problem: many teams shipping independently. The cost is network failures everywhere, distributed transactions, harder debugging, and a large platform burden.

{% <alert_warning> %}
**When not to use microservices**: one team, an early product, unclear domain boundaries, or no investment in CI/CD, tracing, and on-call. Splitting too early produces a "distributed monolith," where every change still touches five services but now they fail over the network. Start with a modular monolith and extract a service when a concrete reason appears.
{% </alert_warning> %}

### 11.2 CQRS, Event Sourcing & Serverless

* **CQRS**: separate models for writes and reads. Writes go to a normalised store; reads come from views built for specific queries (a search index, a feed table, an analytics rollup). Many systems do this without calling it CQRS.
* **Event sourcing**: store the sequence of events as the source of truth and derive current state by replaying them. It gives you a full audit history at the cost of harder schema evolution. Useful for ledgers; heavy for a typical CRUD app.
* **Serverless** functions run on demand and scale to zero. Good for spiky traffic, glue code, and webhooks. Watch for cold starts, time limits, cost at sustained load, and thousands of instances each opening a database connection.

### 11.3 Multi-Region, Search & Geospatial

* **Multi-region**: start with one write region plus read replicas and a CDN elsewhere. Active-active writes across regions need conflict resolution or a globally consistent database, and both are expensive. Know your RPO (data you can lose) and RTO (time to recover) before choosing.
* **Search**: an inverted-index engine (Elasticsearch, OpenSearch) fed asynchronously from the source-of-truth database, often via CDC. Search results may lag writes by seconds, and that is usually fine.
* **Geospatial**: "find drivers near me" uses a spatial index (geohash, H3, or S2 cells, or Redis `GEO` commands) so a query checks a few nearby cells instead of every point.

### 11.4 Capstone Sketch: Ride Matching

{% <mermaid> %}
graph LR
    D["Driver App"] -->|"location every 4s"| LS["Location Service"]
    LS --> GI[("In-memory geo index<br/>geohash / H3 cells")]
    R["Rider App"] --> MS["Matching Service"]
    MS --> GI
    MS --> TS["Trip Service<br/>state machine"]
    TS --> TDB[("Trips DB")]
{% </mermaid> %}

500K active drivers updating every 4 s is about 125,000 location writes per second, and only the latest position matters. Keep current positions in memory, sharded by city, and persist a sampled trail asynchronously. Two riders must never get the same driver, so reserve a driver with an atomic compare-and-set (available → offered) that times out, and model the trip as an explicit state machine (requested → matched → arrived → in progress → completed or cancelled).

#### Go Deeper on Archon

* [Microservices vs Monolith](https://archon.ayushjadaun.com/system-design/patterns/microservices-vs-monolith) (10 min)
* [Database per Service](https://archon.ayushjadaun.com/system-design/advanced/database-per-service) (15 min)
* [CQRS](https://archon.ayushjadaun.com/system-design/advanced/cqrs-when-to-use) (10 min)
* [Multi-Region Architecture](https://archon.ayushjadaun.com/system-design/advanced/multi-region-design) (15 min)
* [Search Systems](https://archon.ayushjadaun.com/system-design/patterns/search-patterns) (10 min) and [Geospatial Basics](https://archon.ayushjadaun.com/system-design/geospatial/index) (10 min)
* **Capstone**: [Design Amazon / E-Commerce](https://archon.ayushjadaun.com/system-design-interviews/e-commerce). For the ride-matching sketch above in full, see [Design Uber / Lyft](https://archon.ayushjadaun.com/system-design-interviews/uber).

---

## 12. Module 11: The Interview Method

**Goal**: run a 45-minute system design interview end to end: clarify, estimate, sketch, deep-dive, and defend trade-offs out loud.

### 12.1 A 45-Minute Framework

| Phase | Time | What You Do |
| :--- | :--- | :--- |
| **1. Requirements** | 5 min | Functional requirements (the 3-4 core features) and non-functional ones (scale, latency, availability, consistency). Write them down. |
| **2. Estimates** | 3-5 min | QPS, storage, read:write ratio. Only the numbers that affect the design. |
| **3. API & data model** | 5 min | Key endpoints and the main tables or entities with their access patterns. |
| **4. High-level design** | 10-15 min | Draw the request path end to end. Get a simple, working design on the board first. |
| **5. Deep dives** | 10-15 min | Scale the bottleneck, handle failure, discuss trade-offs. Follow the interviewer's lead, or pick the most interesting part yourself. |
| **6. Wrap-up** | 2-3 min | Summarise, name what you would monitor, and what you would improve with more time. |

### 12.2 Driving the Conversation

* **Think out loud.** Silence reads as being stuck. Narrate options before choosing one.
* **State trade-offs explicitly**: "I'll use fan-out on write because reads dominate; the cost is expensive celebrity posts, which I'll handle with a hybrid."
* **Check in** at the end of each phase: "Does this cover what you had in mind before I go deeper?"
* **Start simple, then scale.** One server and a database first, then add the cache, replicas, queue, and shards as the numbers demand. Interviewers want the reasoning, not a finished diagram copied from a blog post.

### 12.3 Practice Problem: News Feed

{% <mermaid> %}
graph LR
    P["Post Service"] --> PDB[("Posts")]
    P --> FQ["Fan-out Queue"]
    FQ --> FW["Fan-out Workers"]
    FW --> FC[("Feed cache<br/>per-user post IDs")]
    R["Feed Service"] --> FC
    R --> PDB
{% </mermaid> %}

100M daily users loading the feed 10 times a day is about 12,000 feed reads per second. **Fan-out on write** pushes post IDs into every follower's feed at post time (fast reads, expensive for accounts with millions of followers). **Fan-out on read** builds the feed at request time (cheap writes, slow reads). The standard answer is a **hybrid**: push for normal users, pull for celebrities, and merge at read time. Store only post IDs in feed caches and hydrate content from a separate post cache, so edits and deletes do not require rewriting millions of feeds. Full walkthrough: [Design Twitter / News Feed](https://archon.ayushjadaun.com/system-design-interviews/twitter-feed).

### 12.4 Common Mistakes

* Jumping to the diagram without clarifying requirements.
* Adding Kafka, Kubernetes, and microservices to a problem that needs none of them.
* Estimates that never affect any decision.
* Ignoring failure: what happens when this database, cache, or region goes down?
* Hand-waving the hard part ("we'll just shard it") without naming the shard key.
* Defending a choice after the interviewer points out a flaw. Acknowledge it and adapt.

#### Go Deeper on Archon

* [The 45-Minute Framework](https://archon.ayushjadaun.com/system-design/interview/framework) (10 min)
* [Discussing Trade-offs](https://archon.ayushjadaun.com/system-design/interview/discussing-tradeoffs) (10 min)
* [Common Mistakes](https://archon.ayushjadaun.com/system-design/interview/common-mistakes) (10 min)
* [Mock Interview: Design Twitter](https://archon.ayushjadaun.com/system-design/interview/mock-walkthrough) (15 min)
* [Architecture Review Drills](https://archon.ayushjadaun.com/system-design/advanced/architecture-review) (15 min)
* **Capstone**: [Design Instagram](https://archon.ayushjadaun.com/system-design-interviews/instagram) as a full timed mock. When you finish the course, the final capstones combine everything: [Uber / Lyft](https://archon.ayushjadaun.com/system-design-interviews/uber), [Google Docs](https://archon.ayushjadaun.com/system-design-interviews/google-docs), and [YouTube](https://archon.ayushjadaun.com/system-design-interviews/youtube).

---

## 13. Module 12: Low-Level Design (LLD)

LLD rounds test whether you can turn a fuzzy problem into a clean object model that survives the next requirement change. Machine-coding rounds go further and ask for working code in 90 minutes. This module follows Archon's [LLD course](https://archon.ayushjadaun.com/lld/).

### 13.1 OOP & Modelling

Find the **nouns** in the problem (candidate classes) and the **verbs** (candidate methods), then decide which nouns are real entities with identity and rules, and which are just values. Prefer **composition** ("a car has an engine") over inheritance unless there is a genuine is-a relationship. Be able to draw a UML class diagram and a simple state diagram on the spot.

* [OOP Concepts in Depth & UML Class Diagrams](https://archon.ayushjadaun.com/cs-fundamentals/oop-concepts-uml) (55 min)
* [UML for Interviews](https://archon.ayushjadaun.com/lld/modelling/uml-for-interviews) (50 min)
* [From Nouns to Classes: Domain Modelling for LLD](https://archon.ayushjadaun.com/lld/modelling/from-nouns-to-classes) (65 min)

### 13.2 Design Principles

* **S**ingle Responsibility: a class has one reason to change.
* **O**pen/Closed: add behaviour by adding code (a new class), not by editing a growing `if/else` chain.
* **L**iskov Substitution: a subclass must work anywhere its parent is expected, without surprises.
* **I**nterface Segregation: many small interfaces beat one large one that forces empty implementations.
* **D**ependency Inversion: depend on interfaces and inject implementations. This is what makes code testable.

Around SOLID sit the practical rules: keep coupling low and cohesion high, prefer immutable value objects, and design for testability from the start.

* [SOLID Principles: Overview](https://archon.ayushjadaun.com/architecture-patterns/solid-principles/) (10 min)
* [Composition over Inheritance](https://archon.ayushjadaun.com/lld/principles/composition-over-inheritance) (30 min)
* [Cohesion, Coupling & the Law of Demeter](https://archon.ayushjadaun.com/lld/principles/cohesion-coupling-demeter) (35 min)
* [Designing for Testability](https://archon.ayushjadaun.com/lld/principles/designing-for-testability) (40 min)

### 13.3 Design Patterns That Actually Come Up

| Pattern | Problem It Solves | Classic LLD Use |
| :--- | :--- | :--- |
| **Strategy** | Swap an algorithm at runtime | Pricing rules, payment methods, rate-limit algorithms |
| **Factory** | Centralise object creation | Creating vehicles or notification channels by type |
| **Observer** | Notify many listeners of a change | Event updates, stock price alerts |
| **State** | Behaviour depends on an object's state | Vending machine, elevator, order lifecycle |
| **Builder** | Construct objects with many optional parts | Complex request or config objects |
| **Decorator** | Add behaviour without subclassing | Logging, caching, retries around a service |
| **Adapter** | Make an incompatible interface fit | Wrapping third-party payment SDKs |
| **Singleton** | One shared instance | Config, connection pool. Use sparingly; it hurts testability |

* [Design Patterns: One Page Each](https://archon.ayushjadaun.com/lld/patterns/) (10 min)
* [Strategy](https://archon.ayushjadaun.com/lld/patterns/strategy) (25 min), [Observer](https://archon.ayushjadaun.com/lld/patterns/observer) (25 min), [State](https://archon.ayushjadaun.com/lld/patterns/state) (25 min)
* [Pattern Selection Guide](https://archon.ayushjadaun.com/lld/patterns/pattern-selection-guide) (35 min)
* **Capstone**: [Design a Parking Lot](https://archon.ayushjadaun.com/lld-interviews/parking-lot)

### 13.4 The LLD Interview Method

1. **Clarify requirements and scope** for 3-5 minutes. Ask what is in and out.
2. **Identify entities** and their **behaviours**.
3. **Draw relationships**: has-a vs. is-a.
4. **Define interfaces** for anything likely to vary (pricing, payment, notification).
5. **Write the core code** for one or two key flows, not every getter.
6. **Discuss extensions and concurrency**: what changes if two users book the last slot at once?

{% <mermaid> %}
classDiagram
    class ParkingLot {
        +List~Floor~ floors
        +park(Vehicle) Ticket
        +unpark(Ticket) Receipt
    }
    class Floor {
        +List~Spot~ spots
        +findFreeSpot(VehicleType) Spot
    }
    class Spot {
        +SpotType type
        +boolean occupied
    }
    class Ticket {
        +String id
        +Spot spot
        +Instant entryTime
    }
    class PricingStrategy {
        <<interface>>
        +price(Ticket, Instant) Money
    }
    ParkingLot "1" --> "*" Floor
    Floor "1" --> "*" Spot
    ParkingLot --> PricingStrategy
    Ticket --> Spot
{% </mermaid> %}

* [The LLD Interview Framework](https://archon.ayushjadaun.com/lld/method/lld-interview-framework) (35 min)
* [Machine Coding Rounds](https://archon.ayushjadaun.com/lld/method/machine-coding-rounds) (40 min)
* [Common LLD Mistakes](https://archon.ayushjadaun.com/lld/method/common-lld-mistakes) (30 min)
* [Mock Interview: Design a Parking Lot](https://archon.ayushjadaun.com/lld/method/mock-interview-parking-lot) (40 min)

### 13.5 Concurrency in LLD

Interviewers love the double-booking question: two users click "book" on the last seat at the same moment. Answers, from simplest to most scalable: a lock around the check-and-book (correct, but a bottleneck if global); a lock per show or per seat; a database unique constraint or conditional update (`UPDATE seats SET held_by = ? WHERE id = ? AND held_by IS NULL`); and a temporary **hold with expiry**, so abandoned checkouts release seats. Know what makes a class thread-safe (immutability, confinement, or synchronisation) and the classic problems: producer-consumer, readers-writers, and dining philosophers.

* [Thread-Safe Class Design](https://archon.ayushjadaun.com/lld/concurrency/thread-safe-class-design) (50 min)
* [Booking & Inventory Concurrency: Preventing Double Booking](https://archon.ayushjadaun.com/lld/concurrency/booking-inventory-concurrency) (55 min)
* [Classic Synchronization Problems, Solved](https://archon.ayushjadaun.com/system-design/concurrency/classic-synchronization-problems) (75 min)
* **Capstone**: [Design a Movie Booking System](https://archon.ayushjadaun.com/lld-interviews/movie-booking)

### 13.6 Classic Case Studies

* **Parking lot**: floors, spots by type, tickets, and a pricing strategy (hourly, flat, weekend). Interesting parts: assigning spots fairly, two cars arriving for the last spot, and adding EV charging spots without rewriting everything.
* **Elevator**: a state machine per elevator (idle, moving up, moving down, doors open) and a scheduling strategy that assigns requests. The scheduling algorithm is the part to make swappable.
* **Rate limiter (LLD)**: a `RateLimiter` interface with `TokenBucket` and `SlidingWindow` implementations, per-user state in a concurrent map, and thread-safe refills.
* **LRU cache**: a hash map for O(1) lookup plus a doubly linked list for O(1) recency updates. Know the hand-rolled version, and know the Java shortcut:

```java
// LinkedHashMap with accessOrder=true keeps entries in LRU order.
class LRUCache<K, V> extends LinkedHashMap<K, V> {
    private final int capacity;

    LRUCache(int capacity) {
        super(capacity, 0.75f, true); // true = order by access, not insertion
        this.capacity = capacity;
    }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
        return size() > capacity;
    }
}
```

* **Splitwise**: users, groups, expenses with split strategies (equal, exact, percentage), and balances. Interesting parts: storing net balances per user pair, "simplify debts" (compute each user's net balance, then greedily settle the largest creditor against the largest debtor), and rounding paise correctly.

* [Design an Elevator System](https://archon.ayushjadaun.com/lld-interviews/elevator-system) (40 min)
* [Design an LRU / LFU Cache](https://archon.ayushjadaun.com/lld-interviews/lru-cache) (50 min)
* [Design a Rate Limiter (LLD)](https://archon.ayushjadaun.com/lld-interviews/rate-limiter) (40 min)
* **Capstone**: [Design Splitwise](https://archon.ayushjadaun.com/lld-interviews/splitwise) (75 min)

---

## 14. A Real-World Case Study from CC: Pulse

Interview case studies are clean. Production is not. For a design that was built, load-tested, and run in production by a CC member during an internship, read **[Building Pulse During My Internship](@/blog/2026/2026-12-02-pulse-engagement-engine.md)**. It is an event-ingestion and analytics backend, and many concepts from this roadmap show up in it:

| Concept in This Roadmap | How Pulse Applied It |
| :--- | :--- |
| Modular monolith (Module 10) | One Go deployable with hexagonal modules; domain code depends on interfaces, never on database drivers |
| Picking stores by access pattern (Module 2) | Three stores with one job each: MongoDB for content, Redis Streams as an ingest buffer, ClickHouse for analytics |
| Queues as a buffer (Module 6) | The request appends to a Redis Stream and returns `202`; workers batch-insert into ClickHouse, so a slow database never slows the product |
| Batching (Module 1) | Deduplicating a 500-event batch with one Redis round trip instead of 500 raised drain throughput from ~10k to 40-50k events/s |
| Idempotency (Module 6) | Duplicate events are dropped twice: a Redis check on event ID, and `ReplacingMergeTree` in ClickHouse as a backstop |
| Read models (Module 10) | Materialized views maintain daily rollup tables on insert, so dashboards read kilobytes instead of scanning raw events |
| Consistency vs. speed (Module 7) | Approximate `uniq()` counts made side-by-side panels disagree; switching to `uniqExact()` made every panel agree |
| Circuit breakers (Module 9) | Breakers on every store, and a lesson in what counts as a failure: a cache miss is a success, and a caller's cancellation is neither |
| Retry storms and jitter (Module 9) | Breakers on every instance reopening at the same moment overloaded the database; random jitter on the cooldown fixed it |

{% <alert_success> %}
**Why read it**: it shows the part interviews skip. Each textbook pattern needed a production fix before it behaved correctly, and the bug was often in a *classification* decision (what is a failure, what is invalid, what is a duplicate) rather than in the architecture itself.
{% </alert_success> %}

---

## 15. A 10-Week Study Plan

Reading hours come from the lesson times in Archon's courses (about 21 hours for the HLD modules and 54 for the full LLD course). Add roughly the same again for practice: sketching capstones before reading the walkthroughs, and building small pieces in your own projects.

| Week | HLD (Reading) | LLD (Reading) | Practice |
| :--- | :--- | :--- | :--- |
| 1 | Module 1: Foundations (~2.8 h) | 13.1 OOP & Modelling (~3.8 h) | Estimate QPS and storage for 5 apps you use daily; sketch the URL shortener |
| 2 | Module 2: Storage & Databases (~5.2 h) | — | `EXPLAIN ANALYZE` your slow queries and add indexes; sketch Dropbox |
| 3 | Modules 3-4: Caching, Networking (~3.4 h) | 13.2 Principles (~5.5 h) | Add Redis cache-aside to a CRUD project and measure the speed-up |
| 4 | Modules 5-6: APIs, Messaging (~2.8 h) | 13.3 Patterns, first half (~6 h) | Move one slow task to a background queue; add idempotency keys to an endpoint |
| 5 | Modules 7-8: Distributed Data, Coordination (~3.6 h) | 13.3 Patterns, second half (~6 h) | Set up a Postgres read replica in Docker; sketch the KV store and payment system |
| 6 | Modules 9-10: Reliability, Architecture (~2.4 h) | 13.4 Interview Method (~2.9 h) | Add timeouts, retries with jitter, and a circuit breaker around one dependency; break it on purpose |
| 7 | Module 11: Interview Method (~1.2 h) | 13.5 Concurrency (~4.2 h) | Timed mock: Instagram. Solve parking lot in code |
| 8 | Final capstones: Uber, Google Docs, YouTube | 13.6 Classic case studies (~9.3 h) | Solve LRU and movie booking in code with tests |
| 9 | Revisit your weakest two modules | More case studies (pick ~8 h) | Two mock HLD interviews with batchmates; swap roles |
| 10 | Mixed mocks | Splitwise and one machine-coding round (90 min) | Two mock LLD interviews; review every mistake |

{% <alert_info> %}
**Building beats reading.** A cache you added, a queue you drained, and a breaker you watched trip will make your interview answers specific in a way that videos will not. Pick one project and keep adding the building blocks from this roadmap to it.
{% </alert_info> %}

---

## 16. Curated Resources

**Start here (free and open source)**

{{<pretty_link url="https://archon.ayushjadaun.com/system-design/course" title="Archon: System Design Course" description="The 11-module course this roadmap follows, with ordered lessons, a capstone walkthrough per module, and progress tracking." />}}

{{<pretty_link url="https://archon.ayushjadaun.com/lld/" title="Archon: Low-Level Design Course" description="OOP, principles, every classic pattern, the LLD interview method, concurrency, and 25+ LLD case studies." />}}

{{<pretty_link url="https://archon.ayushjadaun.com/system-design-interviews/" title="Archon: System Design Interview Walkthroughs" description="Full written walkthroughs of 40+ HLD problems, from URL shortener to stock exchange." />}}

**Books**

* **Designing Data-Intensive Applications** by Martin Kleppmann. The single best book on this subject. Its chapters on replication, partitioning, transactions, and consistency map directly to Modules 2, 7, and 8.
* **System Design Interview, Volumes 1 & 2** by Alex Xu (Volume 2 with Sahn Lam). Interview-shaped walkthroughs of the classic problems.
* **Head First Design Patterns** by Eric Freeman and Elisabeth Robson. An approachable start for LLD patterns.

**Free references**

{{<pretty_link url="https://github.com/donnemartin/system-design-primer" title="The System Design Primer" description="The most popular open-source system design study guide on GitHub, with topic summaries, case studies, and Anki flashcards." />}}

{{<pretty_link url="https://aws.amazon.com/builders-library/" title="Amazon Builders' Library" description="How Amazon engineers handle timeouts, retries, backoff with jitter, load shedding, and caching in production." />}}

{{<pretty_link url="https://sre.google/books/" title="Google SRE Books (free online)" description="The canonical texts on SLOs, error budgets, monitoring, and handling overload." />}}

{{<pretty_link url="https://jepsen.io/" title="Jepsen" description="Detailed analyses of how real databases behave under network partitions, and whether they keep the guarantees they advertise." />}}

**Papers worth reading once**

{{<pretty_link url="https://raft.github.io/" title="Raft Consensus Algorithm" description="The Raft paper, In Search of an Understandable Consensus Algorithm, plus an interactive visualisation of leader election and log replication." />}}

{{<pretty_link url="https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf" title="Dynamo: Amazon's Highly Available Key-value Store (2007)" description="The paper behind leaderless replication, quorums, consistent hashing, and vector clocks in practice." />}}

Also worth finding: the Google **Bigtable**, **Spanner**, and **MapReduce** papers.

**Engineering blogs and creators**

* Company engineering blogs (Discord, Uber, Netflix, Cloudflare, Stripe, Zerodha, Swiggy, Zomato). Read the posts about migrations and outages; they show real trade-offs.
* **ByteByteGo** (Alex Xu): short visual explainers.
* **Gaurav Sen** and **Arpit Bhayani**: Indian educators with deep system design content.
* **Concept && Coding** (Shrayansh Jain): a thorough LLD playlist, Hindi-friendly.

---

## 17. Where to Next in the CC Ecosystem

* **[Java & Spring Boot Roadmap](@/roadmaps/java-spring-boot.md)**: build the backend services you design here, with transactions, caching, and production essentials.
* **[Web Development Roadmap](@/roadmaps/web-development.md)**: the full-stack applications these designs serve, from the browser to the API.
* **[DevOps Roadmap](@/roadmaps/devops.md)**: deploy, scale, and observe your designs with Docker, Kubernetes, and Prometheus.
* **[System Administration Roadmap](@/roadmaps/sysadmin.md)**: the Linux and networking layer every distributed system runs on.
* **[Competitive Programming Roadmap](@/roadmaps/competitive-programming.md)**: the DSA rounds that come before the design rounds in most placement processes.
