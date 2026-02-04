⚠️ Project Status: Archived

This repository is no longer under active development.
It remains public as a portfolio reference for architecture,
service design, and DevOps-related decisions.

📘 Auth Service – Online Reservation

Identity & Authentication for a microservice-based reservation system

---

## 🌿 About this repository

This repository contains the **Auth Service** for my portfolio project **Online Reservation**.  
The service is implemented as a standalone microservice and serves as an entry point into the following topics:

- authentication  
- authorization  
- role models (RBAC)  
- token-based identity  
- cross-service security  

This project accompanies my learning journey towards microservices, FastAPI, and modern web architecture.

---

## 🎯 Responsibilities of the Auth Service

The Auth Service handles all functionality related to user identity and access control, including:

### ✔ Registration
- creation of a new account  
- storage of the password hash  
- initial assignment of a user role (e.g. `customer`)

### ✔ Login
- validation of email + password  
- issuing a JWT access token  
- issuing an optional refresh token (later)

### ✔ Roles & Claims
- storage of the user’s role  
- passing the role within the JWT (e.g. `role=customer`, `role=business`)  
- foundation for routing to the appropriate frontend

### ✔ Token Verification
- endpoint to validate existing tokens  
- used by both BFFs (Business & Customer)

### ✔ Routing / Frontend Detection
- after login, the system determines which UI the user should see:
  - Customer frontend  
  - Business frontend  

*(The actual redirect happens on the client side – the Auth Service only provides the role information.)*

---

## 🧱 Part of the overall architecture

The Auth Service forms the foundation for all other components of the system.

```mermaid
graph LR
  CFE[Customer Frontend] --> CBFF[Customer BFF]
  BFE[Business Frontend] --> BBFF[Business BFF]

  CBFF -->|Verify Token| AUTH[Auth Service]
  BBFF -->|Verify Token| AUTH

  AUTH --> DBAUTH[(Auth DB)]

