# Context: PlantUML Sequence Diagram (Robustness Analysis)

Use this syntax guide to generate Sequence Diagrams following the Boundary-Control-Entity (Robustness) pattern.

## 1. Participant Types (Robustness Analysis)
Explicitly declare participants to define the architecture:
```plantuml
actor "User Name" as User
boundary "Page/ViewName" as View
control "Controller/Service" as Ctrl
entity "Model/Database" as Entity
database "DB System" as DB
```
- **Boundary**: UI components (Pages, Forms).
- **Control**: Logic components (Controllers, API Handlers, Services).
- **Entity**: Data models or Database tables.

## 2. Relationships & Messages
- **Synchronous**: `Source -> Target: Message`
- **Return/Reply**: `Target --> Source: Data/Response`
- **Self-Call**: `Source -> Source: Internal Process`

## 3. Activation Lifecycle
Track the lifespan of execution:
```plantuml
User -> Ctrl: Request
activate Ctrl
Ctrl -> Entity: Save
activate Entity
Entity --> Ctrl: ID
deactivate Entity
Ctrl --> User: Response
deactivate Ctrl
```
**Shortcut Syntax:**
- `++` Activate target.
- `--` Deactivate source.
```plantuml
User -> Ctrl ++: Request
Ctrl --> User --: Response
```

## 4. Control Structures
**Conditionals (Alt/Else):**
```plantuml
alt Condition True
    Ctrl -> View: Show Success
else Condition False
    Ctrl -> View: Show Error
end
```
**Loops:**
```plantuml
loop For each item
    Ctrl -> Entity: Process Item
end
```
**Optional:**
```plantuml
opt If config enabled
    Ctrl -> External: Sync
end
```

## 5. Grouping & Partitioning
Use `box` to group components by layer:
```plantuml
box "Frontend" #White
    boundary View
end box

box "Backend" #LightGrey
    control Ctrl
    entity Entity
end box
```

## 6. Formatting
- Use `autonumber` for step numbering.
- Use `return` for simple returns.
- **Strict Mode**: `skinparam style strictuml` (Recommended for clean arrows).

## Example Template
```plantuml
@startuml
autonumber
skinparam style strictuml

actor User
box "System"
    boundary UI
    control API
    entity DB
end box

User -> UI ++: Submit Form
UI -> API ++: POST /data
API -> DB ++: Save()
return ID
return 200 OK
return Show Success
@enduml
```
