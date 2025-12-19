# Context: PlantUML Use Case Diagram

Use this syntax guide to generate Use Case Diagrams.

## 1. Actors
- **Definition**: `:Actor Name:` or `actor "Actor Name" as Alias`
- **Inheritance**: `User <|-- Admin` (Admin satisfies User role)

## 2. Use Cases
- **Definition**: `(Use Case Name)` or `usecase "Name" as Alias`
- **Description**: Use `..`, `--`, `==` separators inside quotes for multi-line details.

## 3. Relationships
- **Association**: `Actor --> (UseCase)`
- **Include**: `(Base) .> (Included) : <<include>>` (Required dependency)
- **Extend**: `(Extension) .> (Base) : <<extend>>` (Optional behavior)

## 4. Structure
- **Left to Right**: `left to right direction` (Recommended for readability).
- **Packages/Rectangles**: Group use cases by system boundary.
```plantuml
rectangle "System Name" {
  (Use Case 1)
  (Use Case 2)
}
```

## 5. Notes
- `note right of (UseCase) : Note Text`
- `note "Text" as N` linked with `(UseCase) .. N`

## Example Template
```plantuml
@startuml
left to right direction
actor User
actor "System Admin" as Admin

rectangle "System Boundary" {
  usecase "Login" as UC1
  usecase "Register" as UC2
  usecase "View Dashboard" as UC3
}

User --> UC1
User --> UC2
Admin --> UC1
Admin --> UC3
@enduml
```
