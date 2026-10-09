# The Gateway Layer: Reverse Proxy, Load Balancer, and API Gateway

This document explores the infrastructure components that sit between a user and a backend server to ensure scalability, reliability, and security.

## 1. The Single Server Bottleneck
- A direct connection between a client and a single server works for small traffic but fails under load.
- Exposed servers handle too many responsibilities (SSL/TLS, application logic, static files, and security), leading to performance degradation.

## 2. Reverse Proxy
- **Definition:** A component that sits in front of backend servers and works on their behalf.
- **Key Benefits:**
    - **SSL Termination:** Offloads expensive TLS handshakes from the application server.
    - **Caching:** Serves repetitive responses (e.g., product catalogs) from memory, bypassing the backend.
    - **Compression:** Reduces payload size using *Gzip* or *Brotli*.
    - **Security:** Hides server IP addresses and blocks malicious traffic.

## 3. Load Balancer
- **Problem:** A single backend server reaches capacity; adding multiple servers requires a way to distribute traffic.
- **Strategies:**
    - **Round Robin:** Sequential distribution.
    - **Least Connections:** Sends traffic to the server with the fewest active requests.
    - **IP Hashing:** Routes specific client IPs to the same backend for session consistency.
- **Layer 4 vs. Layer 7:**
    - **Layer 4:** Operates on TCP/IP; fast but unaware of HTTP content.
    - **Layer 7:** Inspects URLs, headers, and cookies; allows intelligent content-based routing.
- **Health Checks:** Automatically removes failing servers from the traffic pool to ensure high availability.

## 4. API Gateway
- **Context:** Essential for microservices architectures to avoid duplicated infrastructure code across multiple services.
- **Core Functions:**
    - **Authentication/Authorization:** Validates tokens and permissions at the edge.
    - **Rate Limiting:** Protects the system from abuse/spikes.
    - **Request/Response Transformation:** Translates between formats (e.g., JSON to XML).
    - **API Versioning:** Routes requests to specific versions of a service.
    - **Visibility:** Centralized logging and monitoring for the entire system.

## 5. Modern Architecture & Decision Framework
- **Why they are confused:** Modern tools (like *Nginx*, *Kong*, and *Envoy*) often combine all three roles depending on configuration.
- **Real-world layering:**
    - **CDN:** Globally distributed edge servers for static content.
    - **API Gateway:** Entry point for authentication and policy enforcement.
    - **Load Balancer:** Distributes traffic to specific service clusters.
    - **Reverse Proxy:** Internal proxying for service-to-service communication.

**Key Takeaway:** These components are not competitors but complementary layers that solve distinct problems as systems scale from a simple monolith to complex, distributed microservices.
