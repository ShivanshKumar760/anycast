# Multi-Region Django API Architecture on Fly.io

This architecture deploys a stateless **Django + DRF + JWT** API across two geographic regions (**Singapore `sin`** and **Frankfurt `fra`**) behind a **Single Anycast IP**, backed by a **Fly Managed Postgres** primary database connected over Fly's private WireGuard (`6PN`) mesh.

---

## 1. Normal Multi-Region Traffic Flow

Under normal conditions, **Fly.io's BGP Anycast Edge Proxy** terminates TLS at the edge closest to the user and routes requests to the nearest healthy Fly Machine.

![Multi-Region Django API Architecture on Fly.io](./images/fly-django-multi-region.jpeg)

### How Traffic Moves
* **Global Edge Entry:** All clients connect to the exact same **Single Anycast IPv4/IPv6** address regardless of their location.
* **Geo-Proximity Routing:**
  * **Asian traffic** is routed by the Fly Edge Proxy directly to **Fly Machine (`sin`)** in Singapore.
  * **European traffic** is routed to **Fly Machine (`fra`)** in Frankfurt.
* **Private Mesh Database Access:** Both Fly Machines communicate with **Fly Managed Postgres (`sin`)** over an encrypted **Private WireGuard (`6PN`) Mesh** without exposing the database to the public internet.
  * `sin` executes low-latency local queries.
  * `fra` performs cross-region queries transparently over `6PN`.

---

## 2. Automatic Regional Failover (Same Anycast IP)

If a region experiences an outage or fails health checks, Fly.io automatically reroutes global traffic to the remaining healthy region with zero DNS changes or IP updates.

![Django API Regional Failover on Fly.io](./images/fly-django-failover.jpeg)

### Failover Behavior
* **Zero-DNS Failover:** Clients continue hitting the **Same Single Anycast IP**—no client-side retries against a new IP or DNS TTL delays are required.
* **Health Check Detection:** When **Fly Machine (`sin`)** stops responding to HTTP/TCP health checks, the **Fly Edge Proxy** immediately removes `sin` from the active routing pool.
* **Automatic Rerouting:** Both Asian and European requests are seamlessly routed to **Fly Machine (`fra`)**, which scales to handle 100% of global traffic.
* **Continued Database Connectivity:** As long as the primary database remains reachable, `fra` continues serving reads and writes over the **Private `6PN` Mesh**.

---

## 3. Core Architecture Components

| Component | Region | Role & Tech Stack |
| :--- | :--- | :--- |
| **Fly Edge Proxy** | Global (Anycast) | BGP routing, SSL/TLS termination, and automated health-check failover |
| **App Compute (`sin`)** | Singapore (`sin`) | Firecracker microVM running **Django + DRF + JWT** via Gunicorn/uWSGI |
| **App Compute (`fra`)** | Frankfurt (`fra`) | Firecracker microVM running **Django + DRF + JWT** via Gunicorn/uWSGI |
| **Private Network** | Global (`6PN`) | Encrypted WireGuard mesh connecting all Machines and databases privately |
| **Primary Database** | Singapore (`sin`) | **Fly Managed Postgres** with persistent NVMe volume and automated backups |