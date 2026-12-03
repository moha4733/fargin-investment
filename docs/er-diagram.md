# ER-diagram

```mermaid
erDiagram
    BRUGER ||--o{ HENVENDELSE : sender
    PROJEKT ||--o{ HENVENDELSE : modtager
```

En henvendelse vedrører ét projekt og sendes af én bruger. Henvendelsen reserverer ingen plads.
