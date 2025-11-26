# Debugging Lecture Demo

This is the "buggy" e-commerce system we used in demo of the lecture on debugging. It has bugs to demo how to proceed to demo real-world bugs. The system includes bugs in server-side Python code (which you can debug with IDE debuggers) and client-side JavaScript code (which you can debug with browser developer tools). One component also has performance problems, which we used to show how profilers like [py-spy](https://github.com/benfred/py-spy) can help find slow code (see `debuging-perfromance-send-batch.txt` for example commands). Since the system has multiple services, we also show how distributed tracing systems like [Jaeger](https://www.jaegertracing.io/) can help you understand how requests flow through the services (see `distributed-tracing.txt` for setup instructions). Check `simplle-curl-commands.txt` for example API calls to test the system.

## System Architecture

```mermaid
graph TB
    Client[Web Browser]
    Gateway[API Gateway :5010<br/>Serves Frontend & API]

    User[User Service :5001]
    Inventory[Inventory Service :5002]
    Notification[Notification Service :5003]
    Order[Order Service :5004]
    Payment[Payment Service :5005]

    DB[(MySQL Database<br/>ecommerce)]

    Client -->|Static Files| Gateway
    Client -->|/api/* REST API| Gateway

    Gateway --> User
    Gateway --> Inventory
    Gateway --> Notification
    Gateway --> Order
    Gateway --> Payment

    User --> DB
    Inventory --> DB
    Order --> DB
    Payment --> DB

    Order --> Inventory
    Order --> User
    Notification --> User
    Payment --> ExternalBank[External Bank API]

    style User fill:#fff,stroke:#000
    style Inventory fill:#fff,stroke:#000
    style Notification fill:#fff,stroke:#000
    style Order fill:#fff,stroke:#000
    style Payment fill:#fff,stroke:#000
    style Gateway fill:#fff,stroke:#000
    style Client fill:#fff,stroke:#000
    style DB fill:#fff,stroke:#000
    style ExternalBank fill:#fff,stroke:#000,stroke-dasharray: 5 5
```

## Service Definitions

### API Gateway (Port 5010)
- Serves static frontend files (HTML, CSS, JavaScript)
- Routes all API requests to appropriate microservices
- Acts as single entry point for the entire application
- Handles CORS configuration for cross-origin requests

### User Service (Port 5001)
- Manages user data and authentication
- Handles discount code validation and usage tracking
- Calculates promotional discounts (Buy 2 Get 1 Free)
- Database tables: `users`, `discount_codes`, `used_discount_codes`

### Inventory Service (Port 5002)
- Manages product catalog and stock levels
- Tracks available and reserved inventory
- Serves product images
- Handles stock availability checks
- Database table: `products`

### Order Service (Port 5004)
- Creates and manages customer orders
- Coordinates between User, Inventory, and Notification services
- Calculates order totals with discounts
- Validates inventory availability before order creation
- Database table: `orders`

### Notification Service (Port 5003)
- Sends notifications to users about order status
- Fetches user details for notification delivery
- Supports batch notification sending
- No database storage (stateless service)

### Payment Service (Port 5005)
- Processes payment transactions
- Integrates with external bank API (simulated)
- Tracks payment status and transaction numbers
- Handles concurrent payment requests
- Database table: `payments`

### MySQL Database
- Stores all persistent application data
- Database name: `ecommerce`
- User: `ecommerce_user` / Password: `ecommerce_pass`
- Tables: users, products, orders, payments, notifications, discount_codes, used_discount_codes
